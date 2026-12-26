#!/usr/bin/env python3
"""python3 betik/test_hece.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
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


if __name__ == "__main__":
    unittest.main()
