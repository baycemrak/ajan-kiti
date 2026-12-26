#!/usr/bin/env python3
"""Türkçe dudak senkronu: metin + zamanlama -> ağız şekli çizelgesi; çizelge denetimi.

  dudak.py cevir   (--metin "..." | --metin-dosya f) (--wav s.wav | --sure 3.2)  [--fps 24] [-o c.json]
  dudak.py cevir   --zaman zaman.json [--wav s.wav]                              [--fps 24] [-o c.json]
  dudak.py denetle c.json [--metin "..."] [--wav s.wav] [--fps 24]      # bulgu varsa çıkış 1

Zamanlama (--zaman): kelime zamanlı [{word|text,start,end}], {"words":[...]}, {"segments":[{"words":[...]}]},
whisper.cpp {"transcription":[{"text","offsets":{"from","to"}}]} (ms) ya da karakter hizalı {"characters", "character_start_times_seconds", "character_end_times_seconds"}
(bir üstte "alignment" anahtarı olabilir). Süreler saniye. --fps verilince tutuşlar tam kareye oturur.
--zaman ile --wav birlikte: ses adaları esas, kelime zamanı ipucu; kelime değdiği (değmiyorsa en yakın) adaya yazılır,
ada kelimelerine baştan sona paylaştırılır (whisper kelimeyi duraklamaya yazabilir, 0 ms verebilir).
Küme: --kume tr (IDLE MBP FV S L E A O U; --cizim 9|7|4) ya da --kume rhubarb (X A G B H C D E F).
Yalnız standart kütüphane. PCM olmayan ses için ffmpeg varsa kullanılır, yoksa komutu yazar.
Çıkış: 0 temiz · 1 denetim bulgusu · 2 girdi hatası. Kural ve gerekçe: ../references/turkce-agiz-sekilleri.md
"""
import argparse, array, json, math, os, re, shutil, subprocess, sys, tempfile, unicodedata, wave

UNLU, YUVARLAK = "aeıioöuü", "oöuü"
SAYDAM = "kghyğ"  # dudakta görünmez: komşu ünlünün şeklini alır
IC = dict({"a": "A", "e": "E", "ı": "I", "i": "I", "o": "O", "ö": "O", "u": "U", "ü": "U",
           "p": "MBP", "b": "MBP", "m": "MBP", "f": "FV", "v": "FV", "l": "L", "r": "L"},
          **{h: "S" for h in "szşjcçtdn"})
ONCELIK = {"IDLE": 0, "S": 1, "L": 1, "A": 2, "E": 2, "I": 2, "O": 2, "U": 2, "FV": 3, "MBP": 4}
ESLEME = {
    ("tr", 9): {"I": "E"},
    ("tr", 7): {"I": "E", "IDLE": "MBP", "L": "S"},
    ("tr", 4): {"IDLE": "MBP", "FV": "S", "L": "S", "I": "S", "E": "A", "U": "O"},
    ("rhubarb", 9): {"IDLE": "X", "MBP": "A", "FV": "G", "S": "B", "L": "H", "I": "B", "E": "C",
                     "A": "D", "O": "E", "U": "F"},
}
KAPALI = {"tr": ({"MBP"}, {"IDLE"}), "rhubarb": ({"A"}, {"X"})}  # (kapanış, boşta)
BOSLUK = 0.20        # bundan kısa sessizlikte ağız kapanmaz
DURAK = {1: 0.12, 2: 0.30}  # yalnız metin + süre: virgül, cümle sonu
EPS = 1e-6

BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
BUYUK = ["", "bin", "milyon", "milyar", "trilyon"]
HARF_ADI = dict(zip("abcçdefgğhıijklmnoöprsştuüvyzqwx",
                    "a be ce çe de e fe ge yumuşakge he ı i je ke le me ne o ö pe re se şe te u ü ve ye ze kü çiftve iks".split()))
KISALTMA = {"abd": "a be de", "ab": "a be", "avm": "a ve me", "atm": "a te me", "dna": "de ne a", "usb": "u se be"}
NOKTALI = {"dr": "doktor", "prof": "profesör", "doç": "doçent", "vb": "ve benzeri", "vs": "vesaire"}
PARCA = re.compile(r"(\d+(?:[.,]\d+)*)|([^\W\d_]+(?:['’][^\W\d_]+)*)|(%)|(\.{3}|[,;:—–…])|([.!?]+)")


class GirdiHatasi(Exception):
    pass


# ---------- okunuş ----------

def kucult(s):
    return s.replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")


def sayi_oku(n):
    if n == 0:
        return "sıfır"
    gruplar = []
    while n:
        gruplar.append(n % 1000)
        n //= 1000
    if len(gruplar) > len(BUYUK):
        return " ".join(BIRLER[int(c)] or "sıfır" for c in str(sum(g * 1000 ** i for i, g in enumerate(gruplar))))
    parca = []
    for i in reversed(range(len(gruplar))):
        g = gruplar[i]
        if not g:
            continue
        if not (i == 1 and g == 1):  # "bir bin" denmez
            y, o, b = g // 100, g // 10 % 10, g % 10
            parca += ([BIRLER[y]] if y > 1 else []) + (["yüz"] if y else []) + [ONLAR[o], BIRLER[b]]
        parca.append(BUYUK[i])
    return " ".join(p for p in parca if p)


def _rakam_dizisi(s):
    if len(s) > 1 and s[0] == "0":
        return " ".join(BIRLER[int(c)] or "sıfır" for c in s)
    return sayi_oku(int(s))


def rakam_oku(tok):
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", tok):  # 1.250 = bin iki yüz elli
        return sayi_oku(int(tok.replace(".", "")))
    m = re.fullmatch(r"(\d+)([.,])(\d+)", tok)
    if m:
        return "%s %s %s" % (_rakam_dizisi(m.group(1)), "virgül" if m.group(2) == "," else "nokta", _rakam_dizisi(m.group(3)))
    return " ".join(_rakam_dizisi(p) for p in re.split(r"[.,]", tok))


def harflestir(okunus):
    """Okunuş -> Türkçe harf listesi; boşluk ve tanınmayan işaret düşer; q->k, w->v, x->ks."""
    cik = []
    for c in kucult(okunus):
        c = {"â": "a", "î": "i", "û": "u"}.get(c, c)
        if c not in HARF_ADI:
            c = unicodedata.normalize("NFD", c)[0]
        cik += {"q": ["k"], "w": ["v"], "x": ["k", "s"]}.get(c, [c] if c in HARF_ADI else [])
    return cik


def birimle(metin, sozluk=None, uyarilar=None, tum_buyuk=None):
    """Metni okunuş birimlerine böler: [{yazi, okunus, duraklama 0|1|2}]."""
    sozluk = {kucult(k): v for k, v in (sozluk or {}).items()}
    uyarilar = uyarilar if uyarilar is not None else []
    if tum_buyuk is None:
        tum_buyuk = metin == metin.upper()
    birimler, atla = [], -1
    for m in PARCA.finditer(metin):
        sayi, kelime, yuzde, virgul, nokta = m.groups()
        if sayi:
            okunus = rakam_oku(sayi)
        elif yuzde:
            okunus = "yüzde"
        elif kelime:
            anahtar = kucult(kelime).replace("’", "'")
            govde, _, ek = anahtar.partition("'")
            ham_govde = re.split("['’]", kelime)[0]
            if anahtar in sozluk:
                okunus = sozluk[anahtar]
            elif govde in sozluk:
                okunus = (sozluk[govde] + " " + ek).strip()
            elif govde in NOKTALI and metin[m.end():m.end() + 1] == ".":
                okunus, atla = NOKTALI[govde], m.end()
            elif ham_govde.isupper() and 2 <= len(ham_govde) <= 5 and (
                    not tum_buyuk or govde in KISALTMA or not any(h in UNLU for h in govde)):
                if govde in KISALTMA:
                    okunus = KISALTMA[govde]
                elif not any(h in UNLU for h in govde):  # ünlüsüz: kelime gibi okunamaz
                    okunus = " ".join(HARF_ADI.get(h, h) for h in govde)
                else:
                    okunus = govde
                    uyarilar.append("KISALTMA? '%s' kelime gibi okundu; harf harf okunuyorsa --sozluk ile ver" % ham_govde)
                okunus = (okunus + " " + ek).strip()
            else:
                okunus = anahtar.replace("'", "")
                if re.search("[qwx]", okunus):
                    uyarilar.append("YABANCI '%s': q/w/x harf harf çevrildi; okunuşunu --sozluk ile ver" % kelime)
        else:
            if birimler and m.start() != atla:
                birimler[-1]["duraklama"] = max(birimler[-1]["duraklama"], 2 if nokta else 1)
            continue
        if harflestir(okunus):
            birimler.append({"yazi": m.group(0), "okunus": okunus, "duraklama": 0})
    return birimler


# ---------- harf -> şekil ----------

def siniflandir(harfler):
    """Harf listesi -> iç şekil listesi (saydam ünsüz, ğ, ön yuvarlama, v çözülmüş)."""
    n, ic = len(harfler), []
    for i, h in enumerate(harfler):
        once = harfler[i - 1] if i else ""
        sonra = harfler[i + 1] if i + 1 < n else ""
        if h == "ğ":  # önceki ünlüyü uzatır
            s = IC[once] if once and once in UNLU else IC[sonra] if sonra and sonra in UNLU else "S"
        elif h in SAYDAM:
            s = IC[sonra] if sonra and sonra in UNLU else IC[once] if once and once in UNLU else "S"
        elif h == "v" and ((once and once in YUVARLAK) or (sonra and sonra in YUVARLAK)):
            s = "U"  # yuvarlak ünlü yanında çift dudak: diş-dudak çizimi yanlış okunur
        elif IC[h] in ("S", "L") and sonra and sonra in YUVARLAK:
            s = "U"  # dudak ünlüden önce yuvarlanır
        else:
            s = IC[h]
        ic.append(s)
    return ic


def _agirlik(h):
    """Göreli ses süresi (kaba sezgisel; ölçülmüş değer değil). Yalnız kelime/ada içi dağıtımda kullanılır."""
    return 1.0 if h in UNLU else 0.9 if h in "szşjcçfv" else 0.7 if h in "pbmtdnkg" else 0.4 if h == "r" else 0.6


def _dagit(harfler, a, b):
    ic, w = siniflandir(harfler), [_agirlik(h) for h in harfler]
    toplam, t, cik = sum(w), a, []
    for h, s, x in zip(harfler, ic, w):
        son = t + (b - a) * x / toplam
        cik.append({"a": t, "b": son, "harf": h, "ic": s})
        t = son
    return cik


# ---------- zamanlama kaynakları ----------

def _zamandan(veri, sozluk, uyarilar, adalar=None):
    if isinstance(veri, dict) and isinstance(veri.get("alignment"), dict):
        veri = veri["alignment"]
    if isinstance(veri, dict) and "characters" in veri:
        return _karakterden(veri, sozluk, uyarilar)
    if isinstance(veri, dict) and "transcription" in veri:
        veri = _whisper_cpp(veri["transcription"], uyarilar)
        if adalar is None:
            uyarilar.append("WHISPER kelime bitişleri duraklamayı da içerir (sessizlikte ağız açık kalır); --wav ekle")
    elif isinstance(veri, dict) and "segments" in veri:
        veri = [w for s in veri["segments"] for w in s.get("words", [])]
    elif isinstance(veri, dict) and "words" in veri:
        veri = veri["words"]
    if not isinstance(veri, list):
        raise GirdiHatasi("tanınmayan zamanlama biçimi (beklenen: kelime listesi, words, segments[].words, "
                          "transcription[].offsets ya da characters)")
    kelimeler = []
    for w in veri:
        yazi = str(w.get("word", w.get("text", ""))).strip() if isinstance(w, dict) else ""
        if not yazi or w.get("type") in ("spacing", "audio_event"):
            continue
        try:
            a, b = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            raise GirdiHatasi("kelimede start/end yok: %r" % (w,))
        if not (math.isfinite(a) and math.isfinite(b)):  # Infinity/NaN: --wav olsa da olmasa da girdi hatası
            raise GirdiHatasi("kelimede start/end sonlu sayı değil: %r" % (w,))
        kelimeler.append((yazi, a, b))
    tum_buyuk = all(y == y.upper() for y, _, _ in kelimeler)
    if adalar is not None:
        return _adalara_yay(kelimeler, adalar, sozluk, uyarilar, tum_buyuk)
    sesler = []
    for yazi, a, b in kelimeler:
        harfler = [h for x in birimle(yazi, sozluk, uyarilar, tum_buyuk) for h in harflestir(x["okunus"])]
        if harfler:
            sesler += _dagit(harfler, a, b)
    return sesler


def _whisper_cpp(bolumler, uyarilar):
    """whisper.cpp JSON'u (-oj / -ojf): offsets milisaniye. Kelime listesine çevirir."""
    kelimeler = []
    for b in bolumler:
        try:
            metin, a, son = b["text"].strip(), b["offsets"]["from"] / 1000, b["offsets"]["to"] / 1000
        except (KeyError, TypeError, AttributeError):
            raise GirdiHatasi("whisper.cpp bölümünde text/offsets yok: %r" % (b,))
        parca = []
        for t in b.get("tokens") or []:  # -ojf: parçalar; boşlukla başlayan yeni kelime
            yazi = str(t.get("text", ""))
            if "offsets" not in t or re.fullmatch(r"\[_.*\]", yazi.strip()) or not yazi.strip():
                continue
            if parca and not yazi.startswith(" "):
                parca[-1]["word"] += yazi
                parca[-1]["end"] = t["offsets"]["to"] / 1000
            else:
                parca.append({"word": yazi.strip(), "start": t["offsets"]["from"] / 1000, "end": t["offsets"]["to"] / 1000})
        if parca and " ".join(k["word"] for k in parca) == " ".join(metin.split()):
            kelimeler += parca
        else:
            if len(metin.split()) > 1:
                uyarilar.append("WHISPER çok kelimeli bölüm aralığına yayıldı; kelime zamanı için: whisper-cli -ml 1 -sow -oj")
            kelimeler.append({"word": metin, "start": a, "end": son})
    return kelimeler


def _karakterden(v, sozluk, uyarilar):
    try:
        ch, bs, es = v["characters"], v["character_start_times_seconds"], v["character_end_times_seconds"]
    except KeyError as e:
        raise GirdiHatasi("karakter hizasında alan eksik: %s" % e)
    if not len(ch) == len(bs) == len(es):
        raise GirdiHatasi("karakter ve zaman dizileri aynı uzunlukta değil")
    tum = "".join(ch)
    tum_buyuk, sesler, i, n = tum == tum.upper(), [], 0, len(ch)
    while i < n:
        if ch[i].isspace():
            i += 1
            continue
        j = i
        while j < n and not ch[j].isspace():
            j += 1
        okunus = [h for x in birimle("".join(ch[i:j]), sozluk, uyarilar, tum_buyuk) for h in harflestir(x["okunus"])]
        tek = [(h, k) for k in range(i, j) for h in harflestir(ch[k])]
        if okunus and [h for h, _ in tek] == okunus:  # düz kelime: her harf kendi zamanında
            ic = siniflandir(okunus)
            for sira, (h, k) in enumerate(tek):
                ayni = [s for s, (_, kk) in enumerate(tek) if kk == k]
                pay = (float(es[k]) - float(bs[k])) / len(ayni)
                a = float(bs[k]) + pay * ayni.index(sira)
                sesler.append({"a": a, "b": a + pay, "harf": h, "ic": ic[sira]})
        elif okunus:  # sayı, kısaltma, sözlük: okunuş kelimenin aralığına yayılır
            sesler += _dagit(okunus, float(bs[i]), float(es[j - 1]))
        i = j
    return sesler


def _hece(b):
    return max(1, sum(1 for h in harflestir(b["okunus"]) if h in UNLU))


def _adalardan(metin, adalar, sozluk, uyarilar, tum_buyuk=None):
    birimler = birimle(metin, sozluk, uyarilar, tum_buyuk)
    if not birimler:
        raise GirdiHatasi("metinde okunacak harf yok")
    if not adalar:
        raise GirdiHatasi("seste konuşma adası bulunamadı (sessiz dosya ya da --esik-db çok yüksek)")
    adalar = [list(a) for a in adalar]
    while len(adalar) > len(birimler):  # kelimeden çok ada: en dar aralık birleşir
        i = min(range(len(adalar) - 1), key=lambda i: adalar[i + 1][0] - adalar[i][1])
        adalar[i][1] = adalar.pop(i + 1)[1]
        uyarilar.append("ADA kelimeden çok ses adası vardı; en dar aralık birleştirildi")
    sesler, k = [], 0
    for (a, b), adet in zip(adalar, _paylastir([_hece(x) for x in birimler], [b - a for a, b in adalar])):
        sesler += _dagit([h for x in birimler[k:k + adet] for h in harflestir(x["okunus"])], a, b)
        k += adet
    return sesler


def _paylastir(hece, sureler):
    """Birimleri sırayla aralıklara böler (aralık <= birim): her aralığa en az bir birim, hece payı süre payını izler.
    Dönen: aralık başına birim sayısı."""
    toplam_hece, toplam_sure = sum(hece), sum(sureler)
    adetler, k, gecen_hece, gecen_sure = [], 0, 0, 0.0
    for sira, sure in enumerate(sureler):
        kalan = len(sureler) - sira - 1
        gecen_sure += sure
        # whisper bir kelimeye 0 ms verebilir: süre yoksa heceler ilk adaya düşer, kare ızgarası sonra yer açar
        hedef = toplam_hece * gecen_sure / toplam_sure if toplam_sure > 0 else toplam_hece
        ilk = k
        while k < len(hece) - kalan and (k == ilk or kalan == 0 or gecen_hece + hece[k] / 2 <= hedef):
            gecen_hece += hece[k]
            k += 1
        adetler.append(k - ilk)
    return adetler


def _adalara_yay(kelimeler, adalar, sozluk, uyarilar, tum_buyuk):
    """Kelime zamanı + wav: ses adası esas, kelime zamanı ipucu. Kelime en çok örtüştüğü adaya yazılır (sese
    değmiyorsa en yakınına; sıra geri dönmez), çok kelimeli bölüm değdiği adalara hece sayısıyla bölünür. Her ada
    kelimelerine baştan sona paylaştırılır: ağız yalnız ses varken oynar. Kelimenin payı, ipucu süresi ile harf
    ağırlığına düşen sürenin büyüğüdür: ipucu kelimeyi uzatır ama ezemez (gerçek kayıtta 6 harfe 150 ms, 2 harfe
    0 ms yazıldı; o hızda ilk ünlü tek karede kalıyordu)."""
    if not adalar:
        raise GirdiHatasi("seste konuşma adası bulunamadı (sessiz dosya ya da --esik-db çok yüksek)")
    yuk, son, tasinan = [[] for _ in adalar], 0, []
    for yazi, a, b in kelimeler:
        birimler = birimle(yazi, sozluk, uyarilar, tum_buyuk)
        if not birimler:
            continue
        ort = [max(0.0, min(b, y) - max(a, x)) for x, y in adalar]
        uzak = [max(x - b, a - y) for x, y in adalar]
        parca = [i for i in range(son, len(adalar)) if ort[i] >= 0.06]  # 60 ms'den kısa kırıntı: komşuya taşan sınır
        if not 1 < len(parca) <= len(birimler):
            parca = [min(range(son, len(adalar)), key=lambda i: (-ort[i], uzak[i], -i))]
            if uzak[parca[0]] > 0:
                tasinan.append(a)
        hece, k = [_hece(x) for x in birimler], 0
        for i, adet in zip(parca, _paylastir(hece, [ort[i] for i in parca])):
            for x, n in zip(birimler[k:k + adet], hece[k:k + adet]):
                yuk[i].append((harflestir(x["okunus"]), (ort[i] or b - a) * n / sum(hece[k:k + adet])))
            k += adet
        son = parca[-1]
    if tasinan:
        uyarilar.append("KELIME %d kelimenin zamanı sese değmiyordu, en yakın ses adasına yazıldı (ilki %.2f sn); "
                        "kayıt ve --esik-db doğru mu" % (len(tasinan), tasinan[0]))
    bos = [x for (x, _), ada in zip(adalar, yuk) if not ada]
    if bos:
        uyarilar.append("ADA %d ses adasına kelime düşmedi (nefes, gürültü ya da eksik metin), ağız kapalı kalır "
                        "(ilki %.2f sn)" % (len(bos), bos[0]))
    sesler = []
    for (x, y), ada in zip(adalar, yuk):
        agir = [sum(_agirlik(h) for h in harfler) for harfler, _ in ada]
        pay = [max(ipucu, (y - x) * w / sum(agir)) for (_, ipucu), w in zip(ada, agir)]
        t = x
        for (harfler, _), p in zip(ada, pay):
            bitis = t + (y - x) * p / sum(pay)
            sesler += _dagit(harfler, t, bitis)
            t = bitis
    return sesler


def _suredan(metin, sure, sozluk, uyarilar):
    birimler = birimle(metin, sozluk, uyarilar)
    if not birimler:
        raise GirdiHatasi("metinde okunacak harf yok")
    durak = [DURAK.get(b["duraklama"], 0.0) for b in birimler[:-1]] + [0.0]
    if sum(durak) > 0.25 * sure:  # duraklama sürenin dörtte birini geçmez
        durak = [d * 0.25 * sure / sum(durak) for d in durak]
    harfler = [harflestir(b["okunus"]) for b in birimler]
    birim_sure = (sure - sum(durak)) / sum(_agirlik(h) for hs in harfler for h in hs)
    sesler, t = [], 0.0
    for hs, d in zip(harfler, durak):
        son = t + birim_sure * sum(_agirlik(h) for h in hs)
        sesler += _dagit(hs, t, son)
        t = son + d
    return sesler


def ses_adalari(yol, esik_db=-28.0):
    """PCM wav -> ([(başlangıç, bitiş)], toplam süre). 10 ms RMS; eşik = 95. yüzdelik RMS + esik_db."""
    gecici = None
    try:
        try:
            w = wave.open(yol, "rb")
        except (wave.Error, EOFError):
            ff = shutil.which("ffmpeg")
            komut = ["ffmpeg", "-v", "error", "-y", "-i", yol, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le"]
            if not ff:
                raise GirdiHatasi("PCM wav değil ve ffmpeg yok; önce çevir: %s ses.wav" % " ".join(komut))
            fd, gecici = tempfile.mkstemp(suffix=".wav")
            os.close(fd)
            if subprocess.run(komut + [gecici]).returncode:
                raise GirdiHatasi("ffmpeg sesi çeviremedi: %s" % yol)
            w = wave.open(gecici, "rb")
        with w:
            kanal, gen, hiz, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            ham = w.readframes(n)
    except OSError as e:
        raise GirdiHatasi("ses okunamadı: %s" % e)
    finally:
        if gecici and os.path.exists(gecici):
            os.unlink(gecici)
    adim = max(1, hiz // 8000)  # 8 kHz yeter; ilk kanal
    if gen == 1:
        ornek = [b - 128 for b in ham[::kanal * adim]]
    elif gen == 3:
        ornek = [int.from_bytes(ham[i:i + 3], "little", signed=True) for i in range(0, len(ham) - 2, 3 * kanal * adim)]
    elif gen in (2, 4):
        dizi = array.array("h" if gen == 2 else "i")
        dizi.frombytes(ham[:len(ham) // gen * gen])
        if sys.byteorder == "big":
            dizi.byteswap()
        ornek = dizi[::kanal * adim]
    else:
        raise GirdiHatasi("desteklenmeyen örnek genişliği: %d bayt" % gen)
    pencere = max(1, round(hiz / adim * 0.01))
    rms = [math.sqrt(sum(x * x for x in ornek[i:i + pencere]) / pencere) for i in range(0, len(ornek), pencere)]
    sure = n / hiz
    if not rms or max(rms) <= 0:
        return [], sure
    esik = sorted(rms)[int(0.95 * (len(rms) - 1))] * 10 ** (esik_db / 20)
    adim_sn, adalar = pencere * adim / hiz, []
    for i, r in enumerate(rms):
        if r > esik:
            a, b = i * adim_sn, min(sure, (i + 1) * adim_sn)
            if adalar and a - adalar[-1][1] < BOSLUK:
                adalar[-1][1] = b
            else:
                adalar.append([a, b])
    return [(a, b) for a, b in adalar if b - a >= 0.06], sure


# ---------- eş-sesletim ----------

def _birlestir(seg):
    cik = []
    for s in seg:
        if s["b"] - s["a"] <= 1e-9:
            continue
        if cik and cik[-1]["sekil"] == s["sekil"]:
            o = cik[-1]
            o.update(b=s["b"], harf=o["harf"] + s["harf"], onc=max(o["onc"], s["onc"]), kilit=o["kilit"] and s["kilit"])
        else:
            cik.append(dict(s))
    return cik


def _en_kisa(seg, enk, taban, fps=None, capali=False):
    """En kısa tutma (enk); dudak sesleri sıkışınca taban'a (1 kare) iner ama asla düşmez.
    Kapanış (onc 4) ve f/v (3) komşunun fazlasıyla büyür; ünlü (2) ünlü komşunun fazlasını alır, fazla yoksa ona karışır;
    zayıf ünsüz (1) komşularına bölünür; kısa sessizlik (0) önceki şekle katılır. fps: sınırlar kare ızgarasında.
    capali: sessizlikler kayıttan ölçülmüş; kısa tutuş SOLDAKİ sessizlikten süre almaz (ağız sesten önce açılırdı).
    Sağdaki sessizlikten alır: ağız erken açılmaz, yalnız geç kapanır (tek ünlülü kısa ada 1 karede kalmasın)."""
    seg = _birlestir(seg)
    for _ in range(20 * len(seg) + 100):  # her tur bir tutuşu siler, doyurur ya da kilitler; sınır asılı kalmaya karşı
        aday = [i for i, s in enumerate(seg) if not s["kilit"] and s["b"] - s["a"] < enk - EPS]
        if not aday:
            return seg
        i = min(aday, key=lambda i: (seg[i]["onc"], seg[i]["b"] - seg[i]["a"]))
        s = seg[i]
        sol = seg[i - 1] if i else None
        sag = seg[i + 1] if i + 1 < len(seg) else None
        ks = [k for k in (sol, sag) if k]

        def eksik(hedef=enk):
            return hedef - (s["b"] - s["a"])

        def al(k, kalsin, hedef=enk):
            m = min(eksik(hedef), k["b"] - k["a"] - kalsin)
            if m > 0 and k is sol:
                k["b"] -= m
                s["a"] -= m
            elif m > 0:
                k["a"] += m
                s["b"] += m

        def dus(alanlar):
            if len(alanlar) == 2:
                orta = (s["a"] + s["b"]) / 2
                sol["b"] = sag["a"] = int(orta * fps + 0.5) / fps if fps else orta
            elif alanlar[0] is sol:
                sol["b"] = s["b"]
            else:
                sag["a"] = s["a"]
            s["a"] = s["b"]

        if not ks:
            s["kilit"] = True
        elif s["onc"] == 0:
            dus([sol or sag])
        else:
            for k in sorted(ks, key=lambda k: k["onc"]):  # önce alt öncelikli komşunun fazlası
                if k["onc"] < s["onc"] and not (capali and k["onc"] == 0 and k is sol):
                    al(k, 0 if k["onc"] == 0 else enk)
            if eksik() > EPS and s["onc"] >= 3:
                for k in sorted(ks, key=lambda k: k["onc"]):
                    if k["onc"] == 1:
                        al(k, 0)
                    elif k["onc"] == 2:  # ünlüyü en kısa tutmanın altına yalnız 1 kareye ulaşmak için iter
                        al(k, taban, taban)
                s["kilit"] = eksik() > EPS
            elif eksik() > EPS and s["onc"] == 2:
                unlu = [k for k in ks if k["onc"] == 2]
                for k in unlu:  # önce ünlü komşunun fazlası: kapanışa süre veren ünlü ("bu ka…") komşusuna karışıp kaybolmasın
                    al(k, enk)
                if eksik() <= EPS:
                    pass
                elif unlu:
                    dus(unlu)
                else:
                    for k in sorted(ks, key=lambda k: (k["onc"], k["a"] - k["b"])):
                        if k["onc"] == 1:
                            al(k, 0)
                        elif k["onc"] >= 3:  # dudak sesi 1 kareye iner, ünlü 2 karesini bulur
                            al(k, taban)
                    s["kilit"] = eksik() > EPS
            elif eksik() > EPS:
                alan = [k for k in ks if k["onc"] > 0]
                ayni = len(ks) == 2 and sol["sekil"] == sag["sekil"]
                if not alan or (ayni and sol["onc"] >= 3):
                    s["kilit"] = True  # düşerse iki kapanış tek kapanışa karışır
                elif ayni and sum(max(0.0, k["b"] - k["a"] - enk) for k in ks) >= eksik():
                    al(sol, enk)  # iki yanı aynı şekil: düşerse ağız donar, komşuların fazlasıyla büyür
                    al(sag, enk)
                else:
                    dus(alan)
        seg = _birlestir(seg)
    raise RuntimeError("en kısa tutma yakınsamadı (hata: bildir)")


def _izgaraya(seg, fps, n):
    """Sınırları kare ızgarasına oturtur. Dudak sesi ve ünlü (onc >= 2) yuvarlamada kaybolmaz: en az
    1 kare alır, gerekirse sonraki sınırı bir kare iter; itilen pay ilk uzun tutuşta ya da düşen zayıf ünsüzde erir."""
    sonra, t = sum(1 for s in seg if s["onc"] >= 2), 0
    for i, s in enumerate(seg):
        gerek = 1 if s["onc"] >= 2 else 0
        sonra -= gerek
        son = n if i == len(seg) - 1 else int(s["b"] * fps + 0.5)
        son = max(t, min(max(son, t + gerek), n - sonra))
        s["a"], s["b"], t = t / fps, son / fps, son
    return _birlestir(seg)


def _sessizlikte_acik(seg, adalar, son, kapali):
    """seg [(a, b, şekil)], sıralı. Ses yokken açık duran ağız: sessizlik başına ilki, [(t, sessizlik başı, sonu, şekil)]."""
    cik, sinirlar = [], [0.0] + [x for ada in adalar for x in ada] + [son]
    for x, y in zip(sinirlar[0::2], sinirlar[1::2]):  # sessizlikler
        ic_a, ic_b = x + 0.085, y - 0.125  # kapanma ve erken açılma payı
        if y - x < BOSLUK or ic_b <= ic_a:
            continue
        for a, b, s in seg:
            if s not in kapali and min(b, ic_b) - max(a, ic_a) > EPS:
                cik.append((max(a, ic_a), x, y, s))
                break
    return cik


def _arti(ad, deger):
    """Süre ve kare hızı: sonlu ve sıfırdan büyük; değilse bölme, dizin ve JSON sessizce bozulur."""
    if isinstance(deger, bool) or not isinstance(deger, (int, float)) or not math.isfinite(deger) or deger <= 0:
        raise GirdiHatasi("%s sıfırdan büyük, sonlu bir sayı olmalı: %r" % (ad, deger))
    return deger


def en_kisa_kare(fps):
    return max(1, round(fps / 12))  # 12 fps: 1 kare, 24 fps: 2 kare (ikili çekim) = 83 ms


def cevir(metin=None, zaman=None, wav=None, sure=None, kume="tr", cizim=9, fps=None, one_al=0.04,
          sozluk=None, esik_db=-28.0):
    """Çizelge üretir. Dönen sözlük: cizelge [{t,sure,sekil,harf}], sure, kume, uyarilar; fps verilirse kareler."""
    if (kume, cizim) not in ESLEME:
        raise GirdiHatasi("küme/çizim yok: %s/%s (tr: 9, 7, 4; rhubarb: 9)" % (kume, cizim))
    if sure is not None:
        _arti("--sure", sure)
    if fps is not None:
        _arti("--fps", fps)
    if sozluk is not None and not (isinstance(sozluk, dict) and all(isinstance(v, str) for v in sozluk.values())):
        raise GirdiHatasi('sözlük {"kelime": "okunuş"} biçiminde olmalı')
    uyarilar, adalar = [], None
    if zaman is not None:
        adalar, ses_sure = ses_adalari(wav, esik_db) if wav else (None, 0.0)
        sesler = _zamandan(zaman, sozluk, uyarilar, adalar)
        toplam = max([s["b"] for s in sesler] + [sure or 0.0, ses_sure])
    elif metin and wav:
        adalar, toplam = ses_adalari(wav, esik_db)
        sesler = _adalardan(metin, adalar, sozluk, uyarilar)
    elif metin and sure:
        sesler, toplam = _suredan(metin, float(sure), sozluk, uyarilar), float(sure)
    else:
        raise GirdiHatasi("zamanlama kaynağı gerek: --zaman, ya da --metin ile --wav ya da --sure")
    if not sesler:
        raise GirdiHatasi("okunacak harf yok")

    esleme, seg, t = ESLEME[(kume, cizim)], [], 0.0

    def ekle(a, b, ic, harf):
        sekil, onc = esleme.get(ic, ic), ONCELIK[ic]
        if kume == "tr" and onc >= 3 and ONCELIK[sekil] < 3:  # rhubarb harfleri (A = kapalı) ONCELIK adlarıyla çakışır
            onc = ONCELIK[sekil]  # f/v dudak çizimi olmayan sette S'dir: 1 kareye inemez, denetle de 2 kare ister
        seg.append({"a": a, "b": b, "sekil": sekil, "harf": harf, "onc": onc, "kilit": False})

    for s in sorted(sesler, key=lambda s: s["a"]):  # one_al: ağız sesten önce yola çıkar
        a = max(s["a"] - one_al, t)
        b = max(s["b"] - one_al, a + 0.001)
        if a - t >= BOSLUK or (not seg and a > t):
            ekle(t, a, "IDLE", "")
        elif seg:
            seg[-1]["b"] = a  # kısa boşluk: önceki şekil sürer
        ekle(a, b, s["ic"], s["harf"])
        t = b
    toplam = max(toplam, t)
    if toplam - t >= BOSLUK + one_al:
        ekle(t, toplam, "IDLE", "")
    seg[-1]["b"] = toplam

    kfps = fps or 24
    kare = en_kisa_kare(kfps)
    enk, taban = kare / kfps, 1 / kfps
    capali = wav is not None
    seg = _en_kisa(seg, enk, taban, capali=capali)
    if fps:  # tutuşlar tam kare: aynı fps'te denetim ve rig aynı şeyi görür
        n = max(1, math.ceil(toplam * fps - 1e-9))
        seg = _en_kisa(_izgaraya(seg, fps, n), enk, taban, fps, capali)
        for s in seg:
            s["a"], s["b"] = int(s["a"] * fps + 0.5) / fps, int(s["b"] * fps + 0.5) / fps
        seg[-1]["b"] = toplam
    kisa = [s for s in seg[1:-1] if s["b"] - s["a"] < (taban if s["onc"] >= 3 else enk) - 5e-4]
    if kisa:
        uyarilar.append("HIZLI %d tutuş en kısa tutmanın (%d kare @%g fps) altında kaldı, ilki %.2f sn: konuşma bu "
                        "kare hızı için fazla hızlı; denetle de bunu bulgu sayar" % (len(kisa), kare, kfps, kisa[0]["a"]))
    if adalar:
        for t, x, y, sekil in _sessizlikte_acik([(s["a"], s["b"], s["sekil"]) for s in seg], adalar, toplam,
                                                set().union(*KAPALI[kume])):
            uyarilar.append("SESSIZ-ACIK ses yok (%.2f–%.2f sn) ama ağız %.2f sn'de %s: konuşma bu kare hızında adaya "
                            "sığmadı, sessizliğe taştı; denetle de bunu bulgu sayar" % (x, y, t, sekil))

    sonuc = {"kume": kume, "cizim": cizim, "fps": fps, "en_kisa_kare": kare, "sure": round(toplam, 4),
             "cizelge": [{"t": round(s["a"], 4), "sure": round(s["b"] - s["a"], 4), "sekil": s["sekil"], "harf": s["harf"]}
                         for s in seg],
             "uyarilar": sorted(set(uyarilar))}
    if kume == "rhubarb":
        sonuc["metadata"] = {"duration": round(toplam, 2)}
        sonuc["mouthCues"] = [{"start": round(s["a"], 2), "end": round(s["b"], 2), "value": s["sekil"]} for s in seg]
    if fps:
        kareler = [None] * n
        for s in seg:
            for i in range(int(s["a"] * fps + 0.5), min(n, int(s["b"] * fps + 0.5))):
                kareler[i] = s["sekil"]
        for s in seg:  # kareye sığmayan kapanış yine de bir kare alır
            ilk = min(n - 1, int(s["a"] * fps + 0.5))
            if s["onc"] == 4 and s["sekil"] not in kareler[ilk:max(ilk + 1, int(s["b"] * fps + 0.5))]:
                kareler[ilk] = s["sekil"]
        for i in range(n):
            if kareler[i] is None:
                kareler[i] = kareler[i - 1] if i else seg[0]["sekil"]
        sonuc["kareler"] = kareler
    return sonuc


# ---------- denetim ----------

def denetle(veri, metin=None, wav=None, fps=None, donuk=0.5, sozluk=None, kume=None, esik_db=-28.0):
    """Çizelgeyi sınar. Dönen: (bulgular [(kod, t, mesaj)], atlananlar [(kod, neden)])."""
    ogeler = veri
    if isinstance(veri, dict):
        fps = fps or veri.get("fps")
        kume = kume or veri.get("kume") or ("rhubarb" if "mouthCues" in veri and "cizelge" not in veri else None)
        ogeler = veri.get("cizelge", veri.get("mouthCues"))
    if not isinstance(ogeler, list) or not ogeler:
        raise GirdiHatasi("çizelge boş ya da tanınmıyor (beklenen: cizelge, mouthCues ya da düz liste)")
    seg = []
    for o in ogeler:
        try:
            if "sekil" in o:
                seg.append((float(o["t"]), float(o["t"]) + float(o["sure"]), o["sekil"]))
            else:
                seg.append((float(o["start"]), float(o["end"]), o["value"]))
        except (KeyError, TypeError, ValueError):
            raise GirdiHatasi("çizelge öğesi okunamadı: %r" % (o,))
    seg.sort()
    kume = kume or ("rhubarb" if "value" in ogeler[0] else "tr")
    if kume not in KAPALI:
        raise GirdiHatasi("küme tanınmıyor: %r (tr, rhubarb)" % (kume,))
    fps = _arti("--fps", fps or 24)
    # Kendi çizelgemiz 0,1 ms'ye yuvarlıdır; start/end/value (Rhubarb) 0,01 sn'ye: iki uçta 5'er ms kayabilir.
    pay = 5e-4 if "sekil" in ogeler[0] else 0.0105
    kapanis, bosta = KAPALI[kume]
    kapali = kapanis | bosta
    ayirt = any(s in bosta for _, _, s in seg)  # boşta ile kapanış ayrı çizim mi
    bulgu, atlanan = [], []

    dudak_sesi = {"tr": {"MBP", "FV"}, "rhubarb": {"A", "G"}}[kume]  # sıkışınca 1 kare olabilir
    for a, b, s in seg[1:-1]:
        kare = 1 if s in dudak_sesi else en_kisa_kare(fps)
        if b - a < kare / fps - pay:
            bulgu.append(("HIZLI", a, "%s %.0f ms tutuluyor; %g fps'te en az %.0f ms (%d kare)"
                          % (s, (b - a) * 1000, fps, kare / fps * 1000, kare)))

    adalar = None
    if wav:
        adalar, ses_sure = ses_adalari(wav, esik_db)

    def konusmada(a, b):
        return sum(max(0.0, min(b, y) - max(a, x)) for x, y in adalar) if adalar is not None else b - a

    for a, b, s in seg:
        if s not in kapali and konusmada(a, b) > donuk + EPS:
            bulgu.append(("DONUK", a, "%s %.2f sn kıpırtısız (sınır %.2f sn)" % (s, b - a, donuk)))

    if metin:
        harfler = "".join(h for x in birimle(metin, sozluk) for h in harflestir(x["okunus"]))
        beklenen = len(re.findall("[pbm]+", harfler))
        sayilan = kapanis if ayirt else kapali
        bulunan = sum(1 for a, b, s in seg if s in sayilan and (b - a) * fps >= 0.5)
        if bulunan < beklenen:
            bulgu.append(("KAPANIS", 0.0, "metinde %d dudak kapanışı (p/b/m) var, çizelgede %d kapalı tutuş" % (beklenen, bulunan)))
    else:
        atlanan.append(("KAPANIS", "metin verilmedi"))

    if adalar is None:
        atlanan += [("SESSIZ-ACIK", "wav verilmedi"), ("KAYMA", "wav verilmedi")]
        return bulgu, atlanan

    for t, x, y, s in _sessizlikte_acik(seg, adalar, max(ses_sure, seg[-1][1]), kapali):
        bulgu.append(("SESSIZ-ACIK", t, "ses yok (%.2f–%.2f sn) ama ağız %s" % (x, y, s)))

    konusma = (lambda s: s not in bosta) if ayirt else (lambda s: s not in kapali)
    baslangic = [a for i, (a, b, s) in enumerate(seg) if konusma(s) and (i == 0 or not konusma(seg[i - 1][2]))]
    gec = max(0.045, 1 / fps) + (0 if ayirt else 0.10)  # kapanışla başlayan söz geç açılır
    erken = max(0.125, 1.5 / fps)
    for x, _ in adalar:
        yakin = [a for a in baslangic if abs(a - x) <= 0.3]
        if yakin:
            d = min(yakin, key=lambda a: abs(a - x)) - x
            if d > gec + EPS or d < -erken - EPS:
                bulgu.append(("KAYMA", x, "ses %.2f sn'de başlıyor, ağız %.0f ms %s" % (x, abs(d) * 1000, "geç" if d > 0 else "erken")))
        elif any(not konusma(s) and min(b, x + 0.3) - max(a, x - 0.3) > EPS for a, b, s in seg):
            bulgu.append(("KAYMA", x, "ses %.2f sn'de başlıyor, ±0,3 sn içinde ağız açılışı yok" % x))
    return sorted(bulgu, key=lambda b: (b[1], b[0])), atlanan


# ---------- komut satırı ----------

def _json_oku(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise GirdiHatasi("%s okunamadı: %s" % (yol, e))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = p.add_subparsers(dest="komut", required=True)
    c = alt.add_parser("cevir", help="metin + zamanlama -> çizelge")
    d = alt.add_parser("denetle", help="çizelgeyi sına; bulgu varsa çıkış 1")
    d.add_argument("cizelge")
    for a in (c, d):
        a.add_argument("--metin")
        a.add_argument("--metin-dosya")
        a.add_argument("--wav", help="kuru konuşma kaydı (müziksiz)")
        a.add_argument("--fps", type=float)
        a.add_argument("--sozluk", help='okunuş sözlüğü JSON: {"nasa": "nasa", "ibm": "ay bi em"}')
        a.add_argument("--esik-db", type=float, default=-28.0, help="sessizlik eşiği, yüksek sese göre dB (varsayılan -28)")
    c.add_argument("--zaman", help="kelime ya da karakter zamanlı JSON")
    c.add_argument("--sure", type=float, help="toplam süre, sn")
    c.add_argument("--kume", choices=["tr", "rhubarb"], default="tr")
    c.add_argument("--cizim", type=int, choices=[9, 7, 4], default=9, help="tr kümesinde ağız çizimi sayısı")
    c.add_argument("--one-al", type=float, default=0.04, help="ağzın sesten önce başlama payı, sn (varsayılan 0.04)")
    c.add_argument("-o", "--cikti")
    d.add_argument("--kume", choices=["tr", "rhubarb"])
    d.add_argument("--donuk", type=float, default=0.5, help="açık ağzın kıpırtısız kalabileceği süre, sn")
    a = p.parse_args(argv)
    try:
        metin = a.metin
        if a.metin_dosya:
            try:
                with open(a.metin_dosya, encoding="utf-8") as f:
                    metin = f.read()
            except OSError as e:
                raise GirdiHatasi("metin okunamadı: %s" % e)
        sozluk = _json_oku(a.sozluk) if a.sozluk else None
        if a.komut == "cevir":
            sonuc = cevir(metin=metin, zaman=_json_oku(a.zaman) if a.zaman else None, wav=a.wav, sure=a.sure,
                          kume=a.kume, cizim=a.cizim, fps=a.fps, one_al=a.one_al, sozluk=sozluk, esik_db=a.esik_db)
            for u in sonuc["uyarilar"]:
                print("UYARI " + u, file=sys.stderr)
            yazi = json.dumps(sonuc, ensure_ascii=False, indent=1, allow_nan=False)
            if a.cikti:
                try:
                    with open(a.cikti, "w", encoding="utf-8") as f:
                        f.write(yazi + "\n")
                except OSError as e:
                    raise GirdiHatasi("çıktı yazılamadı: %s" % e)
                print("%s: %d tutuş, %.2f sn" % (a.cikti, len(sonuc["cizelge"]), sonuc["sure"]), file=sys.stderr)
            else:
                print(yazi)
            return 0
        bulgu, atlanan = denetle(_json_oku(a.cizelge), metin=metin, wav=a.wav, fps=a.fps, donuk=a.donuk,
                                 sozluk=sozluk, kume=a.kume, esik_db=a.esik_db)
        for kod, t, mesaj in bulgu:
            print("BULGU   %-11s %7.2f sn  %s" % (kod, t, mesaj))
        for kod, neden in atlanan:
            print("ATLANDI %-11s %s" % (kod, neden))
        print("%d bulgu, %d sınama atlandı" % (len(bulgu), len(atlanan)))
        return 1 if bulgu else 0
    except GirdiHatasi as e:
        print("HATA " + str(e), file=sys.stderr)
        return 2
    except (KeyError, TypeError, AttributeError, ValueError, IndexError, ArithmeticError) as e:
        # Beklenmeyen biçimdeki JSON (eksik alan, null zaman, yanlış tip) iz dökmez: girdi hatasıdır.
        print("HATA girdi beklenen biçimde değil (%s: %s)" % (type(e).__name__, e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
