#!/usr/bin/env python3
"""Türkçe şarkı sözünü ölçer: satır başına hece, bölüm içinde ölçü sapması, kafiye şeması, söylenmesi zor yerler.

python3 hece.py sozler.txt [--json]

Bölümler `[Verse 1]` gibi köşeli etiketle ya da boş satırla ayrılır. Parantez içi (geri vokal) sayılmaz;
yalnız parantezden oluşan satır söz satırı değildir, atlanır.
Ölçmez: vurgu, ezgiye oturma, anlam. Türkçede hece sayısı ünlü sayısıdır; alıntı kelimelerde de böyle sayılır.
Kafiye, satır sonlarındaki ortak ses sayısıdır (redif ayrılmaz): 1 yarım, 2 tam, 3+ zengin; şemada 2 ve üstü eş sayılır.
Çıkış: 0 uyarı yok · 1 uyarı var · 2 dosya verilmedi ya da okunamadı.
"""
import json, re, sys
from collections import Counter

UNLU = set("aeıioöuüâîû")
HARF = "abcçdefgğhıijklmnoöprsştuüvyzâîûqwx"


def kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def temiz(satir):
    return re.sub(r"\([^)]*\)", " ", satir)


def hece_say(satir):
    return sum(c in UNLU for c in kucuk(temiz(satir)))


def son(satir):
    return "".join(c for c in kucuk(temiz(satir)) if c in HARF)


def ortak_son(a, b):
    a, b, n = son(a), son(b), 0
    while n < min(len(a), len(b)) and a[-1 - n] == b[-1 - n]:
        n += 1
    return n


def zor(satir):
    """Kelime sınırını aşan üç ve üstü ünsüz yığını: hızlı söylenirken dil takılır."""
    s = re.sub(r"[^%s ]" % HARF, "", kucuk(temiz(satir)))
    return [m.group(0).strip() for m in re.finditer(r"[^ %s]+ [^ %s]{2,}|[^ %s]{2,} [^ %s]+" % (("".join(UNLU),) * 4), s)]


def coz(metin):
    bolumler, ad, satirlar = [], None, []

    def kapat():
        if satirlar:
            bolumler.append({"ad": ad or f"Bölüm {len(bolumler) + 1}", "satirlar": list(satirlar)})
        satirlar.clear()

    for ham in metin.splitlines():
        s = ham.strip()
        m = re.fullmatch(r"\[(.+?)\]", s)
        if m or not s:
            kapat()
            ad = m.group(1) if m else None
            continue
        if not temiz(s).strip():  # yalnız geri vokal: "(oooh oooh)"
            continue
        satirlar.append({"metin": s, "hece": hece_say(s)})
    kapat()
    for b in bolumler:
        sayilar = [s["hece"] for s in b["satirlar"]]
        olagan = Counter(sayilar).most_common(1)[0][0]
        b["olagan"], b["uyarilar"], harfler, uclar = olagan, [], [], []
        for i, s in enumerate(b["satirlar"]):
            if len(sayilar) >= 3 and abs(s["hece"] - olagan) > 2:
                b["uyarilar"].append(f"{i + 1}. satır {s['hece']} hece; bölümde olağan {olagan}. Ezgiye sığması için böl ya da kısalt.")
            if re.search(r"\d", temiz(s["metin"])):
                b["uyarilar"].append(f"{i + 1}. satırda rakam var; okunuşunu yazıyla yaz (model yanlış okuyabilir).")
            for z in zor(s["metin"]):
                b["uyarilar"].append(f"{i + 1}. satır: \"{z}\" ünsüz yığını, hızlı tempoda dil takılır.")
            es = next((harfler[j] for j, u in enumerate(uclar) if ortak_son(u, s["metin"]) >= 2), None)
            harfler.append(es or chr(ord("A") + len(set(harfler))))
            uclar.append(s["metin"])
        b["sema"] = "".join(harfler)
    return bolumler


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__, file=sys.stderr)
        sys.exit(2 if len(sys.argv) < 2 else 0)
    try:
        with open(sys.argv[1], encoding="utf-8-sig") as d:
            b = coz(d.read())
    except (OSError, UnicodeError) as e:
        print(f"HATA: {e}", file=sys.stderr)
        sys.exit(2)
    if "--json" in sys.argv:
        print(json.dumps(b, ensure_ascii=False, indent=1))
    else:
        for x in b:
            print(f"\n[{x['ad']}] olağan {x['olagan']} hece · kafiye {x['sema']}")
            for s, h in zip(x["satirlar"], x["sema"]):
                print(f"  {s['hece']:2d} {h}  {s['metin']}")
            for u in x["uyarilar"]:
                print("  ! " + u)
    sys.exit(any(x["uyarilar"] for x in b))
