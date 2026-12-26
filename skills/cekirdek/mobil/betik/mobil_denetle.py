#!/usr/bin/env python3
"""Mobil proje klasörünü metin olarak tarar; mağazaya gitmeden önce can yakan yapılandırma hatalarını bildirir.

  python3 mobil_denetle.py <proje-klasörü|dosya>
  python3 mobil_denetle.py <proje> --asgari-hedef-api 36     # eşik mağazanın resmî sayfasından okunur, betikte sabit değildir
  python3 mobil_denetle.py <proje> --ek-izin FOREGROUND_SERVICE_LOCATION --tum-dosyalar

Çıkış: 0 bulgu yok · 1 bulgu var · 2 yol okunamadı ya da klasörde mobil proje dosyası yok.
Git deposunda yalnız İZLENEN dosyalara bakar (depoya girmiş olan); `--tum-dosyalar` diskteki her şeye bakar.

IMZA    depoda imzalama dosyası: .jks .keystore .p12 .pfx .p8 .mobileprovision, key.properties (debug.keystore hariç)
SIR     anahtar/parola kalıbı, .properties dosyasında tırnaksız parola. Değer ASLA yazdırılmaz; yalnız dosya:satır ve tür.
        (imza parolası tam `android` ise atlanır: çatı şablonlarının herkese açık hata ayıklama anahtarı)
PLIST   kodda/bağımlılıkta kullanılan korumalı kaynak için Info.plist'te kullanım açıklaması yok ya da boş
IZIN    AndroidManifest'te çalışma zamanı ("tehlikeli") izni: gerekçesi yazılı olmalı
HATA_AYIK  manifestte android:debuggable="true"; Gradle'da `debug { }` bloğu dışında debuggable true / isDebuggable = true
ACIK_HTTP  usesCleartextTraffic / cleartextTrafficPermitted="true"; manifestte usesCleartextTraffic="${…}" (değer
           Gradle yer tutucusundan gelir, betik hesaplayamaz: yayın yapısında false olduğu doğrulanıp gerekçe yazılır);
           usesCleartextTraffic="@bool/ad": `res/values*/` altındaki <bool name="ad"> okunur (debug/test kaynak kümesi
           hariç); biri true ise bulgu, hepsi false ise temiz, tanım bulunamazsa yer tutucu gibi bulgu
Expo    yerel klasörü olmayan (yönetimli) projede IZIN, ACIK_HTTP ve boş PLIST açıklaması app.json'dan okunur;
        AndroidManifest / Info.plist varsa o platform için yerel dosyaya bakılır
        app.config.js / app.config.ts ÇALIŞTIRILMAZ: dışa aktarılan düz nesne değişmezi okunur (`export default {…}`,
        `module.exports = {…}`, `export default ({ config }) => ({ ...config, … })`, `export default <değişken>`;
        blok gövdeli işlevde gövdedeki TEK ve koşulsuz `return {…}`; birden çok ya da koşullu return denetlenemez).
        Dışa aktarım dizgi ve yorumların içinde aranmaz. Hesaplanan alan (process.env, değişken, çağrı, şablon)
        uydurulmaz: bulgu çıkmaz, BİLGİ satırında "hesaplanan değer, denetlenemedi" diye adıyla yazılır. Dizi
        değişmezinin ardından yöntem/işleç gelirse (`[…].filter(Boolean)`) değişmez öğeleri yine denetlenir, hesaplanan
        öğe BİLGİ'ye yazılır. Aynı klasörde app.json da varsa app.config esas alınır:
        nesne dışa aktarımında app.json okunmaz; işlev biçiminde yalnız `...` ile yayılan alanlar app.json'dan tamamlanır
BICIM   app.json / app.config.json JSON olarak okunamıyor (boş, yarım, nesne değil): içi denetlenemedi, temiz sayılmaz
SURUM   sürüm adı ya da yapı numarası dosyalar arasında tutarsız (app.json, pubspec.yaml, build.gradle, Info.plist, pbxproj)
HEDEF   targetSdk, --asgari-hedef-api eşiğinin altında (eşik verilmezse yalnız bilgi satırı)

Bilerek bırakılan satır, aynı satırda ya da bir üst satırda gerekçeyle işaretlenir. Üst satır yalnız tümüyle
yorumsa sayılır; kodun sonundaki yorum yalnız kendi satırını kabul ettirir:
  <!-- mobil-kabul: belge tarama için kamera -->      // mobil-kabul: <neden>      # mobil-kabul: <neden>
app.config.js / .ts içinde kabul satırı `// mobil-kabul: <neden>` ile yazılır.
JSON ve ikili dosyada kabul satırı yazılamaz: o bulgu düzeltilir; app.json'daki izin gerçekten gerekliyse
`--kabul-izin AD=NEDEN` ile gerekçesiyle kabul edilir. Kalıp eşlemesidir, kanıt değil:
temiz çıkması uygulamanın mağaza incelemesinden geçeceğini göstermez.
"""
import argparse, collections, json, os, plistlib, re, subprocess, sys
from xml.parsers.expat import ExpatError

Bulgu = collections.namedtuple("Bulgu", "yol satir kod mesaj")

KABUL = re.compile(r"mobil-kabul:\s*\w")  # gerekçe harf ya da rakamla başlar; boş "-->" kabul değildir
YORUM_SATIRI = re.compile(r"\s*(?:<!--(?:(?!-->).)*(?:-->)?|//.*|#.*|/\*(?:(?!\*/).)*(?:\*/)?)\s*$")  # kod içermeyen satır
ATLA_DIZIN = {".git", "node_modules", "Pods", "build", ".gradle", ".dart_tool", "DerivedData", ".expo",
              "dist", "vendor", ".venv", "__pycache__", ".symlinks", ".idea", "xcuserdata"}
KILIT_DOSYA = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Podfile.lock", "pubspec.lock", "Gemfile.lock"}
EN_BUYUK = 1_000_000  # bayt; üstü metin taramasına girmez

IMZA_UZANTI = (".jks", ".keystore", ".p12", ".pfx", ".p8", ".mobileprovision")
IMZA_AD = {"key.properties", "keystore.properties"}
IMZA_HARIC = {"debug.keystore"}  # çatı şablonlarının herkese açık hata ayıklama anahtarı

SIR_KALIP = [
    ("özel anahtar bloğu", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS erişim anahtarı", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub belirteci", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("Google API anahtarı", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack belirteci", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("ödeme sağlayıcı canlı anahtarı", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
    ("sk- önekli API anahtarı", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
]
# Firebase istemci yapılandırması bu anahtarı tasarım gereği taşır (bu oturumda belgeden doğrulanmadı):
GOOGLE_ANAHTAR_BEKLENEN = {"google-services.json", "GoogleService-Info.plist"}
IMZA_PAROLA = re.compile(r"\b(?:storePassword|keyPassword)\b\s*[=(]?\s*[\"']([^\"'$]+)[\"']")
OZELLIK_PAROLA = re.compile(r"(?i)^\s*[\w.-]*(?:passw(?:or)?d|parola|sifre)[\w.-]*\s*[=:]\s*([^\s$]\S*)")  # .properties, tırnaksız
SIR_ATAMA = re.compile(
    r"(?i)\b[\w.-]*(?:api[_-]?key|secret|token|passw(?:or)?d|parola|sifre|private[_-]?key)[\w.-]*[\"']?\s*[:=]\s*"
    r"([\"'])([A-Za-z0-9_\-+/=.]{16,})\1")
YER_TUTUCU = re.compile(r"(?i)example|ornek|örnek|xxxx|changeme|degistir|değiştir|placeholder|your[_-]|dummy")

# (Info.plist anahtarı, Swift/ObjC işareti, npm paketleri, pub paketleri). Liste Apple belgesinden bu oturumda
# doğrulanamadı (sayfa içeriği açılmadı); iOS sürümüyle değişir, eksik kalan anahtar olabilir.
IOS_IZIN = [
    ("NSCameraUsageDescription", r"\bAVCaptureDevice\b|\bAVCaptureSession\b",
     {"expo-camera", "react-native-vision-camera", "react-native-camera"}, {"camera", "mobile_scanner"}),
    ("NSMicrophoneUsageDescription", r"\bAVAudioRecorder\b|requestRecordPermission",
     {"react-native-audio-recorder-player"}, {"record"}),
    ("NSPhotoLibraryUsageDescription", r"\bPHPhotoLibrary\b",
     {"expo-media-library", "@react-native-camera-roll/camera-roll"}, {"photo_manager"}),
    ("NSLocationWhenInUseUsageDescription", r"\bCLLocationManager\b",
     {"expo-location", "react-native-geolocation-service", "@react-native-community/geolocation"},
     {"geolocator", "location"}),
    ("NSContactsUsageDescription", r"\bCNContactStore\b",
     {"expo-contacts", "react-native-contacts"}, {"contacts_service", "flutter_contacts"}),
    ("NSFaceIDUsageDescription", r"\bLAContext\b",
     {"expo-local-authentication", "react-native-biometrics"}, {"local_auth"}),
    ("NSBluetoothAlwaysUsageDescription", r"\bCBCentralManager\b|\bCBPeripheralManager\b",
     {"react-native-ble-plx", "react-native-ble-manager"}, {"flutter_blue_plus"}),
    ("NSMotionUsageDescription", r"\bCMMotionActivityManager\b|\bCMPedometer\b", set(), {"pedometer"}),
    ("NSSpeechRecognitionUsageDescription", r"\bSFSpeechRecognizer\b",
     {"@react-native-voice/voice"}, {"speech_to_text"}),
    ("NSUserTrackingUsageDescription", r"\bATTrackingManager\b",
     {"expo-tracking-transparency", "react-native-tracking-transparency"}, {"app_tracking_transparency"}),
]
BOS_ACIKLAMA = re.compile(r"(?i)^\s*(todo|tbd|test|xxx+|lorem.*|description|açıklama)?\s*$")

# Koruma düzeyi "dangerous" olan izinler. Liste Android sürümüyle değişir; tam liste ve düzeyler:
# https://developer.android.com/reference/android/Manifest.permission (bu oturumda tek tek doğrulanmadı).
TEHLIKELI = {
    "READ_CALENDAR", "WRITE_CALENDAR", "CAMERA", "READ_CONTACTS", "WRITE_CONTACTS", "GET_ACCOUNTS",
    "ACCESS_FINE_LOCATION", "ACCESS_COARSE_LOCATION", "ACCESS_BACKGROUND_LOCATION", "RECORD_AUDIO",
    "READ_PHONE_STATE", "READ_PHONE_NUMBERS", "CALL_PHONE", "ANSWER_PHONE_CALLS", "READ_CALL_LOG",
    "WRITE_CALL_LOG", "ADD_VOICEMAIL", "USE_SIP", "BODY_SENSORS", "ACTIVITY_RECOGNITION", "SEND_SMS",
    "RECEIVE_SMS", "READ_SMS", "RECEIVE_WAP_PUSH", "RECEIVE_MMS", "READ_EXTERNAL_STORAGE",
    "WRITE_EXTERNAL_STORAGE", "ACCESS_MEDIA_LOCATION", "READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
    "READ_MEDIA_AUDIO", "READ_MEDIA_VISUAL_USER_SELECTED", "BLUETOOTH_SCAN", "BLUETOOTH_CONNECT",
    "BLUETOOTH_ADVERTISE", "NEARBY_WIFI_DEVICES", "UWB_RANGING", "POST_NOTIFICATIONS",
}
IZIN_ETIKET = re.compile(r"<uses-permission(?:-sdk-23)?\b([^>]*)>")
IZIN_AD = re.compile(r"android:name\s*=\s*[\"']android\.permission\.(\w+)[\"']")
DOGRU = r"\s*=\s*[\"']true[\"']"  # XML özniteliği çift ya da tek tırnakla yazılabilir
GRADLE_HATA_AYIK = re.compile(r"[{}]|\b(?:isDebuggable|setDebuggable|debuggable)\b\s*[=(]?\s*true\b")
HEDEF = re.compile(r"\btargetSdk(?:Version)?[\"']?\s*[=:(]?\s*[\"']?(\d+)\b")
EXPO_JSON = ("app.json", "app.config.json")
EXPO_KOD = ("app.config.js", "app.config.ts")  # çalıştırılmaz; düz nesne değişmezi okunur
MOBIL_ISARET = {*EXPO_JSON, *EXPO_KOD, "pubspec.yaml", "AndroidManifest.xml", "Info.plist",
                "build.gradle", "build.gradle.kts"}

JS_DIZGI = r"\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*'"
JS_YORUM = re.compile(r"(%s|`(?:[^`\\]|\\.)*`)|//[^\n]*|/\*.*?\*/" % JS_DIZGI, re.S)
JS_AD = r"[A-Za-z_$][\w$]*"
JS_TIP = r"(?::\s*[\w.<>\[\]]+\s*)?"
JS_DISA = r"(?:\bexport\s+default|\bmodule\.exports\s*=)\s*"
JS_KOK = re.compile(JS_DISA + r"(?:(\([^()]*\)|%s)\s*%s=>\s*\(\s*)?(?=\{)" % (JS_AD, JS_TIP))
JS_KOK_BLOK = re.compile(JS_DISA + r"(?:function\b[^(]*\([^()]*\)\s*%s|(?:\([^()]*\)|%s)\s*%s=>\s*)\{" % (JS_TIP, JS_AD, JS_TIP))
JS_KOK_AD = re.compile(JS_DISA + r"(%s)\s*;?\s*$" % JS_AD, re.M)
JS_ANAHTAR = re.compile(r"(?:(%s)|(%s))\s*:" % (JS_AD, JS_DIZGI))
JS_BASIT = re.compile(r"(?P<d>%s|`(?:[^`\\$]|\\.)*`)|(?P<s>-?\d+(?:\.\d+)?)\b|(?P<k>true|false|null)\b" % JS_DIZGI)
JS_PARCA = re.compile(r"%s|`(?:[^`\\]|\\.)*`|[()\[\]{},]" % JS_DIZGI, re.S)
JS_EK = re.compile(r"\s*(?:(?:as|satisfies)\s+[\w.<>\[\]]+)?\s*")  # TS: `as const`, `satisfies ExpoConfig`


class _Hesap:
    """Değişmez olmayan JS değeri (process.env, değişken, çağrı, şablon): denetlenmez, adı BİLGİ satırına yazılır."""
    def __repr__(self):
        return "<hesaplanan>"


HESAP = _Hesap()


class Nesne(dict):
    """JS nesne değişmezi. yayilim: içinde `...x` var; o alanlar bu nesnede görünmez."""
    yayilim = False


def dosya_listesi(kok, tum):
    """(göreli yollar, 'git' | 'disk'). Git deposunda yalnız izlenen dosyalar: soru 'depoya ne girmiş'."""
    if not tum:
        try:
            c = subprocess.run(["git", "-C", kok, "ls-files", "-z"], capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            c = None  # git yok ya da yanıt vermiyor: diske düş, çıktıda 'disk' yazar
        if c is not None and c.returncode == 0:
            ham = [p for p in c.stdout.decode("utf-8", "surrogateescape").split("\0") if p]
            return [p for p in ham if os.path.isfile(os.path.join(kok, p)) and not atlanir(p)], "git"
    liste = []
    for dizin, altlar, adlar in os.walk(kok):
        altlar[:] = sorted(a for a in altlar if a not in ATLA_DIZIN)
        liste += [os.path.relpath(os.path.join(dizin, a), kok) for a in sorted(adlar)]
    return liste, "disk"


def atlanir(goreli):
    return any(p in ATLA_DIZIN for p in goreli.replace("\\", "/").split("/")[:-1])


def oku(yol):
    """Metin ise içeriği, değilse (ikili, çok büyük, okunamıyor) None."""
    try:
        if os.path.getsize(yol) > EN_BUYUK:
            return None
        with open(yol, "rb") as f:
            ham = f.read()
    except OSError:
        return None
    if b"\0" in ham:
        return None
    return ham.decode("utf-8-sig", "replace")  # BOM'lu app.json JSON olarak okunabilsin


def satir_no(metin, konum):
    return metin.count("\n", 0, konum) + 1


def satir_bul(metin, desen):
    m = re.search(desen, metin)
    return satir_no(metin, m.start()) if m else 1


def xml_yorumsuz(metin):
    """XML yorumlarını satır sayısını bozmadan siler: yoruma alınmış izin bulgu değildir."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), metin, flags=re.S)


def sir_tara(goreli, metin):
    ad = os.path.basename(goreli)
    for no, satir in enumerate(metin.split("\n"), 1):
        turler = [t for t, k in SIR_KALIP if k.search(satir)
                  and not (t == "Google API anahtarı" and ad in GOOGLE_ANAHTAR_BEKLENEN)]
        m = IMZA_PAROLA.search(satir)
        if m and m.group(1) != "android" and not YER_TUTUCU.search(m.group(1)):  # 'android': herkese açık debug anahtarı
            turler.append("imza parolası (düz yazı)")
        m = OZELLIK_PAROLA.match(satir) if ad.endswith(".properties") else None
        if m and not YER_TUTUCU.search(m.group(1)):
            turler.append("parola (düz yazı)")
        m = SIR_ATAMA.search(satir)
        if m and not turler and not YER_TUTUCU.search(m.group(2)) \
                and re.search(r"\d", m.group(2)) and re.search(r"[A-Za-z]", m.group(2)):
            turler.append("anahtar/parola ataması")
        for t in turler:
            yield Bulgu(goreli, no, "SIR", f"{t}: depodan çıkar, anahtarı yenile (geçmişte kalır)")


def bool_kaynaklari(kok, liste):
    """{ad: [(goreli, 'true' | 'false')]} — yayın kaynak kümelerindeki `res/values*/` <bool> tanımları."""
    bulunan = {}
    for goreli in liste:
        yol = "/" + goreli.replace("\\", "/")
        if re.search(r"/res/values[^/]*/[^/]+\.xml$", yol) and not re.search(r"/(debug|androidTest|test)/", yol):
            for m in re.finditer(r"<bool\s+name\s*=\s*[\"'](\w+)[\"']\s*>\s*(true|false)\s*</bool>",
                                 xml_yorumsuz(oku(os.path.join(kok, goreli)) or "")):
                bulunan.setdefault(m.group(1), []).append((goreli, m.group(2)))
    return bulunan


def manifest_tara(goreli, metin, ek_izin, mantiksal=None):
    temiz = xml_yorumsuz(metin)
    for m in IZIN_ETIKET.finditer(temiz):
        ad = IZIN_AD.search(m.group(1))
        if ad and ad.group(1) in TEHLIKELI | ek_izin and not re.search(r"tools:node\s*=\s*[\"']remove[\"']", m.group(1)):
            yield Bulgu(goreli, satir_no(temiz, m.start()), "IZIN",
                        f"çalışma zamanı izni {ad.group(1)}: istek akışı, ret durumu ve mağaza beyanı gerekir; gerekçeyi yaz")
    for m in re.finditer(r"android:debuggable" + DOGRU, temiz):
        yield Bulgu(goreli, satir_no(temiz, m.start()), "HATA_AYIK",
                    "android:debuggable=\"true\": yayın yapısında hata ayıklayıcı bağlanır; özniteliği sil, yapı türü belirlesin")
    for m in re.finditer(r"android:usesCleartextTraffic" + DOGRU, temiz):
        yield Bulgu(goreli, satir_no(temiz, m.start()), "ACIK_HTTP",
                    "usesCleartextTraffic=\"true\": bütün alan adlarına şifresiz HTTP açık; yalnız gereken alan adına network_security_config ile izin ver")
    for m in re.finditer(r"android:usesCleartextTraffic\s*=\s*[\"']\$\{", temiz):
        yield Bulgu(goreli, satir_no(temiz, m.start()), "ACIK_HTTP",
                    "usesCleartextTraffic yapı yer tutucusundan geliyor: yayın yapısında hangi değeri aldığını Gradle'da doğrula "
                    "(varsayılan adres http:// ise açık kalır); false ise gerekçeyi yaz")
    for m in re.finditer(r"android:usesCleartextTraffic\s*=\s*[\"']@[\w.*:]*bool/(\w+)[\"']", temiz):
        tanimlar = (mantiksal or {}).get(m.group(1), [])
        acik = [g for g, d in tanimlar if d == "true"]
        if acik:
            yield Bulgu(goreli, satir_no(temiz, m.start()), "ACIK_HTTP",
                        f"usesCleartextTraffic=@bool/{m.group(1)}, {acik[0]} içinde true: bütün alan adlarına şifresiz HTTP açık; "
                        "false yap ya da yalnız gereken alan adına network_security_config ile izin ver")
        elif not tanimlar:
            yield Bulgu(goreli, satir_no(temiz, m.start()), "ACIK_HTTP",
                        f"usesCleartextTraffic=@bool/{m.group(1)} çözülemedi (res/values*/ altında true/false tanımı yok): "
                        "yayın yapısında hangi değeri aldığını doğrula; false ise gerekçeyi yaz")


def ag_guvenlik_tara(goreli, metin):
    temiz = xml_yorumsuz(metin)
    for m in re.finditer(r"<base-config[^>]*cleartextTrafficPermitted" + DOGRU, temiz):
        yield Bulgu(goreli, satir_no(temiz, m.start()), "ACIK_HTTP",
                    "base-config cleartextTrafficPermitted=\"true\": şifresiz HTTP her alan adına açık; domain-config ile daralt")


def gradle_tara(goreli, metin):
    """debuggable true / isDebuggable = true; başlığında `debug` geçen bloğun içi sayılmaz (blok bağlamı kabaca izlenir)."""
    temiz = re.sub(r"/\*.*?\*/|(?<!:)//[^\n]*", lambda m: "\n" * m.group(0).count("\n"), metin, flags=re.S)
    yigin, son = [], 0  # yigin: açık blokların her biri debug bloğu mu
    for m in GRADLE_HATA_AYIK.finditer(temiz):
        if m.group(0) == "{":
            baslik = temiz[son:m.start()].rstrip().rsplit("\n", 1)[-1]
            yigin.append(bool(re.search(r"(?i)\bdebug\b", baslik)))
            son = m.end()
        elif m.group(0) == "}":
            yigin[-1:] = []
            son = m.end()
        elif not any(yigin):
            yield Bulgu(goreli, satir_no(temiz, m.start()), "HATA_AYIK",
                        "debuggable true, debug bloğu dışında: yayın yapısında hata ayıklayıcı bağlanır, mağaza reddeder; "
                        "satırı sil (yayın dışı bir yapı türüyse `// mobil-kabul: <neden>`)")


def js_dizgi(ham):
    return re.sub(r"\\(.)", r"\1", ham[1:-1])


def js_ifade_sonu(m, i):
    """i'den başlayan ifadenin bittiği üst düzey `,` `}` `]` `)` konumu (dizgi ve iç içe ayraç atlanır)."""
    derinlik = 0
    for e in JS_PARCA.finditer(m, i):
        c = e.group(0)
        if c in ("(", "[", "{"):
            derinlik += 1
        elif c in (")", "]", "}"):
            if not derinlik:
                return e.start()
            derinlik -= 1
        elif c == "," and not derinlik:
            return e.start()
    return len(m)


def js_deger(m, i):
    """(değer, sonraki konum). Nesne, dizi, dizgi, sayı, true/false/null değişmezdir; gerisi HESAP."""
    i = re.compile(r"\s*").match(m, i).end()
    if m.startswith("{", i):
        v, i = js_nesne(m, i + 1)
    elif m.startswith("[", i):
        v, i = js_dizi(m, i + 1)
    else:
        e = JS_BASIT.match(m, i)
        if e is None:
            return HESAP, js_ifade_sonu(m, i)
        i = e.end()
        if e.group("d"):
            v = js_dizgi(e.group("d"))
        elif e.group("s"):
            v = float(e.group("s")) if "." in e.group("s") else int(e.group("s"))
        else:
            v = {"true": True, "false": False, "null": None}[e.group("k")]
    i = JS_EK.match(m, i).end()
    son = js_ifade_sonu(m, i)
    if son == i:
        return v, i
    if isinstance(v, list):  # `[…].filter(Boolean)`, `[…].concat(x)`: yazılı öğeler yine denetlenir, sonuç hesaplanandır
        return v + [HESAP], son
    return HESAP, son  # değişmezin ardında işleç var (`"1." + x`): hesaplanan


def js_nesne(m, i):
    n = Nesne()
    while i < len(m):
        if m[i].isspace() or m[i] in ",)]":
            i += 1
        elif m[i] == "}":
            return n, i + 1
        elif m.startswith("...", i):
            n.yayilim = True
            i = js_ifade_sonu(m, i + 3)
        else:
            e = JS_ANAHTAR.match(m, i)
            if e:
                n[e.group(1) or js_dizgi(e.group(2))], i = js_deger(m, e.end())
            else:  # kısaltma (`version,`) hesaplanandır; yöntem ve hesaplanan anahtar atlanır
                k = re.compile(r"(%s)\s*(?=[,}])" % JS_AD).match(m, i)
                if k:
                    n[k.group(1)] = HESAP
                i = max(js_ifade_sonu(m, i), i + 1)
    return n, i


def js_dizi(m, i):
    d = []
    while i < len(m):
        if m[i].isspace() or m[i] in ",)}":
            i += 1
        elif m[i] == "]":
            return d, i + 1
        elif m.startswith("...", i):
            d.append(HESAP)
            i = js_ifade_sonu(m, i + 3)
        else:
            v, i = js_deger(m, i)
            d.append(v)
    return d, i


def js_maske(metin, dizgi=False):
    """Yorumları (dizgi=True ise dizgi ve şablon içeriklerini de) boşlukla değiştirir; satır ve konum kaymaz."""
    def bos(parca):
        return re.sub(r"[^\n]", " ", parca)

    def degistir(e):
        d = e.group(1)
        if d is None:
            return bos(e.group(0))
        return d[0] + bos(d[1:-1]) + d[-1] if dizgi else d
    return JS_YORUM.sub(degistir, metin)


def js_blok_donusu(maske):
    """Blok gövdeli işlevin tek ve koşulsuz `return {`ındaki `{` konumu; yoksa None (birden çok ya da koşullu return)."""
    e = JS_KOK_BLOK.search(maske)
    if not e:
        return None
    govde = maske[e.end():js_ifade_sonu(maske, e.end())]
    donus = list(re.finditer(r"\breturn\b", govde))
    if len(donus) != 1:
        return None
    once = govde[:donus[0].start()]
    if sum(once.count(c) for c in "([{") != sum(once.count(c) for c in ")]}") or re.search(r"(?:\)|\belse)\s*$", once):
        return None  # iç blokta ya da `if (x) return …`: koşullu
    n = re.compile(r"\s*\(?\s*(?=\{)").match(govde, donus[0].end())
    return e.end() + n.end() if n else None


def js_kok(metin):
    """app.config.js/.ts'in dışa aktardığı nesne değişmezi: (Nesne | None, işlev biçimi mi). Kod çalıştırılmaz.
    Dışa aktarım, dizgi içerikleri ve yorumlar boşluklanmış kopyada aranır; değerler dizgileri duran metinden okunur."""
    m, maske = js_maske(metin), js_maske(metin, True)
    e = JS_KOK.search(maske)
    if e:
        return js_nesne(m, e.end() + 1)[0], bool(e.group(1))
    bas = js_blok_donusu(maske)
    if bas is not None:
        return js_nesne(m, bas + 1)[0], True
    ad = JS_KOK_AD.search(maske)
    e = ad and re.search(r"\b(?:const|let|var)\s+%s\s*%s=\s*(?=\{)" % (re.escape(ad.group(1)), JS_TIP), maske)
    if not e:
        return None, False
    return js_nesne(m, e.end() + 1)[0], False


def birlestir(taban, ust):
    """İşlev biçiminde `...config` yayan nesnenin eksik alanı app.json'dan gelir; yaymayan nesne tabanı tümüyle değiştirir."""
    if not isinstance(ust, Nesne):
        return ust
    taban = taban if isinstance(taban, dict) else {}
    sonuc = Nesne(taban if ust.yayilim else {})
    for a, d in ust.items():
        sonuc[a] = birlestir(taban.get(a), d)
    return sonuc


def yayilim_var(veri):
    if isinstance(veri, dict):
        return getattr(veri, "yayilim", False) or any(yayilim_var(d) for d in veri.values())
    return isinstance(veri, list) and any(yayilim_var(d) for d in veri)


def json_oku(metin):
    try:
        veri = json.loads(metin)
    except ValueError:
        return None  # çağıran BICIM bulgusu yazar: okunamayan yapılandırma "0 bulgu" sayılmaz
    return veri if isinstance(veri, dict) else None


def expo_yapilandirmalari(kok, liste):
    """Expo yapılandırmaları: [{"c": sözlük, "dosyalar": [(goreli, metin)], "atlanan": set, "bilgi": [], "yok": [goreli],
    "bozuk": [JSON olarak okunamayan goreli]}].
    dosyalar[0] esas alınan dosyadır; aynı klasörde app.config.js/.ts varsa app.json ayrı yapılandırma sayılmaz."""
    cikti, hepsi = [], set(liste)
    for goreli in liste:
        ad, dizin = os.path.basename(goreli), os.path.dirname(goreli)
        if ad not in EXPO_JSON + EXPO_KOD or (ad == "app.json" and any(os.path.join(dizin, k) in hepsi for k in EXPO_KOD)):
            continue
        metin = oku(os.path.join(kok, goreli))
        if metin is None:
            continue
        y = {"c": {}, "dosyalar": [(goreli, metin)], "atlanan": set(), "bilgi": [], "yok": [], "bozuk": []}
        if ad in EXPO_JSON:
            veri = json_oku(metin)
            if veri is None:
                y["bozuk"].append(goreli)
            else:
                y["c"] = sozluk(veri.get("expo", veri))
            cikti.append(y)
            continue
        taban_yol = os.path.join(dizin, "app.json")
        taban_metin = oku(os.path.join(kok, taban_yol)) if taban_yol in hepsi else None
        taban = json_oku(taban_metin) if taban_metin is not None else None
        nesne, islev = js_kok(metin)
        if taban_metin is not None and taban is None and (nesne is None or islev):  # nesne dışa aktarımı app.json'u almaz
            y["bozuk"].append(taban_yol)
        if nesne is None:
            y["bilgi"].append(f"{goreli}: dışa aktarılan düz nesne değişmezi bulunamadı (birden çok ya da koşullu return, hesaplanan yapı): "
                              "denetlenemedi" + ("; app.json tek başına denetlendi, app.config onu değiştirebilir" if taban else ""))
            if taban:
                y["c"], y["dosyalar"] = sozluk(taban.get("expo", taban)), [(taban_yol, taban_metin)]
            cikti.append(y)
            continue
        if nesne.get("expo") is HESAP:
            y["atlanan"].add("expo")
        c = sozluk(nesne.get("expo", nesne))
        if taban and islev:
            c = birlestir(sozluk(taban.get("expo", taban)), c)
            y["dosyalar"].append((taban_yol, taban_metin))
            y["bilgi"].append(f"{goreli} esas alındı (Expo'da app.config kazanır); app.json yalnız `...` ile yayılan alanlar için okundu")
        else:
            if taban_metin is not None:
                y["yok"].append(taban_yol)
                y["bilgi"].append(f"{goreli} esas alındı (Expo'da app.config kazanır); nesne dışa aktarımı app.json'u almaz: app.json okunmadı")
            if not islev and yayilim_var(c):
                y["bilgi"].append(f"{goreli}: `...` ile yayılan nesne okunmadı; ondan gelen alanlar denetlenmedi")
        y["c"] = c
        cikti.append(y)
    return cikti


def al(c, yol, atlanan):
    """Noktalı yoldaki değer; yol üstünde hesaplanan değer varsa adını atlanan'a yazar ve None döner."""
    d = c
    for parca in yol.split("."):
        d = d.get(parca) if isinstance(d, dict) else None
        if d is HESAP:
            atlanan.add(yol)
            return None
    return d


def yer(y, desen):
    """(dosya, satır): desenin geçtiği ilk yapılandırma dosyası; yoksa esas dosyanın ilk satırı. Yorumlarda aranmaz."""
    for goreli, metin in y["dosyalar"]:
        if os.path.basename(goreli) in EXPO_KOD:
            metin = js_maske(metin)
        m = re.search(desen, metin)
        if m:
            return goreli, satir_no(metin, m.start())
    return y["dosyalar"][0][0], 1


def anahtar_deseni(ad):
    return r"[\"']?\b%s[\"']?\s*:" % re.escape(ad)


def dizgi_deseni(deger):
    return r"[\"'`]%s[\"'`]" % re.escape(deger)


def sozluk(deger):
    return deger if isinstance(deger, dict) else {}


def deger_iceriyor(veri, anahtar, aranan):
    if isinstance(veri, dict):
        return any((a == anahtar and d is aranan) or deger_iceriyor(d, anahtar, aranan) for a, d in veri.items())
    return isinstance(veri, list) and any(deger_iceriyor(d, anahtar, aranan) for d in veri)


def expo_tara(y, ek_izin, android_yerel, ios_yerel):
    """Yönetimli Expo projesi: yerel dosyası olmayan platformun izin ve ağ ayarı yalnız Expo yapılandırmasındadır."""
    c, atlanan = y["c"], y["atlanan"]
    if not android_yerel:
        izinler = al(c, "android.permissions", atlanan)
        for izin in izinler if isinstance(izinler, list) else []:
            if izin is HESAP:
                atlanan.add("android.permissions (hesaplanan öğe)")
            ad = izin.rsplit(".", 1)[-1] if isinstance(izin, str) else None
            if ad in TEHLIKELI | ek_izin:
                yield Bulgu(*yer(y, dizgi_deseni(izin)), "IZIN",
                            f"çalışma zamanı izni {ad}: istek akışı, ret durumu ve mağaza beyanı gerekir; gerekçeyi yaz")
        if deger_iceriyor(c, "usesCleartextTraffic", True):
            yield Bulgu(*yer(y, anahtar_deseni("usesCleartextTraffic")), "ACIK_HTTP",
                        "usesCleartextTraffic: true — bütün alan adlarına şifresiz HTTP açık; kapat ya da yalnız gereken alan adına izin ver")
        elif deger_iceriyor(c, "usesCleartextTraffic", HESAP):
            atlanan.add("usesCleartextTraffic")
    if not ios_yerel:
        for anahtar, deger in sozluk(al(c, "ios.infoPlist", atlanan)).items():
            if not anahtar.endswith("UsageDescription"):
                continue
            if deger is HESAP:
                atlanan.add("ios.infoPlist." + anahtar)
            elif isinstance(deger, str) and BOS_ACIKLAMA.match(deger):
                yield Bulgu(*yer(y, anahtar_deseni(anahtar)), "PLIST",
                            f"{anahtar} boş ya da yer tutucu: kullanıcıya neden istendiğini anlatan cümle yaz")


def plist_oku(yol):
    try:
        with open(yol, "rb") as f:
            veri = plistlib.load(f)
    except (plistlib.InvalidFileException, ExpatError, ValueError, OSError):  # bozuk plist: çağıran PLIST bulgusu yazar
        return None
    return veri if isinstance(veri, dict) else None


def ios_isaretleri(kok, liste):
    """{plist anahtarı: (dosya, satır, işaret)} — korumalı kaynağın kullanıldığına dair ilk kanıt."""
    bulunan = {}

    def ekle(anahtar, goreli, no, isaret):
        bulunan.setdefault(anahtar, (goreli, no, isaret))

    for goreli in liste:
        ad = os.path.basename(goreli)
        if goreli.endswith((".swift", ".m", ".mm")):
            metin = oku(os.path.join(kok, goreli)) or ""
            for anahtar, desen, _, _ in IOS_IZIN:
                m = re.search(desen, metin)
                if m:
                    ekle(anahtar, goreli, satir_no(metin, m.start()), m.group(0))
        elif ad == "package.json":
            metin = oku(os.path.join(kok, goreli)) or ""
            try:
                veri = json.loads(metin)
            except ValueError:
                continue  # bozuk package.json bu betiğin konusu değil; paket yöneticisi zaten durur
            paketler = set(veri.get("dependencies") or {}) if isinstance(veri, dict) else set()
            for anahtar, _, npm, _ in IOS_IZIN:
                for p in sorted(npm & paketler):
                    ekle(anahtar, goreli, satir_bul(metin, re.escape('"%s"' % p)), p)
        elif ad == "pubspec.yaml":
            metin = oku(os.path.join(kok, goreli)) or ""
            for anahtar, _, _, pub in IOS_IZIN:
                for p in sorted(pub):
                    m = re.search(r"(?m)^  %s:" % re.escape(p), metin)
                    if m:
                        ekle(anahtar, goreli, satir_no(metin, m.start()), p)
    return bulunan


def plist_tara(kok, liste):
    """Info.plist kullanım açıklamaları + sürüm alanları. Dönen: (bulgular, {goreli: dict})."""
    bulgular, okunan = [], {}
    adaylar = sorted((g for g in liste if os.path.basename(g) == "Info.plist" and "Tests" not in g),
                     key=lambda g: (g.count("/"), g))
    for goreli in adaylar:
        veri = plist_oku(os.path.join(kok, goreli))
        if veri is None:
            bulgular.append(Bulgu(goreli, 1, "PLIST", "Info.plist okunamadı (bozuk biçim)"))
            continue
        okunan[goreli] = veri
        metin = oku(os.path.join(kok, goreli)) or ""
        for anahtar, deger in veri.items():
            if anahtar.endswith("UsageDescription") and isinstance(deger, str) and BOS_ACIKLAMA.match(deger):
                bulgular.append(Bulgu(goreli, satir_bul(metin, re.escape(anahtar)), "PLIST",
                                      f"{anahtar} boş ya da yer tutucu: kullanıcıya neden istendiğini anlatan cümle yaz"))
    if okunan:
        ana = next(iter(okunan))
        tum_anahtarlar = set().union(*okunan.values())
        for anahtar, (dosya, no, isaret) in sorted(ios_isaretleri(kok, liste).items()):
            if anahtar not in tum_anahtarlar:
                bulgular.append(Bulgu(ana, 1, "PLIST",
                                      f"{anahtar} yok ama {isaret} kullanılıyor ({dosya}:{no}): izin istenince uygulama kapanır"))
    return bulgular, okunan


def surum_kaynaklari(kok, liste, plistler, expo=()):
    """{'sürüm adı' | 'Android yapı numarası' | 'iOS yapı numarası': [(goreli, satır, değer)]}"""
    g = collections.defaultdict(list)
    uzak = any(os.path.basename(p) == "eas.json"
               and re.search(r"\"appVersionSource\"\s*:\s*\"remote\"", oku(os.path.join(kok, p)) or "")
               for p in liste)  # EAS uzak sürüm kaynağında app.json'daki yapı numaraları yok sayılır
    esas = {y["dosyalar"][0][0]: y for y in expo}
    for goreli in liste:
        ad = os.path.basename(goreli)
        yol = os.path.join(kok, goreli)
        if goreli in esas:
            y = esas[goreli]
            surum = al(y["c"], "version", y["atlanan"])
            if isinstance(surum, str):
                g["sürüm adı"].append(yer(y, anahtar_deseni("version")) + (surum,))
            elif isinstance(surum, list):  # `[…].join(".")`: hesaplanan
                y["atlanan"].add("version")
            for alan, grup in (() if uzak else (("android.versionCode", "Android yapı numarası"),
                                                ("ios.buildNumber", "iOS yapı numarası"))):
                deger = al(y["c"], alan, y["atlanan"])
                if isinstance(deger, list):
                    y["atlanan"].add(alan)
                elif deger is not None:
                    g[grup].append(yer(y, anahtar_deseni(alan.split(".")[1])) + (str(deger),))
        elif ad == "pubspec.yaml":
            metin = oku(yol) or ""
            m = re.search(r"(?m)^version:\s*[\"']?([^\s#+\"']+)(?:\+(\d+))?", metin)
            if m:
                no = satir_no(metin, m.start())
                g["sürüm adı"].append((goreli, no, m.group(1)))
                if m.group(2):
                    g["Android yapı numarası"].append((goreli, no, m.group(2)))
                    g["iOS yapı numarası"].append((goreli, no, m.group(2)))
        elif ad in ("build.gradle", "build.gradle.kts"):
            metin = oku(yol) or ""
            for m in re.finditer(r"\bversionName\s*=?\s*[\"']([^\"'$]+)[\"']", metin):
                g["sürüm adı"].append((goreli, satir_no(metin, m.start()), m.group(1)))
            for m in re.finditer(r"(?m)\bversionCode\s*=?\s*(\d+)\s*(?://.*|/\*.*?\*/\s*)?$", metin):
                g["Android yapı numarası"].append((goreli, satir_no(metin, m.start()), m.group(1)))
        elif ad == "project.pbxproj":
            metin = oku(yol) or ""
            for alan, grup in (("MARKETING_VERSION", "sürüm adı"), ("CURRENT_PROJECT_VERSION", "iOS yapı numarası")):
                gorulen = set()
                for m in re.finditer(r"\b%s = \"?([\w.]+)\"?;" % alan, metin):
                    if m.group(1) not in gorulen:
                        gorulen.add(m.group(1))
                        g[grup].append((goreli, satir_no(metin, m.start()), m.group(1)))
    for goreli, veri in plistler.items():
        metin = oku(os.path.join(kok, goreli)) or ""
        for alan, grup in (("CFBundleShortVersionString", "sürüm adı"), ("CFBundleVersion", "iOS yapı numarası")):
            deger = veri.get(alan)
            if isinstance(deger, str) and "$(" not in deger and "${" not in deger:  # değişken: pbxproj'tan gelir
                g[grup].append((goreli, satir_bul(metin, alan), deger))
    return g


def hedef_api(kok, liste):
    for goreli in liste:
        ad = os.path.basename(goreli)
        if ad.endswith((".gradle", ".gradle.kts", ".versions.toml")) or ad in (
                "gradle.properties", "AndroidManifest.xml") + EXPO_JSON + EXPO_KOD:
            metin = oku(os.path.join(kok, goreli)) or ""
            for m in HEDEF.finditer(metin):
                yield goreli, satir_no(metin, m.start()), int(m.group(1))


def kabul_edildi(kok, b, onbellek):
    if b.yol not in onbellek:
        onbellek[b.yol] = (oku(os.path.join(kok, b.yol)) or "").split("\n")
    satirlar = onbellek[b.yol]
    if b.yol.endswith(".json"):
        return False
    def kabul(n, yalniz_yorum):  # üst satır tümüyle yorumsa alt satır içindir; kod sonundaki yorum yalnız kendi satırı için
        return 0 < n <= len(satirlar) and bool(KABUL.search(satirlar[n - 1])) \
            and (not yalniz_yorum or bool(YORUM_SATIRI.match(satirlar[n - 1])))
    return kabul(b.satir, False) or kabul(b.satir - 1, True)


def tara(kok, liste, asgari_hedef=None, ek_izin=frozenset()):
    """(bulgular, kabul edilenler, bilgi satırları)."""
    bulgular, bilgi = [], []
    adlar = {os.path.basename(g) for g in liste}
    android_yerel, ios_yerel = "AndroidManifest.xml" in adlar, "Info.plist" in adlar
    expo = expo_yapilandirmalari(kok, liste)
    mantiksal = bool_kaynaklari(kok, liste) if android_yerel else {}
    if adlar & set(EXPO_JSON + EXPO_KOD) and not (android_yerel or ios_yerel):
        bilgi.append("yerel proje yok: manifest/plist denetimi yapılmadı (`expo prebuild` sonrası yeniden çalıştır)")
    for goreli in liste:
        ad = os.path.basename(goreli)
        if ad.lower().endswith(IMZA_UZANTI) or ad in IMZA_AD:
            if ad not in IMZA_HARIC:
                bulgular.append(Bulgu(goreli, 1, "IMZA",
                                      "imzalama dosyası depoda: depodan ve geçmişten çıkar, sır deposuna taşı; sızdıysa yenile"))
            continue
        if ad in KILIT_DOSYA:
            continue
        metin = oku(os.path.join(kok, goreli))
        if metin is None:
            continue
        bulgular += sir_tara(goreli, metin)
        yol = "/" + goreli.replace("\\", "/")
        if ad == "AndroidManifest.xml" and not re.search(r"/(debug|androidTest|test)/", yol):
            bulgular += manifest_tara(goreli, metin, ek_izin, mantiksal)
        elif ad.endswith(".xml") and "/res/xml/" in yol and "<network-security-config" in metin:
            bulgular += ag_guvenlik_tara(goreli, metin)
        elif ad.endswith((".gradle", ".gradle.kts")):
            bulgular += gradle_tara(goreli, metin)
    plist_bulgu, plistler = plist_tara(kok, liste)
    bulgular += plist_bulgu
    for y in expo:
        bulgular += expo_tara(y, ek_izin, android_yerel, ios_yerel)
        bulgular += [Bulgu(g, 1, "BICIM", "JSON okunamadı (boş, yarım, nesne değil; yorum ya da sonda virgül içeriyor olabilir): izin, sürüm ve açık HTTP denetlenemedi")
                     for g in y["bozuk"]]
    for grup, kaynaklar in sorted(surum_kaynaklari(kok, liste, plistler, expo).items()):
        bilgi.append("%s: %s" % (grup, " · ".join("%s=%s" % (g, d) for g, _, d in kaynaklar)))
        if len({d for _, _, d in kaynaklar}) > 1:
            g0, no0, _ = kaynaklar[0]
            bulgular.append(Bulgu(g0, no0, "SURUM", "%s tutarsız: %s" % (
                grup, " · ".join("%s:%d=%s" % k for k in kaynaklar))))
    for y in expo:
        bilgi += y["bilgi"]
        if y["atlanan"]:
            bilgi.append("%s: hesaplanan değer, denetlenemedi: %s (process.env, değişken ya da çağrı; çözülmüş değeri elle doğrula)"
                         % (y["dosyalar"][0][0], ", ".join(sorted(y["atlanan"]))))
    okunmayan = {g for y in expo for g in y["yok"]}
    hedefler = list(hedef_api(kok, [g for g in liste if g not in okunmayan]))
    for goreli, no, deger in hedefler:
        if asgari_hedef is None:
            bilgi.append(f"targetSdk={deger} ({goreli}:{no}); eşik verilmedi: --asgari-hedef-api <mağazanın güncel sayısı>")
        elif deger < asgari_hedef:
            bulgular.append(Bulgu(goreli, no, "HEDEF", f"targetSdk {deger} < istenen {asgari_hedef}: mağaza yeni sürümü kabul etmez"))
    if not hedefler and any(os.path.basename(g) == "AndroidManifest.xml" for g in liste):
        bilgi.append("targetSdk dosyalarda sayı olarak bulunamadı (çatı varsayılanı olabilir): derlenmiş çıktıdan oku")
    onbellek, kalan, kabul = {}, [], []
    for b in sorted(set(bulgular)):
        (kabul if kabul_edildi(kok, b, onbellek) else kalan).append(b)
    return kalan, kabul, bilgi


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mobil proje denetleyicisi (yalnız okur, hiçbir şeyi değiştirmez).")
    ap.add_argument("yol")
    ap.add_argument("--asgari-hedef-api", type=int, metavar="N",
                    help="mağazanın istediği en düşük targetSdk; resmî sayfadan okuyup ver")
    ap.add_argument("--ek-izin", action="append", default=[], metavar="AD",
                    help="tehlikeli sayılacak ek Android izni (android.permission. öneki olmadan); yinelenebilir")
    ap.add_argument("--kabul-izin", action="append", default=[], metavar="AD=NEDEN",
                    help="app.json'daki (yorum yazılamayan) gerekli izni gerekçesiyle kabul et; yinelenebilir")
    ap.add_argument("--tum-dosyalar", action="store_true", help="git'te izlenmeyen dosyalara da bak")
    a = ap.parse_args(argv)
    kabul_izin = {}
    for girdi in a.kabul_izin:
        ad, _, neden = girdi.partition("=")
        if not ad.strip() or not neden.strip():
            print(f"--kabul-izin AD=NEDEN ister, gerekçe boş olamaz: {girdi}", file=sys.stderr)
            return 2
        kabul_izin[ad.strip()] = neden.strip()
    if os.path.isfile(a.yol):
        kok, liste, kaynak = os.path.dirname(os.path.abspath(a.yol)), [os.path.basename(a.yol)], "tek dosya"
    elif os.path.isdir(a.yol):
        kok = a.yol
        liste, kaynak = dosya_listesi(kok, a.tum_dosyalar)
        if not any(os.path.basename(g) in MOBIL_ISARET for g in liste):
            print(f"mobil proje dosyası bulunamadı ({kaynak}, {len(liste)} dosya): {a.yol}"
                  + (" — izlenmeyen dosyalar için --tum-dosyalar" if kaynak == "git" else ""), file=sys.stderr)
            return 2
    else:
        print(f"okunamadı: {a.yol}", file=sys.stderr)
        return 2
    kalan, kabul, bilgi = tara(kok, liste, a.asgari_hedef_api, frozenset(a.ek_izin))
    # JSON'a yorum yazılamaz: app.json'daki gerekli izin komut satırından gerekçeyle kabul edilir.
    json_kabul = [b for b in kalan if b.kod == "IZIN" and b.yol.endswith(".json")
                  and any(f" {ad}:" in b.mesaj for ad in kabul_izin)]
    kalan = [b for b in kalan if b not in json_kabul]
    kabul = list(kabul) + json_kabul
    for b in kalan:
        print(f"{b.yol}:{b.satir}: {b.kod} {b.mesaj}")
    for satir in bilgi:
        print("BİLGİ " + satir)
    print(f"{len(liste)} dosya ({kaynak}) · {len(kalan)} bulgu · {len(kabul)} gerekçeyle kabul edildi")
    return 1 if kalan else 0


if __name__ == "__main__":
    sys.exit(main())
