#!/usr/bin/env python3
"""python3 betik/test_istem_denetle.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
from istem_denetle import denetle

TEMEL = """REFERENCES: image 1 = fox (identity only). image 2 = forest (place and light only).
LOOK: thick gouache, visible short brush marks, soft melting edges, ochre teal and rust with one red accent, low warm side light, paper grain ground
STORY: a fox chases a falling leaf.
0.0–5.0s  Wide shot, slow dolly in. The fox from image 1 leaps, because the leaf drops. Ends on: fox mid-air.
5.0–10.0s  Close shot, static. The fox lands on wet moss. Ends on: fox still, leaf on its nose.
SOUND: 1s wind, 6s soft thud on moss
KEEP: red scarf, short left ear, light from the left, brush texture fixed to the surfaces, one fox.
"""


class Denetim(unittest.TestCase):
    def test_temel_gecer(self):
        self.assertEqual(denetle(TEMEL, 10), [])

    def test_olmayan_referans_numarasi(self):
        k = denetle(TEMEL.replace("The fox from image 1 leaps", "The fox from image 3 leaps"), 10)
        self.assertTrue(any("image 3" in x for x in k), k)

    def test_tek_plan_derken_kesme(self):
        m = TEMEL.replace("STORY: a fox", "STORY: one continuous shot, a fox").replace("Close shot, static.", "Cut to a close shot, static.")
        self.assertTrue(any("kesme" in x for x in denetle(m, 10)), denetle(m, 10))


if __name__ == "__main__":
    unittest.main()
