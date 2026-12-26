#!/usr/bin/env python3
"""python3 betik/test_mobil_denetle.py — her kural için KALAN ve GEÇEN örnek, geçici dizinde sentetik dosyalarla."""
import contextlib, io, os, shutil, subprocess, sys, tempfile, unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from mobil_denetle import dosya_listesi, main, tara

# Sahte anahtarlar parça parça kurulur: bu dosyada gerçek anahtar kalıbı durmasın.
SAHTE_AWS = "AKIA" + "ABCDEFGH" * 2
SAHTE_GOOGLE = "AIza" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R"
SAHTE_ATAMA = "q7Rk2Lm9" + "Xz4Tn8Vb"
OZEL_ANAHTAR = "-----BEGIN " + "PRIVATE KEY-----"

PLIST = """<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
%s
</dict></plist>
"""
MANIFEST = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
%s
  <application %s android:label="x"></application>
</manifest>
"""


class Temel(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.d = self.gecici.name

    def tearDown(self):
        self.gecici.cleanup()

    def yaz(self, goreli, metin, ikili=False):
        yol = os.path.join(self.d, goreli)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "wb" if ikili else "w", **({} if ikili else {"encoding": "utf-8"})) as f:
            f.write(metin)
        return yol

    def tara(self, **kw):
        liste, _ = dosya_listesi(self.d, True)
        return tara(self.d, liste, **kw)

    def kodlar(self, **kw):
        return sorted(b.kod for b in self.tara(**kw)[0])


class Imza(Temel):
    def test_kalan_keystore_ve_key_properties(self):
        self.yaz("android/app/yayin.jks", b"\x00\x01ikili", ikili=True)
        self.yaz("android/key.properties", "storeFile=yayin.jks\n")
        self.yaz("ios/dagitim.mobileprovision", b"\x00", ikili=True)
        self.assertEqual(self.kodlar(), ["IMZA", "IMZA", "IMZA"])

    def test_gecen_debug_keystore(self):
        self.yaz("android/app/debug.keystore", b"\x00", ikili=True)
        self.assertEqual(self.kodlar(), [])

    @unittest.skipUnless(shutil.which("git"), "git yok")
    def test_gecen_izlenmeyen_keystore_git_deposunda(self):
        self.yaz("pubspec.yaml", "name: x\nversion: 1.0.0+1\n")
        self.yaz("yayin.jks", b"\x00", ikili=True)
        subprocess.run(["git", "init", "-q", self.d], check=True)
        subprocess.run(["git", "-C", self.d, "add", "pubspec.yaml"], check=True)
        liste, kaynak = dosya_listesi(self.d, False)
        self.assertEqual((liste, kaynak), (["pubspec.yaml"], "git"))
        self.assertEqual([b.kod for b in tara(self.d, liste)[0]], [])
        subprocess.run(["git", "-C", self.d, "add", "yayin.jks"], check=True)  # depoya girince bulgu
        self.assertEqual([b.kod for b in tara(self.d, dosya_listesi(self.d, False)[0])[0]], ["IMZA"])


class Sir(Temel):
    def test_kalan_ve_deger_yazdirilmaz(self):
        self.yaz("pubspec.yaml", "name: x\n")
        self.yaz("lib/ayar.dart", f'const a = "{SAHTE_AWS}";\nconst apiKey = "{SAHTE_ATAMA}";\n')
        self.yaz("android/app/build.gradle", 'signingConfigs { release { storePassword "hunter2"\n keyPassword System.getenv("K") } }\n')
        self.yaz("sunucu.pem", OZEL_ANAHTAR + "\nabc\n")
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            kod = main([self.d, "--tum-dosyalar"])
        metin = cikti.getvalue()
        self.assertEqual(kod, 1)
        self.assertEqual(metin.count(" SIR "), 4)
        for gizli in (SAHTE_AWS, SAHTE_ATAMA, "hunter2"):
            self.assertNotIn(gizli, metin)
        self.assertIn("lib/ayar.dart:1: SIR AWS erişim anahtarı", metin)
        self.assertIn("android/app/build.gradle:1: SIR imza parolası", metin)

    def test_properties_tirnaksiz_parola_ve_debug_anahtari(self):
        self.yaz("android/gradle.properties", "MYAPP_UPLOAD_STORE_FILE=yukleme.keystore\nMYAPP_UPLOAD_STORE_PASSWORD=GercekParola77\n"
                                              "# ESKI_PASSWORD=GercekParola77\nBOS_PASSWORD=\nORTAM_PASSWORD=${CI_PAROLA}\n"
                                              "ORNEK_PASSWORD=changeme\norg.gradle.jvmargs=-Xmx2g\n")
        self.yaz("android/app/build.gradle", "android { signingConfigs {\n debug {\n  storePassword 'android'\n  keyPassword 'android'\n }\n"
                                             " release {\n  storePassword MYAPP_UPLOAD_STORE_PASSWORD\n }\n} }\n")
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            main([self.d, "--tum-dosyalar"])
        metin = cikti.getvalue()
        self.assertEqual([s.split(": ")[0] for s in metin.splitlines() if " SIR " in s], ["android/gradle.properties:2"])
        self.assertNotIn("GercekParola77", metin)

    def test_gecen_yer_tutucu_ortam_degiskeni_ve_firebase(self):
        self.yaz("lib/ayar.dart", 'const apiKey = "your_api_key_here_0000";\nconst t = String.fromEnvironment("API_TOKEN");\n'
                                  'final passwordResetTitleText = "password_reset_title_text";\n')
        self.yaz("android/app/google-services.json", '{"api_key": [{"current_key": "%s"}]}' % SAHTE_GOOGLE)
        self.yaz("yarn.lock", f"integrity {SAHTE_AWS}\n")
        self.assertEqual(self.kodlar(), [])

    def test_kalan_google_anahtari_baska_dosyada(self):
        self.yaz("lib/harita.dart", f'const k = "{SAHTE_GOOGLE}";\n')
        self.assertEqual(self.kodlar(), ["SIR"])


class Plist(Temel):
    SWIFT = "import AVFoundation\nlet c = AVCaptureDevice.default(for: .video)\n"

    def test_kalan_kod_kamerayi_kullaniyor_aciklama_yok(self):
        self.yaz("ios/Uyg/Info.plist", PLIST % "<key>CFBundleName</key><string>x</string>")
        self.yaz("ios/Uyg/Kamera.swift", self.SWIFT)
        b = self.tara()[0]
        self.assertEqual([x.kod for x in b], ["PLIST"])
        self.assertIn("NSCameraUsageDescription yok ama AVCaptureDevice kullanılıyor (ios/Uyg/Kamera.swift:2)", b[0].mesaj)

    def test_kalan_bagimlilik_ve_bos_aciklama(self):
        self.yaz("ios/Uyg/Info.plist", PLIST % "<key>NSCameraUsageDescription</key><string> </string>")
        self.yaz("package.json", '{"dependencies": {"expo-location": "1.0.0"}}')
        mesajlar = [b.mesaj for b in self.tara()[0]]
        self.assertEqual(len(mesajlar), 2)
        self.assertTrue(any("NSCameraUsageDescription boş" in m for m in mesajlar))
        self.assertTrue(any("NSLocationWhenInUseUsageDescription yok ama expo-location" in m for m in mesajlar))

    def test_gecen_aciklama_var(self):
        self.yaz("ios/Uyg/Info.plist", PLIST % "<key>NSCameraUsageDescription</key><string>Belge taramak için kamerayı kullanırız.</string>")
        self.yaz("ios/Uyg/Kamera.swift", self.SWIFT)
        self.yaz("ios/Pods/Kutuphane/Ses.swift", "let r = AVAudioRecorder()\n")  # Pods taranmaz
        self.assertEqual(self.kodlar(), [])

    def test_kalan_bozuk_plist(self):
        self.yaz("ios/Uyg/Info.plist", "<plist><dict><key>a</key>")
        self.assertEqual(self.kodlar(), ["PLIST"])


class Manifest(Temel):
    YOL = "android/app/src/main/AndroidManifest.xml"

    def test_kalan_tehlikeli_izin_debuggable_acik_http(self):
        self.yaz(self.YOL, MANIFEST % ('  <uses-permission android:name="android.permission.CAMERA"/>\n'
                                      '  <uses-permission\n      android:name="android.permission.READ_SMS" />',
                                      'android:debuggable="true" android:usesCleartextTraffic="true"'))
        b = self.tara()[0]
        self.assertEqual(sorted(x.kod for x in b), ["ACIK_HTTP", "HATA_AYIK", "IZIN", "IZIN"])
        self.assertEqual(sorted(x.satir for x in b if x.kod == "IZIN"), [2, 3])

    def test_kalan_acik_http_yapi_yer_tutucusundan(self):
        # değer Gradle'ın manifestPlaceholders'ından geliyor: betik hesaplayamaz, yayın yapısındaki değer doğrulanmalı
        self.yaz(self.YOL, MANIFEST % ("", 'android:usesCleartextTraffic="${acikHttp}"'))
        b = self.tara()[0]
        self.assertEqual([(x.kod, x.satir) for x in b], [("ACIK_HTTP", 3)])
        self.assertIn("yer tutucu", b[0].mesaj)
        self.yaz(self.YOL, MANIFEST % ("", 'android:usesCleartextTraffic="false"'))
        self.assertEqual(self.kodlar(), [])

    def test_gecen_normal_izin_yorum_kaldirilan_ve_debug_manifesti(self):
        self.yaz(self.YOL, MANIFEST % ('  <uses-permission android:name="android.permission.INTERNET"/>\n'
                                      '  <!-- <uses-permission android:name="android.permission.CAMERA"/> -->\n'
                                      '  <uses-permission android:name="android.permission.READ_PHONE_STATE" tools:node="remove"/>', ""))
        self.yaz("android/app/src/debug/AndroidManifest.xml", MANIFEST % ("", 'android:usesCleartextTraffic="true"'))
        self.assertEqual(self.kodlar(), [])

    def test_gecen_gerekceyle_kabul(self):
        self.yaz(self.YOL, MANIFEST % ('  <!-- mobil-kabul: belge tarama için kamera -->\n'
                                      '  <uses-permission android:name="android.permission.CAMERA"/>', ""))
        kalan, kabul, _ = self.tara()
        self.assertEqual((kalan, [b.kod for b in kabul]), ([], ["IZIN"]))

    def test_kalan_gerekcesiz_kabul_sayilmaz(self):
        self.yaz(self.YOL, MANIFEST % ('  <uses-permission android:name="android.permission.CAMERA"/> <!-- mobil-kabul: -->', ""))
        self.assertEqual(self.kodlar(), ["IZIN"])

    def test_ek_izin_parametresi(self):
        self.yaz(self.YOL, MANIFEST % ('  <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES"/>', ""))
        self.assertEqual(self.kodlar(), [])
        self.assertEqual(self.kodlar(ek_izin=frozenset({"QUERY_ALL_PACKAGES"})), ["IZIN"])

    def test_kalan_tek_tirnakli_oznitelik(self):
        self.yaz(self.YOL, MANIFEST % ("  <uses-permission android:name='android.permission.CAMERA'/>\n"
                                      "  <uses-permission android:name='android.permission.READ_SMS' tools:node='remove'/>",
                                      "android:debuggable='true' android:usesCleartextTraffic='true'"))
        self.assertEqual(self.kodlar(), ["ACIK_HTTP", "HATA_AYIK", "IZIN"])
        self.yaz("android/app/src/main/res/xml/ag.xml",
                 "<network-security-config>\n<base-config cleartextTrafficPermitted='true'/>\n</network-security-config>\n")
        self.assertEqual(self.kodlar(), ["ACIK_HTTP", "ACIK_HTTP", "HATA_AYIK", "IZIN"])

    def test_ust_satirin_sonundaki_kabul_alt_satiri_kabul_ettirmez(self):
        # yorum kodla aynı satırdaysa yalnız o satır içindir; alt satır için üst satır tümüyle yorum olmalı
        self.yaz(self.YOL, MANIFEST % ('  <uses-permission android:name="android.permission.CAMERA"/> <!-- mobil-kabul: belge tarama -->\n'
                                      '  <uses-permission android:name="android.permission.RECORD_AUDIO"/>', ""))
        kalan, kabul, _ = self.tara()
        self.assertEqual(([(b.kod, b.satir) for b in kalan], [b.satir for b in kabul]), ([("IZIN", 3)], [2]))

    def test_acik_http_bool_kaynagi(self):
        deger = "android/app/src/main/res/values/bools.xml"
        self.yaz(self.YOL, MANIFEST % ("", 'android:usesCleartextTraffic="@bool/acik_http"'))
        b = self.tara()[0]  # kaynak yok: çözülemedi, yer tutucu gibi bulgu
        self.assertEqual([(x.kod, x.satir) for x in b], [("ACIK_HTTP", 3)])
        self.assertIn("çözülemedi", b[0].mesaj)
        self.yaz(deger, '<resources>\n  <!-- <bool name="acik_http">false</bool> -->\n  <bool name="acik_http">true</bool>\n</resources>\n')
        b = self.tara()[0]
        self.assertEqual([(x.kod, x.yol, x.satir) for x in b], [("ACIK_HTTP", self.YOL, 3)])
        self.assertIn(deger, b[0].mesaj)
        self.yaz(deger, '<resources><bool name="acik_http">false</bool></resources>\n')
        self.yaz("android/app/src/debug/res/values/bools.xml", '<resources><bool name="acik_http">true</bool></resources>\n')
        self.assertEqual(self.kodlar(), [])  # yayın kaynağında false; debug kaynak kümesi sayılmaz
        self.yaz("android/app/src/main/res/values-v28/bools.xml", '<resources><bool name="acik_http">true</bool></resources>\n')
        self.assertEqual(self.kodlar(), ["ACIK_HTTP"])  # bir niteleyicide true: o cihazlarda açık

    def test_ag_guvenlik_yapilandirmasi(self):
        yol = "android/app/src/main/res/xml/network_security_config.xml"
        self.yaz(yol, '<network-security-config>\n<base-config cleartextTrafficPermitted="true"/>\n</network-security-config>\n')
        self.assertEqual(self.kodlar(), ["ACIK_HTTP"])
        self.yaz(yol, '<network-security-config>\n<domain-config cleartextTrafficPermitted="true">'
                      '<domain>10.0.2.2</domain></domain-config>\n</network-security-config>\n')
        self.assertEqual(self.kodlar(), [])


class Gradle(Temel):
    YOL = "android/app/build.gradle"

    def test_kalan_debuggable_yayin_yapisinda(self):
        self.yaz(self.YOL, "android {\n  buildTypes {\n    release {\n      debuggable true\n    }\n  }\n}\n")
        self.assertEqual([(b.kod, b.satir) for b in self.tara()[0]], [("HATA_AYIK", 4)])
        self.yaz(self.YOL, "android { buildTypes { release { debuggable true } } }\n")
        self.assertEqual(self.kodlar(), ["HATA_AYIK"])
        os.remove(os.path.join(self.d, self.YOL))
        self.yaz("app/build.gradle.kts", 'android {\n  buildTypes {\n    getByName("debug") { isDebuggable = true }\n'
                                         '    release {\n      isDebuggable = true\n    }\n  }\n}\n')
        self.assertEqual([(b.kod, b.satir) for b in self.tara()[0]], [("HATA_AYIK", 5)])

    def test_gecen_debug_blogu_yorum_ve_kabul(self):
        self.yaz(self.YOL, "android {\n  buildTypes {\n    debug {\n      debuggable true\n    }\n    release {\n"
                           "      // debuggable true\n      debuggable false\n    }\n  }\n}\n")
        self.assertEqual(self.kodlar(), [])
        self.yaz(self.YOL, "android { buildTypes { icTest {\n  debuggable true // mobil-kabul: yalnız iç dağıtım yapısı\n} } }\n")
        kalan, kabul, _ = self.tara()
        self.assertEqual((kalan, [b.kod for b in kabul]), ([], ["HATA_AYIK"]))


class Expo(Temel):
    KOTU = ('{ "expo": { "version": "1.0.0",\n'
            '  "ios": { "infoPlist": { "NSCameraUsageDescription": "" } },\n'
            '  "android": { "permissions": ["RECORD_AUDIO", "android.permission.ACCESS_BACKGROUND_LOCATION", "INTERNET"] },\n'
            '  "plugins": [["expo-build-properties", {"android": {"usesCleartextTraffic": true}}]] } }\n')

    def test_kalan_yonetimli_proje(self):
        self.yaz("app.json", self.KOTU)
        kalan, _, bilgi = self.tara()
        self.assertEqual(sorted((b.kod, b.satir) for b in kalan), [("ACIK_HTTP", 4), ("IZIN", 3), ("IZIN", 3), ("PLIST", 2)])
        self.assertTrue(any(s.startswith("yerel proje yok") and "expo prebuild" in s for s in bilgi), bilgi)
        self.assertEqual(self.kodlar(ek_izin=frozenset({"INTERNET"})).count("IZIN"), 3)

    def test_gecen_temiz_yapilandirma(self):
        self.yaz("app.json", '{"expo": {"version": "1.0.0", "android": {"permissions": ["INTERNET"]},\n'
                             ' "ios": {"infoPlist": {"NSCameraUsageDescription": "Belge taramak için kamerayı kullanırız."}},\n'
                             ' "plugins": [["expo-build-properties", {"android": {"usesCleartextTraffic": false}}]]}}\n')
        self.assertEqual(self.kodlar(), [])

    def test_yerel_proje_varsa_yerel_dosya_denetlenir(self):
        self.yaz("app.json", self.KOTU)
        self.yaz(Manifest.YOL, MANIFEST % ('  <!-- mobil-kabul: sesli not -->\n'
                                          '  <uses-permission android:name="android.permission.RECORD_AUDIO"/>', ""))
        self.yaz("ios/Uyg/Info.plist", PLIST % "<key>NSCameraUsageDescription</key><string>Belge taramak için.</string>")
        kalan, kabul, bilgi = self.tara()
        self.assertEqual((kalan, [b.yol for b in kabul]), ([], [Manifest.YOL]))
        self.assertFalse(any(s.startswith("yerel proje yok") for s in bilgi))

    def test_bomlu_app_json_okunur(self):
        self.yaz("app.json", ("\ufeff" + self.KOTU).encode("utf-8"), ikili=True)
        self.assertEqual(self.kodlar(), ["ACIK_HTTP", "IZIN", "IZIN", "PLIST"])

    def test_okunamayan_app_json_temiz_sayilmaz(self):
        for icerik in ('{"expo": {"android": {"permissions": ["CAMERA"]', "", "[1, 2]\n"):
            self.yaz("app.json", icerik)
            kalan, _, _ = self.tara()
            self.assertEqual([(b.yol, b.kod) for b in kalan], [("app.json", "BICIM")], repr(icerik))

    def test_islev_bicimli_app_config_bozuk_app_jsonu_yayarsa_bulgudur(self):
        self.yaz("app.json", '{"expo": {"version": ')
        self.yaz("app.config.js", "module.exports = ({ config }) => ({ ...config, version: '1.0.0' });\n")
        self.assertEqual([(b.yol, b.kod) for b in self.tara()[0]], [("app.json", "BICIM")])


class ExpoKod(Temel):
    """app.config.js / app.config.ts: JS çalıştırılmaz, düz nesne değişmezi okunur; hesaplanan değer bulgu değil BİLGİ."""
    KOTU = ('// yapılandırma\n'
            'module.exports = { expo: { version: "1.0.0", /* "android": {"permissions": ["READ_SMS"]} */\n'
            "  ios: { infoPlist: { NSCameraUsageDescription: '' } },\n"
            '  android: { permissions: ["RECORD_AUDIO", \'android.permission.ACCESS_BACKGROUND_LOCATION\', "INTERNET"], },\n'
            '  plugins: [["expo-build-properties", { android: { usesCleartextTraffic: true } }]],\n'
            '  // android: { permissions: ["CAMERA"] },\n'
            '} };\n')
    GRADLE = 'android { defaultConfig {\n versionCode %s\n versionName "%s"\n} }\n'

    def test_kalan_nesne_disa_aktarimi(self):
        self.yaz("app.config.js", self.KOTU)
        kalan, _, bilgi = self.tara()
        self.assertEqual(sorted((b.kod, b.satir) for b in kalan), [("ACIK_HTTP", 5), ("IZIN", 4), ("IZIN", 4), ("PLIST", 3)])
        self.assertEqual({b.yol for b in kalan}, {"app.config.js"})
        self.assertTrue(any(s.startswith("yerel proje yok") for s in bilgi), bilgi)

    def test_kalan_ts_islev_bicimi_surum_tutarsiz(self):
        self.yaz("app.config.ts", 'import { ExpoConfig, ConfigContext } from "expo/config";\n\n'
                                  'export default ({ config }: ConfigContext): ExpoConfig => ({\n  ...config,\n'
                                  '  version: "1.4.0",\n  ios: { buildNumber: "12" },\n  android: { versionCode: 12 },\n});\n')
        self.yaz("android/app/build.gradle", self.GRADLE % (11, "1.3.0"))
        b = sorted(x.mesaj for x in self.tara()[0] if x.kod == "SURUM")
        self.assertEqual(len(b), 2, b)
        self.assertIn("app.config.ts:7=12", b[0])
        self.assertIn("app.config.ts:5=1.4.0", b[1])

    def test_kalan_degiskenden_disa_aktarim(self):
        self.yaz("app.config.ts", 'const yapilandirma: ExpoConfig = {\n  version: "1.0.0",\n'
                                  '  android: { permissions: ["CAMERA"] },\n} as const;\n\nexport default yapilandirma;\n')
        self.assertEqual([(b.kod, b.satir) for b in self.tara()[0]], [("IZIN", 3)])

    def test_hesaplanan_deger_bulgu_degil_bilgi(self):
        self.yaz("app.config.js", 'const IZINLER = require("./izinler");\n'
                                  'export default {\n  expo: {\n    version: process.env.SURUM,\n'
                                  '    ios: { buildNumber: `${process.env.YAPI}`, infoPlist: { NSCameraUsageDescription: aciklama() } },\n'
                                  '    android: { versionCode: Number(process.env.YAPI) + 1, permissions: IZINLER,\n'
                                  '               usesCleartextTraffic: process.env.ORTAM !== "canli" },\n  },\n};\n')
        self.yaz("android/app/build.gradle", self.GRADLE % (11, "1.3.0"))
        kalan, _, bilgi = self.tara()
        self.assertEqual(kalan, [])
        satir = [s for s in bilgi if "hesaplanan değer, denetlenemedi" in s]
        self.assertEqual(len(satir), 1, bilgi)
        for alan in ("version", "ios.buildNumber", "ios.infoPlist.NSCameraUsageDescription", "android.versionCode",
                     "android.permissions", "usesCleartextTraffic"):
            self.assertIn(alan, satir[0])
        self.assertFalse(any(s.startswith("sürüm adı") and "app.config" in s for s in bilgi), bilgi)

    def test_hesaplanan_izin_ogesi_ve_yayilan_nesne(self):
        self.yaz("app.config.js", 'module.exports = {\n  ...ortak,\n  version: "1." + kucuk,\n'
                                  '  android: { permissions: [...ortak.izinler, "CAMERA", ek] },\n};\n')
        kalan, _, bilgi = self.tara()
        self.assertEqual([(b.kod, b.satir) for b in kalan], [("IZIN", 4)])
        self.assertTrue(any("denetlenemedi" in s and "android.permissions" in s and "version" in s for s in bilgi), bilgi)
        self.assertTrue(any("yayılan" in s for s in bilgi), bilgi)

    def test_nesne_bulunamazsa_bilgi(self):
        self.yaz("app.config.js", 'module.exports = () => {\n  const c = kur();\n  c.android.permissions.push("CAMERA");\n  return c;\n};\n')
        kalan, _, bilgi = self.tara()
        self.assertEqual(kalan, [])
        self.assertTrue(any("app.config.js" in s and "denetlenemedi" in s for s in bilgi), bilgi)

    def test_app_config_app_jsona_ustun(self):
        self.yaz("app.json", '{"expo": {"version": "1.0.0", "android": {"versionCode": 3, "permissions": ["CAMERA"]}}}')
        self.yaz("android/app/build.gradle", self.GRADLE % (7, "2.0.0"))
        # nesne dışa aktarımı: app.json hiç okunmaz
        self.yaz("app.config.js", 'module.exports = { version: "2.0.0", android: { versionCode: 7 } };\n')
        kalan, _, bilgi = self.tara()
        self.assertEqual(kalan, [])
        self.assertTrue(any("app.config.js esas alındı" in s for s in bilgi), bilgi)
        # işlev biçimi: `...config` ile yayılan alan app.json'dan gelir, yazılan alan onu ezer
        self.yaz("app.config.js", 'module.exports = ({ config }) => ({\n  ...config,\n  version: "2.0.0",\n'
                                  '  android: { ...config.android, versionCode: 7 },\n});\n')
        kalan, _, _ = self.tara()
        self.assertEqual([(b.kod, b.yol) for b in kalan], [("IZIN", "app.json")])

    def test_gecen_kabul_satiri_ve_dizgi_icindeki_ayrac(self):
        self.yaz("app.config.js", 'export default {\n  name: "a, b } c // d",\n  version: "1.0.0",\n  android: {\n'
                                  '    // mobil-kabul: barkod okuma\n    permissions: ["CAMERA"],\n    versionCode: 4,\n  },\n};\n')
        kalan, kabul, bilgi = self.tara()
        self.assertEqual((kalan, [b.kod for b in kabul]), ([], ["IZIN"]))
        self.assertIn("Android yapı numarası: app.config.js=4", bilgi)


    def test_kalan_dizgi_icindeki_disa_aktarim_aranmaz(self):
        self.yaz("app.config.js", 'const not = "export default { android: { permissions: [] } }";\n'
                                  'export default { android: { permissions: ["android.permission.CAMERA"], usesCleartextTraffic: true } };\n')
        self.assertEqual(sorted((b.kod, b.satir) for b in self.tara()[0]), [("ACIK_HTTP", 2), ("IZIN", 2)])

    def test_kalan_dizi_ardindan_yontem_gelirse_degismez_ogeler_denetlenir(self):
        self.yaz("app.config.js", 'export default {\n  version: ["1", "2"].join("."),\n  android: {\n'
                                  '    permissions: [isDev && "android.permission.CAMERA", "android.permission.RECORD_AUDIO"].filter(Boolean),\n'
                                  '  },\n};\n')
        self.yaz("android/app/build.gradle", self.GRADLE % (11, "1.3.0"))
        kalan, _, bilgi = self.tara()
        self.assertEqual([(b.kod, b.satir) for b in kalan], [("IZIN", 4)])
        self.assertIn("RECORD_AUDIO", kalan[0].mesaj)
        satir = [s for s in bilgi if "hesaplanan değer, denetlenemedi" in s]
        self.assertEqual(len(satir), 1, bilgi)
        self.assertIn("android.permissions (hesaplanan öğe)", satir[0])
        self.assertIn("version", satir[0])

    def test_kalan_blok_govdeli_islev_tek_return(self):
        for bas in ("module.exports = ({ config }) => {", "export default () => {",
                    "export default function (ctx: ConfigContext): ExpoConfig {", "module.exports = function ayar(ctx) {"):
            self.yaz("app.config.ts", bas + '\n  const ad = "return { x }"; // return { y }\n  return {\n    ...ctx,\n'
                                            '    android: { permissions: ["CAMERA"], usesCleartextTraffic: true },\n  };\n};\n')
            self.assertEqual(sorted((b.kod, b.satir) for b in self.tara()[0]), [("ACIK_HTTP", 5), ("IZIN", 5)], bas)

    def test_blok_govdede_kosullu_ya_da_birden_cok_return_bilgi(self):
        nesne = '{ android: { permissions: ["CAMERA"] } }'
        for govde in ("if (canli) {\n    return %s;\n  }\n  return %s;" % (nesne, nesne),
                      "if (canli) {\n    return %s;\n  }" % nesne,
                      "if (canli) return %s;" % nesne,
                      "return kur(%s);" % nesne):
            self.yaz("app.config.js", "module.exports = () => {\n  %s\n};\n" % govde)
            kalan, _, bilgi = self.tara()
            self.assertEqual(kalan, [], govde)
            self.assertTrue(any("app.config.js" in s and "denetlenemedi" in s for s in bilgi), (govde, bilgi))

    def test_ust_satirin_sonundaki_kabul_alt_satiri_kabul_ettirmez(self):
        self.yaz("app.config.js", 'export default { android: { permissions: [\n'
                                  '  "android.permission.CAMERA", // mobil-kabul: belge tarama\n'
                                  '  "android.permission.RECORD_AUDIO",\n] } };\n')
        kalan, kabul, _ = self.tara()
        self.assertEqual(([(b.kod, b.satir) for b in kalan], [b.satir for b in kabul]), ([("IZIN", 3)], [2]))

    def test_yorumdaki_anahtar_bulgunun_satiri_degil(self):
        self.yaz("app.config.js", '/* eski: usesCleartextTraffic: true, "CAMERA" — mobil-kabul: eski karar */\n'
                                  'export default {\n  android: {\n    permissions: ["CAMERA"],\n'
                                  '    usesCleartextTraffic: true,\n  },\n};\n')
        kalan, kabul, _ = self.tara()
        self.assertEqual((sorted((b.kod, b.satir) for b in kalan), kabul), ([("ACIK_HTTP", 5), ("IZIN", 4)], []))


class Surum(Temel):
    GRADLE = 'android { defaultConfig { applicationId "a.b"\n versionCode %s\n versionName "%s"\n targetSdkVersion 34 } }\n'

    def test_kalan_surum_adi_ve_yapi_numarasi(self):
        self.yaz("app.json", '{"expo": {"version": "1.4.0", "ios": {"buildNumber": "12"}, "android": {"versionCode": 12}}}')
        self.yaz("android/app/build.gradle", self.GRADLE % (11, "1.3.0"))
        self.yaz("ios/Uyg/Info.plist", PLIST % ("<key>CFBundleShortVersionString</key><string>1.4.0</string>"
                                                "<key>CFBundleVersion</key><string>12</string>"))
        mesajlar = [b.mesaj for b in self.tara()[0] if b.kod == "SURUM"]
        self.assertEqual(len(mesajlar), 2)
        self.assertTrue(any(m.startswith("sürüm adı tutarsız") and "=1.3.0" in m for m in mesajlar))
        self.assertTrue(any(m.startswith("Android yapı numarası tutarsız") for m in mesajlar))

    def test_kalan_yapi_numarasi_satir_sonu_yorumuyla(self):
        self.yaz("app.json", '{"expo": {"version": "1.0.0", "android": {"versionCode": 42}}}')
        for satir in ("versionCode 41 // eski", "versionCode = 41 /* eski */"):
            self.yaz("android/app/build.gradle", "android { defaultConfig {\n %s\n versionName \"1.0.0\"\n} }\n" % satir)
            b = [x for x in self.tara()[0] if x.kod == "SURUM"]
            self.assertEqual(len(b), 1, satir)
            self.assertIn("android/app/build.gradle:2=41", b[0].mesaj)

    def test_gecen_tutarli_ve_degiskenli(self):
        self.yaz("pubspec.yaml", "name: x\nversion: 2.1.0+37\n")
        self.yaz("android/app/build.gradle", "android { defaultConfig { versionCode flutter.versionCode\n versionName flutter.versionName } }\n")
        self.yaz("ios/Runner/Info.plist", PLIST % ("<key>CFBundleShortVersionString</key><string>$(FLUTTER_BUILD_NAME)</string>"
                                                   "<key>CFBundleVersion</key><string>$(FLUTTER_BUILD_NUMBER)</string>"))
        kalan, _, bilgi = self.tara()
        self.assertEqual(kalan, [])
        self.assertIn("sürüm adı: pubspec.yaml=2.1.0", bilgi)

    def test_gecen_ios_ve_android_yapi_numarasi_ayri_olabilir(self):
        self.yaz("app.json", '{"expo": {"version": "1.0.0", "ios": {"buildNumber": "40"}, "android": {"versionCode": 7}}}')
        self.assertEqual(self.kodlar(), [])

    def test_gecen_eas_uzak_surum_kaynagi(self):
        self.yaz("app.json", '{"expo": {"version": "1.0.0", "android": {"versionCode": 1}}}')
        self.yaz("eas.json", '{"cli": {"appVersionSource": "remote"}}')
        self.yaz("android/app/build.gradle", self.GRADLE % (93, "1.0.0"))
        self.assertEqual(self.kodlar(), [])

    def test_kalan_pbxproj(self):
        self.yaz("pubspec.yaml", "version: 3.0.0+5\n")
        self.yaz("ios/Runner.xcodeproj/project.pbxproj", "MARKETING_VERSION = 2.9.0;\nCURRENT_PROJECT_VERSION = 5;\nMARKETING_VERSION = 2.9.0;\n")
        b = [x for x in self.tara()[0] if x.kod == "SURUM"]
        self.assertEqual(len(b), 1)
        self.assertIn("pubspec.yaml:1=3.0.0 · ios/Runner.xcodeproj/project.pbxproj:1=2.9.0", b[0].mesaj)


class Hedef(Temel):
    def setUp(self):
        super().setUp()
        self.yaz("android/app/build.gradle", Surum.GRADLE % (1, "1.0.0"))

    def test_kalan_esigin_altinda(self):
        b = self.tara(asgari_hedef=35)[0]
        self.assertEqual([(x.kod, x.satir) for x in b], [("HEDEF", 4)])

    def test_gecen_esikte(self):
        self.assertEqual(self.kodlar(asgari_hedef=34), [])

    def test_esik_verilmezse_bulgu_degil_bilgi(self):
        kalan, _, bilgi = self.tara()
        self.assertEqual(kalan, [])
        self.assertTrue(any(s.startswith("targetSdk=34 (android/app/build.gradle:4)") for s in bilgi))

    def test_kotlin_dsl_ve_surum_katalogu(self):
        self.yaz("android/app/build.gradle", "android { defaultConfig { targetSdk = libs.versions.targetSdk.get().toInt() } }\n")
        self.yaz("gradle/libs.versions.toml", '[versions]\ntargetSdk = "33"\n')
        self.assertEqual([(b.kod, b.yol) for b in self.tara(asgari_hedef=35)[0]], [("HEDEF", "gradle/libs.versions.toml")])


class KomutSatiri(Temel):
    def calistir(self, *arg):
        cikti, hata = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(hata):
            kod = main(list(arg))
        return kod, cikti.getvalue(), hata.getvalue()

    def test_mobil_proje_degilse_2(self):
        self.yaz("README.md", "x\n")
        kod, _, hata = self.calistir(self.d)
        self.assertEqual(kod, 2)
        self.assertIn("mobil proje dosyası bulunamadı", hata)

    def test_yol_yoksa_2(self):
        self.assertEqual(self.calistir(os.path.join(self.d, "yok"))[0], 2)

    def test_temiz_proje_0_bulgulu_1(self):
        self.yaz("pubspec.yaml", "name: x\nversion: 1.0.0+1\n")
        kod, cikti, _ = self.calistir(self.d)
        self.assertEqual(kod, 0)
        self.assertIn("0 bulgu", cikti)
        self.yaz("yayin.keystore", b"\x00", ikili=True)
        self.assertEqual(self.calistir(self.d)[0], 1)

    def test_app_json_izni_gerekceyle_kabul(self):
        self.yaz("app.json", '{"expo": {"version": "1.0.0", "android": {"permissions": ["CAMERA"]}}}')
        self.assertEqual(self.calistir(self.d)[0], 1)
        kod, cikti, _ = self.calistir(self.d, "--kabul-izin", "CAMERA=barkod okuma")
        self.assertEqual(kod, 0)
        self.assertIn("1 gerekçeyle kabul", cikti)
        self.assertEqual(self.calistir(self.d, "--kabul-izin", "CAMERA=")[0], 2)
        self.assertEqual(self.calistir(self.d, "--kabul-izin", "RECORD_AUDIO=ses notu")[0], 1)

    def test_yalniz_app_config_mobil_proje_sayilir(self):
        self.yaz("app.config.ts", 'export default { version: "1.0.0" };\n')
        kod, cikti, _ = self.calistir(self.d)
        self.assertEqual(kod, 0, cikti)
        self.assertIn("BİLGİ sürüm adı: app.config.ts=1.0.0", cikti)

    def test_tek_dosya(self):
        yol = self.yaz("is.yml", "jobs:\n  a:\n    steps: []\n")
        self.assertEqual(self.calistir(yol)[0], 0)


if __name__ == "__main__":
    unittest.main()
