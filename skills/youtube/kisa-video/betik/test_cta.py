#!/usr/bin/env python3
"""python3 betik/test_cta.py"""
import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cta


def kodlar(metin, **kw):
    return sorted({b.kod for b in cta.denetle(metin, **kw)[0]})


TEMIZ = "Ekmek neden bayatlar? Cevap nişastada.\n\nBir dahaki hamurdan önce lazım olur, kaydet.\n\n#ekmek #mayalama"


class Kurallar(unittest.TestCase):
    def test_temiz_metin(self):
        self.assertEqual(kodlar(TEMIZ), [])
        self.assertEqual(cta.istekler(TEMIZ), ["kaydet"])

    def test_iki_istek(self):
        self.assertEqual(kodlar("Hamur neden çöker?\n\nKaydet, sonra da takip et."), ["COK_ISTEK"])

    def test_yem_kaliplari(self):
        for m in ("Katılıyorsan beğen.", "Bunu sevecek arkadaşını etiketle!", "Yorumlara EVET yaz.",
                  "Bunu 5 kişiyle paylaş.", "Beğenenler arasında çekiliş var.", "Çekiliş için takip et.", "Follow to win a phone.", "takip edeni takip ediyorum, f4f",
                  "Like if you agree.", "Tag a friend who needs this.", "Comment YES below.", "Share with 5 friends."):
            self.assertIn("YEM", kodlar("Soru şu.\n\n" + m), m)

    def test_icerik_isteyen_yorum_yem_degil(self):
        self.assertEqual(kodlar("Hangi şehirde gördün?\n\nYorumlara şehrini yaz."), [])
        self.assertEqual(kodlar("Bunu arayan arkadaşına gönder."), ["ILK_SATIR"])

    def test_anlatim_cumlesi_istek_ya_da_yem_degil(self):
        for m in ("Beğendiğim üç kitap var.\n\nBeğeni sayısı önemli değil.",
                  "Bir yaz günü çekildi.\n\nKazanan takım kupayı aldı, yorumcular şaşırdı.",
                  "Hediye fikirlerini paylaşıyorum.\n\nÖdül alan filmi anlattım.",
                  "People like this because it works.\n\nNo comment needed.",
                  "Biyoloji dersinde bio kimya gördük.\n\nTakip ettiğim konu bu, abone olanların sayısı arttı.",
                  "Yorumlarda yazanlar haklıydı, linki profile koydum."):
            self.assertEqual((kodlar(m), cta.istekler(m)), ([], []), m)

    def test_buyuk_i_dogru_kuculur(self):
        self.assertIn("YEM", kodlar("Soru.\n\nKATILIYORSAN BEĞENİN"))
        self.assertIn("KAPANIS", kodlar("Soru.\n\nİZLEDİĞİNİZ İÇİN TEŞEKKÜRLER"))
        self.assertIn("GENEL_ETIKET", kodlar("Soru.\n\n#KEŞFET #ekmek"))

    def test_yorum_kapisi(self):
        self.assertIn("YORUM_KAPISI", kodlar("Liste hazır.\n\nYoruma KİT yaz, linki göndereyim."))
        self.assertIn("YORUM_KAPISI", kodlar("The list is ready.\n\nComment KIT and I'll send you the link."))

    def test_istek_ilk_satirda(self):
        self.assertEqual(kodlar("Kaydet, lazım olacak.\n\nEkmek neden bayatlar?"), ["ILK_SATIR"])

    def test_kapanis_ve_genel_etiket(self):
        self.assertEqual(kodlar("Soru.\n\nThanks for watching!\n\n#fyp #viral #ekmek"), ["GENEL_ETIKET", "KAPANIS"])

    def test_etiket_istek_sayilmaz(self):
        self.assertEqual(cta.istekler("Soru.\n\n#kaydet #paylaş"), [])


class Platform(unittest.TestCase):
    def test_platformsuz_sinir_yok(self):
        self.assertEqual(kodlar("Soru.\n\n" + " ".join("#e%d" % i for i in range(8))), [])

    def test_reels_bes_etiket(self):
        m = "Soru.\n\n" + " ".join("#e%d" % i for i in range(6))
        self.assertEqual(kodlar(m, platform="reels"), ["SINIR"])
        self.assertEqual(kodlar(m, platform="tiktok"), [])

    def test_tiktok_utf16(self):
        self.assertEqual(kodlar("Soru.\n" + "a" * 2190, platform="tiktok"), [])
        self.assertEqual(kodlar("Soru.\n" + "😀" * 1100, platform="tiktok"), ["SINIR"])  # 1100 emoji = 2200 birim + başlık

    def test_shorts(self):
        self.assertEqual(kodlar("Soru.\n\nKaynak: https://example.org/a", platform="shorts"), ["SINIR"])
        self.assertEqual(kodlar("Soru.", platform="shorts", baslik="b" * 101), ["SINIR"])
        self.assertEqual(kodlar("Soru.\n" + " ".join("#e%d" % i for i in range(61)), platform="shorts"), ["SINIR"])
        self.assertEqual(kodlar("Soru.\n\nKaynak: https://example.org/a", platform="reels"), [])


class SenaryoVeKabul(unittest.TestCase):
    def test_senaryo(self):
        s = "0:00 Ekmek neden bayatlar?\n0:12 Nişasta geri kristalleşir.\n0:25 İzlediğiniz için teşekkürler, takip edin."
        b = cta.denetle(TEMIZ, senaryo=s)[0]
        self.assertEqual(sorted(x.kod for x in b), ["ISTEK_UYUMSUZ", "KAPANIS"])
        self.assertIn("0:25", [x for x in b if x.kod == "KAPANIS"][0].yer)

    def test_senaryoda_istek_basta(self):
        self.assertEqual(kodlar(TEMIZ, senaryo="0:00 Önce kaydet.\n0:05 Ekmek neden bayatlar?"), ["ILK_SATIR"])

    def test_kabul_satiri(self):
        m = "Liste hazır.\n\n# cta-kabul: liste sabit yorumda da açık duruyor\nYoruma KİT yaz, linki göndereyim."
        kalan, kabul = cta.denetle(m)
        self.assertEqual([b.kod for b in kalan], [])
        self.assertEqual([b.kod for b in kabul], ["YORUM_KAPISI"])
        self.assertIn("YORUM_KAPISI", kodlar(m.replace("liste sabit yorumda da açık duruyor", "")))  # gerekçesiz kabul yok

    def test_kabul_satiri_uzunluga_sayilmaz(self):
        self.assertEqual(kodlar("# cta-kabul: " + "x" * 300 + "\nSoru.\n" + "a" * 2190, platform="tiktok"), [])


class Komut(unittest.TestCase):
    def calistir(self, metin, *ek):
        with tempfile.TemporaryDirectory() as g:
            yol = os.path.join(g, "a.txt")
            with open(yol, "w", encoding="utf-8") as d:
                d.write(metin)
            return subprocess.run([sys.executable, cta.__file__, yol, *ek], capture_output=True, text=True)

    def test_cikis_kodlari(self):
        self.assertEqual(self.calistir(TEMIZ, "--platform", "reels").returncode, 0)
        r = self.calistir("Soru.\n\nYorumlara EVET yaz.")
        self.assertEqual(r.returncode, 1)
        self.assertIn("YEM", r.stdout)
        self.assertEqual(self.calistir("   \n").returncode, 2)
        self.assertEqual(subprocess.run([sys.executable, cta.__file__, "/yok/a.txt"], capture_output=True).returncode, 2)
        self.assertEqual(self.calistir(TEMIZ, "--platform", "facebook").returncode, 2)


if __name__ == "__main__":
    unittest.main()
