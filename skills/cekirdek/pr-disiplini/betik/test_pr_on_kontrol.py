#!/usr/bin/env python3
"""python3 betik/test_pr_on_kontrol.py — geçici git deposuyla."""
import os, subprocess, sys, tempfile, unittest

BETIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pr_on_kontrol.py")
# Sahte anahtarlar çalışma anında kurulur; bu dosyanın kendisi tarayıcılara takılmasın.
AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
PAROLA = "kR9" + "x2mQ7vLp4ZtW8"


class Depo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = self._tmp.name
        self.git("init", "-q", "-b", "main")
        self.yaz("README.md", "ilk\n")
        self.git("add", "README.md")
        self.git("commit", "-q", "-m", "ilk")

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                               "-c", "commit.gpgsign=false", *a], cwd=self.d, check=True,
                              capture_output=True, text=True).stdout

    def yaz(self, yol, icerik):
        tam = os.path.join(self.d, yol)
        os.makedirs(os.path.dirname(tam), exist_ok=True)
        with open(tam, "wb" if isinstance(icerik, bytes) else "w") as f:
            f.write(icerik)

    def kos(self, *a):
        return subprocess.run([sys.executable, BETIK, *a], cwd=self.d, capture_output=True, text=True)

    def test_temiz_degisiklik_gecer(self):
        self.yaz("src/a.py", "def topla(a, b):\n    return a + b\n")
        self.git("add", "-A")
        r = self.kos()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1 dosya, +2 satır", r.stdout)
        self.assertNotIn("HATA", r.stdout)
        self.assertNotIn("UYARI", r.stdout)

    def test_sir_env_ve_buyuk_dosya_hatadir_sir_ciktiya_yazilmaz(self):
        self.yaz("src/ayar.py", f"ANAHTAR = '{AWS}'\npassword = \"{PAROLA}\"\nparola = os.environ['PAROLA']\n")
        self.yaz(".env", "A=1\n")
        self.yaz(".env.example", "A=\n")
        self.yaz("veri/dokum.bin", b"\0" * (1024 * 1024 + 10))
        self.git("add", "-A")
        r = self.kos()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("HATA [sir] src/ayar.py:1,2", r.stdout)
        self.assertIn("HATA [sir-dosyasi] .env", r.stdout)
        self.assertNotIn(".env.example", r.stdout)
        self.assertIn("HATA [buyuk-dosya] veri/dokum.bin", r.stdout)
        self.assertNotIn(AWS, r.stdout + r.stderr)
        self.assertNotIn(PAROLA, r.stdout + r.stderr)

    def test_tirnaksiz_sirlar_ve_env_uzantisi(self):
        gizli = [PAROLA, "9f8a7b6c" + "5d4e3f2a1b0c", "sk_live_" + "51HabcDEF234ghiJKL", "Latest-Deploy-" + "9981"]
        self.yaz("ayar.yml", f"password: {gizli[0]}\napi_key: {gizli[1]}\n")
        self.yaz("kur.sh", f"export API_TOKEN={gizli[1]}\nSTRIPE=\"{gizli[2]}\"\n")
        self.yaz("src/a.js", f'const password = "{gizli[3]}";\n')
        self.yaz("prod.env", "A=1\n")
        self.git("add", "-A")
        r = self.kos()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("HATA [sir] ayar.yml:1,2 ", r.stdout)
        self.assertIn("HATA [sir] kur.sh:1,2 ", r.stdout)
        self.assertIn("HATA [sir] src/a.js:1 ", r.stdout)
        self.assertIn("HATA [sir-dosyasi] prod.env", r.stdout)
        for g in gizli:
            self.assertNotIn(g, r.stdout + r.stderr)

    def test_yer_tutucu_ve_ortam_okumasi_temiz(self):
        self.yaz("ayar.yml", "password: ${DB_PASSWORD}\ntoken: <TOKEN>\napi_key: os.environ[\"SERVIS_API_KEY\"]\n"
                             "password: changeme\nsecret: {{ vault.db_secret_value }}\n"
                             "api_key: your-api-key-here-1234\npassword: test-parola-123456\n")
        self.yaz("kur.sh", "export API_TOKEN=\"$(cat /etc/gizli/anahtar-dosyasi)\"\nTOKEN=$SERVIS_TOKEN_DEGERI\n"
                           "token_sayisi = hesapla_token_sayisi(metin)\n")
        self.yaz(".env.example", "A=\n")
        self.git("add", "-A")
        r = self.kos()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("HATA", r.stdout)

    def test_artik_uretilmis_ve_cok_amacli_uyaridir(self):
        self.yaz("web/a.test.ts", "test.only('x', () => {\n  console.log('a');\n  debugger;\n});\n")
        self.yaz("api/b.py", "def f():\n    print('burada')\n    return 1\n")
        self.yaz("dist/paket.min.js", "x\n")
        self.yaz("docs/not.md", "console.log( metinde geçer ama kod değil\n")
        self.yaz("infra/x.tf", "a = 1\n")
        self.yaz("api/cli.py", "print('çıktı bu betiğin işi')\nif __name__ == '__main__':\n    breakpoint()\n")
        self.git("add", "-A")
        r = self.kos()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("UYARI [artik] api/cli.py:3 ", r.stdout)  # komut satırı betiğinde print( çıktıdır
        self.assertIn("UYARI [artik] web/a.test.ts:1,2,3", r.stdout)
        self.assertIn("UYARI [artik] api/b.py:2", r.stdout)
        self.assertIn("UYARI [uretilmis] dist/paket.min.js", r.stdout)
        self.assertNotIn("docs/not.md", r.stdout)
        self.assertIn("UYARI [cok-amacli] 5 üst klasör", r.stdout)
        self.assertEqual(self.kos("--siki").returncode, 1)
        self.assertNotIn("cok-amacli", self.kos("--klasor", "5").stdout)

    def test_yalniz_eklenen_satir_ve_yalniz_sahnedeki(self):
        self.yaz("src/a.js", "console.log('eski');\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "eski")
        self.yaz("src/a.js", "console.log('eski');\nconst a = 1;\n")
        self.git("add", "-A")
        self.yaz("src/sahnede-degil.js", "debugger;\n")
        r = self.kos()
        self.assertNotIn("UYARI", r.stdout)
        self.assertIn("1 dosya, +1 satır", r.stdout)

    def test_aralik(self):
        self.git("checkout", "-q", "-b", "is")
        self.yaz("src/a.js", "debugger;\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "is")
        r = self.kos("main...HEAD")
        self.assertIn("UYARI [artik] src/a.js:1", r.stdout)
        self.assertNotIn("UYARI", self.kos().stdout)  # sahne boş

    def test_git_deposu_degilse(self):
        with tempfile.TemporaryDirectory() as bos:
            r = subprocess.run([sys.executable, BETIK], cwd=bos, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


    def test_bosluklu_tirnakli_ve_turkce_dosya_adinda_sir_gorulur(self):
        # git boşluklu adın sonuna sekme koyar (`+++ b/my config.py\t`), tırnak içeren adı C dizgisi gibi yazar
        # ve ikisi birden varsa tırnaklı adın sonuna da sekme koyar (`+++ "b/my \\"x\\".py"\t`)
        for ad in ("src/my config.py", 'src/tir"nak.py', "src/çığlık.py", 'src/my "x".py'):
            self.yaz(ad, f"ANAHTAR = '{AWS}'\n")
        self.git("add", "-A")
        r = self.kos()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for ad in ("src/my config.py:1", 'src/tir"nak.py:1', "src/çığlık.py:1", 'src/my "x".py:1'):
            self.assertIn(f"HATA [sir] {ad} ", r.stdout)

    def test_sk_on_eki_sozcuk_ortasinda_sir_degildir(self):
        self.yaz("src/a.html", '<div class="mask-image-linear-gradient-to-bottom">\n')
        self.yaz("src/b.txt", "deger: sk-" + "a1B2c3D4e5F6g7H8i9J0k1L2" + "\n")
        self.git("add", "-A")
        r = self.kos()
        self.assertNotIn("src/a.html", r.stdout)
        self.assertIn("HATA [sir] src/b.txt:1 ", r.stdout)

    def test_alt_modul_boyut_denetimine_girmez(self):
        self.git("update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",alt")
        r = self.kos()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("1 dosya", r.stdout)


if __name__ == "__main__":
    unittest.main()
