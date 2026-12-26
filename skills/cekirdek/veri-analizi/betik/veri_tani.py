#!/usr/bin/env python3
"""Bir CSV'yi analizden ÖNCE tanır; iki oranı güven aralığıyla karşılaştırır. Yalnız standart kütüphane.

  python3 veri_tani.py tani <dosya.csv> [--anahtar siparis_id,kalem_no] [--ayrac ';'] [--kodlama cp1254] [--kati]
  python3 veri_tani.py oran <a> <n> <b> <m> [--guven 0.95]      # a/n ile b/m; fark = b/m − a/n

Çıkış: 0 (uyarı olsa da) · 1 yalnız --kati verilmiş ve uyarı varsa · 2 dosya/girdi okunamadı.

tani ne okur
  Kodlama: UTF-8 BOM → UTF-16 BOM → UTF-8 → windows-1254 (Excel TR) → latin-1 (uyarıyla). Ayraç: ; , sekme | arasından
  başlıkla tutarlı olan; başlıkta ayraç yoksa ve satırlar bütün olarak sayıysa (1,5) dosya tek sütundur.
  Boş sayılan hücre: boş, NA, N/A, null, None, nan, - (büyük-küçük harf fark etmez).
  Sayı: 1.234,56 ve 1,234.56 yazımları, ₺ $ € £ TL TRY USD EUR GBP % ekleri (% başta da: %12,5), muhasebe
  eksileri (120,00) ve 12,00-. "1.234" gibi tek ayraçlı, üç haneli değer önce sütundaki öbür değerlere, sütunda
  kanıt yoksa dosyanın öbür sütunlarındaki baskın yazıma göre okunur (BELIRSIZ uyarısıyla); dosyada da kanıt
  yoksa ondalık sayılır ve BELIRSIZ uyarısı çıkar.
  Tarih: 2026-12-31, 31.12.2026, 31/12/2026 (saatli de). 03/04/2026 sütundaki 13'ten büyük güne göre okunur;
  kanıt yoksa gün/ay sayılır ve TARIH-BELIRSIZ uyarısı çıkar.
  Sütun tipi: boş olmayan değerlerin en az %90'ı tarihse tarih, sayıysa sayı, değilse metin. Değerlerin
  %50–90'ı sayıysa sütun metin kalır ama TIP uyarısı çıkar.

Uyarılar
  KODLAMA · BASLIK (boş ya da yinelenen başlık) · SATIR-UZUNLUGU (hücre sayısı başlıktan farklı)
  TAM-YINELENEN (birebir kopya satır) · ANAHTAR (--anahtar tekil değil) · ANAHTAR-BOS
  EKSIK (sütunun ≥ %5'i boş) · TIP (sayı/tarih sütununda uymayan değer; yarısından çoğu sayı olan metin sütunu)
  ONDALIK (aynı sütunda iki yazım) · BELIRSIZ · BIRIM (aynı sütunda birden çok para birimi)
  CARPIK (ortalama, çeyrekler arası aralığın dışında: tipik değeri temsil etmiyor) ·
  AYKIRI (Q1 − 1,5·ÇAA altı ya da Q3 + 1,5·ÇAA üstü; çeyrekler `statistics.quantiles(method="inclusive")`)
  TARIH-BICIM · TARIH-BELIRSIZ · BOS-GUN (günlük seride satırı olmayan gün) ·
  SON-GUN (son günün satırı öbür günlerin medyanının yarısından az: gün yarım olabilir)
  Kimlik sütunu (adının son sözcüğü id, no, kod, kodu, code, sku, barkod, barcode, bütün değerleri tam sayı ve
  en az yarısı tekil): numaranın ortalaması anlam taşımaz; CARPIK ve AYKIRI aranmaz, özet satırında yalnız en küçük
  ve en büyük yazar. Değerlerinin yarısından azı tekil olan sütun (taksit_no 1–12, yolcu_no 1–4; çok yinelenen
  yabancı anahtar, ör. az müşterili musteri_id de) sıra/sayı sütunu sayılır, uyarılar aranır.
  BOSLUK (baş/son boşluk) · KATEGORI (boşluk ve büyük-küçük harf dışında aynı olan değerler)

Uyarı kusur kanıtı değildir, bakılacak yerdir; temiz çıkması da verinin doğru olduğunu göstermez.
Çıktı hücre değerlerinden örnek basar: kişisel veri içeren dosyanın çıktısını rapora ya da başka bir modele
yapıştırmadan önce temizle. --anahtar çıktısı yinelenen anahtar değerini (kimlik no olabilir) basar.
"""
import argparse, collections, csv, datetime, io, re, statistics, sys

csv.field_size_limit(2 ** 31 - 1)  # varsayılan 131.072 karakter: uzun not ya da JSON hücresi okunamıyordu
Uyari = collections.namedtuple("Uyari", "kod sutun mesaj")
Tablo = collections.namedtuple("Tablo", "basliklar satirlar kodlama ayrac uyarilar")  # satirlar: [(satır no, [hücre…])]

BOS = {"", "na", "n/a", "null", "none", "nan", "-"}
AYRACLAR = ";,\t|"
EKSIK_ESIK = 0.05
TIP_ESIK = 0.90
EN_AZ_N = 5  # çeyrek ve aykırı değer hesabı için en az değer
KIMLIK_SON = {"id", "no", "kod", "kodu", "code", "sku", "barkod", "barcode"}
_SOZCUK = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+")


# --- okuma -----------------------------------------------------------------------------------------
def _coz(ham, kodlama):
    if kodlama:
        return ham.decode(kodlama), kodlama, []
    if ham.startswith(b"\xef\xbb\xbf"):
        return ham.decode("utf-8-sig"), "utf-8-sig", []
    if ham.startswith((b"\xff\xfe", b"\xfe\xff")):  # Excel "Unicode Metin" dışa aktarımı
        return ham.decode("utf-16"), "utf-16", []
    for k in ("utf-8", "cp1254"):
        try:
            return ham.decode(k), k, []
        except UnicodeDecodeError:
            continue
    return ham.decode("latin-1"), "latin-1", [Uyari("KODLAMA", "", "UTF-8 ve windows-1254 olarak okunamadı; latin-1 ile "
                                                    "okundu, Türkçe harfler bozuk olabilir (--kodlama ver)")]


def _ayrac_bul(metin):
    en_iyi, en_iyi_puan = ",", (False, 0, 1)
    for a in AYRACLAR:
        boylar = []
        for kayit in csv.reader(io.StringIO(metin), delimiter=a):
            if kayit:
                boylar.append(len(kayit))
            if len(boylar) >= 50:
                break
        if not boylar:
            continue
        mod = collections.Counter(boylar).most_common(1)[0][0]
        if mod < 2:
            continue
        puan = (boylar[0] == mod, boylar.count(mod) / len(boylar), mod)
        if puan > en_iyi_puan:
            en_iyi, en_iyi_puan = a, puan
    if not en_iyi_puan[0]:  # hiçbir aday başlıkla tutarlı 2+ sütun vermedi
        baslik, *govde = [s for s in metin.splitlines() if s.strip()][:51]
        sayi = [s for s in govde if _sinifla(_sayi_ayir(s)[1])]
        # başlıkta ayraç yok, satırların kendisi sayı: "1,5" ondalık virgüldür, iki hücre değil
        if not any(a in baslik for a in AYRACLAR) and govde and len(sayi) >= TIP_ESIK * len(govde):
            return None
    return en_iyi


def oku(yol, ayrac=None, kodlama=None):
    with open(yol, "rb") as f:
        ham = f.read()
    if not ham.strip():
        raise ValueError("dosya boş")
    metin, kodlama, uyarilar = _coz(ham, kodlama)
    ayrac = ayrac or _ayrac_bul(metin)  # None: tek sütun
    okuyucu = csv.reader(io.StringIO(metin, newline=""), delimiter=ayrac or "\x1f")
    basliklar, satirlar = None, []
    for kayit in okuyucu:
        if not any(h.strip() for h in kayit):
            continue
        if basliklar is None:
            basliklar = [h.strip() for h in kayit]
        else:
            satirlar.append((okuyucu.line_num, kayit))
    return Tablo(basliklar, satirlar, kodlama, ayrac, uyarilar)


# --- sayı ------------------------------------------------------------------------------------------
BIRIM = {"₺": "TRY", "tl": "TRY", "try": "TRY", "$": "USD", "usd": "USD", "€": "EUR", "eur": "EUR",
         "£": "GBP", "gbp": "GBP", "%": "%"}
_ON = re.compile(r"^([₺$€£%])\s*")
_SON = re.compile(r"\s*(TL|TRY|USD|EUR|GBP|₺|\$|€|£|%)$", re.I)
_ISARET = re.compile(r"^[+-]\s*")


def _sayi_ayir(s):
    """'-₺1.234,56' → (-1, '1.234,56', 'TRY'). Muhasebe eksileri: '(120,00)', '12,00-'. Sayı gövdesi doğrulanmaz."""
    s = s.strip().replace("\u2212", "-")
    isaret, birim = 1, None
    if len(s) > 2 and s[0] == "(" and s[-1] == ")":
        isaret, s = -1, s[1:-1].strip()
    for _ in range(2):
        m = _ISARET.match(s)
        if m:
            isaret = -1 if m.group()[0] == "-" else isaret
            s = s[m.end():]
        m = _ON.match(s)
        if m:
            birim, s = BIRIM[m.group(1)], s[m.end():]
    m = _SON.search(s)
    if m:
        birim, s = BIRIM[m.group(1).lower()], s[:m.start()]
    if s.endswith("-") and s[:1].isdigit():
        isaret, s = -1, s[:-1].rstrip()
    return isaret, s, birim


def _sinifla(g):
    """tam · tr (1.234,56) · us (1,234.56) · b_nokta / b_virgul (tek ayraç + üç hane: belirsiz) · None"""
    if re.fullmatch(r"\d+", g):
        return "tam"
    nokta, virgul = "." in g, "," in g
    if nokta and virgul:
        if g.rfind(",") > g.rfind("."):
            return "tr" if re.fullmatch(r"\d{1,3}(\.\d{3})+,\d+", g) else None
        return "us" if re.fullmatch(r"\d{1,3}(,\d{3})+\.\d+", g) else None
    for ayrac, binlik, ondalik, belirsiz in ((".", "tr", "us", "b_nokta"), (",", "us", "tr", "b_virgul")):
        if ayrac not in g:
            continue
        a = re.escape(ayrac)
        if g.count(ayrac) > 1:
            return binlik if re.fullmatch(r"\d{1,3}(%s\d{3})+" % a, g) else None
        if re.fullmatch(r"[1-9]\d{0,2}%s\d{3}" % a, g):
            return belirsiz
        return ondalik if re.fullmatch(r"\d*%s\d+" % a, g) else None
    return "us" if re.fullmatch(r"\d+(\.\d+)?[eE][+-]?\d+", g) else None


def _cevir(g, tur, stil):
    if tur == "tam":
        return int(g)
    binlik_nokta = tur == "tr" or (tur == "b_nokta" and stil == "tr") or (tur == "b_virgul" and stil != "us")
    if binlik_nokta:
        g = g.replace(".", "").replace(",", ".")
    else:
        g = g.replace(",", "")
    x = float(g)
    return int(x) if x.is_integer() and "e" not in g.lower() else x


# --- tarih -----------------------------------------------------------------------------------------
_SAAT = r"(?:[T ]\d{1,2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?\s*(?:Z|[+-]\d{2}:?\d{2})?)?"
_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})%s$" % _SAAT)
_NOKTA = re.compile(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})%s$" % _SAAT)
_EGIK = re.compile(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})%s$" % _SAAT)


def _gun(y, a, g):
    try:
        return datetime.date(y, a, g)
    except ValueError:
        return None


def _tarih_aday(s):
    """(aile, gün/ay okuması, ay/gün okuması) ya da None. iso ve nokta ailesinde tek okuma vardır."""
    m = _ISO.match(s)
    if m:
        t = _gun(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return ("iso", t, None) if t else None
    m = _NOKTA.match(s)
    if m:
        t = _gun(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        return ("nokta", t, None) if t else None
    m = _EGIK.match(s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        gun_ay, ay_gun = _gun(y, b, a), _gun(y, a, b)
        return ("egik", gun_ay, ay_gun) if gun_ay or ay_gun else None
    return None


# --- sütun -----------------------------------------------------------------------------------------
def _ornek(satirlar, en_cok=3):
    return "satır " + ", ".join(str(s) for s in satirlar[:en_cok]) + ("…" if len(satirlar) > en_cok else "")


def _katla(s):
    """Boşluk ve harf büyüklüğü farkını siler; I/İ/ı/i tek harfe iner (Türkçe ve İngilizce katlama ayrışmasın)."""
    s = " ".join(s.replace("\u00a0", " ").split()).lower()
    return s.replace("i\u0307", "i").replace("ı", "i")


def _fmt(x):
    if isinstance(x, datetime.date):
        return x.isoformat()
    if isinstance(x, int) or float(x).is_integer():
        return "{:,}".format(int(x)).replace(",", ".")
    return "{:,.2f}".format(x).replace(",", "X").replace(".", ",").replace("X", ".")


def _dosya_stili(sutun_hucreleri):
    """Dosyanın baskın sayı yazımı: 'tr' (1.234,56), 'us' (1,234.56) ya da kanıt yoksa/eşitse None."""
    say = collections.Counter(_sinifla(_sayi_ayir(h)[1]) for hucreler in sutun_hucreleri for _, h in hucreler)
    return "tr" if say["tr"] > say["us"] else "us" if say["us"] > say["tr"] else None


def _sayi_sutunu(ad, dolu, ozet, uyar, dosya_stil=None):
    ayrik = [(no, h) + _sayi_ayir(h) for no, h in dolu]
    tur = [(no, h, i, g, b, _sinifla(g)) for no, h, i, g, b in ayrik]
    sayi = [t for t in tur if t[5]]
    if len(sayi) < TIP_ESIK * len(dolu):
        if len(sayi) >= 0.5 * len(dolu):
            uyar("TIP", ad, "değerlerin %%%s kadarı sayı, sütun metin sayıldı; sayı olmayanlar: %s"
                 % (_yuzde(len(sayi) / len(dolu)), _ornek([t[0] for t in tur if not t[5]])))
        return False
    say = collections.Counter(t[5] for t in sayi)
    stil = None
    if say["tr"] and say["us"]:
        azinlik = "tr" if say["tr"] < say["us"] else "us"
        uyar("ONDALIK", ad, "iki sayı yazımı karışık: %d değer 1.234,56, %d değer 1,234.56 biçiminde (%s)"
             % (say["tr"], say["us"], _ornek([t[0] for t in sayi if t[5] == azinlik])))
        stil = "us" if azinlik == "tr" else "tr"
    elif say["tr"] or say["us"]:
        stil = "tr" if say["tr"] else "us"
    elif say["b_nokta"] or say["b_virgul"]:
        belirsiz = [t for t in sayi if t[5].startswith("b_")]
        stil, karar = dosya_stil, "ondalık sayıldı"
        if stil:  # sütunda kanıt yok, dosyanın öbür sütunları yazımı belli ediyor
            binlik = (belirsiz[0][5] == "b_nokta") == (stil == "tr")
            karar = "dosyadaki öbür sütunlara göre %s sayıldı" % ("binlik" if binlik else "ondalık")
        uyar("BELIRSIZ", ad, "%d değer tek ayraçlı ve üç haneli (ör. %r): binlik mi ondalık mı sütundan belli değil; "
             "%s, kaynağın biçimini doğrula (%s)" % (len(belirsiz), belirsiz[0][1].strip(), karar, _ornek([t[0] for t in belirsiz])))
    degerler = [t[2] * _cevir(t[3], t[5], stil) for t in sayi]
    uymayan = [t[0] for t in tur if not t[5]]
    if uymayan:
        uyar("TIP", ad, "sayı sütununda %d değer sayı değil (%s)" % (len(uymayan), _ornek(uymayan)))
    birimler = collections.Counter(t[4] for t in sayi if t[4])
    if len(birimler) > 1:
        uyar("BIRIM", ad, "aynı sütunda birden çok birim: %s; toplamadan önce ayır ya da çevir"
             % ", ".join("%s ×%d" % kv for kv in birimler.most_common()))
    ozet.update(tip="sayı", n=len(degerler), ort=statistics.fmean(degerler), medyan=statistics.median(degerler),
                min=min(degerler), max=max(degerler), q1=None, q3=None, aykiri=0)
    sozcukler = _SOZCUK.findall(ad)
    # yarısından azı tekilse sıra/sayı sütunudur (taksit_no 1–12, yolcu_no 1–4): dağılımı anlamlıdır
    ozet["kimlik"] = (bool(sozcukler) and sozcukler[-1].lower() in KIMLIK_SON and set(say) == {"tam"}
                      and 2 * len(set(degerler)) >= len(degerler))
    if len(degerler) >= EN_AZ_N and not ozet["kimlik"]:
        q1, _, q3 = statistics.quantiles(degerler, n=4, method="inclusive")
        ozet.update(q1=q1, q3=q3)
        caa, ort = q3 - q1, ozet["ort"]
        pay = 1e-9 * max(1.0, abs(q1), abs(q3))
        if ort > q3 + pay or ort < q1 - pay:
            uyar("CARPIK", ad, "ortalama %s, medyan %s: ortalama çeyrekler arası aralığın (%s – %s) dışında, yani "
                 "satırların en az %%75'i ortalamanın %s; tipik değer için medyanı yaz"
                 % (_fmt(ort), _fmt(ozet["medyan"]), _fmt(q1), _fmt(q3), "altında" if ort > q3 else "üstünde"))
        if caa > 0:
            alt, ust = q1 - 1.5 * caa, q3 + 1.5 * caa
            dis = [(t[0], d) for t, d in zip(sayi, degerler) if d < alt or d > ust]
            ozet["aykiri"] = len(dis)
            if dis:
                uyar("AYKIRI", ad, "%d değer %s – %s aralığının dışında (ör. %s): giriş hatası mı gerçek mi, bak; "
                     "silmeden önce nedenini yaz" % (len(dis), _fmt(alt), _fmt(ust),
                                                      ", ".join("satır %d: %s" % (no, _fmt(d)) for no, d in dis[:3])))
    return True


def _tarih_sutunu(ad, dolu, ozet, uyar):
    aday = [(no, _tarih_aday(h.strip())) for no, h in dolu]
    tarihli = [(no, a) for no, a in aday if a]
    if len(tarihli) < TIP_ESIK * len(dolu):
        return False
    aileler = {a[0] for _, a in tarihli}
    egik = [a for _, a in tarihli if a[0] == "egik"]
    gun_ay_kanit = any(a[1] and not a[2] for a in egik)
    ay_gun_kanit = any(a[2] and not a[1] for a in egik)
    if len(aileler) > 1 or (gun_ay_kanit and ay_gun_kanit):
        uyar("TARIH-BICIM", ad, "aynı sütunda birden çok tarih biçimi: iki kaynağın birleşimi olabilir; "
             "gün/ay sırasını kaynak başına doğrula")
    elif egik and not gun_ay_kanit and not ay_gun_kanit:
        uyar("TARIH-BELIRSIZ", ad, "03/04 gibi değerlerde gün mü ay mı önce, sütundan anlaşılmıyor; gün/ay sayıldı")
    ay_once = ay_gun_kanit and not gun_ay_kanit
    gunler = []
    for _, a in tarihli:
        gunler.append((a[2] or a[1]) if ay_once else (a[1] or a[2]))
    uymayan = [no for no, a in aday if not a]
    if uymayan:
        uyar("TIP", ad, "tarih sütununda %d değer tarih değil (%s)" % (len(uymayan), _ornek(uymayan)))
    say = collections.Counter(gunler)
    ilk, son = min(say), max(say)
    aralik = (son - ilk).days + 1
    bos = []
    if aralik <= 3660:
        bos = [ilk + datetime.timedelta(days=i) for i in range(aralik) if ilk + datetime.timedelta(days=i) not in say]
    ozet.update(tip="tarih", n=len(gunler), ilk=ilk, son=son, gun=len(say), bos_gun=bos)
    gunluk = len(say) / aralik >= 0.5  # günlerin yarısından azı doluysa seri günlük değildir
    if bos and gunluk:
        uyar("BOS-GUN", ad, "%s – %s arasında %d günün satırı yok (%s%s): gerçekten sıfır mı, veri mi eksik?"
             % (ilk, son, len(bos), ", ".join(str(g) for g in bos[:3]), "…" if len(bos) > 3 else ""))
    if gunluk and len(say) >= 7:
        oncekiler = statistics.median(v for g, v in say.items() if g != son)
        if say[son] < oncekiler / 2:
            uyar("SON-GUN", ad, "son gün %s: %d satır, öbür günlerin medyanı %s; gün yarım dışa aktarılmış olabilir, "
                 "karşılaştırmadan çıkar" % (son, say[son], _fmt(oncekiler)))
    return True


def _metin_sutunu(ad, dolu, ozet, uyar):
    ozet["tip"] = "metin"
    bosluklu = [no for no, h in dolu if h != h.strip()]
    if bosluklu:
        uyar("BOSLUK", ad, "%d değerin başında ya da sonunda boşluk var (%s): eşleştirme ve gruplama ayrı sayar"
             % (len(bosluklu), _ornek(bosluklu)))
    gruplar = collections.defaultdict(collections.Counter)
    for _, h in dolu:
        gruplar[_katla(h)][h] += 1
    cift = [c for c in gruplar.values() if len(c) > 1]
    if cift:
        cift.sort(key=lambda c: -sum(c.values()))
        ornek = "; ".join(" / ".join("%r ×%d" % kv for kv in c.most_common(4)) for c in cift[:3])
        uyar("KATEGORI", ad, "%d grup aynı değerin farklı yazımı gibi (boşluk, büyük-küçük harf): %s" % (len(cift), ornek))


def tani(tablo, anahtar=()):
    """(sütun özetleri, uyarılar). anahtar: tekil olması beklenen sütun adları."""
    uyarilar = list(tablo.uyarilar)

    def uyar(kod, sutun, mesaj):
        uyarilar.append(Uyari(kod, sutun, mesaj))

    b, satirlar = tablo.basliklar, tablo.satirlar
    bos_baslik = [i + 1 for i, ad in enumerate(b) if not ad]
    if bos_baslik:
        uyar("BASLIK", "", "%d sütunun başlığı boş (sütun %s)" % (len(bos_baslik), ", ".join(map(str, bos_baslik))))
    yinelenen = [ad for ad, n in collections.Counter(b).items() if ad and n > 1]
    if yinelenen:
        uyar("BASLIK", "", "yinelenen başlık: %s; ada göre seçim yanlış sütunu alabilir" % ", ".join(yinelenen))
    uzunluk = [no for no, h in satirlar if len(h) != len(b)]
    if uzunluk:
        uyar("SATIR-UZUNLUGU", "", "%d satırın hücre sayısı başlıktaki %d sütundan farklı (%s): tırnaksız ayraç ya da "
             "ondalık virgül hücreyi bölmüş olabilir; o satırlar kaymış okunur" % (len(uzunluk), len(b), _ornek(uzunluk)))
    gorulen, kopya = set(), []
    for no, h in satirlar:
        k = tuple(h)
        if k in gorulen:
            kopya.append(no)
        gorulen.add(k)
    if kopya:
        uyar("TAM-YINELENEN", "", "%d satır başka bir satırın birebir kopyası (%s): çift dışa aktarım mı, gerçek "
             "tekrar mı?" % (len(kopya), _ornek(kopya)))

    def hucre(h, i):
        return h[i] if i < len(h) else ""

    if anahtar:
        olmayan = [a for a in anahtar if a not in b]
        if olmayan:
            raise ValueError("anahtar sütunu yok: %s (başlıklar: %s)" % (", ".join(olmayan), ", ".join(b)))
        yerler = [b.index(a) for a in anahtar]
        ad = "+".join(anahtar)
        grup, bos = collections.defaultdict(list), []
        for no, h in satirlar:
            k = tuple(hucre(h, i).strip() for i in yerler)
            if any(p.lower() in BOS for p in k):
                bos.append(no)
            else:
                grup[k].append(no)
        if bos:
            uyar("ANAHTAR-BOS", ad, "%d satırda anahtar boş (%s): bu satırlar hiçbir şeyle eşleşmez" % (len(bos), _ornek(bos)))
        cok = sorted((v for v in grup.items() if len(v[1]) > 1), key=lambda v: -len(v[1]))
        if cok:
            k, nolar = cok[0]
            uyar("ANAHTAR", ad, "%d anahtar değeri birden çok satırda, fazladan %d satır (ör. %s: %s): bu tabloyla "
                 "birleştirme satır çoğaltır, toplamlar şişer"
                 % (len(cok), sum(len(v[1]) - 1 for v in cok), "|".join(k), _ornek(nolar, 5)))

    sutunlar = []
    hepsi = [[(no, hucre(h, i)) for no, h in satirlar] for i in range(len(b))]
    dosya_stil = _dosya_stili(hepsi)
    for i, ad in enumerate(b):
        hucreler = hepsi[i]
        dolu = [(no, h) for no, h in hucreler if h.strip().lower() not in BOS]
        ozet = {"ad": ad, "tip": "boş", "eksik": len(hucreler) - len(dolu), "n": len(dolu),
                "tekil": len({h for _, h in dolu})}
        etiket = ad or "(sütun %d)" % (i + 1)
        if hucreler and ozet["eksik"] / len(hucreler) >= EKSIK_ESIK:
            uyar("EKSIK", etiket, "%d/%d değer boş (%%%s): boşlar rastgele mi, belli bir dönem ya da gruba mı ait?"
                 % (ozet["eksik"], len(hucreler), _yuzde(ozet["eksik"] / len(hucreler))))
        if dolu:
            _tarih_sutunu(etiket, dolu, ozet, uyar) or _sayi_sutunu(etiket, dolu, ozet, uyar, dosya_stil) \
                or _metin_sutunu(etiket, dolu, ozet, uyar)
        sutunlar.append(ozet)
    return sutunlar, uyarilar


# --- oran ------------------------------------------------------------------------------------------
def wilson(x, n, guven=0.95):
    """Wilson skor aralığı: (alt, üst). x başarı, n deneme."""
    z = statistics.NormalDist().inv_cdf(0.5 + guven / 2)
    p = x / n
    payda = 1 + z * z / n
    merkez = (p + z * z / (2 * n)) / payda
    yari = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / payda
    # Uçlarda sınır kesindir; kayan nokta yuvarlaması 0 yerine 3e-17 bırakabiliyor (Linux'ta görüldü).
    return (0.0 if x == 0 else max(0.0, merkez - yari)), (1.0 if x == n else min(1.0, merkez + yari))


def oran_farki(a, n, b, m, guven=0.95):
    """b/m − a/n farkı ve Newcombe'un iki Wilson aralığını birleştiren aralığı. ayirt: aralık 0'ı içermiyor."""
    p1, p2 = a / n, b / m
    l1, u1 = wilson(a, n, guven)
    l2, u2 = wilson(b, m, guven)
    fark = p2 - p1
    alt = fark - ((p2 - l2) ** 2 + (u1 - p1) ** 2) ** 0.5
    ust = fark + ((u2 - p2) ** 2 + (p1 - l1) ** 2) ** 0.5
    return {"p1": p1, "p2": p2, "ga1": (l1, u1), "ga2": (l2, u2), "fark": fark, "alt": alt, "ust": ust,
            "ayirt": alt > 0 or ust < 0}


def _yuzde(p, isaret=False):
    return (("%+.1f" if isaret else "%.1f") % (100 * p)).replace(".", ",")


# --- komut satırı ----------------------------------------------------------------------------------
def _tani_yaz(yol, tablo, sutunlar, uyarilar):
    print("%s · %d satır · %d sütun · kodlama %s · ayraç %s" % (yol, len(tablo.satirlar), len(tablo.basliklar), tablo.kodlama,
                                                                 repr(tablo.ayrac) if tablo.ayrac else "yok (tek sütun)"))
    toplam = len(tablo.satirlar)
    for s in sutunlar:
        if s["tip"] == "sayı" and s["kimlik"]:
            ek = "kimlik · min %s · maks %s" % (_fmt(s["min"]), _fmt(s["max"]))
        elif s["tip"] == "sayı":
            ek = "ort %s · medyan %s · min %s · maks %s" % tuple(_fmt(s[k]) for k in ("ort", "medyan", "min", "max"))
            if s["aykiri"]:
                ek += " · aykırı %d" % s["aykiri"]
        elif s["tip"] == "tarih":
            ek = "%s – %s · %d ayrı gün · %d boş gün" % (s["ilk"], s["son"], s["gun"], len(s["bos_gun"]))
        else:
            ek = ""
        eksik = _yuzde(s["eksik"] / toplam) if toplam else "0"
        print("  %-24s %-6s eksik %%%-5s tekil %-7d %s" % (s["ad"] or "(başlıksız)", s["tip"], eksik, s["tekil"], ek))
    for u in uyarilar:
        print("UYARI %-15s %s%s" % (u.kod, "[%s] " % u.sutun if u.sutun else "", u.mesaj))
    print("%d uyarı" % len(uyarilar) if uyarilar else "uyarı yok")


def main(argv=None):
    p = argparse.ArgumentParser(description="CSV tanıma ve iki oranın karşılaştırması.")
    alt = p.add_subparsers(dest="komut", required=True)
    t = alt.add_parser("tani", help="CSV'yi tanı")
    t.add_argument("dosya")
    t.add_argument("--anahtar", default="", help="tekil olması beklenen sütun(lar), virgüllü")
    t.add_argument("--ayrac", help="alan ayracı (varsayılan: otomatik); sekme için '\\t'")
    t.add_argument("--kodlama", help="ör. utf-8, cp1254 (varsayılan: otomatik)")
    t.add_argument("--kati", action="store_true", help="uyarı varsa çıkış 1")
    o = alt.add_parser("oran", help="a/n ile b/m oranlarını karşılaştır")
    for ad in ("a", "n", "b", "m"):
        o.add_argument(ad, type=int)
    o.add_argument("--guven", type=float, default=0.95)
    a = p.parse_args(argv)

    if a.komut == "oran":
        if a.n <= 0 or a.m <= 0 or not (0 <= a.a <= a.n) or not (0 <= a.b <= a.m) or not (0 < a.guven < 1):
            print("geçersiz girdi: 0 ≤ a ≤ n, 0 ≤ b ≤ m, n ve m > 0, 0 < güven < 1 olmalı", file=sys.stderr)
            return 2
        r = oran_farki(a.a, a.n, a.b, a.m, a.guven)
        g = _fmt(round(100 * a.guven, 1))
        print("A: %d/%d = %%%s   (%%%s GA: %%%s – %%%s)" % (a.a, a.n, _yuzde(r["p1"]), g, _yuzde(r["ga1"][0]), _yuzde(r["ga1"][1])))
        print("B: %d/%d = %%%s   (%%%s GA: %%%s – %%%s)" % (a.b, a.m, _yuzde(r["p2"]), g, _yuzde(r["ga2"][0]), _yuzde(r["ga2"][1])))
        print("Fark (B − A): %s puan   (%%%s GA: %s – %s puan)" % (_yuzde(r["fark"], True), g, _yuzde(r["alt"], True), _yuzde(r["ust"], True)))
        if r["ayirt"]:
            kucuk = min(abs(r["alt"]), abs(r["ust"]))
            print("Sonuç: fark var; yönü belli, büyüklüğü en az %s puan olabilir. Nedeni bu hesap söylemez." % _yuzde(kucuk))
        else:
            print("Sonuç: fark gürültüden ayırt edilemiyor (aralık 0'ı içeriyor). \"Arttı/azaldı\" deme; "
                  "\"bu örneklemle söylenemez\" de ya da veri topla.")
        if min(a.a, a.n - a.a, a.b, a.m - a.b) < 5:
            print("Not: gruplardan birinde olay ya da olmayan sayısı 5'in altında; aralık kabadır.")
        return 0

    try:
        ayrac = a.ayrac.replace("\\t", "\t") if a.ayrac else None
        if ayrac and (len(ayrac) != 1 or ayrac in "\r\n\""):
            print("HATA: --ayrac tek karakter olmalı (sekme için '\\t'); verilen: %r" % a.ayrac, file=sys.stderr)
            return 2
        tablo = oku(a.dosya, ayrac, a.kodlama)
        if tablo.basliklar is None:
            raise ValueError("başlık satırı yok")
        sutunlar, uyarilar = tani(tablo, [x.strip() for x in a.anahtar.split(",") if x.strip()])
    except (OSError, ValueError, LookupError, csv.Error) as e:
        print("okunamadı: %s" % e, file=sys.stderr)
        return 2
    _tani_yaz(a.dosya, tablo, sutunlar, uyarilar)
    return 1 if a.kati and uyarilar else 0


if __name__ == "__main__":
    sys.exit(main())
