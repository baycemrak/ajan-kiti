import os
import subprocess
import sys
import unittest

from yapay_iz import tara

BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yapay_iz.py')

YAPAY = """Günümüzde yapay zekâ hayatımızın her alanında.
Bu sadece bir araç değil, aynı zamanda bir yolculuktur.
Deney 1961'de gerçekleştirildi ve bir dönüm noktası oldu.
Uzmanlara göre sonuçlar hızlı, güçlü ve etkileyici bulunmaktadır.
Belki de asıl soru şu: kim bilir?"""

INSAN = """Arnold kibriti yaktı. Eli titriyordu, çünkü kutuda tek çöp kalmıştı.
Fitil tutuşmadı. Bir daha denedi mi? Hayır: cebinden çakmağını çıkardı ve kapıya yürüdü."""


class Test(unittest.TestCase):
    def test_yapay_metin_yakalanir(self):
        izler, _ = tara(YAPAY)
        turler = {t for _, t, _ in izler}
        for bekle in ('boş giriş', 'karşıtlık kalıbı', 'rapor dili', 'önem şişirme', 'ödünç otorite', 'boş kapanış', 'süs mecazı'):
            self.assertIn(bekle, turler)
        self.assertTrue(any(t.startswith('üçleme') for t in turler))
        self.assertIn((3, 'rapor dili', 'gerçekleştirildi'), izler)

    def test_insan_metni_temiz(self):
        self.assertEqual(tara(INSAN)[0], [])

    def test_duz_ritim(self):
        m = 'Adam eve geç saatte geldi. Kadın ona hiçbir şey sormadı. Çocuk kendi odasında sessizce bekledi. Sonra?'
        izler, _ = tara(m)
        self.assertEqual([s for _, t, s in izler if t == 'düz ritim'],
                         ['art arda üç cümle -dı ile bitiyor', 'art arda üç cümle 5–5 kelime'])

    def test_baslik_ve_kodda_ritim_olculmez(self):
        m = 'Adam eve geç saatte geldi. Kadın ona hiçbir şey sormadı. Çocuk kendi odasında sessizce bekledi.'
        self.assertEqual(tara('# ' + m)[0], [])
        self.assertEqual(tara('```\n' + m + '\n```')[0], [])

    def ritim(self, metin):
        return [(no, s) for no, t, s in tara(metin)[0] if t == 'düz ritim']

    def test_dir_eki_kendi_adiyla_raporlanir(self):
        m = 'Ekşi maya bir sabır pratiğidir. Her kavanoz başkadır. Un ile suyun oranı bu işte en çok önem verilecek şeydir.'
        self.assertEqual(self.ritim(m), [(1, 'art arda üç cümle -dır ile bitiyor')])

    def test_ritim_paragraf_sinirini_asmaz(self):
        m = ('Adam eve geç saatte geldi. Kadın ona hiçbir şey sormadı.\n\n'
             'Çocuk kendi odasında sessizce bekledi. Sonra?')
        self.assertEqual(self.ritim(m), [])
        self.assertEqual(self.ritim(m.replace('\n\n', '\n# Ara başlık\n')), [])

    def test_anlati_gecmis_zamani_boy_degisiyorsa_duz_ritim_degil(self):
        m = ('Kavanoza un koydum. Üçüncü gün kapağı açınca burnuma keskin bir sirke kokusu geldi. '
             'Yarısını döküp aynı ölçüyle yeniden besledim.')
        self.assertEqual(self.ritim(m), [])
        uzun = m + ' Sabah baktım. Hamur kavanozun ağzına kadar iki katına çıkıp taşmıştı ama ben yine de bekledim.'
        self.assertEqual(self.ritim(uzun), [(1, 'art arda 5 cümle -dı ile bitiyor')])

    def test_adla_biten_cumle_gecmis_zaman_sayilmaz(self):
        m = 'Kapının önünde bir kedi. Saat daha altı. Evde kimse yok şimdi. Sonra?'
        self.assertEqual(self.ritim(m), [])

    def test_mekte_makta_adlari_rapor_dili_degil(self):
        m = ('Akşam yemekte konuştuk. Ekmekte tuz yoktu. Emekte hak var. Elini çakmakta yaktı. '
             'Yüzük parmakta durur. Akşam yemekteydi. Konuşmakta zorlanıyordu.')
        self.assertEqual([i for i in tara(m)[0] if i[1] == 'rapor dili'], [])

    def test_gercek_rapor_dili_yakalanir(self):
        m = ('Çalışmalar yapılmaktadır. Artış görülmektedir. Süreç devam etmekte. '
             'Ekip konuyu incelemekteydi. Sonuçlar beklenmektedirler.')
        self.assertEqual([s for _, t, s in tara(m)[0] if t == 'rapor dili'],
                         ['beklenmektedirler', 'etmekte', 'görülmektedir', 'incelemekteydi', 'yapılmaktadır'])

    def test_bozuk_komut_satiri_cikis_2(self):
        for arg in (['-', '--esik'], ['-', '--esik', 'abc'], ['yok-boyle-dosya.md']):
            with self.subTest(arg):
                r = subprocess.run([sys.executable, BETIK, *arg], input='Bir iki.', capture_output=True, text=True)
                self.assertEqual((r.returncode, 'Traceback' in r.stderr), (2, False), r.stderr)
                self.assertTrue(r.stderr.startswith('HATA '), r.stderr)


if __name__ == '__main__':
    unittest.main()
