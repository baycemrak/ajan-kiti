# Türkçe açıklamada denetçinin doğru saydığını sınar: python3 test_caption.py
import os, sys, unittest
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


if __name__ == "__main__":
    unittest.main()
