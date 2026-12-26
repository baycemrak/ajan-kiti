"""python3 test_pano.py"""
import os, subprocess, sys, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
PANO = Path(__file__).with_name('pano.py')

def cal(*a, **ortam):
    return subprocess.run([sys.executable, str(PANO), *map(str, a)], capture_output=True, text=True, env=dict(os.environ, **ortam))
C_YEREL = dict(PYTHONUTF8='0', PYTHONIOENCODING='', PYTHONCOERCECLOCALE='0', LC_ALL='C', LANG='C')

class Pano(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.k = Path(self.t.name)
        self.assertEqual(cal('ac', self.k).returncode, 0)
    def tearDown(self): self.t.cleanup()

    def test_ac_var_olani_ezmez(self):
        f = self.k/'pano/varliklar.md'; f.write_text('benim')
        cal('ac', self.k)
        self.assertEqual(f.read_text(), 'benim')

    def test_es_zamanli_mesaj_kaybolmaz(self):
        with ThreadPoolExecutor(8) as h:
            list(h.map(lambda i: cal('mesaj', self.k, 'kurgucu', 'istem-yazari', 'P01', f'not {i}'), range(20)))
        s = (self.k/'pano/mesajlar.md').read_text()
        self.assertEqual([s.count(f' #{i} ') for i in range(1, 21)], [1]*20)

    def test_oku_yalniz_rolun_acik_mesajini_gosterir(self):
        cal('mesaj', self.k, 'kurgucu', 'istem-yazari', 'P01', 'birinci\nsatır')
        cal('mesaj', self.k, 'kurgucu', 'yonetmen', 'P02', 'ikinci')
        cal('mesaj', self.k, 'yonetmen', 'hepsi', '-', 'ortak')
        c = cal('oku', self.k, 'istem-yazari').stdout
        self.assertIn('birinci satır', c); self.assertNotIn('ikinci', c); self.assertIn('ortak', c)
        self.assertEqual(cal('bitti', self.k, 1).returncode, 0)
        self.assertNotIn('birinci', cal('oku', self.k, 'istem-yazari').stdout)
        self.assertNotEqual(cal('bitti', self.k, 1).returncode, 0)

    def test_oku_takilan_plani_ve_onaysiz_varligi_gosterir(self):
        for ad, satir in (('tablo', '| P07 | var | hayır | motor | - | 2 | - | - | kol kopuk |\n| P08 | var | evet | motor | - | 1 | 1 | evet | - |\n'),
                          ('varliklar', '| Maskot ıslak | 3/4 | P07 | başrol | - | düzelt: kulak | - |\n| Kapı | ön | P07 | yardımcı | - | onaylı | - |\n')):
            with (self.k/f'pano/{ad}.md').open('a') as f: f.write(satir)
        c = cal('oku', self.k).stdout
        self.assertIn('kol kopuk', c); self.assertNotIn('P08', c)
        self.assertIn('Maskot ıslak', c); self.assertNotIn('Kapı', c)

    def test_bilinmeyen_rol_ve_panosuz_klasor_hata(self):
        self.assertNotEqual(cal('mesaj', self.k, 'kurgucu', 'kurgcu', 'P1', 'x').returncode, 0)
        with tempfile.TemporaryDirectory() as b: self.assertNotEqual(cal('oku', b).returncode, 0)

    def test_c_yerelinde_turkce_bozulmaz(self):
        with tempfile.TemporaryDirectory() as b:
            c = cal('ac', b, **C_YEREL)
            self.assertEqual(c.returncode, 0, c.stderr)
            self.assertIn('Hat planı', (Path(b)/'pano/hat-plani.md').read_text(encoding='utf-8'))
            self.assertIn('Çekimler', (Path(b)/'pano/cekimler.md').read_text(encoding='utf-8'))
            with (Path(b)/'pano/tablo.md').open('a', encoding='utf-8') as f: f.write('| P07 | var | hayır | motor | - | 2 | - | - | kol ıslak |\n')
            self.assertEqual(cal('mesaj', b, 'kurgucu', 'yonetmen', 'P01', 'not', **C_YEREL).returncode, 0)
            c = cal('oku', b, **C_YEREL)
            self.assertEqual(c.returncode, 0, c.stderr); self.assertIn('P07', c.stdout); self.assertIn('kurgucu', c.stdout)

    def test_yarim_kalmis_bos_dosya_doldurulur(self):
        f = self.k/'pano/hat-plani.md'; f.write_text('')
        self.assertEqual(cal('ac', self.k).returncode, 0)
        self.assertIn('Hat planı', f.read_text(encoding='utf-8'))

    def test_fcntl_olmayan_sistemde_calisir(self):
        # iki kilit modülü de gizlenir: kilitsiz yol ve uyarısı her sistemde (Windows'ta msvcrt varken de) sınanır
        kod = 'import sys, runpy; sys.modules["fcntl"] = sys.modules["msvcrt"] = None; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")'
        c = subprocess.run([sys.executable, '-c', kod, str(PANO), 'mesaj', str(self.k), 'kurgucu', 'yonetmen', 'P01', 'kilitsiz'], capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stderr); self.assertIn('kilidi yok', c.stderr)
        self.assertIn('kilitsiz', cal('oku', self.k).stdout)

if __name__ == '__main__': unittest.main()
