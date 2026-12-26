# Türkçe açıklamada denetçinin doğru saydığını sınar: python3 test_caption.py
import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caption import analyse


class Turkce(unittest.TestCase):
    def test_turkce_hashtag_bolunmez(self):
        a = analyse("Satır bir.\n\n#ilginçbilgiler #görünmezgoril")
        self.assertEqual(a["hashtags"], ["#ilginçbilgiler", "#görünmezgoril"])

    def test_turkce_istek_sayilir(self):
        self.assertEqual(len(analyse("Kaç top saydın? Yoruma numarayı yaz.")["asks"]), 1)
        self.assertEqual(len(analyse("Sonra lazım olur, kaydet.")["asks"]), 1)

    def test_buyuk_i_ile_arama_kelimesi(self):
        a = analyse("İnsan beyni aynı anda dört şey izler.", keywords=["insan beyni"])
        self.assertEqual([c["status"] for c in a["checks"] if c["check"] == "SEARCH TERMS"], ["PASS"])

    def test_turkce_ozel_ad_somut_sayilir(self):
        a = analyse("Bunu Çin'de denediler, sonuç şaşırttı.")
        self.assertEqual([c["status"] for c in a["checks"] if c["check"] == "HOOK IS CONCRETE"], ["PASS"])

    def test_ingilizce_bozulmadi(self):
        a = analyse("Comment CONTRACT and I will send it.\n\n#agency #pricing")
        self.assertEqual(a["asks"], ["comment a keyword"])
        self.assertEqual(a["hashtags"], ["#agency", "#pricing"])

    def test_yorum_kapisi_uyarir(self):
        """kisa-video/references/cta-ve-yem.md §3: yorum, içeriğe tek yol olamaz."""
        def kapi(metin):
            return [c["status"] for c in analyse(metin)["checks"] if c["check"] == "COMMENT GATE"]
        self.assertEqual(kapi("Liste hazır.\n\nYoruma KİT yaz, linki göndereyim."), ["WARN"])
        self.assertEqual(kapi("The list is ready.\n\nComment KIT and I'll send you the link."), ["WARN"])
        self.assertEqual(kapi("Kaç top saydın? Yoruma numarayı yaz."), ["PASS"])
        self.assertEqual(analyse("Liste hazır.\n\nYoruma KİT yaz, linki göndereyim.")["asks"], ["yoruma yaz"])

    def test_ingilizce_buyuk_i_kapida(self):
        a = analyse("The guide is ready.\n\nComment GUIDE and I'll send it.")
        self.assertEqual([c["status"] for c in a["checks"] if c["check"] == "COMMENT GATE"], ["WARN"])
        self.assertEqual(analyse("Soru.\n\nLINK IN BIO")["asks"], ["link in bio"])

    def test_ekli_turkce_istek(self):
        self.assertEqual(analyse("Soru.\n\nKaydedin, arkadaşınıza gönderin, takip edin.")["asks"], ["kaydet", "paylaş", "takip et"])
        self.assertEqual(analyse("Soru.\n\nARKADAŞLARINLA PAYLAŞMAYI UNUTMA")["asks"], ["paylaş"])
        self.assertEqual(analyse("Annesine her ay para gönder diyen adamın hikâyesi")["asks"], [])
        self.assertEqual(analyse("Nobody could tell me why bread goes stale.")["asks"], [])
        self.assertEqual(analyse("Which loaf won? Tell me below.")["asks"], ["answer a question"])

    def test_yazdiginiz_kapi_degil(self):
        a = analyse("Yorumlara yazdığınız sorulara videoyla cevap atarım")
        self.assertEqual([c["status"] for c in a["checks"] if c["check"] == "COMMENT GATE"], ["PASS"])

    def test_kesfet_genel_etiket(self):
        for etiket in ("#keşfet", "#KEŞFET", "#VIRAL"):
            a = analyse("Satır bir.\n\n%s #ekmek" % etiket)
            self.assertEqual([c["status"] for c in a["checks"] if c["check"] == "HASHTAGS"], ["WARN"], etiket)


class Komut(unittest.TestCase):
    BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "caption.py")

    def test_okunamayan_dosya_cikis_2(self):
        r = subprocess.run([sys.executable, self.BETIK, "/yok/a.txt"], capture_output=True, text=True)
        self.assertEqual((r.returncode, "Traceback" in r.stderr), (2, False), r.stderr)
        with tempfile.TemporaryDirectory() as g:
            yol = os.path.join(g, "a.txt")
            with open(yol, "wb") as d:
                d.write(b"\xff\xfe bozuk")
            r = subprocess.run([sys.executable, self.BETIK, yol], capture_output=True, text=True)
            self.assertEqual((r.returncode, "Traceback" in r.stderr), (2, False), r.stderr)

    def test_bom_ve_crlf(self):
        with tempfile.TemporaryDirectory() as g:
            yol = os.path.join(g, "a.txt")
            with open(yol, "w", encoding="utf-8-sig", newline="") as d:
                d.write("#ekmek ilk satırda\r\nSonra lazım olur, kaydet.\r\n")
            r = subprocess.run([sys.executable, self.BETIK, yol, "--json"], capture_output=True, text=True, encoding="utf-8")
            self.assertIn('"detail": "opens on a hashtag', r.stdout)  # BOM ilk satırın başındaki # işaretini gizlemez
            self.assertNotIn("\\r", r.stdout)


if __name__ == "__main__":
    unittest.main()
