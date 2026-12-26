#!/usr/bin/env python3
"""python3 betik/test_otomasyon_denetle.py"""
import contextlib, io, os, subprocess, sys, tempfile, time, unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from otomasyon_denetle import denetle, main

SABLON = os.path.join(os.path.dirname(BURASI), "sablon")
SARMALAYICI = os.path.join(SABLON, "calistir.sh")
# Sahte anahtar parça parça kurulur; dosyada gerçek anahtar kalıbı durmasın.
SAHTE_ANAHTAR = "sk-" + "a1B2c3D4" * 4

KOTU_KABUK = """#!/bin/bash
curl https://ornek.invalid/veri -o veri.json
rm -rf eski || true
"""

IYI_KABUK = """#!/bin/bash
set -euo pipefail
exec 9>/var/tmp/is.lock; flock -n 9
timeout 300 /usr/bin/curl --max-time 60 https://ornek.invalid/veri >>/var/log/is.log 2>&1
[ "${KURU:-1}" = 1 ] && echo dry-run
/usr/bin/curl -fsS https://hc-ping.invalid/nabiz
"""


def yaz(dizin, ad, metin):
    yol = os.path.join(dizin, ad)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)
    return yol


def kodlar(bulgular, duzey=None):
    return sorted({b.kod for b in bulgular if duzey in (None, b.duzey)})


class Denetleyici(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.d = self.gecici.name

    def tearDown(self):
        self.gecici.cleanup()

    def test_kotu_kabuk(self):
        b = denetle(yaz(self.d, "is.sh", KOTU_KABUK))
        self.assertEqual(kodlar(b, "HATA"), ["SET", "YUT", "ZAMAN"])
        self.assertEqual(kodlar(b, "UYARI"), ["KILIT", "KURU", "LOG", "NABIZ"])
        self.assertEqual([x.satir for x in b if x.kod == "YUT"], [3])

    def test_iyi_kabuk_temiz(self):
        self.assertEqual(denetle(yaz(self.d, "is.sh", IYI_KABUK)), [])

    def test_gomulu_anahtar_satiri_ve_gizlilik(self):
        yol = yaz(self.d, "is.sh", IYI_KABUK + 'API_KEY="%s"\n' % SAHTE_ANAHTAR)
        b = denetle(yol)
        self.assertEqual([(x.kod, x.duzey, x.satir) for x in b], [("SIR", "HATA", 7)])
        self.assertNotIn(SAHTE_ANAHTAR, b[0].mesaj)

    def test_ortamdan_okunan_anahtar_serbest(self):
        yol = yaz(self.d, "is.sh", IYI_KABUK + 'API_KEY="$(cat "$HOME/.config/x/anahtar")"\nTOKEN="${TOKEN:?}"\n')
        self.assertEqual(denetle(yol), [])

    def test_yoksay_gerekce_ister(self):
        gerekceli = IYI_KABUK + "kill 1 2>/dev/null || true  # denetim-yoksay: süreç bitmiş olabilir\n"
        self.assertEqual(denetle(yaz(self.d, "a.sh", gerekceli)), [])
        gerekcesiz = IYI_KABUK + "kill 1 2>/dev/null || true  # denetim-yoksay:\n"
        self.assertEqual(kodlar(denetle(yaz(self.d, "b.sh", gerekcesiz))), ["YUT"])

    def test_python_yutulan_hata(self):
        metin = "import logging, fcntl\ntry:\n    fcntl.flock(k, fcntl.LOCK_EX); calis(timeout=5, dry_run=True)\nexcept Exception:\n    pass\nnabiz()\n"
        b = denetle(yaz(self.d, "is.py", metin))
        self.assertEqual([(x.kod, x.satir) for x in b], [("YUT", 4)])

    def test_crontab_goreli_yol(self):
        b = denetle(yaz(self.d, "crontab", "5 7 * * * python3 is.py >> /var/log/is.log 2>&1\n"))
        self.assertEqual([(x.kod, x.duzey, x.satir) for x in b if x.kod == "YOL"], [("YOL", "HATA", 1)])
        temiz = "PATH=/usr/bin:/bin\n5 7 * * * python3 /opt/is.py\n@daily /opt/gunluk.sh\n"
        self.assertEqual(kodlar(denetle(yaz(self.d, "b.cron", temiz)), "HATA"), [])

    def test_crontab_cd_ortam_ve_kullanici_alani(self):
        gecerli = "0 7 * * * cd /srv/is && /usr/bin/python3 calis.py\n0 7 * * * FOO=1 /usr/bin/x\n" \
                  "0 7 * * * FOO=1 BAR=\"a b\" cd /srv/is && ./calis.sh\n@daily /opt/gunluk.sh\n"
        self.assertEqual(kodlar(denetle(yaz(self.d, "a.cron", gecerli)), "HATA"), [])
        goreli = "0 7 * * * cd /srv/is && python3 calis.py\n0 7 * * * FOO=1 x\n0 7 * * * cd is && /usr/bin/x\n" \
                 "0 7 * * * root /usr/local/bin/x.sh\n"  # kullanıcı crontab'ında 'root' komuttur
        self.assertEqual([(x.kod, x.satir) for x in denetle(yaz(self.d, "b.cron", goreli)) if x.duzey == "HATA"],
                         [("YOL", 1), ("YOL", 2), ("YOL", 3), ("YOL", 4)])
        # Sistem biçimi (/etc/crontab, /etc/cron.d/*): zamanlamadan sonra kullanıcı alanı gelir.
        for klasor, ad in (("cron.d", "yedek"), ("etc", "crontab")):
            os.makedirs(os.path.join(self.d, klasor))
            yol = yaz(os.path.join(self.d, klasor), ad, "*/5 * * * * root /usr/local/bin/x.sh\n"
                                                        "0 3 * * * www-data cd /srv && /usr/bin/php is.php\n"
                                                        "0 4 * * * root yedek.sh\n")
            self.assertEqual([(x.kod, x.satir) for x in denetle(yol) if x.duzey == "HATA"], [("YOL", 3)], yol)

    def test_egik_cizgili_anahtar_sirdir_dosya_yolu_degildir(self):
        gizli = "kR9x/2Lm+Qz81TtVbNcYw3EoPd" + "AsGhJ7uIf/45Xy"
        b = denetle(yaz(self.d, "is.sh", IYI_KABUK + 'aws_secret_access_key="%s"\n' % gizli))
        self.assertEqual([(x.kod, x.duzey, x.satir) for x in b], [("SIR", "HATA", 7)])
        yollar = 'TOKEN_DOSYASI="/etc/gizli/servis-token-2024"\nSECRET_FILE=./gizli/anahtar-dosyasi-01\n' \
                 'export PAROLA_DOSYASI=/var/run/secrets/parola-2024\n'
        self.assertEqual(denetle(yaz(self.d, "yol.sh", IYI_KABUK + yollar)), [])

    def test_plist_goreli_yol_ve_log(self):
        metin = """<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
  <key>Label</key><string>ornek.is</string>
  <key>ProgramArguments</key><array>
    <string>python3</string>
    <string>~/otomasyon/is.py</string>
  </array>
</dict></plist>
"""
        b = denetle(yaz(self.d, "ornek.is.plist", metin))
        self.assertEqual([(x.kod, x.satir) for x in b if x.duzey == "HATA"], [("YOL", 5), ("YOL", 6)])
        self.assertIn("LOG", kodlar(b, "UYARI"))

    def test_plist_kabuk_c_argumaninda_degisken_serbest(self):
        sablon = """<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
  <key>Label</key><string>ornek.is</string>
  <key>ProgramArguments</key><array>
    <string>%s</string>
    <string>-c</string>
    <string>cd "$HOME/is" &amp;&amp; ./calistir.sh</string>
  </array>
  <key>WorkingDirectory</key><string>%s</string>
  <key>StandardOutPath</key><string>/var/log/is.log</string>
  <key>StandardErrorPath</key><string>/var/log/is.log</string>
</dict></plist>
"""
        for kabuk in ("/bin/bash", "/bin/sh", "/bin/zsh"):
            self.assertEqual(denetle(yaz(self.d, "kabuk.plist", sablon % (kabuk, "/Users/x/is"))), [], kabuk)
        # kabuk yalnız kendi argümanını açar: WorkingDirectory'yi launchd okur; kabuk olmayan programda kural sürer
        b = denetle(yaz(self.d, "kabuk.plist", sablon % ("/bin/bash", "$HOME/is")))
        self.assertEqual([(x.kod, x.satir) for x in b], [("YOL", 9)])
        b = denetle(yaz(self.d, "kabuk.plist", sablon % ("/usr/bin/python3", "/Users/x/is")))
        self.assertEqual([x.kod for x in b], ["YOL"])

    def test_actions_zamanlama(self):
        metin = "on:\n  schedule:\n    - cron: '7 4 * * *'\njobs:\n  is:\n    runs-on: ubuntu-latest\n    steps:\n      - run: ./is.sh || true\n"
        b = denetle(yaz(self.d, "is.yml", metin))
        self.assertEqual(kodlar(b, "HATA"), ["YUT"])
        self.assertEqual(kodlar(b, "UYARI"), ["KILIT", "NABIZ", "ZAMAN"])

    def test_klasor_birlikte_degerlendirilir(self):
        # Kilit, zaman aşımı, log sarmalayıcıda; iş betiği bunları yinelemek zorunda değil.
        yaz(self.d, "calistir.sh", IYI_KABUK)
        yaz(self.d, "is.sh", "#!/bin/bash\nset -euo pipefail\n/usr/bin/true\n")
        self.assertEqual(denetle(self.d), [])

    def test_cikis_kodu(self):
        kotu = yaz(self.d, "kotu.sh", KOTU_KABUK)
        yalniz_uyari = yaz(self.d, "uyari.sh", "#!/bin/bash\nset -euo pipefail\ntimeout 5 /usr/bin/true\n")
        with contextlib.redirect_stdout(io.StringIO()) as cikti, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main([kotu]), 1)
            self.assertEqual(main([yalniz_uyari]), 0)
            self.assertEqual(main(["--siki", yalniz_uyari]), 1)
            self.assertEqual(main([os.path.join(self.d, "yok.sh")]), 2)
        self.assertIn("kotu.sh:3: HATA [YUT]", cikti.getvalue())
        self.assertIn("3 hata, 4 uyarı", cikti.getvalue())

    def test_sablon_temiz(self):
        self.assertEqual(denetle(SABLON), [])


class Sarmalayici(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.durum = os.path.join(self.gecici.name, "durum")

    def tearDown(self):
        self.gecici.cleanup()

    def calistir(self, *arg, zaman_asimi="20"):
        ortam = dict(os.environ, OTOMASYON_DURUM=self.durum, OTOMASYON_ZAMAN_ASIMI=zaman_asimi)
        ortam.pop("OTOMASYON_BILDIR", None)
        return subprocess.run(["/bin/bash", SARMALAYICI, *arg], env=ortam, capture_output=True, text=True, timeout=60)

    def log(self):
        with open(os.path.join(self.durum, "calisma.log"), encoding="utf-8") as f:
            return f.read()

    def test_varsayilan_kuru_nabzi_yenilemez(self):
        s = self.calistir("--", "/bin/sh", "-c", 'echo "is_gordu=$KURU_CALISTIRMA"')
        self.assertEqual(s.returncode, 0, s.stderr)
        self.assertIn("is_gordu=1", self.log())
        self.assertIn("olay=bitti", self.log())
        self.assertTrue(os.path.exists(os.path.join(self.durum, "son-kuru")))
        self.assertFalse(os.path.exists(os.path.join(self.durum, "son-basari")))
        self.assertFalse(os.path.exists(os.path.join(self.durum, "kilit")))

    def test_gercek_bayragi_nabzi_yeniler(self):
        self.calistir("--gercek", "--", "/bin/sh", "-c", 'echo "is_gordu=$KURU_CALISTIRMA"')
        self.assertIn("is_gordu=0", self.log())
        self.assertTrue(os.path.exists(os.path.join(self.durum, "son-basari")))

    def test_hata_kodu_tasinir_nabiz_yazilmaz(self):
        s = self.calistir("--gercek", "--", "/bin/sh", "-c", "exit 3")
        self.assertEqual(s.returncode, 3)
        self.assertIn("olay=hata kod=3", self.log())
        self.assertFalse(os.path.exists(os.path.join(self.durum, "son-basari")))

    def test_zaman_asimi_124(self):
        bas = time.time()
        s = self.calistir("--", "/bin/sleep", "30", zaman_asimi="1")
        self.assertEqual(s.returncode, 124)
        self.assertLess(time.time() - bas, 15)
        self.assertIn("olay=zaman_asimi", self.log())

    def test_dur_dosyasi_calistirmaz(self):
        os.makedirs(self.durum)
        open(os.path.join(self.durum, "DUR"), "w").close()
        s = self.calistir("--", "/bin/sh", "-c", "echo calisti")
        self.assertEqual(s.returncode, 0)
        self.assertIn("olay=atlandi neden=dur", self.log())
        self.assertNotIn("calisti", self.log())

    def test_canli_kilit_ikinci_ornegi_atlar_olu_kilit_devralinir(self):
        kilit = os.path.join(self.durum, "kilit")
        os.makedirs(kilit)
        with open(os.path.join(kilit, "pid"), "w") as f:
            f.write(str(os.getpid()))
        s = self.calistir("--", "/bin/sh", "-c", "echo calisti")
        self.assertEqual(s.returncode, 0)
        self.assertIn("olay=atlandi neden=kilit", self.log())
        olu = subprocess.Popen(["/usr/bin/true"])
        olu.wait()
        with open(os.path.join(kilit, "pid"), "w") as f:
            f.write(str(olu.pid))
        self.calistir("--", "/bin/sh", "-c", "echo calisti")
        self.assertIn("calisti", self.log())

    def test_sayi_olmayan_zaman_asimi_reddedilir(self):
        # 'sleep abc' bekçiyi öldürür: zaman aşımı sessizce kapanırdı.
        for deger in ("abc", "-5", "1.5", "0", "10s"):
            with self.subTest(deger):
                s = self.calistir("--", "/bin/sh", "-c", "echo calisti", zaman_asimi=deger)
                self.assertEqual(s.returncode, 64, s.stderr)
                self.assertIn("OTOMASYON_ZAMAN_ASIMI", s.stderr)
                self.assertFalse(os.path.exists(self.durum))  # iş başlamadı, iz bırakmadı

    def test_goreli_komut_reddedilir(self):
        s = self.calistir("--", "sh", "-c", "true")
        self.assertEqual(s.returncode, 64)


if __name__ == "__main__":
    unittest.main()
