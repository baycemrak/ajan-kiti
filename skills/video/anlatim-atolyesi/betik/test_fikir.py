import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date

from fikir import denetle, oku

BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fikir.py')
BUGUN = date(2030, 6, 30)
BASLIK = 'fikir\tsütun\tbiçim\tkanca\tdurum\tson\n'
TEMIZ = BASLIK + ('Yüzen taş\tbilim\tdeney\tBu taş suya atılınca batmıyor.\tbekliyor\t2030-06-01\n'
                  '# yorum satırı\n\n'
                  'Eski köprü\ttarih\tbelge üstü çizim\tKöprüyü tek cıvata yıktı.\tyazıldı\t2030-04-02\n')


def kodlar(metin, gun=90):
    return [(b[0], b[1]) for b in denetle(oku(metin), BUGUN, gun)]


class Test(unittest.TestCase):
    def test_temiz_tablo(self):
        self.assertEqual(kodlar(TEMIZ), [])

    def test_bos_kanca_ve_bicim(self):
        m = BASLIK + 'Yüzen taş\tbilim\t\t \tbekliyor\t2030-06-01\n'
        self.assertEqual(kodlar(m), [(2, 'BICIM'), (2, 'KANCA')])

    def test_diyezle_baslayan_fikir_yorum_degil(self):
        m = BASLIK + ('#1 fikir\tbilim\tdeney\tBir kanca.\tbekliyor\t2030-06-01\n'
                      '#\n#\tsekmeli yorum\n  # girintili yorum\n'
                      '#etiket\tbilim\t\tİkinci kanca.\tbekliyor\t2030-06-01\n')
        self.assertEqual([s['fikir'] for _, s in oku(m)], ['#1 fikir', '#etiket'])
        self.assertEqual(kodlar(m), [(6, 'BICIM')])

    def test_doksan_gun(self):
        sinirda = BASLIK + 'A\tbilim\tdeney\tBir kanca.\tbekliyor\t2030-04-01\n'  # tam 90 gün: daha geçmedi
        self.assertEqual(kodlar(sinirda), [])
        gecmis = BASLIK + 'A\tbilim\tdeney\tBir kanca.\tbekliyor\t2030-03-31\n'
        self.assertEqual(kodlar(gecmis), [(2, 'ESKI')])
        self.assertEqual(kodlar(gecmis, gun=120), [])

    def test_yayindaki_ve_arsivdeki_eskimez(self):
        m = BASLIK + ('A\tbilim\tdeney\tBir kanca.\tYAYINDA\t2029-01-01\n'
                      'B\tbilim\tdeney\tİkinci kanca.\tarşiv\t2029-01-01\n')
        self.assertEqual(kodlar(m), [])

    def test_yinelenen_kanca(self):
        m = BASLIK + ('A\tbilim\tdeney\tIŞIK söndü, su ılık!\tbekliyor\t2030-06-01\n'
                      'B\ttarih\tharita\tBaşka kanca.\tbekliyor\t2030-06-01\n'
                      'C\tbilim\tsayaç\tışık söndü su ılık\tbekliyor\t2030-06-01\n')
        self.assertEqual(kodlar(m), [(4, 'YINELEME')])
        self.assertIn('satır 2', denetle(oku(m), BUGUN, 90)[0][2])

    def test_bozuk_tarih_ve_durum(self):
        m = BASLIK + ('A\tbilim\tdeney\tBir kanca.\tbekliyor\t01.06.2030\n'
                      'B\tbilim\tdeney\tİkinci kanca.\tbelki\t2030-06-01\n'
                      'C\tbilim\tdeney\tÜçüncü kanca.\tbekliyor\t2030-07-15\n'
                      'D\tbilim\tdeney\tDördüncü kanca.\tbekliyor\n')
        self.assertEqual(kodlar(m), [(2, 'TARIH'), (3, 'DURUM'), (4, 'TARIH'), (5, 'TARIH')])

    def test_komut_satiri(self):
        with tempfile.TemporaryDirectory() as d:
            def kos(metin, *arg):
                yol = os.path.join(d, 'f.tsv')
                with open(yol, 'w', encoding='utf-8') as f:
                    f.write(metin)
                return subprocess.run([sys.executable, BETIK, yol, *arg], capture_output=True, text=True)
            r = kos(TEMIZ, '--bugun', '2030-06-30')
            self.assertEqual((r.returncode, r.stdout.strip()), (0, '2 fikir, 0 bulgu'))
            r = kos(TEMIZ, '--bugun', '2030-12-30')
            self.assertEqual(r.returncode, 1)
            self.assertIn('satır 2: [ESKI]', r.stdout)
            for metin, arg in ((TEMIZ, ['--bugun', '30.06.2030']), (TEMIZ, ['--gun', 'x']), (TEMIZ, ['--gun']), (TEMIZ, ['--yok', '1']),
                               ('fikir\tkanca\nA\tB\n', []), ('', []), (BASLIK, [])):
                with self.subTest(metin=metin, arg=arg):
                    r = kos(metin, *arg)
                    self.assertEqual((r.returncode, 'Traceback' in r.stderr), (2, False), r.stderr)
                    self.assertTrue(r.stderr.startswith('HATA '), r.stderr)
            r = subprocess.run([sys.executable, BETIK, os.path.join(d, 'yok.tsv')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == '__main__':
    unittest.main()
