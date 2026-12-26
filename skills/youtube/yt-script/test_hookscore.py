"""python3 test_hookscore.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def cli(*a, **env):
    return subprocess.run([sys.executable, os.path.join(HERE, "hookscore.py"), *a], capture_output=True, text=True,
                          encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8", **env))


class HookScore(unittest.TestCase):
    def test_scores_a_hook(self):
        r = cli("--hook", "You are wasting 3 hours a week before you even open the editor", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(json.loads(r.stdout)[0]["band"], ("STRONG", "WORKABLE"))

    def test_file_with_bom_and_a_c_locale(self):
        # hooks.json ve kanca dosyası UTF-8'dir; yerel kodlama ASCII olsa da okunmalı
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "h.txt")
            with open(p, "w", encoding="utf-8-sig") as fh: fh.write("Why you lost 40% of viewers — before 0:30\n")
            r = cli(p, "--json", PYTHONUTF8="0", LC_ALL="C", LANG="C")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(json.loads(r.stdout)[0]["hook"].startswith("Why"), r.stdout)

    def test_input_errors_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            bos = os.path.join(d, "bos.txt"); open(bos, "w").close()
            for a in ([os.path.join(d, "yok.txt")], ["--hook"], [bos], []):
                r = cli(*a)
                self.assertEqual(r.returncode, 2, (a, r.stdout, r.stderr))
                self.assertNotIn("Traceback", r.stderr)
                if a: self.assertIn("HATA:", r.stderr, a)


if __name__ == "__main__":
    unittest.main()
