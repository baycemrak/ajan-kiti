import os
import subprocess
import sys
import tempfile
import unittest

from kanca import Esik, denetle, oku

BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kanca.py')

IYI = """GORUNTU: Bardaktaki su tersine akıyor, el bardağı bırakmış
SOZ: Bu bardak dört yüz yıldır kimsenin elinden düşmedi.
YAZI: Kıran olmadı
SES: cam tınısı, sonra sessizlik
"""

KOTU = """SOZ: Merhaba arkadaşlar, bu videoda sizlere çok ama çok ilginç bir bardağın hikâyesini baştan sona anlatacağım.
YAZI: Bu videoda ilginç bir bardağın hikâyesini anlatacağım
"""


def kodlar(metin, **kw):
    bulgu, _ = denetle(oku(metin), Esik(**kw))
    return sorted(b[2] for b in bulgu)


class Test(unittest.TestCase):
    def test_iyi_kanca_temiz(self):
        self.assertEqual(kodlar(IYI), [])

    def test_kotu_kanca(self):
        self.assertEqual(kodlar(KOTU), ['ACILIS', 'ACILIS', 'GORUNTU', 'SOZ-UZUN', 'YAZI-BOY', 'YINELEME'])

    def test_yazi_sozu_tamamlarsa_yineleme_degil(self):
        m = 'GORUNTU: yanan fiş\nSOZ: Kahve takımına dört yüz lira verdim, tadı daha kötü.\nYAZI: 400 lira yandı\n'
        self.assertEqual(kodlar(m), [])
        ekli = 'GORUNTU: yanan fiş\nSOZ: Kahvenin tadı bozuldu.\nYAZI: Kahve tadını bozdu\n'  # ek değişse de aynı söz
        self.assertEqual(kodlar(ekli), ['YINELEME'])

    def test_tarihle_acilis(self):
        for soz in ("1943'te bir subay kapıyı çaldı.", '1943 yılında bir subay kapıyı çaldı.', '1943, Stalingrad. Bir subay kapıyı çaldı.',
                    "14 Mart'ta bir subay kapıyı çaldı.", '1943. Bir subay kapıyı çaldı.', 'Yıl 1943, bir subay kapıyı çaldı.'):
            with self.subTest(soz):
                self.assertEqual(kodlar(f'GORUNTU: kapı\nSOZ: {soz}\n'), ['TARIH'])
        # yer adı kişi adından ayrılamaz ("Ahmet'te" de "Almanya'da" da büyük harf + ek): yerle açılışı betik denetlemez
        # sıra sayısı tarih değildir: noktadan sonra küçük harfli sözcük gelir ("1500. müşteri")
        for soz in ('3 hata bu köprüyü yıktı.', "Subay kapıyı 1943'te çaldı.", '2000 lira bir gecede eridi.', 'Ali kapıyı çaldı.',
                    '1500. müşteri kapıdan girdiğinde alarm çaldı.', '2024. denemede ışık yandı.',
                    "Ahmet'te beş lira bile yoktu.", "Almanya'da bir subay kapıyı çaldı."):
            with self.subTest(soz):
                self.assertEqual(kodlar(f'GORUNTU: kapı\nSOZ: {soz}\n'), [])

    def test_soru_cevabiyla(self):
        self.assertEqual(kodlar('GORUNTU: taş\nSOZ: Bu taş neden yüzüyor? Çünkü içi boş.\n'), ['CEVAP'])
        self.assertEqual(kodlar('GORUNTU: taş\nSOZ: Bu taş neden yüzüyor?\n'), [])

    def test_yasakli_acilislar(self):
        for soz in ('Kanalıma hoş geldiniz, taş yüzüyor.', 'Bugün yüzen taşı konuşacağız.', 'Bugün size yüzen taşı anlatacağım.',
                    'İNANAMAYACAKSINIZ, taş yüzüyor.', 'MERHABA ARKADAŞLAR taş yüzüyor.'):
            with self.subTest(soz):
                self.assertEqual(kodlar(f'GORUNTU: taş\nSOZ: {soz}\n'), ['ACILIS'])
        self.assertEqual(kodlar('GORUNTU: taş\nSOZ: Bugün bu taş hâlâ yüzüyor.\n'), [])

    def test_selamla_acilis(self):
        for soz in ('Selam arkadaşlar, ben Ali, taş yüzüyor.', 'Merhaba, ben Ali ve bugün size taşı gösteriyorum.', 'Selamlar, taş yüzüyor.'):
            with self.subTest(soz):
                self.assertEqual(kodlar(f'GORUNTU: taş\nSOZ: {soz}\n'), ['ACILIS'])
        self.assertEqual(kodlar('GORUNTU: taş\nSOZ: Selamsız geçen komşu bu taşı bıraktı.\n'), [])

    def test_kelimesiz_yazi_bolmez(self):
        self.assertEqual(kodlar('GORUNTU: taş\nYAZI: 🔥🔥\nSOZ: Bu taş yüzüyor.\n'), ['YAZI-BOY'])

    def test_turkce_anahtar_ve_buyuk_harf(self):
        m = 'Görüntü: ışıkta ılık su\nSÖZ: IŞIK söndü, su hâlâ ılık.\nYazı: ışık söndü, su ılık\nses: tık\n'
        self.assertEqual(kodlar(m), ['YINELEME'])  # IŞIK = ışık; I → ı, İ → i

    def test_esikler_bayrakla_degisir(self):
        m = 'GORUNTU: taş\nSOZ: Bu taş suya atıldığı gün yüzdü ve kimse nedenini bilmiyor.\nYAZI: Battı\n'
        self.assertEqual(kodlar(m), ['YAZI-BOY'])
        self.assertEqual(kodlar(m, soz_ust=5, yazi_alt=1), ['SOZ-UZUN'])

    def test_gerekceli_kabul(self):
        m = "GORUNTU: kapı\nSOZ: 1943'te bir subay kapıyı çaldı.\nKABUL: TARIH yıl kancanın kendisi, dizi adı bu\n"
        bulgu, kabul = denetle(oku(m), Esik())
        self.assertEqual((bulgu, [k[2] for k in kabul]), ([], ['TARIH']))
        for kod in ('TARİH', 'tarih', 'Tarih'):  # Türkçe klavyeyle yazılmış kod
            with self.subTest(kod):
                self.assertEqual(kodlar(m.replace('KABUL: TARIH', 'KABUL: ' + kod)), [])
        self.assertEqual(kodlar('GORUNTU: taş\nSOZ: Bu taş yüzüyor.\nYAZI: Battı\nKABUL: YAZI-BOY tek kelime bilerek\n'.replace('YAZI-BOY', 'yazı-boy')), [])
        gerekcesiz = "GORUNTU: kapı\nSOZ: 1943'te bir subay kapıyı çaldı.\nKABUL: TARIH\n"
        self.assertEqual(kodlar(gerekcesiz), ['KABUL', 'TARIH'])

    def test_birden_cok_aday_ve_bos_katman(self):
        m = IYI + '\n' + 'SOZ: Bu taş yüzüyor.\nGORUNTU:\n' + '\n# yorum\n\nGORUNTU: taş\nSES: su\n'
        bulgu, _ = denetle(oku(m), Esik())
        self.assertEqual([(b[0], b[2]) for b in bulgu], [(2, 'GORUNTU'), (3, 'BOS')])

    def test_komut_satiri(self):
        with tempfile.TemporaryDirectory() as d:
            def kos(metin, *arg):
                yol = os.path.join(d, 'k.txt')
                with open(yol, 'w', encoding='utf-8') as f:
                    f.write(metin)
                return subprocess.run([sys.executable, BETIK, yol, *arg], capture_output=True, text=True)
            self.assertEqual(kos(IYI).returncode, 0)
            r = kos(KOTU)
            self.assertEqual(r.returncode, 1)
            self.assertIn('aday 1 satır 1: [SOZ-UZUN]', r.stdout)
            for metin, arg in ((IYI, ['--soz-ust', 'abc']), (IYI, ['--bilinmeyen']), ('BASLIK: taş\n', []), ('düz satır\n', []), ('# yalnız yorum\n', []),
                               ('SOZ: bir\nSOZ: iki\n', [])):
                with self.subTest(metin=metin, arg=arg):
                    r = kos(metin, *arg)
                    self.assertEqual((r.returncode, 'Traceback' in r.stderr), (2, False), r.stderr)
                    self.assertTrue(r.stderr.startswith('HATA '), r.stderr)
            r = subprocess.run([sys.executable, BETIK, os.path.join(d, 'yok.txt')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            r = subprocess.run([sys.executable, BETIK, '-'], input=IYI, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            yol = os.path.join(d, 'bom.txt')
            with open(yol, 'w', encoding='utf-8-sig', newline='') as f:  # BOM + CRLF: Windows Not Defteri
                f.write(IYI.replace('\n', '\r\n'))
            r = subprocess.run([sys.executable, BETIK, yol], capture_output=True, text=True)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, '1 aday, 0 bulgu, 0 gerekçeli kabul'), r.stderr)


if __name__ == '__main__':
    unittest.main()
