"""python3 test_check_setup.py — check_setup.sh venv yolunu OMNI_VENV_PY'den okur (bash ister)."""
import os, shutil, subprocess, tempfile, unittest

BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_setup.sh")


@unittest.skipUnless(shutil.which("bash") and os.name != "nt", "bash yok")
class CheckSetup(unittest.TestCase):
    def kos(self, ev, **ortam):
        return subprocess.run(["bash", BETIK], capture_output=True, text=True, encoding="utf-8",
                              env=dict({k: v for k, v in os.environ.items() if k != "OMNI_VENV_PY"}, HOME=ev, **ortam)).stdout

    def test_venv_yolu_degiskenle_degisir(self):
        with tempfile.TemporaryDirectory() as ev:
            sahte = os.path.join(ev, "proje", "araclar", "python")     # sürüm denetimine 0 dönen sahte yorumlayıcı
            os.makedirs(os.path.dirname(sahte))
            with open(sahte, "w") as f:
                f.write("#!/bin/sh\ncat >/dev/null\nexit 0\n")
            os.chmod(sahte, 0o755)
            self.assertIn("FAIL  共享 venv", self.kos(ev))                       # varsayılan yol bu HOME'da yok
            self.assertIn("PASS  共享 venv", self.kos(ev, OMNI_VENV_PY=sahte))
            self.assertIn("FAIL  共享 venv", self.kos(ev, OMNI_VENV_PY=os.path.join(ev, "yok")))


if __name__ == "__main__":
    unittest.main()
