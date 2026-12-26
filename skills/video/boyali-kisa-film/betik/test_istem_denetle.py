#!/usr/bin/env python3
"""python3 betik/test_istem_denetle.py"""
import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "istem_denetle.py")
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


    def test_kagit_turna_ve_elde_kamera_hareket_sayilmaz(self):
        m = TEMEL.replace("slow dolly in. The fox from image 1 leaps", "slow dolly in. A paper crane drifts past as the fox from image 1 leaps")
        self.assertEqual(denetle(m, 10), [])
        m = TEMEL.replace("Close shot, static.", "Handheld tracking shot.")
        self.assertEqual(denetle(m, 10), [])

    def test_gercek_cift_hareket_yakalanir(self):
        for h in ("Crane shot rising, then pan left.".replace(", then", " with a"), "Handheld, slow zoom while the camera cranes up."):
            k = denetle(TEMEL.replace("Close shot, static.", h), 10)
            self.assertTrue(any("birden çok kamera" in x for x in k), (h, k))

    def test_crane_her_baglamda_harekettir_kus_degilse(self):
        for h in ("Slow crane, then tilt down.", "Crane-up with a zoom.", "Crane rise and orbit.", "Crane in, zoom in.",
                  "The crane lifts as we pan."):
            k = denetle(TEMEL.replace("Close shot, static.", h), 10)
            self.assertTrue(any("birden çok kamera" in x for x in k), (h, k))
        for kus in ("A paper crane drifts past", "An origami crane turns", "Two cranes fly overhead", "A crane wades in the reeds"):
            m = TEMEL.replace("slow dolly in. The fox from image 1 leaps", "slow dolly in. %s as the fox from image 1 leaps" % kus)
            self.assertEqual(denetle(m, 10), [], kus)

    def test_bozuk_zaman_kodu_bulgudur(self):
        k = denetle(TEMEL.replace("5.0–10.0s  Close", "5.0.1–10.0s  Close"), 10)
        self.assertTrue(any("zaman kodu okunamadı" in x for x in k), k)

    def kos(self, metin, kodlama="utf-8"):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "istem.txt")
            if metin is not None:
                with open(yol, "w", encoding=kodlama) as f:
                    f.write(metin)
            return subprocess.run([sys.executable, BETIK, yol, "--sure", "10"], capture_output=True, text=True, encoding="utf-8",
                                  env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def test_cikis_kodlari_ve_bom(self):
        c = self.kos(TEMEL, "utf-8-sig")
        self.assertEqual((c.returncode, c.stdout.strip()), (0, "GEÇTİ"), c.stdout + c.stderr)
        self.assertEqual(self.kos(TEMEL.replace("KEEP:", "KEP:")).returncode, 1)
        for metin in (None, "0.0–1.2.3s  Wide shot. Ends on: fox."):
            c = self.kos(metin)
            self.assertNotIn("Traceback", c.stderr)
        c = self.kos(None)
        self.assertEqual(c.returncode, 2, c.stdout + c.stderr)
        self.assertIn("HATA:", c.stderr)


if __name__ == "__main__":
    unittest.main()
