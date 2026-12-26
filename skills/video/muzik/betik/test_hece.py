#!/usr/bin/env python3
"""python3 betik/test_hece.py"""
import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hece.py")
from hece import hece_say, ortak_son, coz

SOZ = """[Verse 1]
Gece indi şehrin üstüne
Bir ışık yandı penceremde
Kimse bilmez nereye gittin
Ben hâlâ aynı yerdeyim, bekliyorum seni burada

[Chorus]
Dön bana, dön bana
Yollar uzun, gece kısa
"""


class Hece(unittest.TestCase):
    def test_hece_sayimi(self):
        self.assertEqual(hece_say("Gece indi şehrin üstüne"), 9)
        self.assertEqual(hece_say("IŞIK, İĞNE! hâlâ"), 6)
        self.assertEqual(hece_say("(ooh) saat 3'te"), 3)  # parantez içi sayılmaz; rakam ayrıca uyarı verir

    def test_ortak_son(self):
        self.assertEqual(ortak_son("üstüne", "penceremde"), 1)
        self.assertEqual(ortak_son("dön bana", "gece kısa"), 1)
        self.assertGreaterEqual(ortak_son("yandı", "kandı"), 4)

    def test_bolum_ve_sapma(self):
        b = coz(SOZ)
        self.assertEqual([x["ad"] for x in b], ["Verse 1", "Chorus"])
        self.assertEqual([s["hece"] for s in b[0]["satirlar"]], [9, 9, 9, 17])
        self.assertTrue(any("17 hece" in u for u in b[0]["uyarilar"]), b[0]["uyarilar"])
        self.assertEqual(b[1]["uyarilar"], [])

    def test_kafiye_semasi(self):
        b = coz("Yandı gece\nKandı hece\nSustu deniz\nKaldı iz\n")
        self.assertEqual(b[0]["sema"], "AABB")


    def test_yalniz_geri_vokal_satiri_soz_satiri_degildir(self):
        b = coz("[Chorus]\nDön bana, dön bana\n(oooh oooh)\nYollar uzun, gece kısa\nSen yoksun, ben varım\n")
        self.assertEqual([s["hece"] for s in b[0]["satirlar"]], [6, 8, 6])
        self.assertEqual(b[0]["uyarilar"], [])

    def kos(self, metin, kodlama="utf-8"):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "soz.txt")
            if metin is not None:
                with open(yol, "w", encoding=kodlama) as f:
                    f.write(metin)
            return subprocess.run([sys.executable, BETIK, yol], capture_output=True, text=True, encoding="utf-8",
                                  env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def test_bom_ilk_etiketi_soz_satiri_yapmaz(self):
        c = self.kos("[Verse 1]\nGece indi şehrin üstüne\nBir ışık yandı penceremde\n", "utf-8-sig")
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertIn("[Verse 1] olağan 9 hece", c.stdout)
        self.assertNotIn("0 ", c.stdout.split("\n")[2])

    def test_cikis_kodlari(self):
        self.assertEqual(self.kos(SOZ).returncode, 1)          # 17 heceli satır bulgu
        c = self.kos(None)                                     # dosya yok
        self.assertEqual(c.returncode, 2, c.stdout + c.stderr)
        self.assertIn("HATA:", c.stderr)
        self.assertNotIn("Traceback", c.stderr)


if __name__ == "__main__":
    unittest.main()
