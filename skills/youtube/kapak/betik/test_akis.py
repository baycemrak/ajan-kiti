#!/usr/bin/env python3
"""python3 betik/test_akis.py"""
import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
import akis


def renk(yol, r, en=1280, boy=720):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={r}:s={en}x{boy}", "-frames:v", "1", yol], check=True)


class Akis(unittest.TestCase):
    def test_dizilis_tohumla_ayni_ve_karisik(self):
        a, r = ["a1", "a2"], ["r1", "r2", "r3", "r4"]
        self.assertEqual(akis.diz(a, r, 7), akis.diz(a, r, 7))
        self.assertNotEqual([k["dosya"] for k in akis.diz(a, r, 7)], a + r)
        self.assertEqual(sum(k["aday"] for k in akis.diz(a, r, 7)), 2)

    def test_pano_olcusu_ve_anahtar(self):
        with tempfile.TemporaryDirectory() as g:
            yollar = []
            for i, c in enumerate(["red", "blue", "green", "white", "yellow"]):
                yollar.append(os.path.join(g, f"{i}.png")); renk(yollar[-1], c, *( (1080, 1920) if i == 4 else (1280, 720) ))
            cikti = os.path.join(g, "akis.png")
            r = subprocess.run([sys.executable, akis.__file__, "--aday", yollar[0], "--rakip", *yollar[1:], "--cikti", cikti], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            olcu = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", cikti], capture_output=True, text=True).stdout.strip()
            self.assertEqual(olcu, f"{3 * 336},{2 * 196}")
            anahtar = json.load(open(os.path.join(g, "akis.anahtar.json")))
            self.assertEqual(len(anahtar), 5)
            self.assertEqual({(k["satir"], k["sutun"]) for k in anahtar}, {(1, 1), (1, 2), (1, 3), (2, 1), (2, 2)})

    def test_olmayan_dosya(self):
        r = subprocess.run([sys.executable, akis.__file__, "--aday", "/yok/a.png"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("dosya yok", r.stderr)


if __name__ == "__main__":
    unittest.main()
