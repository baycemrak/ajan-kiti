"""Gerçek kurulum sınaması: kur.sh (macOS/Linux) ya da kur.ps1 (Windows) geçici bir HOME'a kurar, yeniden kurar, kaldırır.

  python3 -m unittest discover -s testler -v

Gerçek ~/.claude, ~/.codex ve ~/.gemini'ye dokunmaz: kur.sh'e geçici HOME verilir. kur.ps1 Codex dosyalarını
$HOME altına yazar ve PowerShell'in $HOME'u ortam değişkeniyle değişmez; bu yüzden Windows'ta Codex adımı yalnız
CI'da (tek kullanımlık makine, CI ortam değişkeni) sınanır.
"""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parent.parent
WINDOWS = os.name == "nt"
BASLA, BITIR = "<!-- ajan-kiti:basla -->", "<!-- ajan-kiti:bitir -->"
BENIM = "# Benim kuralim: bu satir kurulumdan once de vardi."
SKILLLER = sorted(p.parent.name for p in KIT.glob("skills/*/*/SKILL.md"))
AJANLAR = sorted(p.name for p in (KIT / "agents" / "claude").glob("*.md"))
# Windows'ta kabuk AJAN_KITI_PS ile seçilir (CI iki kez çalıştırır: pwsh ve Windows PowerShell 5.1 = powershell).
KABUK = (shutil.which(os.environ.get("AJAN_KITI_PS") or "pwsh") or shutil.which("powershell")) if WINDOWS else shutil.which("bash")
if WINDOWS and os.environ.get("AJAN_KITI_PS") and not shutil.which(os.environ["AJAN_KITI_PS"]):
    raise RuntimeError("AJAN_KITI_PS kabuğu bulunamadı: " + os.environ["AJAN_KITI_PS"])
KALDIR = "-Kaldir" if WINDOWS else "--kaldir"


def baglanti_kur(kaynak, hedef):
    """Kurucunun yaptığı türden bağlantı: Windows'ta junction, ötekilerde sembolik bağ."""
    if WINDOWS:
        import _winapi
        _winapi.CreateJunction(str(kaynak), str(hedef))
    else:
        os.symlink(str(kaynak), str(hedef))


def baglanti_mi(yol):
    """Sembolik bağ ya da junction mı (hedefi silinmiş olsa da): Windows'ta reparse point özniteliği."""
    return os.path.islink(str(yol)) or (WINDOWS and bool(os.lstat(str(yol)).st_file_attributes & 0x400))


@unittest.skipUnless(KABUK, "kabuk yok: " + ("pwsh/powershell" if WINDOWS else "bash"))
class Kurulum(unittest.TestCase):
    def setUp(self):
        self.ev = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, str(self.ev), ignore_errors=True)
        self.claude = self.ev / "claude-ayar"
        self.codex_var = not WINDOWS or bool(os.environ.get("CI"))
        codex_ev = pathlib.Path.home() if WINDOWS else self.ev
        self.codex_skills = codex_ev / ".codex" / "skills"
        self.codex_md = codex_ev / ".codex" / "AGENTS.md"
        self.ag = self.ev / ".gemini" / "config"

    def kullanici_icerigi_yaz(self):
        """Kurulumdan önce var olan içerik: kendi kural satırı ve kitteki bir skill'le aynı adlı kendi klasörü."""
        self.claude.mkdir()
        (self.claude / "CLAUDE.md").write_text(BENIM + "\n", encoding="utf-8")
        self.kendi_skill = self.claude / "skills" / SKILLLER[0]
        self.kendi_skill.mkdir(parents=True)
        (self.kendi_skill / "not.txt").write_text("benim", encoding="utf-8")
        if self.codex_var:
            self.codex_md.parent.mkdir(parents=True, exist_ok=True)
            self.codex_md.write_text(BENIM + "\n", encoding="utf-8")

    def kur(self, *ek, kit=KIT, kod=0, codex=None):
        """Kurucuyu çalıştırır. codex=False: yalnız Claude dizini (Windows'ta gerçek ~/.codex'e yazmamak için)."""
        codex = self.codex_var if codex is None else codex
        if WINDOWS:
            komut = [KABUK, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(kit / "kur.ps1"),
                     "-Claude", str(self.claude), "-Codex" if codex else "-CodexYok", *ek]
        elif codex:
            komut = ["bash", str(kit / "kur.sh"), "--claude", str(self.claude), "--codex",
                     "--codex-dizin", str(self.codex_skills), "--antigravity", *ek]
        else:
            komut = ["bash", str(kit / "kur.sh"), "--claude", str(self.claude), "--codex-yok", "--antigravity-yok", *ek]
        env = dict(os.environ, HOME=str(self.ev))
        env.pop("CLAUDE_CONFIG_DIR", None)
        s = subprocess.run(komut, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        self.assertEqual(s.returncode, kod, s.stdout + s.stderr)
        return s.stdout + s.stderr

    def kit_kopyasi(self, hedef):
        """Kitin küçük bir kopyası (yalnız cekirdek paketi): GitHub ZIP'i gibi başka adlı klasöre açılmış kit."""
        hedef.mkdir(parents=True)
        for ad in ("kur.sh", "kur.ps1"):
            shutil.copy2(str(KIT / ad), str(hedef / ad))
        for ad in ("global", "agents", "araclar", os.path.join("skills", "cekirdek")):
            shutil.copytree(str(KIT / ad), str(hedef / ad), ignore=shutil.ignore_patterns("__pycache__"))
        return hedef

    def blok_sayisi(self, dosya):
        satirlar = dosya.read_text(encoding="utf-8").splitlines()
        return satirlar.count(BASLA), satirlar.count(BITIR)

    def kurulu_dogrula(self):
        # Claude: kullanıcının kendi klasörü dışındaki her skill bağlı ve SKILL.md okunuyor.
        self.assertEqual(sorted(p.name for p in (self.claude / "skills").iterdir()), SKILLLER)
        for ad in SKILLLER[1:]:
            self.assertTrue((self.claude / "skills" / ad / "SKILL.md").read_text(encoding="utf-8").startswith("---"), ad)
        self.assertFalse((self.kendi_skill / "SKILL.md").exists(), "kullanıcının klasörü ezildi")
        self.assertEqual((self.kendi_skill / "not.txt").read_text(encoding="utf-8"), "benim")
        for ad in AJANLAR:
            self.assertTrue((self.claude / "agents" / ad).read_text(encoding="utf-8").startswith("---"), ad)
        dosyalar = [self.claude / "CLAUDE.md"]
        if self.codex_var:
            dosyalar.append(self.codex_md)
            for ad in SKILLLER:
                self.assertTrue((self.codex_skills / ad / "SKILL.md").is_file(), ad)
        for d in dosyalar:
            self.assertEqual(self.blok_sayisi(d), (1, 1), d)
            metin = d.read_text(encoding="utf-8")
            self.assertTrue(metin.startswith(BENIM), d)
            self.assertIn("Ortak Ajan İlkeleri", metin)
        if not WINDOWS:  # Antigravity yalnız kur.sh'te
            for ad in SKILLLER:
                self.assertTrue((self.ag / "skills" / ad / "SKILL.md").is_file(), ad)
            eklenti = self.ag / "plugins" / "ajan-kiti"
            self.assertTrue((eklenti / "plugin.json").is_file())
            self.assertIn("Ortak Ajan İlkeleri", (eklenti / "rules" / "AGENTS.md").read_text(encoding="utf-8"))
            if shutil.which("python3"):
                self.assertEqual(sorted(p.name for p in (eklenti / "agents").iterdir()), AJANLAR)

    def test_bos_makineye_kur_kaldir(self):
        """Hiçbir dizinin olmadığı temiz makine: kurulum dizinleri açar, kaldırma geride kendi dosyasını bırakmaz."""
        self.kur()
        self.assertEqual(sorted(p.name for p in (self.claude / "skills").iterdir()), SKILLLER)
        self.assertEqual(self.blok_sayisi(self.claude / "CLAUDE.md"), (1, 1))
        self.kur(KALDIR)
        self.assertEqual(list((self.claude / "skills").iterdir()), [])
        self.assertFalse((self.claude / "CLAUDE.md").exists())
        if not WINDOWS:
            self.assertFalse(self.codex_md.exists())

    def test_kur_yeniden_kur_kaldir(self):
        self.assertGreaterEqual(len(SKILLLER), 2)
        self.assertTrue(AJANLAR)
        self.kullanici_icerigi_yaz()
        cikti = self.kur()
        self.kurulu_dogrula()
        # Bağlanamayan (kullanıcının aynı adlı klasörü) sonda sayıyla söylenir.
        self.assertRegex(cikti, r"UYARI: 1 skill ba")
        self.kur()  # yinelenebilir: blok hâlâ bir kez, bağlantılar yerinde
        self.kurulu_dogrula()

        self.kur(KALDIR)
        self.assertEqual([p.name for p in (self.claude / "skills").iterdir()], [SKILLLER[0]])
        self.assertEqual((self.kendi_skill / "not.txt").read_text(encoding="utf-8"), "benim")
        self.assertEqual([p.name for p in (self.claude / "agents").iterdir() if p.suffix == ".md"], [])
        dosyalar = [self.claude / "CLAUDE.md"] + ([self.codex_md] if self.codex_var else [])
        for d in dosyalar:
            self.assertEqual(d.read_text(encoding="utf-8").strip(), BENIM, d)
        if self.codex_var:
            self.assertEqual([p.name for p in self.codex_skills.iterdir() if p.name in SKILLLER], [])
        if not WINDOWS:
            self.assertEqual(list((self.ag / "skills").iterdir()), [])
            self.assertFalse((self.ag / "plugins" / "ajan-kiti").exists())

    def test_kit_tasininca_yeniden_kurulur(self):
        """ZIP adıyla (ajan-kiti-main) açılmış kit kurulur, klasör taşınır: yeniden kurulum bağlantıları onarır."""
        cekirdek = sorted(p.parent.name for p in KIT.glob("skills/cekirdek/*/SKILL.md"))
        skills = self.claude / "skills"
        self.kur("-Paket" if WINDOWS else "--paket", "cekirdek", kit=self.kit_kopyasi(self.ev / "indirilen" / "ajan-kiti-main"),
                 codex=not WINDOWS)
        yeni = self.ev / "tasinan" / "kitim"
        yeni.parent.mkdir()
        shutil.move(str(self.ev / "indirilen" / "ajan-kiti-main"), str(yeni))
        self.assertFalse((skills / cekirdek[0] / "SKILL.md").exists(), "taşıma sonrası bağlantı kırık olmalıydı")

        cikti = self.kur("-Paket" if WINDOWS else "--paket", "cekirdek", kit=yeni, codex=not WINDOWS)
        self.assertNotIn("UYARI", cikti)  # hiçbir bağlantı atlanmadı ("Codex bulunamadı; atlandı" satırı sayılmaz)
        self.assertNotIn("ait", cikti)
        dizinler = [skills] + ([] if WINDOWS else [self.codex_skills, self.ag / "skills"])
        for dizin in dizinler:
            self.assertEqual(sorted(p.name for p in dizin.iterdir()), cekirdek, dizin)
            for ad in cekirdek:
                self.assertTrue((dizin / ad / "SKILL.md").read_text(encoding="utf-8").startswith("---"), ad)
        for ad in AJANLAR:
            self.assertTrue((self.claude / "agents" / ad).read_text(encoding="utf-8").startswith("---"), ad)

        # Yine taşınır ve bu kez kaldırılır: ölü bağlantı kalmaz.
        son = self.ev / "tasinan" / "kitim-2"
        shutil.move(str(yeni), str(son))
        self.kur(KALDIR, kit=son, codex=not WINDOWS)
        for dizin in dizinler + [self.claude / "agents"]:
            self.assertEqual([p.name for p in dizin.iterdir() if baglanti_mi(p)], [], dizin)

    def test_baska_kopyanin_baglantisina_dokunulmaz(self):
        """Kullanıcının başka bir kit kopyasına (çatal, yedek) verdiği canlı bağlantı kurulumda ve kaldırmada kalır."""
        kit = self.kit_kopyasi(self.ev / "ajan-kiti")
        skills = self.claude / "skills"
        skills.mkdir(parents=True)
        hedefler = {
            "catal-skill": self.ev / "ajan-kiti-fork" / "skills" / "cekirdek" / "catal-skill",  # kit yolu + ek
            "yedek-skill": self.ev / "yedek" / "ajan-kiti" / "skills" / "cekirdek" / "yedek-skill",  # aynı adlı başka kopya
        }
        for ad, hedef in hedefler.items():
            hedef.mkdir(parents=True)
            (hedef / "SKILL.md").write_text("benim", encoding="utf-8")
            baglanti_kur(hedef, skills / ad)
        for ek in ((), (KALDIR,)):
            self.kur("-Paket" if WINDOWS else "--paket", "cekirdek", *ek, kit=kit, codex=False)
            for ad in hedefler:
                self.assertEqual((skills / ad / "SKILL.md").read_text(encoding="utf-8"), "benim", (ad, ek))

    def test_hepsi_atlanirsa_cikis_sifir_degil(self):
        """Hiçbir skill bağlanamadıysa (hepsinin yerinde kullanıcının klasörü var) kurulum 'kuruldu' deyip 0 dönmez."""
        cekirdek = sorted(p.parent.name for p in KIT.glob("skills/cekirdek/*/SKILL.md"))
        for ad in cekirdek:
            (self.claude / "skills" / ad).mkdir(parents=True)
        cikti = self.kur("-Paket" if WINDOWS else "--paket", "cekirdek", kod=1, codex=False)
        self.assertRegex(cikti, r"UYARI: %d skill ba" % len(cekirdek))
        self.assertIn("HATA", cikti)
        self.assertNotIn("Bitti", cikti)

    def test_crlf_dosyada_blok_bir_kez(self):
        """Satır sonu CRLF olan (ya da sonradan CRLF'ye çevrilmiş) dosyada blok tanınır; kullanıcının satır sonu kalır."""
        md = self.claude / "CLAUDE.md"
        ozgun = (BENIM + "\r\nikinci satir\r\n").encode("utf-8")
        self.claude.mkdir()
        md.write_bytes(ozgun)
        self.kur(codex=False)
        # Bir düzenleyici ya da git bütün dosyayı CRLF'ye çevirmiş olsun.
        md.write_bytes(md.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.kur(codex=False)
        ham = md.read_bytes()
        self.assertTrue(ham.startswith(ozgun), ham[:120])
        satirlar = ham.decode("utf-8").splitlines()
        self.assertEqual((satirlar.count(BASLA), satirlar.count(BITIR)), (1, 1))
        self.kur(KALDIR, codex=False)
        self.assertEqual(md.read_bytes(), ozgun)

    def test_bitis_isareti_silinmisse_dosyaya_dokunulmaz(self):
        """'bitir' satırı elle silinmişse bloktan sonraki kullanıcı satırları silinmez: dosya aynen kalır, çıkış 0 değil."""
        md = self.claude / "CLAUDE.md"
        self.claude.mkdir()
        ozgun = (BENIM + "\n\n" + BASLA + "\neski blok\n\n# Sonradan ekledigim kural\n").encode("utf-8")
        for ek in ((), (KALDIR,)):
            md.write_bytes(ozgun)
            cikti = self.kur(*ek, kod=1, codex=False)
            self.assertEqual(md.read_bytes(), ozgun, ek)
            self.assertIn("ajan-kiti:bitir", cikti)
            self.assertNotIn("Bitti", cikti)

    def test_kullanicinin_kirik_baglantisina_dokunulmaz(self):
        """Kullanıcının kendi kırık bağlantısı (takılı olmayan disk, silinmiş klasör) kurulumda ve kaldırmada kalır."""
        skills = self.claude / "skills"
        skills.mkdir(parents=True)
        hedef = self.ev / "TakiliDegil" / "skills" / "benim-skill"  # kit düzeni değil: skills/<paket>/<ad> yok
        hedef.mkdir(parents=True)
        baglanti_kur(hedef, skills / "benim-skill")
        hedef.rmdir()
        kirik = ["benim-skill"]
        if not WINDOWS:  # junction göreli olamaz
            os.symlink("../yok/skills/cekirdek/goreli-skill", str(skills / "goreli-skill"))
            kirik.append("goreli-skill")
        for ek in ((), (KALDIR,)):
            cikti = self.kur("-Paket" if WINDOWS else "--paket", "cekirdek", *ek, codex=False)
            for ad in kirik:
                self.assertTrue(baglanti_mi(skills / ad), (ad, ek, cikti))
            self.assertRegex(cikti, r"atland[ıi] \(kullan[ıi]c[ıi]ya ait k[ıi]r[ıi]k ba[ğg]lant[ıi]\)", ek)

    def test_ic_ice_baslangic_isaretinde_dosyaya_dokunulmaz(self):
        """Blok kapanmadan ikinci 'basla' gelirse aradaki kullanıcı satırı silinmez: dosya aynen kalır, çıkış 0 değil."""
        md = self.claude / "CLAUDE.md"
        self.claude.mkdir()
        ozgun = "\n".join([BENIM, BASLA, "eski blok", "# KULLANICI SATIRI", BASLA, "yeni blok", BITIR, ""]).encode("utf-8")
        for ek in ((), (KALDIR,)):
            md.write_bytes(ozgun)
            cikti = self.kur(*ek, kod=1, codex=False)
            self.assertEqual(md.read_bytes(), ozgun, ek)
            self.assertRegex(cikti, r"HATA: .*i[çc] i[çc]e", ek)
            self.assertNotIn("Bitti", cikti)

    @unittest.skipIf(WINDOWS or (hasattr(os, "geteuid") and os.geteuid() == 0), "chmod 000 yalnız POSIX'te ve root olmayan kullanıcıda okumayı engeller")
    def test_okunamayan_dosyada_dogru_ileti(self):
        md = self.claude / "CLAUDE.md"
        self.claude.mkdir()
        md.write_text(BENIM + "\n", encoding="utf-8")
        md.chmod(0)
        self.addCleanup(md.chmod, 0o644)
        for ek in ((), (KALDIR,)):
            cikti = self.kur(*ek, kod=1, codex=False)
            self.assertIn("okunamadı", cikti, ek)
            self.assertNotIn("ajan-kiti:bitir", cikti, ek)
        md.chmod(0o644)
        self.assertEqual(md.read_text(encoding="utf-8"), BENIM + "\n")

    @unittest.skipIf(WINDOWS, "kur.ps1 seçenekleri PowerShell'in kendi param() denetiminden geçer")
    def test_degersiz_secenek_anlasilir_hata(self):
        for secenek in ("--paket", "--claude", "--codex-dizin"):
            s = subprocess.run(["bash", str(KIT / "kur.sh"), "--kontrol", secenek], capture_output=True, text=True,
                               encoding="utf-8", env=dict(os.environ, HOME=str(self.ev)))
            self.assertEqual(s.returncode, 2, s.stdout + s.stderr)
            self.assertIn(secenek + " bir değer ister", s.stderr)
            self.assertIn("Kullanım:", s.stdout + s.stderr)
            self.assertNotIn("unbound", s.stderr)

    @unittest.skipIf(WINDOWS, "boşluklu yol kur.sh senaryosu")
    def test_bosluklu_yolda_kur_kaldir(self):
        self.claude = self.ev / "bos luklu ev" / "claude ayar"
        self.codex_skills = self.ev / "bos luklu ev" / "codex skills"
        kit = self.kit_kopyasi(self.ev / "kit klasoru" / "ajan-kiti-main")
        cekirdek = sorted(p.parent.name for p in KIT.glob("skills/cekirdek/*/SKILL.md"))
        for _ in range(2):
            self.kur("--paket", "cekirdek", kit=kit)
            for dizin in (self.claude / "skills", self.codex_skills):
                self.assertEqual(sorted(p.name for p in dizin.iterdir()), cekirdek)
                self.assertTrue((dizin / cekirdek[0] / "SKILL.md").is_file())
            self.assertEqual(self.blok_sayisi(self.claude / "CLAUDE.md"), (1, 1))
        self.kur(KALDIR, kit=kit)
        self.assertEqual(list((self.claude / "skills").iterdir()), [])
        self.assertEqual(list(self.codex_skills.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
