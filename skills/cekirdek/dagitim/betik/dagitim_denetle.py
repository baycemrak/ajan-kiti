#!/usr/bin/env python3
"""Dağıtım dosyalarını metin olarak okur: Dockerfile, GitHub Actions iş akışı, docker-compose, git'te izlenen .env.

  python3 dagitim_denetle.py <klasör|dosya>...

Çıkış: 0 bulgu yok · 1 bulgu var · 2 yol okunamadı ya da denetlenecek dosya bulunamadı.
Hiçbir şeyi değiştirmez; .env dosyalarını AÇMAZ (yalnız adına bakar); sır değerini ASLA yazdırmaz.

Dockerfile  TABAN etiketsiz ya da :latest taban imaj · KOK son aşamada USER yok ya da root · ADD uzak URL (sağlamasız)
            SIR ARG/ENV adında sır, değerde `://kullanıcı:parola@` · ONBELLEK bağımlılık kurulumu `COPY . .`den sonra,
            `apt-get update` tek başına · IGNORE .dockerignore yok: taranan bir compose dosyası bu Dockerfile'ı
            `build: context/dockerfile` ile gösteriyorsa o yapı bağlamında, yoksa Dockerfile'ın klasöründe aranır
Actions     SABIT SHA'ya sabitlenmemiş üçüncü taraf action · PRT pull_request_target + checkout
            YETKI permissions yok ya da write-all · YANKI sırrın run içinde yazdırılması · ZAMAN timeout-minutes yok
compose     SAGLIK port açan serviste healthcheck yok, koşulsuz depends_on · YENIDEN restart yok
            SIR environment'ta düz yazı sır, bağlantı adresinde gömülü parola
            TABAN `image:` etiketsiz ya da :latest; `${AD:-latest}`, `${A:-${B:-latest}}` varsayılanı da. Bulgu değil: @sha256 özeti,
            varsayılanı olmayan ya da sürümlü değişken (`x:${AD}`, `${IMAJ}`), `build:` olan servis (ad, kurulan imajındır)
            (adında ayraçla ayrılmış dev/development/test/local/override/ci/e2e/qa/quality/acceptance geçen
            dosyada bu dördü atlanır; image/build/extends/`<<` taşımayan servis başka dosyanın üstüne binen
            parçadır, onda SAGLIK ve YENIDEN aranmaz, SIR aranır)
git         ENV .env, .env.<ek>, <ad>.env ya da .envrc izleniyor (örnek/şablon dosyaları hariç)
her dosya   SIR bilinen anahtar kalıbı (tür yazılır, değer yazılmaz)

Bilerek bırakılan satır, aynı satırda ya da bir üst satırda gerekçeyle işaretlenir:
  # dagitim-kabul: tek seferlik göç işi, yeniden başlamamalı
Git deposunun içindeki, kendi .git'i olan alt klasör (worktree, alt modül) ayrı çalışma ağacıdır: atlanır, BİLGİ
satırında sayılır; denetlemek için o klasörü argüman ver. Tek ayrıcalık: taranan bir compose dosyası o klasördeki
Dockerfile'ı `build:` ile kuruyorsa o Dockerfile yine denetlenir.
Kalıp eşlemesidir, kanıt değil; YAML'ı girintiyle okur (satır içi eşleme gibi biçimleri görmez).
Çapa: serviste `<<: *ad` (ya da `<<: [*a, *b]`) varsa aynı dosyadaki `ad: &ad` eşlemesinin doğrudan anahtarları
(image, restart, healthcheck, ports, depends_on, environment…) servise sayılır; servisin kendi anahtarı kazanır.
Tek düzey: çapanın içindeki `<<`, satır içi `<<: {…}`, anahtar altındaki çapa (`environment: *ortam`) ve servisin
tamamı olan takma ad (`web: *taban`) çözülmez. `<<` taşıyan servis çözülemese de tam servis sayılır.
Compose dosyaları birleştirilmez: katman dosyasında `image` de yazan servis tam servis sayılır, eksik alanı taban
dosyadan gelse de bulgu çıkar.
"""
import collections, os, re, subprocess, sys

Bulgu = collections.namedtuple("Bulgu", "yol satir kod mesaj")

KABUL = re.compile(r"dagitim-kabul:\s*\w")
ATLA_DIZIN = {".git", "node_modules", ".venv", "venv", "vendor", "__pycache__", ".terraform"}
SIR_KALIP = [
    ("özel anahtar bloğu", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS erişim anahtarı", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub belirteci", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("Google API anahtarı", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack belirteci", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("ödeme sağlayıcı canlı anahtarı", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
    ("sk- önekli API anahtarı", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
]
SIR_AD = re.compile(r"(?i)passw(or)?d|passwd|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|credential|parola|sifre"
                    r"|anahtar(?!_?kelime)|gizli(?!lik)|belirtec")
# Sır taşımayan ayar ekleri (süre, uzunluk, algoritma, başlık adı, dosya yolu). _URL: adres ayrıca URL_PAROLA ile denetlenir.
SIR_AD_HARIC = re.compile(r"(?i)_(FILE|PATH|URL|EXPIR\w*|TTL|MINUTES|SECONDS|LENGTH|ALGORITHM|HEADER|NAME)$|PUBLIC")
URL_PAROLA = re.compile(r"://[^\s:/@\"']*:([^\s@/\"'$][^\s@/\"']*)@")  # parola `$…` ile başlıyorsa ortamdan gelir
YER_TUTUCU = re.compile(r"(?i)example|ornek|örnek|xxxx|changeme|degistir|değiştir|placeholder|your[_-]|dummy|<[^>]+>")
ENV_AD = re.compile(r"(\.env(\..+)?|.+\.env|\.envrc)$")
ENV_ORNEK = re.compile(r"(?i)\.(example|sample|template|dist|defaults|tpl)$|^(example|sample|template|dist|defaults)\.env$")
GELISTIRME_AD = re.compile(r"(?i)(^|[._-])(dev(elopment)?|test|local|override|ci|e2e|qa|quality|acceptance)([._-]|$)")
BAGIMLILIK = re.compile(
    r"\bnpm\s+(ci|install|i)\b|\byarn(\s+install|\s+--frozen-lockfile|\s*$)|\bpnpm\s+(install|i)\b"
    r"|\bpip3?\s+install\s+(-\S+\s+)*-r\b|\bpoetry\s+install\b|\bbundle\s+install\b|\bgo\s+mod\s+download\b"
    r"|\bcomposer\s+install\b|\bapt-get\s+install\b|\bapk\s+add\b|\b(dnf|yum)\s+install\b")
BIRINCI_TARAF = {"actions", "github"}
YAZDIR = re.compile(r"\b(echo|printf|print|console\.log|Write-Host|Write-Output)\b")
BORU = re.compile(r"(?<!\|)\|(?!\|)")
BORU_YAZAR = re.compile(r"\s*(base64|xxd|rev|tr|sed|cat|tee|od|hexdump)\b")  # değeri dönüştürüp yine loga yazan boru ucu


def oku(yol):
    try:
        with open(yol, "rb") as f:
            ham = f.read(2_000_000)
    except OSError:
        return None
    return None if b"\0" in ham else ham.decode("utf-8", "replace")


def tur(yol, metin):
    ad = os.path.basename(yol)
    if ad.endswith(".dockerignore"):
        return None
    if ad in ("Dockerfile", "Containerfile") or ad.startswith("Dockerfile.") or ad.lower().endswith(".dockerfile"):
        return "docker"
    if ad.endswith((".yml", ".yaml")):
        if re.match(r"(docker-)?compose[\w.-]*\.ya?ml$", ad) or re.search(r"(?m)^services:", metin):
            return "compose"
        if re.search(r"(?m)^jobs:", metin) and re.search(r"(?m)^[\"']?on[\"']?:", metin):
            return "actions"
    return None


# ---------- Dockerfile

def docker_komutlari(metin):
    """[(başlangıç satırı, KOMUT, argüman)] — `\\` ile süren satırlar birleşir, yorum satırları atlanır."""
    cikti, tampon, bas = [], None, 0
    for no, satir in enumerate(metin.split("\n"), 1):
        t = satir.strip()
        if t.startswith("#") or (tampon is None and not t):
            continue
        if tampon is None:
            tampon, bas = "", no
        if t.endswith("\\"):
            tampon += t[:-1] + " "
            continue
        komut, _, arg = (tampon + t).strip().partition(" ")
        cikti.append((bas, komut.upper(), arg.strip()))
        tampon = None
    return cikti


def docker_tara(yol, metin, baglamlar=()):
    """baglamlar: compose dosyalarının bu Dockerfile için gösterdiği yapı bağlamı klasörleri (yoksa Dockerfile'ın klasörü)."""
    asamalar, takma = [], {}
    for no, komut, arg in docker_komutlari(metin):
        parcalar = [p for p in arg.split() if not p.startswith("--")]
        if komut == "FROM" and parcalar:
            imaj = parcalar[0]
            asamalar.append({"satir": no, "imaj": imaj, "user": None, "user_satir": no, "hepsi": None})
            if imaj in takma:  # FROM <takma ad>: o aşamanın taban imajı ve USER'ı devralınır
                asamalar[-1].update({a: takma[imaj][a] for a in ("imaj", "user", "user_satir")})
            if len(parcalar) >= 3 and parcalar[1].upper() == "AS":
                takma_ad = parcalar[2]
            else:
                takma_ad = None
            if imaj != "scratch" and imaj not in takma and "$" not in imaj and "@sha256:" not in imaj:
                etiket = imaj.rsplit("/", 1)[-1].partition(":")[2]
                if etiket in ("", "latest"):
                    yield Bulgu(yol, no, "TABAN", f"taban imaj etiketsiz ya da :latest ({imaj}): yapı günden güne değişir; "
                                                  "sürüm etiketi ya da @sha256 özeti yaz")
            if takma_ad:
                takma[takma_ad] = asamalar[-1]
            continue
        if not asamalar:
            if komut == "ARG":
                yield from docker_sir_adi(yol, no, komut, arg)
            continue
        a = asamalar[-1]
        if komut == "USER":
            a["user"], a["user_satir"] = arg.split(":")[0].strip(), no
        elif komut == "ADD":
            if any(p.startswith(("http://", "https://")) for p in parcalar[:-1]) and "--checksum=" not in arg:
                yield Bulgu(yol, no, "ADD", "ADD uzak URL'den sağlamasız indiriyor: içerik değişirse fark edilmez; "
                                            "--checksum=sha256:… ekle ya da dosyayı depoya/yapı bağlamına al")
        elif komut in ("ARG", "ENV"):
            yield from docker_sir_adi(yol, no, komut, arg)
        if komut in ("COPY", "ADD") and len(parcalar) >= 2 and "--from=" not in arg \
                and any(p in (".", "./") for p in parcalar[:-1]) and a["hepsi"] is None:
            a["hepsi"] = no
        if komut == "RUN":
            if a["hepsi"] and BAGIMLILIK.search(arg):
                yield Bulgu(yol, no, "ONBELLEK", f"bağımlılık kurulumu, bütün kaynağı kopyalayan satır {a['hepsi']}'den sonra: "
                                                 "her kod değişikliğinde yeniden kurulur; önce yalnız bildirim dosyasını kopyala")
            if re.search(r"\bapt-get\s+update\b", arg) and not re.search(r"\bapt-get\s+(-\S+\s+)*install\b", arg):
                yield Bulgu(yol, no, "ONBELLEK", "`apt-get update` tek başına bir RUN'da: önbellekten eski paket listesi gelir; "
                                                 "aynı RUN'da `&& apt-get install` ile birleştir")
    if asamalar:
        son = asamalar[-1]
        if son["user"] is None:
            if "nonroot" not in son["imaj"]:
                yield Bulgu(yol, son["satir"], "KOK", "son aşamada USER yok: taban imaj kullanıcı tanımlamıyorsa süreç kök olarak çalışır; "
                                                     "sabit UID'li kullanıcı oluştur ve USER ile geç")
        elif son["user"] in ("root", "0"):
            yield Bulgu(yol, son["user_satir"], "KOK", "son aşama USER root ile bitiyor: süreç kök olarak çalışır")
        dizinler = baglamlar or [os.path.dirname(os.path.abspath(yol))]
        if not (all(os.path.exists(os.path.join(d, ".dockerignore")) for d in dizinler) or os.path.exists(yol + ".dockerignore")):
            yield Bulgu(yol, 1, "IGNORE", ".dockerignore yok: .git, .env ve yerel yapı çıktıları yapı bağlamına, "
                                          "`COPY . .` ile de imaja girer")


def docker_sir_adi(yol, no, komut, arg):
    if komut == "ENV" and "=" not in arg.split(" ", 1)[0]:
        atamalar = [arg.partition(" ")[::2]]                # eski biçim: ENV AD değer
    else:
        atamalar = [p.partition("=")[::2] for p in re.findall(r"(?:[^\s\"']|\"[^\"]*\"|'[^']*')+", arg)]
    for ad, deger in atamalar:
        if SIR_AD.search(ad) and not SIR_AD_HARIC.search(ad):
            yield Bulgu(yol, no, "SIR", f"{komut} {ad}: sır imajın katmanlarında ve geçmişinde kalır; "
                                        "yapıda `RUN --mount=type=secret`, çalışırken ortamdan ver")
        elif gomulu_parola(deger):
            yield Bulgu(yol, no, "SIR", f"{komut} {ad}: bağlantı adresinde gömülü parola imajın katmanlarında kalır; "
                                        "adresi çalışırken ortamdan ver")


def gomulu_parola(deger):
    m = URL_PAROLA.search(deger)
    return bool(m) and not YER_TUTUCU.search(m.group(1))


# ---------- YAML (girintiyle, bağımlılıksız)

def yaml_satirlari(metin):
    """[(satır no, girinti, yorumsuz içerik)] — boş ve yalnız yorum olan satırlar atlanır."""
    cikti = []
    for no, satir in enumerate(metin.split("\n"), 1):
        icerik = re.sub(r"(^|\s)#.*$", "", satir) if satir.count('"') % 2 == 0 and satir.count("'") % 2 == 0 else satir
        if icerik.strip():
            cikti.append((no, len(icerik) - len(icerik.lstrip(" ")), icerik.strip()))
    return cikti


ANAHTAR = re.compile(r"[\"']?([\w.-]+|<<)[\"']?:\s*(.*)$")


def dogrudan_anahtarlar(ic):
    """Bir bloğun ilk satırının girintisindeki anahtarlar: {ad: (satır no, değer)}."""
    dogrudan = {}
    for n, g, t in ic:
        m = ANAHTAR.match(t)
        if g == ic[0][1] and m:
            dogrudan.setdefault(m.group(1), (n, m.group(2)))
    return dogrudan


def capalar(satirlar):
    """`ad: &capa` ile işaretlenmiş eşlemeler: {capa: (doğrudan anahtarlar, bütün satırlar)}."""
    cikti = {}
    for i, (_, g, t) in enumerate(satirlar):
        m = re.match(r"[\"']?[\w.-]+[\"']?:\s*&([\w-]+)$", t)
        if m:
            ic = []
            for s in satirlar[i + 1:]:
                if s[1] <= g:
                    break
                ic.append(s)
            cikti[m.group(1)] = (dogrudan_anahtarlar(ic), ic)
    return cikti


def bloklar(satirlar, ust_anahtar):
    """Üst düzey `ust_anahtar:` altındaki her çocuğu (ad, satır no, doğrudan anahtarlar {ad: (no, değer)}, bütün satırlar) verir."""
    bas = next((i for i, (_, g, t) in enumerate(satirlar) if g == 0 and re.match(r"%s:\s*$" % ust_anahtar, t)), None)
    if bas is None:
        return
    govde = []
    for s in satirlar[bas + 1:]:
        if s[1] == 0:
            break
        govde.append(s)
    if not govde:
        return
    cocuk_girinti = govde[0][1]
    i = 0
    while i < len(govde):
        no, g, t = govde[i]
        j = i + 1
        while j < len(govde) and govde[j][1] > cocuk_girinti:
            j += 1
        m = ANAHTAR.match(t)
        if g == cocuk_girinti and m:
            ic = govde[i + 1:j]
            yield m.group(1), no, dogrudan_anahtarlar(ic), ic
        i = j


def actions_tara(yol, metin):
    satirlar = yaml_satirlari(metin)
    ham = metin.split("\n")
    jobs_no = next((no for no, g, t in satirlar if g == 0 and t.startswith("jobs:")), len(ham) + 1)
    ust = {t.split(":")[0]: (no, t.split(":", 1)[1].strip()) for no, g, t in satirlar if g == 0 and ":" in t}
    isler = list(bloklar(satirlar, "jobs"))

    # YETKI
    for ad, (no, deger) in [("iş akışı", ust.get("permissions", (0, "")))] + \
            [(f"iş {a}", d.get("permissions", (0, ""))) for a, _, d, _ in isler]:
        if deger == "write-all":
            yield Bulgu(yol, no, "YETKI", f"{ad}: permissions: write-all — belirteç her kapsamda yazabilir; yalnız gereken kapsamı yaz")
    if "permissions" not in ust:
        eksik = [a for a, _, d, _ in isler if "permissions" not in d]
        if eksik:
            yield Bulgu(yol, jobs_no, "YETKI", "permissions tanımsız (%s): belirteç deponun varsayılan yetkisiyle çalışır; "
                                               "üstte `permissions: contents: read`, yazma gereken işte ayrıca" % ", ".join(eksik))
    # ZAMAN
    for ad, no, dogrudan, _ in isler:
        if "timeout-minutes" not in dogrudan and "uses" not in dogrudan:
            yield Bulgu(yol, no, "ZAMAN", f"iş {ad}: timeout-minutes yok — asılı kalan iş saatlerce dakika tüketir ve sırayı tutar")
    # SABIT + PRT
    hedefli = any(re.search(r"\bpull_request_target\b", t) for _, _, t in satirlar)
    for i, (no, g, t) in enumerate(satirlar):
        m = re.match(r"(?:-\s*)?uses:\s*[\"']?([^\s\"']+)", t)
        if not m:
            continue
        hedef = m.group(1)
        if hedef.startswith("docker://"):
            if "@sha256:" not in hedef:
                yield Bulgu(yol, no, "SABIT", f"{hedef}: imaj özete sabitlenmemiş; @sha256:… yaz")
        elif not hedef.startswith("./"):
            ad, _, ref = hedef.partition("@")
            if ad.split("/")[0] not in BIRINCI_TARAF and not re.fullmatch(r"[0-9a-f]{40}", ref):
                yield Bulgu(yol, no, "SABIT", f"{ad}@{ref or '(ref yok)'}: üçüncü taraf action etikete/dala bağlı — etiket taşınırsa "
                                              "başkasının kodu senin sırlarınla çalışır; 40 haneli commit SHA'sına sabitle")
        if hedefli and re.match(r"actions/checkout(@|$)", hedef):
            adim = []
            for n2, g2, t2 in satirlar[i + 1:]:
                if g2 < g or (t2.startswith("- ") and g2 <= g):
                    break
                adim.append(t2)
            if any(re.match(r"ref:", x) and re.search(r"head|pull", x) for x in adim):
                yield Bulgu(yol, no, "PRT", "pull_request_target + PR dalının checkout'u: yabancı PR'ın kodu depo sırları ve "
                                            "yazma yetkili belirteçle çalışır; pull_request kullan ya da kodu çalıştırma")
            else:
                yield Bulgu(yol, no, "PRT", "pull_request_target altında checkout: şimdilik taban dalı çekiliyor; PR kodunu çeken "
                                            "ya da çalıştıran bir adım eklenirse sırlar sızar — gerekçeyi yaz ya da pull_request'e geç")
    # YANKI
    sir_env = set(re.findall(r"(?m)^\s*([A-Za-z_]\w*):\s*\$\{\{\s*secrets\.", metin))
    for no, satir in calistir_satirlari(ham):
        if not YAZDIR.search(satir) or "add-mask" in satir or ">" in satir.replace("${{", "").replace("}}", ""):
            continue
        parcalar = BORU.split(satir)
        if len(parcalar) > 1 and not BORU_YAZAR.match(parcalar[-1]):
            continue  # boru ucu değeri tüketiyor (docker login --password-stdin, gh auth login --with-token, ssh-add -)
        if "secrets." in satir or any(re.search(r"\$\{?(env:)?%s\b" % re.escape(a), satir) for a in sir_env):
            yield Bulgu(yol, no, "YANKI", "sır run içinde yazdırılıyor: maskeleme dönüştürülmüş ya da parçalanmış değeri yakalamaz; "
                                          "satırı sil, sızdıysa logu sil ve anahtarı yenile")


def calistir_satirlari(ham):
    """`run:` adımlarının komut satırları: (satır no, metin)."""
    i = 0
    while i < len(ham):
        m = re.match(r"^(\s*)(?:-\s*)?run:\s*(.*)$", ham[i])
        if m:
            girinti = len(ham[i]) - len(ham[i].lstrip(" "))
            if m.group(2) and not re.match(r"[|>][+-]?\s*$", m.group(2)):
                yield i + 1, m.group(2)
            j = i + 1
            while j < len(ham) and (not ham[j].strip() or len(ham[j]) - len(ham[j].lstrip(" ")) > girinti):
                if ham[j].strip():
                    yield j + 1, ham[j].strip()
                j += 1
            i = j
        else:
            i += 1


def yapi_baglamlari(yol, metin):
    """Compose dosyasındaki `build:` tanımları: (Dockerfile'ın tam yolu, yapı bağlamı klasörü). `$` içeren yol atlanır."""
    kok = os.path.dirname(os.path.abspath(yol))
    for _, _, dogrudan, ic in bloklar(yaml_satirlari(metin), "services"):
        if "build" not in dogrudan:
            continue
        bno, deger = dogrudan["build"]
        alan = {"context": deger.strip("\"'") or ".", "dockerfile": "Dockerfile"}
        if not deger:
            girinti = next(g for n, g, _ in ic if n == bno)
            cocuk = None  # build'in doğrudan çocuklarının girintisi: `args:` altındaki aynı adlı argüman okunmaz
            for n, g, t in ic:
                if n <= bno:
                    continue
                if g <= girinti:
                    break
                cocuk = g if cocuk is None else cocuk
                m = re.match(r"(context|dockerfile):\s*[\"']?([^\"']+)", t)
                if m and g == cocuk:
                    alan[m.group(1)] = m.group(2).strip()
        if not re.search(r"[${]", alan["context"] + alan["dockerfile"]):
            baglam = os.path.normpath(os.path.join(kok, alan["context"]))
            yield os.path.normpath(os.path.join(baglam, alan["dockerfile"])), baglam


def imaj_oynak(imaj):
    """Compose `image:` değeri etiketsiz ya da :latest mi. `${AD:-x}` varsayılanıyla (iç içeyse içten dışa) okunur;
    kalan değişken bilinmez sayılır."""
    if "@sha256:" in imaj:
        return False
    acik, adet = imaj, 1
    while adet:
        acik, adet = re.subn(r"\$\{\w+:?-([^${}]*)\}", r"\1", acik)
    ad, _, etiket = re.sub(r"\$\{[^}]*\}|\$\w+", "\0", acik).rsplit("/", 1)[-1].partition(":")
    return "\0" not in etiket and etiket in ("", "latest") and not (etiket == "" and "\0" in ad)


def compose_tara(yol, metin):
    satirlar = yaml_satirlari(metin)
    gelistirme = bool(GELISTIRME_AD.search(os.path.basename(yol)))
    capa = capalar(satirlar)
    for ad, no, dogrudan, ic in bloklar(satirlar, "services"):
        if gelistirme:
            continue
        govde = {a: ic for a in dogrudan}  # anahtar → içinde durduğu blok (servisin kendisi ya da çapa)
        for hedef in re.findall(r"\*([\w-]+)", dogrudan.get("<<", (0, ""))[1]):  # `<<: *taban`: eksik anahtar çapadan gelir
            for a, deger in capa.get(hedef, ({}, []))[0].items():
                if a not in dogrudan:
                    dogrudan[a], govde[a] = deger, capa[hedef][1]
        # başka dosyadaki servisin üstüne binen katman; `<<` taşıyan servis tanımını çapadan alır, parça değildir
        parca = not {"image", "build", "extends", "<<"} & set(dogrudan)
        imaj = dogrudan.get("image", (0, ""))[1].strip("\"'")
        if imaj and "build" not in dogrudan and imaj_oynak(imaj):  # build varsa image, kurulan imaja verilen addır
            yield Bulgu(yol, dogrudan["image"][0], "TABAN", f"servis {ad}: imaj etiketsiz ya da :latest ({imaj}): her çekişte başka "
                                                           "imaj gelebilir, geri alınacak sürüm belirsizleşir; sürüm etiketi ya da @sha256 özeti yaz")
        if not parca and ("ports" in dogrudan or "expose" in dogrudan) and "healthcheck" not in dogrudan:
            yield Bulgu(yol, no, "SAGLIK", f"servis {ad}: port açıyor ama healthcheck yok — süreç ayakta, istek yanıtlamıyor olabilir; "
                                           "healthcheck ekle (imajda HEALTHCHECK varsa gerekçeyi yaz)")
        if "depends_on" in dogrudan and not parca:
            dno = dogrudan["depends_on"][0]
            alt = [t for n2, _, t in govde["depends_on"] if n2 > dno]
            if dogrudan["depends_on"][1].startswith("[") or (alt and alt[0].startswith("- ")):
                yield Bulgu(yol, dno, "SAGLIK", f"servis {ad}: depends_on koşulsuz — Compose bağımlılığın hazır olmasını değil "
                                                "yalnız başlamasını bekler; `condition: service_healthy` kullan")
        if not parca and "restart" not in dogrudan and not any(
                t.startswith("restart_policy:") for b in [ic] + list(govde.values()) for _, _, t in b):
            yield Bulgu(yol, no, "YENIDEN", f"servis {ad}: restart yok (varsayılan `no`) — çöken ya da yeniden başlayan makinede "
                                            "servis kapalı kalır; `restart: unless-stopped` ya da gerekçe")
        if "environment" in dogrudan:
            eno = dogrudan["environment"][0]
            ust_girinti = next(g2 for n2, g2, _ in govde["environment"] if n2 == eno)
            for n2, g2, t2 in govde["environment"]:
                if n2 <= eno:
                    continue
                if g2 < ust_girinti or (g2 == ust_girinti and not t2.startswith("- ")):
                    break
                m = re.match(r"(?:-\s*)?[\"']?([A-Za-z_]\w*)[\"']?\s*[:=]\s*[\"']?([^\"']*)", t2)
                if not m:
                    continue
                deger = m.group(2).strip()
                if SIR_AD.search(m.group(1)) and not SIR_AD_HARIC.search(m.group(1)):
                    if deger and "$" not in deger and not YER_TUTUCU.search(deger):
                        yield Bulgu(yol, n2, "SIR", f"servis {ad}: {m.group(1)} düz yazı — depoda ve `docker inspect` çıktısında görünür; "
                                                    "`${AD}` ile ortamdan ya da `secrets:` ile dosyadan ver")
                elif gomulu_parola(deger):
                    yield Bulgu(yol, n2, "SIR", f"servis {ad}: {m.group(1)} bağlantı adresinde gömülü parola — depoda ve "
                                                "`docker inspect` çıktısında görünür; parolayı `${AD}` ile ortamdan ver")


# ---------- git ve sürücü

def izlenen_env(kok):
    """(izlenen .env yolları, git var mı). Dosyalar açılmaz."""
    try:
        c = subprocess.run(["git", "-C", kok, "ls-files", "-z"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return [], False  # git yok: çağıran bunu bilgi satırı olarak yazar
    if c.returncode != 0:
        return [], False
    adlar = [p for p in c.stdout.decode("utf-8", "surrogateescape").split("\0") if p]
    return [p for p in adlar if ENV_AD.match(os.path.basename(p))
            and not ENV_ORNEK.search(os.path.basename(p))], True


def dosya_bul(yol, ic_agaclar):
    """Dosya yolları. Kök bir git deposuysa kendi `.git`'i olan alt klasörler (worktree, alt modül) atlanır ve
    ic_agaclar listesine yazılır; kök depo değilse (depolar klasörü) hepsi taranır."""
    if os.path.isfile(yol):
        yield yol
        return
    depo = os.path.lexists(os.path.join(yol, ".git"))
    for dizin, altlar, adlar in os.walk(yol):
        agac = [a for a in altlar if depo and a not in ATLA_DIZIN and os.path.lexists(os.path.join(dizin, a, ".git"))]
        ic_agaclar += [os.path.join(dizin, a) for a in agac]
        altlar[:] = sorted(a for a in altlar if a not in ATLA_DIZIN and a not in agac)
        for ad in sorted(adlar):
            yield os.path.join(dizin, ad)


def denetle(yol):
    """(kalan bulgular, kabul edilenler, {tür: denetlenen sayı}, bilgi satırları)."""
    bulgular, sayi, bilgi, metinler, ic_agaclar, okunan = [], collections.Counter(), [], {}, [], []
    for dosya in dosya_bul(yol, ic_agaclar):
        ad = os.path.basename(dosya)
        if not (ad.lower().endswith((".yml", ".yaml", ".dockerfile")) or ad.startswith(("Dockerfile", "Containerfile"))):
            continue
        metin = oku(dosya)
        t = tur(dosya, metin) if metin is not None else None
        if t is not None:
            okunan.append((dosya, t, metin))
    baglamlar = collections.defaultdict(list)
    gorulen = {os.path.normpath(os.path.abspath(d)) for d, _, _ in okunan}
    atlanan = tuple(os.path.normpath(os.path.abspath(a)) + os.sep for a in ic_agaclar)
    for dosya, t, metin in list(okunan):
        if t == "compose":
            for dockerfile, baglam in yapi_baglamlari(dosya, metin):
                baglamlar[dockerfile].append(baglam)
                # atlanan iç çalışma ağacını taranan bir compose kuruyorsa o Dockerfile dağıtımın parçasıdır
                if dockerfile.startswith(atlanan) and dockerfile not in gorulen and os.path.isfile(dockerfile):
                    gorulen.add(dockerfile)
                    ic_metin = oku(dockerfile)
                    if ic_metin is not None:
                        okunan.append((os.path.join(yol, os.path.relpath(dockerfile, os.path.abspath(yol))), "docker", ic_metin))
    for dosya, t, metin in okunan:
        sayi[t] += 1
        metinler[dosya] = metin.split("\n")
        if t == "docker":
            bulgular += docker_tara(dosya, metin, baglamlar[os.path.normpath(os.path.abspath(dosya))])
        else:
            bulgular += {"actions": actions_tara, "compose": compose_tara}[t](dosya, metin)
        for no, satir in enumerate(metinler[dosya], 1):
            bulgular += [Bulgu(dosya, no, "SIR", f"{tur_adi}: dosyadan çıkar, anahtarı yenile (geçmişte kalır)")
                         for tur_adi, kalip in SIR_KALIP if kalip.search(satir)]
    if ic_agaclar:
        bilgi.append(f"{yol}: {len(ic_agaclar)} iç çalışma ağacı atlandı (kendi .git'i olan klasör, ör. "
                     f"{os.path.relpath(ic_agaclar[0], yol)}): denetlemek için o klasörü argüman ver")
    if os.path.isdir(yol):
        envler, git_var = izlenen_env(yol)
        if git_var:
            sayi["git"] += 1
            bulgular += [Bulgu(os.path.join(yol, p), 1, "ENV", ".env git'te izleniyor: değerler depo geçmişinde kalır; "
                               "`git rm --cached`, .gitignore'a ekle, içindeki anahtarları yenile") for p in envler]
        else:
            bilgi.append(f"{yol}: git deposu değil, .env izleme denetimi yapılmadı")
    kalan, kabul = [], []
    for b in sorted(set(bulgular)):
        s = metinler.get(b.yol, [])
        onay = any(0 < n <= len(s) and KABUL.search(s[n - 1]) for n in (b.satir, b.satir - 1))
        (kabul if onay else kalan).append(b)
    return kalan, kabul, sayi, bilgi


def main(argv=None):
    yollar = sys.argv[1:] if argv is None else argv
    if not yollar or yollar[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if yollar else 2
    toplam_kalan, toplam_kabul, toplam_sayi = [], [], collections.Counter()
    for yol in yollar:
        if not os.path.exists(yol):
            print(f"okunamadı: {yol}", file=sys.stderr)
            return 2
        kalan, kabul, sayi, bilgi = denetle(yol)
        toplam_kalan += kalan
        toplam_kabul += kabul
        toplam_sayi += sayi
        for satir in bilgi:
            print("BİLGİ " + satir)
    for b in toplam_kalan:
        print(f"{b.yol}:{b.satir}: {b.kod} {b.mesaj}")
    if not sum(toplam_sayi.values()):
        print("denetlenecek dosya bulunamadı (Dockerfile, .github/workflows/*.yml, compose*.yml, git deposu)", file=sys.stderr)
        return 2
    print("Dockerfile %d · iş akışı %d · compose %d · .env izleme denetimi %s · %d bulgu · %d gerekçeyle kabul edildi" % (
        toplam_sayi["docker"], toplam_sayi["actions"], toplam_sayi["compose"],
        "yapıldı" if toplam_sayi["git"] else "yapılmadı", len(toplam_kalan), len(toplam_kabul)))
    return 1 if toplam_kalan else 0


if __name__ == "__main__":
    sys.exit(main())
