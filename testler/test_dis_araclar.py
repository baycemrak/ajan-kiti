"""araclar/dis_araclar.py testi. Ağ kullanmaz: geçici dizinde yerel bir git deposu kurar, tabloyu ona yöneltir.

  python3 -m unittest discover -s testler -v
"""
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parent.parent
BETIK = KIT / "araclar" / "dis_araclar.py"
PROGRAMLAR = ["node", "ffmpeg", "whisper-cli", "magick", "blender", "c++", "pkg-config"]


def git(*a, cwd):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a],
                          cwd=str(cwd), check=True, capture_output=True, text=True).stdout.strip()


def _yazilabilir_yap_sil(islev, yol, _):
    os.chmod(yol, stat.S_IWRITE)  # Windows: .git içindeki salt okunur nesneler
    islev(yol)


class DisAraclar(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, str(self.tmp), onerror=_yazilabilir_yap_sil)
        self.kaynak = self.tmp / "kaynak"
        self.kaynak.mkdir()
        git("init", "-q", cwd=self.kaynak)
        # Dal ucu olmayan commit'i de sha ile getirebilmek için (GitHub'da açık gelir).
        git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=self.kaynak)
        (self.kaynak / "dosya.txt").write_text("bir\n", encoding="utf-8")
        # Klonlanan deponun betiği çalıştırılırsa bu dosya oluşur; oluşmamalı.
        (self.kaynak / "setup.sh").write_text("touch CALISTI\n", encoding="utf-8")
        (self.kaynak / "package.json").write_text('{"scripts":{"postinstall":"touch CALISTI"}}\n', encoding="utf-8")
        git("add", "-A", cwd=self.kaynak)
        git("commit", "-q", "-m", "bir", cwd=self.kaynak)
        self.sabit = git("rev-parse", "HEAD", cwd=self.kaynak)
        (self.kaynak / "dosya.txt").write_text("iki\n", encoding="utf-8")
        git("commit", "-q", "-am", "iki", cwd=self.kaynak)
        self.uc = git("rev-parse", "HEAD", cwd=self.kaynak)
        self.kok = self.tmp / "kok" / "dis-depolar"  # yok; betik gerektiğinde açar
        self.tablo = self.tmp / "tablo.tsv"
        self.tablo_yaz([("oyuncak", self.sabit, "MIT", ""), ("yasakli", self.sabit, "AGPL-3.0", "AGPL: hizmet olarak sunarsan kaynak açılır")])

    def tablo_yaz(self, satirlar):
        govde = "# ad\turl\tcommit\tlisans\tuyari\tskill\tboyut\tsonraki\n"
        for ad, commit, lisans, uyari in satirlar:
            govde += "\t".join([ad, self.kaynak.as_uri(), commit, lisans, uyari, "deneme-skill", "1 MB",
                                "elle: cd {yol} && npm install"]) + "\n"
        self.tablo.write_text(govde, encoding="utf-8")

    def calistir(self, *a, path=None, yerel=True, **ortam):
        """yerel=True: tablodaki file:// adresine izin veren test anahtarı (--yerel-url-test) eklenir."""
        env = dict(os.environ, AJAN_KITI_DIS_DEPOLAR=str(self.kok), PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        env.update(ortam)
        if path is not None:
            env["PATH"] = path
        s = subprocess.run([sys.executable, str(BETIK), "--tablo", str(self.tablo), *(["--yerel-url-test"] if yerel else []), *a],
                           capture_output=True, text=True, encoding="utf-8", env=env)
        return s.returncode, s.stdout + s.stderr

    def sahte_programlar(self, node="v22.19.0"):
        """PATH'e eklenecek, sistem programlarının hepsini içeren klasör (kontrol 'tam' görsün diye)."""
        kutu = self.tmp / "kutu"
        kutu.mkdir()
        for p in PROGRAMLAR:
            d = kutu / (p + (".cmd" if os.name == "nt" else ""))
            d.write_text(("@echo off\n" if os.name == "nt" else "#!/bin/sh\n") + ("echo %s\n" % node if p == "node" else ""),
                         encoding="utf-8")
            d.chmod(0o755)
        return str(kutu) + os.pathsep + os.environ["PATH"]

    def test_plan_hicbir_sey_yazmaz(self):
        kod, cikti = self.calistir()
        self.assertEqual(kod, 0, cikti)
        self.assertFalse(self.kok.parent.exists(), "plan kipinde klasör açıldı")
        for beklenen in ("oyuncak", self.sabit, "MIT", "deneme-skill", "1 MB", str(self.kok / "oyuncak")):
            self.assertIn(beklenen, cikti)
        # Serbest olmayan lisans planda ayrıca işaretlenir.
        isaretli = [s for s in cikti.splitlines() if "DİKKAT" in s]
        self.assertEqual(len(isaretli), 1, cikti)
        self.assertIn("AGPL", isaretli[0])

    def test_kur_sabit_commite_gecer_ve_betik_calistirmaz(self):
        kod, cikti = self.calistir("--kur", "oyuncak")
        self.assertEqual(kod, 0, cikti)
        hedef = self.kok / "oyuncak"
        self.assertEqual(git("rev-parse", "HEAD", cwd=hedef), self.sabit)
        self.assertNotEqual(self.sabit, self.uc)
        self.assertEqual((hedef / "dosya.txt").read_text(encoding="utf-8").strip(), "bir")
        self.assertEqual(git("rev-parse", "--is-shallow-repository", cwd=hedef), "true")
        self.assertFalse((hedef / "CALISTI").exists())
        self.assertFalse((hedef / "node_modules").exists())
        self.assertFalse((self.kok / "yasakli").exists(), "istenmeyen araç kuruldu")
        self.assertIn("npm install", cikti)  # sonraki adım yalnız yazılır
        self.assertIn(str(hedef), cikti)

    def test_kur_hepsi(self):
        kod, cikti = self.calistir("--kur", "hepsi")
        self.assertEqual(kod, 0, cikti)
        for ad in ("oyuncak", "yasakli"):
            self.assertEqual(git("rev-parse", "HEAD", cwd=self.kok / ad), self.sabit)

    def test_olmayan_commit_hata_verir_ve_iz_birakmaz(self):
        self.tablo_yaz([("oyuncak", "0" * 39 + "1", "MIT", "")])
        kod, cikti = self.calistir("--kur", "oyuncak")
        self.assertEqual(kod, 1, cikti)
        self.assertIn("HATA", cikti)
        self.assertFalse((self.kok / "oyuncak").exists(), "yarım klon bırakıldı")

    def test_var_olan_klasor_ezilmez(self):
        hedef = self.kok / "oyuncak"
        hedef.mkdir(parents=True)
        (hedef / "benim.txt").write_text("dokunma", encoding="utf-8")
        kod, cikti = self.calistir("--kur", "oyuncak")
        self.assertEqual(kod, 1, cikti)
        self.assertEqual((hedef / "benim.txt").read_text(encoding="utf-8"), "dokunma")
        self.assertFalse((hedef / ".git").exists())
        self.assertIn("dokunulmadı", cikti)

    def test_farkli_committeki_klon_ezilmez(self):
        self.assertEqual(self.calistir("--kur", "oyuncak")[0], 0)
        hedef = self.kok / "oyuncak"
        self.tablo_yaz([("oyuncak", self.uc, "MIT", "")])
        kod, cikti = self.calistir("--kur", "oyuncak")
        self.assertEqual(kod, 1, cikti)
        self.assertEqual(git("rev-parse", "HEAD", cwd=hedef), self.sabit)
        self.assertIn(self.sabit, cikti)
        self.assertIn(self.uc, cikti)

    def test_kur_ikinci_kez_sorunsuz(self):
        self.assertEqual(self.calistir("--kur", "oyuncak")[0], 0)
        kod, cikti = self.calistir("--kur", "oyuncak")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("zaten kurulu", cikti)

    def test_kontrol_cikis_kodlari(self):
        yol = self.sahte_programlar()
        kod, cikti = self.calistir("--kontrol", path=yol)
        self.assertEqual(kod, 1, cikti)  # hiçbiri kurulu değil
        self.assertIn("EKSİK", cikti)
        self.assertEqual(self.calistir("--kur", "hepsi")[0], 0)
        kod, cikti = self.calistir("--kontrol", path=yol)
        self.assertEqual(kod, 0, cikti)
        self.assertNotIn("EKSİK", cikti)
        # Commit tabloyla tutmuyorsa eksik sayılır.
        self.tablo_yaz([("oyuncak", self.uc, "MIT", "")])
        kod, cikti = self.calistir("--kontrol", path=yol)
        self.assertEqual(kod, 1, cikti)
        self.assertIn("FARKLI", cikti)

    def test_kontrol_eksik_programin_kurma_komutunu_yazar(self):
        self.assertEqual(self.calistir("--kur", "hepsi")[0], 0)
        yol = self.sahte_programlar()
        (self.tmp / "kutu" / ("ffmpeg" + (".cmd" if os.name == "nt" else ""))).unlink()
        if shutil.which("ffmpeg"):
            self.skipTest("bu makinede gerçek ffmpeg var; eksik durumu kurulamıyor")
        kod, cikti = self.calistir("--kontrol", path=yol)
        self.assertEqual(kod, 1, cikti)
        satir = [s for s in cikti.splitlines() if "ffmpeg" in s and "EKSİK" in s]
        self.assertTrue(satir, cikti)
        self.assertRegex(satir[0], r"brew|apt|winget")

    def test_kontrol_cizim_motorunun_gereklerine_bakar(self):
        """cizgi-film-motoru: C++ derleyicisi, pkg-config ve Cairo. Sahte pkg-config sıfır dönerse Cairo var sayılır."""
        self.assertEqual(self.calistir("--kur", "hepsi")[0], 0)
        kod, cikti = self.calistir("--kontrol", path=self.sahte_programlar())
        self.assertEqual(kod, 0, cikti)
        for ad in ("c++", "pkg-config", "cairo"):
            self.assertTrue([s for s in cikti.splitlines() if s.startswith("  TAMAM  %s" % ad)], cikti)
        # pkg-config var ama Cairo'yu bulamıyor.
        if os.name != "nt":
            (self.tmp / "kutu" / "pkg-config").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            kod, cikti = self.calistir("--kontrol", path=str(self.tmp / "kutu") + os.pathsep + os.environ["PATH"])
            self.assertEqual(kod, 1, cikti)
            satir = [s for s in cikti.splitlines() if "cairo" in s and "EKSİK" in s]
            self.assertTrue(satir, cikti)
            self.assertIn("cizgi-film-motoru", satir[0])
            self.assertRegex(satir[0], r"brew install cairo|libcairo2-dev")

    def test_kontrol_derleyici_ve_pkg_config_yoksa_komutunu_yazar(self):
        """PATH yalnız sahte klasör (git de yok: klon kurulu olmadığı için git çağrılmaz)."""
        self.sahte_programlar()
        for ad in ("c++", "pkg-config"):
            (self.tmp / "kutu" / (ad + (".cmd" if os.name == "nt" else ""))).unlink()
        kod, cikti = self.calistir("--kontrol", path=str(self.tmp / "kutu"))
        self.assertEqual(kod, 1, cikti)
        self.assertNotIn("Traceback", cikti)
        for ad, komut in (("c++", r"xcode-select --install|g\+\+"), ("pkg-config", r"brew install cairo pkg-config|libcairo2-dev pkg-config")):
            satir = [s for s in cikti.splitlines() if s.startswith("  EKSİK  %s " % ad)]
            self.assertTrue(satir, cikti)
            self.assertIn("cizgi-film-motoru", satir[0])
            self.assertRegex(satir[0], komut)
        # pkg-config olmadan Cairo'ya bakılamaz: TAMAM da EKSİK de denmez, ayrıca sayılmaz.
        satir = [s for s in cikti.splitlines() if "cairo" in s.split("→")[0] and "pkg-config" not in s.split("(")[0]]
        self.assertEqual(len(satir), 1, cikti)
        self.assertIn("bakılamadı", satir[0])

    def test_girdi_hatalari_iki_doner(self):
        self.assertEqual(self.calistir("--kur", "boyle-arac-yok")[0], 2)
        self.assertEqual(self.calistir("--kur")[0], 2)
        self.assertEqual(self.calistir("--bilinmeyen")[0], 2)
        self.assertFalse(self.kok.parent.exists())
        # Kısa commit kabul edilmez: tablo tam 40 haneli ister.
        self.tablo_yaz([("oyuncak", self.sabit[:7], "MIT", "")])
        kod, cikti = self.calistir()
        self.assertEqual(kod, 2, cikti)
        self.assertIn("40", cikti)

    def test_kontrol_eski_node_eksik_sayilir(self):
        """HyperFrames Node 22.19+ ister: daha eski ya da sürümü okunamayan node TAMAM yazılmaz."""
        self.assertEqual(self.calistir("--kur", "hepsi")[0], 0)
        kod, cikti = self.calistir("--kontrol", path=self.sahte_programlar(node="v22.18.9"))
        self.assertEqual(kod, 1, cikti)
        satir = [s for s in cikti.splitlines() if " node " in s]
        self.assertEqual(len(satir), 1, cikti)
        self.assertIn("ESKİ", satir[0])
        self.assertIn("v22.18.9", satir[0])
        self.assertIn("22.19", satir[0])
        shutil.rmtree(str(self.tmp / "kutu"))
        kod, cikti = self.calistir("--kontrol", path=self.sahte_programlar(node=""))
        self.assertEqual(kod, 1, cikti)
        self.assertIn("ESKİ", [s for s in cikti.splitlines() if " node " in s][0])
        shutil.rmtree(str(self.tmp / "kutu"))
        kod, cikti = self.calistir("--kontrol", path=self.sahte_programlar(node="v24.1.0"))
        self.assertEqual(kod, 0, cikti)

    def test_https_olmayan_adres_reddedilir(self):
        """Tablodaki adres https:// değilse betik hiçbir şey klonlamaz; file:// yalnız test anahtarıyla geçer."""
        for kip in ((), ("--kur", "oyuncak"), ("--kontrol",)):
            kod, cikti = self.calistir(*kip, yerel=False)
            self.assertEqual(kod, 2, cikti)
            self.assertIn("https://", cikti)
        self.assertFalse(self.kok.parent.exists())
        # Test anahtarı yalnız --tablo ile birlikte kabul edilir (depodaki gerçek tabloda kullanılamaz).
        s = subprocess.run([sys.executable, str(BETIK), "--yerel-url-test"], capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, AJAN_KITI_DIS_DEPOLAR=str(self.kok), PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
        self.assertEqual(s.returncode, 2, s.stdout + s.stderr)
        # Anahtar da yalnız file:// açar; başka şema (git://, ssh, http) yine reddedilir.
        self.tablo.write_text(self.tablo.read_text(encoding="utf-8").replace(self.kaynak.as_uri(), "http://example.com/x.git"),
                              encoding="utf-8")
        self.assertEqual(self.calistir()[0], 2)

    def test_kok_yolunda_tilde_acilir(self):
        kod, cikti = self.calistir(AJAN_KITI_DIS_DEPOLAR=os.path.join("~", "depolarim"), HOME=str(self.tmp), USERPROFILE=str(self.tmp))
        self.assertEqual(kod, 0, cikti)
        self.assertIn(str(self.tmp / "depolarim" / "oyuncak"), cikti)
        self.assertNotIn(os.path.join("~", "depolarim"), cikti)

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "salt okunur klasör kurulamıyor")
    def test_yazilamayan_kokte_iz_dokumu_yok(self):
        salt = self.tmp / "salt-okunur"
        salt.mkdir()
        salt.chmod(0o555)
        self.addCleanup(salt.chmod, 0o755)
        # 1) Kökün üst klasörü yazılamıyor: kök açılamaz. 2) Kök var ama yazılamıyor: git init başarısız.
        for kok in (salt / "alt", salt):
            kod, cikti = self.calistir("--kur", "oyuncak", AJAN_KITI_DIS_DEPOLAR=str(kok))
            self.assertEqual(kod, 1, cikti)
            self.assertNotIn("Traceback", cikti)
            self.assertIn("HATA oyuncak", cikti)
            self.assertRegex(cikti, r"(?i)permission denied|izin")
            self.assertEqual(list(salt.iterdir()), [])

    def test_hedef_kirik_baglantiysa_dokunulmaz(self):
        self.kok.mkdir(parents=True)
        hedef = self.kok / "oyuncak"
        try:
            os.symlink(str(self.tmp / "olmayan-klasor"), str(hedef))
        except (OSError, NotImplementedError):
            self.skipTest("sembolik bağ açılamıyor")
        kod, cikti = self.calistir("--kur", "oyuncak")
        self.assertEqual(kod, 1, cikti)
        self.assertNotIn("Traceback", cikti)
        self.assertIn("HATA oyuncak", cikti)
        self.assertTrue(os.path.islink(str(hedef)), "kullanıcının bağlantısı silindi")
        self.assertFalse((self.tmp / "olmayan-klasor").exists())
        kod, cikti = self.calistir("--kontrol", path=self.sahte_programlar())
        self.assertEqual(kod, 1, cikti)
        self.assertIn("FARKLI oyuncak", cikti)

    def test_gercek_tablo_gecerli(self):
        """Depodaki tablo: plan kipinde okunuyor, her commit 40 haneli, her araç bir skill'e bağlı."""
        s = subprocess.run([sys.executable, str(BETIK)], capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, AJAN_KITI_DIS_DEPOLAR=str(self.kok), PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
        self.assertEqual(s.returncode, 0, s.stdout + s.stderr)
        self.assertFalse(self.kok.parent.exists())
        satirlar = [s.split("\t") for s in (KIT / "araclar" / "dis-araclar.tsv").read_text(encoding="utf-8").splitlines()
                    if s.strip() and not s.startswith("#")]
        self.assertTrue(satirlar)
        for alan in satirlar:
            self.assertEqual(len(alan), 8, alan)
            self.assertRegex(alan[1], r"^https://github\.com/")
            self.assertRegex(alan[2], r"^[0-9a-f]{40}$")
            for skill in alan[5].split(","):
                self.assertTrue(list(KIT.glob("skills/*/%s/SKILL.md" % skill.strip())), "skill yok: " + skill)


if __name__ == "__main__":
    unittest.main()
