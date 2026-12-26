#!/usr/bin/env python3
"""Bir otomasyonu (klasör ya da tek dosya) metin olarak okur, insansız çalışmada can yakan eksikleri bildirir.

  python3 otomasyon_denetle.py <klasör|dosya>...   # çıkış: 0 temiz ya da yalnız uyarı · 1 hata var · 2 okunamadı
  python3 otomasyon_denetle.py --siki <yol>        # uyarı da 1 döndürür

Tanıdığı dosyalar: kabuk betiği (.sh/.bash/.zsh ya da sh shebang'i), python (.py), launchd .plist,
crontab (adı crontab* ya da .cron/.crontab; cron.d/ altındaki her dosya), GitHub Actions yaml'ı.
Crontab'da komut `AD=değer` ve `cd /mutlak/yol &&` öneklerinden sonraki ilk sözcüktür. Dosya cron.d/
altındaysa ya da etc/crontab ise sistem biçimi sayılır: zamanlamadan sonraki sözcük kullanıcı adıdır. Klasör tek otomasyon sayılır:
kilit, zaman aşımı, log, nabız ve kuru çalıştırma klasördeki betiklerin herhangi birinde varsa yeter.
test_*.py ve gizli klasörler atlanır.

HATA  SIR gömülü anahtar · YUT yutulan hata (|| true, except: pass, continue-on-error) ·
      SET set -euo pipefail eksik · ZAMAN zaman aşımı yok · YOL cron/launchd'de mutlak olmayan yol · BICIM bozuk plist
UYARI KILIT tek örnek güvencesi yok · LOG log yok · NABIZ nabız/bildirim yok · KURU kuru çalıştırma yok ·
      ZAMAN/KILIT (Actions: timeout-minutes, concurrency)

Bilerek bırakılan satır aynı satırda gerekçeyle işaretlenir:  ... || true  # denetim-yoksay: <neden>
Kalıp eşlemesidir, kanıt değil: temiz çıkması otomasyonun doğru çalıştığını göstermez.
"""
import argparse, collections, os, plistlib, re, sys

Bulgu = collections.namedtuple("Bulgu", "yol satir duzey kod mesaj")

YOKSAY = re.compile(r"denetim-yoksay:\s*\S")
SIR_KALIP = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
SIR_AD = r"[\w.-]*(?:api[_-]?key|token|secret|passw(?:or)?d|parola|sifre|anahtar)[\w.-]*"
SIR_DEGER = r"[A-Za-z0-9_\-/+.=]{16,}"
SIR_ATAMA = [
    re.compile(r"(?i)\b%s[\"']?\s*[:=]\s*([\"'])(%s)\1" % (SIR_AD, SIR_DEGER)),
    re.compile(r"(?i)^\s*(?:export\s+)?%s=()(%s)\s*$" % (SIR_AD, SIR_DEGER)),
]
YER_TUTUCU = re.compile(r"(?i)ornek|örnek|example|xxxx|degistir|değiştir|changeme|placeholder|your[_-]|kullanici")

YUT_KABUK = re.compile(r"\|\|\s*(true|:)(?=\s|;|\)|$)")
YUT_YAML = re.compile(r"^\s*continue-on-error:\s*true\b")
EXCEPT = re.compile(r"^\s*except(\s+(Exception|BaseException))?(\s+as\s+\w+)?\s*:\s*(pass\b.*|#.*)?$")

VAR = {  # klasörde herhangi bir betikte eşleşmesi yeten özellikler
    "ZAMAN": (re.compile(r"(?i)timeout|zaman[_-]?asimi|--max-time|signal\.alarm|wait_for\("),
              "zaman aşımı yok: asılı kalan iş kilidi ve sonraki çalışmaları tutar (timeout, --max-time, timeout=)"),
    "KILIT": (re.compile(r"(?i)flock|lockf|shlock|\.lock\b|kilit|pidfile|O_EXCL"),
              "tek örnek güvencesi yok: uzayan çalışma bir sonrakiyle çakışır (flock/lockf/mkdir kilidi)"),
    "LOG": (re.compile(r"(?i)\blog|logger\b|\btee\b|syslog"),
            "log yok: çıktı bir dosyaya ya da günlüğe yazılmıyor"),
    "NABIZ": (re.compile(r"(?i)nab[iı]z|heartbeat|healthcheck|hc-ping|bildir|notify|ntfy|\bmail\b|slack|telegram|osascript"),
              "nabız/bildirim yok: iş sessizce durursa kimse öğrenmez"),
    "KURU": (re.compile(r"(?i)dry[-_]?run|kuru"),
             "kuru çalıştırma seçeneği yok: dışa yazan adım denenmeden canlıya gidiyor"),
}
HATA_KODLARI = {"ZAMAN"}  # VAR içinde hata düzeyinde olanlar; kalanı uyarı
CRON_SATIR = re.compile(r"^\s*(@\w+|\S+\s+\S+\s+\S+\s+\S+\s+\S+)\s+(\S.*)")
MUTLAK = ("/", "$HOME", "${HOME}", "~")
CRON_ONEK = re.compile(r"[A-Za-z_]\w*=(\"[^\"]*\"|'[^']*'|\S*)\s+")  # AD=değer
CRON_CD = re.compile(r"cd\s+(\S+)\s*&&\s*")


def sir_degeri(deger):
    """Sabit sır gibi duran değer: rakam içerir, yer tutucu değildir, dosya yolu ya da değişken değildir."""
    return bool(re.search(r"\d", deger)) and not YER_TUTUCU.search(deger) and not deger.startswith(("/", "~", "./", "$"))


def sistem_crontab(yol):
    ust, ad = os.path.split(os.path.abspath(yol))
    return os.path.basename(ust) == "cron.d" or (os.path.basename(ust), ad) == ("etc", "crontab")
CRON_ALAN = re.compile(r"^[\d*/,\-]+$|^@\w+$")


def tur(yol, metin):
    ad = os.path.basename(yol).lower()
    ilk = metin.split("\n", 1)[0]
    if ad.endswith((".sh", ".bash", ".zsh")) or re.match(r"#!.*\b(ba|z|k|da)?sh\b", ilk):
        return "kabuk"
    if ad.endswith(".py") or re.match(r"#!.*python", ilk):
        return "python"
    if ad.endswith(".plist"):
        return "plist"
    if ad.endswith((".yml", ".yaml")):
        return "actions" if re.search(r"(?m)^jobs:", metin) and re.search(r"(?m)^[\"']?on[\"']?:", metin) else None
    if ad.startswith("crontab") or ad.endswith((".cron", ".crontab")) or sistem_crontab(yol):
        return "cron"
    return None


def kod_satirlari(satirlar):
    """Yorum satırları özellik sayılmaz: '# TODO timeout' zaman aşımı değildir."""
    return "\n".join(s for s in satirlar if not s.lstrip().startswith("#"))


def sir_bul(yol, satirlar):
    for no, s in enumerate(satirlar, 1):
        if any(k.search(s) for k in SIR_KALIP):
            yield Bulgu(yol, no, "HATA", "SIR", "gömülü anahtar kalıbı; ortamdan ya da repo dışı dosyadan oku ve anahtarı yenile")
            continue
        for k in SIR_ATAMA:
            m = k.search(s)
            if m and sir_degeri(m.group(2)):
                yield Bulgu(yol, no, "HATA", "SIR", "sır adlı değişkene sabit değer atanmış; ortamdan ya da repo dışı dosyadan oku")
                break


def kabuk(yol, satirlar):
    govde = kod_satirlari(satirlar)
    eksik = [ad for ad, k in (("e", r"-\w*e|-o\s+errexit"), ("u", r"-\w*u|-o\s+nounset"), ("pipefail", r"pipefail"))
             if not re.search(r"(?m)^\s*set\s[^\n]*(%s)" % k, govde)]
    if eksik:
        yield Bulgu(yol, 1, "HATA", "SET", "set -euo pipefail eksik (%s): başarısız adımdan sonra betik devam eder" % ", ".join(eksik))
    for no, s in enumerate(satirlar, 1):
        if not s.lstrip().startswith("#") and YUT_KABUK.search(s):
            yield Bulgu(yol, no, "HATA", "YUT", "çıkış kodu yutuluyor (|| true); hatayı ele al ya da gerekçesini yaz")


def python(yol, satirlar):
    for no, s in enumerate(satirlar, 1):
        m = EXCEPT.match(s)
        if not m:
            continue
        sonraki = next((x for x in satirlar[no:] if x.strip()), "")
        if (m.group(4) or "").startswith("pass") or re.match(r"\s*pass\b", sonraki):
            yield Bulgu(yol, no, "HATA", "YUT", "hata yutuluyor (except: pass); logla ve yeniden fırlat ya da dar istisna yakala")


def cron(yol, satirlar):
    path_var = any(re.match(r"\s*PATH\s*=", s) for s in satirlar)
    sistem = sistem_crontab(yol)
    for no, s in enumerate(satirlar, 1):
        m = CRON_SATIR.match(s)
        if not m or s.lstrip().startswith("#") or not all(CRON_ALAN.match(a) for a in m.group(1).split()):
            continue
        if path_var:
            continue
        komut = m.group(2)
        if sistem:
            komut = komut.split(None, 1)[1] if len(komut.split(None, 1)) == 2 else ""
        cd = False
        while True:
            onek = CRON_ONEK.match(komut) or (not cd and CRON_CD.match(komut))
            if not onek:
                break
            if onek.re is CRON_CD:
                if not onek.group(1).startswith(MUTLAK):
                    break  # göreli cd: 'cd' göreli komut olarak bildirilir
                cd = True
            komut = komut[onek.end():]
        if not komut.startswith(MUTLAK + (("./",) if cd else ())):
            yield Bulgu(yol, no, "HATA", "YOL", "komut mutlak yol değil ve crontab'da PATH tanımlı değil: cron'un PATH'i etkileşimli kabuğunkinden dardır")


def plist(yol, satirlar):
    try:
        veri = plistlib.loads("\n".join(satirlar).encode("utf-8"))
    except Exception as e:  # plistlib bozuk XML'de farklı istisnalar fırlatır; hepsi tek bulgu
        yield Bulgu(yol, 1, "HATA", "BICIM", "plist okunamadı: %s" % e)
        return

    def satir_no(deger):
        return next((no for no, s in enumerate(satirlar, 1) if "<string>%s</string>" % deger in s), 1)

    arg = [a for a in veri.get("ProgramArguments", []) if isinstance(a, str)]
    program = veri.get("Program") or (arg[0] if arg else None)
    if program and not program.startswith("/"):
        yield Bulgu(yol, satir_no(program), "HATA", "YOL", "program mutlak yol değil: launchd yalnız standart sistem PATH'inde arar")
    # `/bin/bash -c "cd \"$HOME/is\" && …"`: ~ ve $DEĞİŞKEN'i kabuk açar; launchd'nin okuduğu yollar yine denetlenir
    kabuk_c = len(arg) > 2 and os.path.basename(arg[0]) in ("sh", "bash", "zsh") and re.fullmatch("-[a-z]*c", arg[1])
    for a in ([] if kabuk_c else arg[1:]) + [veri.get(k) for k in ("WorkingDirectory", "StandardOutPath", "StandardErrorPath") if isinstance(veri.get(k), str)]:
        if a.startswith("~") or "$" in a:
            yield Bulgu(yol, satir_no(a), "HATA", "YOL", "~ ya da $DEĞİŞKEN launchd'de açılmaz (kabuk yok); mutlak yol yaz")
    if not (veri.get("StandardOutPath") and veri.get("StandardErrorPath")):
        yield Bulgu(yol, 0, "UYARI", "LOG", "StandardOutPath/StandardErrorPath yok: işin çıktısı kaybolur")
    for ad, deger in (veri.get("EnvironmentVariables") or {}).items():
        if re.fullmatch("(?i)" + SIR_AD, ad) and isinstance(deger, str) and sir_degeri(deger):
            yield Bulgu(yol, satir_no(deger), "HATA", "SIR", "plist'te sır: LaunchAgents dosyası düz metindir; anahtarı betik repo dışı dosyadan okusun")


def actions(yol, satirlar):
    govde = kod_satirlari(satirlar)
    for no, s in enumerate(satirlar, 1):
        if not s.lstrip().startswith("#") and (YUT_KABUK.search(s) or YUT_YAML.match(s)):
            yield Bulgu(yol, no, "HATA", "YUT", "çıkış kodu yutuluyor (|| true / continue-on-error); adım kırmızı görünmez")
    if "timeout-minutes" not in govde:
        yield Bulgu(yol, 0, "UYARI", "ZAMAN", "timeout-minutes yok: asılı iş varsayılan sınıra kadar dakika harcar")
    if not re.search(r"(?m)^\s*concurrency:", govde):
        yield Bulgu(yol, 0, "UYARI", "KILIT", "concurrency yok: geciken çalışma bir sonrakiyle çakışabilir")
    if not VAR["NABIZ"][0].search(govde):
        yield Bulgu(yol, 0, "UYARI", "NABIZ", VAR["NABIZ"][1] + " (zamanlama sessizce devre dışı kalabilir)")


DENETCI = {"kabuk": kabuk, "python": python, "cron": cron, "plist": plist, "actions": actions}


def dosyalar(hedef):
    if os.path.isfile(hedef):
        return [hedef]
    bulunan = []
    for kok, dizinler, adlar in os.walk(hedef):
        dizinler[:] = sorted(d for d in dizinler if not d.startswith(".") and d not in ("node_modules", "__pycache__"))
        bulunan += [os.path.join(kok, a) for a in sorted(adlar)
                    if not a.startswith(".") and not re.match(r"test_.*\.py$|.*_test\.py$", a)]
    return bulunan


def denetle(hedef):
    """Bulgu listesi döndürür. Tanınan dosya yoksa ValueError, yol yoksa FileNotFoundError."""
    if not os.path.exists(hedef):
        raise FileNotFoundError(hedef)
    bulgular, betik_govdesi, taninan = [], [], 0
    for yol in dosyalar(hedef):
        try:
            with open(yol, encoding="utf-8") as f:
                metin = f.read()
        except (UnicodeDecodeError, OSError):
            continue  # ikili ya da okunamayan dosya otomasyon betiği değildir
        t = tur(yol, metin)
        if not t:
            continue
        satirlar = metin.split("\n")
        ham = list(sir_bul(yol, satirlar)) + list(DENETCI[t](yol, satirlar))
        bulgular += [b for b in ham if not (b.satir and YOKSAY.search(satirlar[b.satir - 1]))]
        taninan += 1
        if t in ("kabuk", "python"):
            betik_govdesi.append(kod_satirlari(satirlar))
    if not taninan:
        raise ValueError("tanınan otomasyon dosyası yok: %s" % hedef)
    if betik_govdesi:
        govde = "\n".join(betik_govdesi)
        for kod, (kalip, mesaj) in VAR.items():
            if not kalip.search(govde):
                bulgular.append(Bulgu(hedef, 0, "HATA" if kod in HATA_KODLARI else "UYARI", kod, mesaj))
    gorulen, tekil = set(), []
    for b in sorted(bulgular, key=lambda b: (b.yol, b.satir, b.kod)):
        if (b.yol, b.satir, b.kod) not in gorulen:
            gorulen.add((b.yol, b.satir, b.kod))
            tekil.append(b)
    return tekil


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("yol", nargs="+", help="otomasyon klasörü ya da dosyası")
    p.add_argument("--siki", action="store_true", help="uyarı da başarısızlık sayılır")
    a = p.parse_args(argv)
    hata = uyari = 0
    for hedef in a.yol:
        try:
            bulgular = denetle(hedef)
        except (FileNotFoundError, ValueError) as e:
            print("okunamadı: %s" % e, file=sys.stderr)
            return 2
        for b in bulgular:
            print("%s%s: %s [%s] %s" % (b.yol, ":%d" % b.satir if b.satir else "", b.duzey, b.kod, b.mesaj))
        hata += sum(b.duzey == "HATA" for b in bulgular)
        uyari += sum(b.duzey == "UYARI" for b in bulgular)
    print("%d hata, %d uyarı" % (hata, uyari))
    return 1 if hata or (a.siki and uyari) else 0


if __name__ == "__main__":
    sys.exit(main())
