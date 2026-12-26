#!/usr/bin/env python3
"""python3 betik/test_kare_cikar.py — ffmpeg istemez; ffprobe yerine sahte betik konur."""
import os, subprocess, sys, tempfile, unittest

BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kare_cikar.py")


@unittest.skipIf(os.name == "nt", "sahte ffprobe kabuk betiğidir")
class KareCikar(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.d = self._tmp.name
        self.video = os.path.join(self.d, "film.mp4")
        with open(self.video, "wb") as f:
            f.write(b"\0")

    def kos(self, *arg, ffprobe=None):
        kutu = os.path.join(self.d, "bin")
        os.makedirs(kutu, exist_ok=True)
        if ffprobe is not None:
            with open(os.path.join(kutu, "ffprobe"), "w") as f:
                f.write("#!/bin/sh\necho '%s'\n" % ffprobe)
            os.chmod(os.path.join(kutu, "ffprobe"), 0o755)
        r = subprocess.run([sys.executable, BETIK, *arg], env=dict(os.environ, PATH=kutu), capture_output=True, text=True)
        self.assertNotIn("Traceback", r.stderr)
        return r

    def test_ffprobe_yoksa_anlasilir_hata(self):
        r = self.kos(self.video, os.path.join(self.d, "kareler"))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("ffprobe bulunamadı", r.stderr)

    def test_kare_hizi_sifirsa_bolme_hatasi_vermez(self):
        r = self.kos(self.video, os.path.join(self.d, "kareler"),
                     ffprobe='{"streams": [{"avg_frame_rate": "0/0"}], "format": {"duration": "6.5"}}')
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("kare hızı", r.stderr)

    def test_girdi_hatasi_2(self):
        r = self.kos(os.path.join(self.d, "yok.mp4"), os.path.join(self.d, "kareler"))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("video yok", r.stderr)


if __name__ == "__main__":
    unittest.main()
