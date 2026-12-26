#!/usr/bin/env python3
"""bicim.py - etiketli videolardan içerik × görünüş tablosu: neyin tuttuğu, neyin kalabalık, neyin boş olduğu.

    python3 bicim.py videolar.json
    python3 bicim.py videolar.json --json

Girdi swipe.py'nin listesidir; her videoya iki etiket ve isteğe bağlı grup eklenir:

    [{"channel":"…","title":"…","views":412000,"url":"…","icerik":"hikâye","gorsel":"arşiv + anlatım","grup":"ana"}]

"grup" "ana" (varsayılan) ya da "komsu"dur. Her video kendi kanalının ortancasına bölünür; hücrenin değeri bu
katların ortancasıdır. Hücre ancak rastlantıdan ayrılıyorsa listelere girer: katlar kanal içinde karıştırılıp sınanır.
İzlenmesi olmayan video sayılmaz.

Çıkış: 0 tablo yazıldı · 2 girdi okunamadı ya da etiket eksik.
"""
import json
import random
import statistics
import sys

# Eşikler gözlem, platform kuralı değil.
EN_AZ_KANAL_VIDEO = 4   # altında kanalın ortancası anlamsız (swipe.py ile aynı)
EN_AZ_HUCRE = 3         # altındaki hücre sınanmaz, ipucu sayılır
TUTAN = 1.2             # hücre/satır/sütun ortancası bu ve üstüyse "tutuyor"
KALABALIK = 5           # bu kadar video ve 1'in altında ortanca: kalabalık
SANS = 0.10             # etiketler kanal içinde karıştırılınca bu kadar fark bundan sık çıkıyorsa kalıp denmez
KARISTIRMA = 1000
TEK_BICIM = 0.8         # videolarının bu oranı tek görünüşteyse kanal o görünüş hakkında bilgi vermez


class GirdiHatasi(Exception):
    pass


def katla(videolar):
    """Her videoya kendi kanalının ortancasına göre kat ekler; (satırlar, atlanan kanallar) döner."""
    kanallar = {}
    for i, v in enumerate(videolar, 1):
        if not isinstance(v, dict):
            raise GirdiHatasi(f"{i}. kayıt nesne değil")
        if isinstance(v.get("views"), (int, float)) and v["views"] > 0:
            kanallar.setdefault(v.get("channel", "?"), []).append((i, v))
    satirlar, atlanan = [], []
    for ad, liste in kanallar.items():
        if len(liste) < EN_AZ_KANAL_VIDEO:
            atlanan.append((ad, len(liste)))
            continue
        orta = statistics.median(v["views"] for _, v in liste)
        for i, v in liste:
            icerik, gorsel = (str(v.get(k) or "").strip() for k in ("icerik", "gorsel"))
            if not icerik or not gorsel:
                raise GirdiHatasi(f"{i}. kayıtta icerik ya da gorsel etiketi yok: {str(v.get('title') or '')[:60]}")
            grup = v.get("grup") or "ana"
            if grup not in ("ana", "komsu"):
                raise GirdiHatasi(f"{i}. kayıtta grup 'ana' ya da 'komsu' olmalı: {grup}")
            satirlar.append({"kanal": ad, "baslik": v.get("title") or "", "url": v.get("url") or "", "grup": grup,
                             "icerik": icerik, "gorsel": gorsel, "kat": v["views"] / orta})
    return satirlar, atlanan


def ozet(satirlar):
    if not satirlar:
        return None
    en_iyi = max(satirlar, key=lambda s: s["kat"])
    return {"n": len(satirlar), "kanal": len({s["kanal"] for s in satirlar}),
            "orta": round(statistics.median(s["kat"] for s in satirlar), 2),
            "tutan": sum(s["kat"] >= 2 for s in satirlar), "en_iyi": en_iyi}


def kanitli(o):
    """Tek kanaldan ya da bir iki videodan gelen değer kalıp sayılmaz."""
    return bool(o) and o["n"] >= EN_AZ_HUCRE and o["kanal"] >= 2


def sans(satirlar, secim):
    """Seçilenlerin ortancası 1'den bu kadar uzak çıkma sıklığı: katlar her kanalın kendi içinde karıştırılır.

    Tek görünüşlü kanalın bütün videoları seçiliyse karıştırma hiçbir şeyi değiştirmez ve olasılık 1 çıkar; doğrusu budur.
    """
    rastgele = random.Random(1)
    kanallar = {}
    for s in satirlar:
        kanallar.setdefault(s["kanal"], []).append(s["kat"])
    adet = {k: sum(s["kanal"] == k for s in secim) for k in kanallar}
    fark = abs(statistics.median(s["kat"] for s in secim) - 1)
    asan = 0
    for _ in range(KARISTIRMA):
        cekilen = [x for k, n in adet.items() for x in rastgele.sample(kanallar[k], n)]
        asan += abs(statistics.median(cekilen) - 1) >= fark - 1e-9
    return round(asan / KARISTIRMA, 2)


def tablo(satirlar):
    ana = [s for s in satirlar if s["grup"] == "ana"]
    komsu = [s for s in satirlar if s["grup"] == "komsu"]
    def sirali(alan):
        adlar = {s[alan] for s in satirlar}
        return sorted(adlar, key=lambda a: (-sum(s[alan] == a for s in satirlar), a))
    icerikler, gorseller = sirali("icerik"), sirali("gorsel")
    def hucre(kaynak, i=None, g=None):
        secim = [s for s in kaynak if i in (None, s["icerik"]) and g in (None, s["gorsel"])]
        o = ozet(secim)
        if o and o["n"] >= EN_AZ_HUCRE:
            o["sans"] = sans(kaynak, secim)
        return o
    satir = {i: hucre(ana, i=i) for i in icerikler}
    sutun = {g: hucre(ana, g=g) for g in gorseller}
    hucreler = {(i, g): hucre(ana, i, g) for i in icerikler for g in gorseller}
    tutuyor = lambda o: kanitli(o) and o["orta"] >= TUTAN and o["sans"] <= SANS
    acik, odunc, kalabalik, tutan = [], [], [], []
    for (i, g), h in hucreler.items():
        bos = h is None or h["n"] <= 1
        k = hucre(komsu, i, g)
        if bos and tutuyor(satir[i]) and tutuyor(sutun[g]):
            acik.append((i, g))
        if bos and k and k["n"] >= EN_AZ_HUCRE and k["orta"] >= TUTAN and k["sans"] <= SANS:
            odunc.append((i, g))
        if h and h["n"] >= KALABALIK and h["orta"] < 1 and h["sans"] <= SANS:
            kalabalik.append((i, g))
        if tutuyor(h):
            tutan.append((i, g))
    tek = []
    for ad in sorted({s["kanal"] for s in satirlar}):
        k = [s["gorsel"] for s in satirlar if s["kanal"] == ad]
        cok = max(set(k), key=k.count)
        if k.count(cok) / len(k) >= TEK_BICIM:
            tek.append((ad, cok))
    return {"icerikler": icerikler, "gorseller": gorseller, "satir": satir, "sutun": sutun, "hucreler": hucreler,
            "acik": acik, "odunc": odunc, "kalabalik": kalabalik, "tutan": tutan, "tek_bicim": tek}


def yaz_hucre(o):
    if not o:
        return "·"
    yildiz = "**" if kanitli(o) and o["sans"] <= SANS else ""
    return f"{yildiz}{o['orta']:.2f}×{yildiz} ({o['n']}v/{o['kanal']}k)" + ("" if kanitli(o) else "?")


def markdown(t, atlanan):
    s = ["| içerik ↓ / görünüş → | " + " | ".join(t["gorseller"]) + " | **toplam** |",
         "|---|" + "---|" * (len(t["gorseller"]) + 1)]
    for i in t["icerikler"]:
        s.append(f"| {i} | " + " | ".join(yaz_hucre(t["hucreler"][i, g]) for g in t["gorseller"])
                 + f" | {yaz_hucre(t['satir'][i])} |")
    s.append("| **toplam** | " + " | ".join(yaz_hucre(t["sutun"][g]) for g in t["gorseller"]) + " | |")
    sinanan = sum("sans" in h for h in t["hucreler"].values() if h)
    s += ["", f"{sinanan} hücre sınandı; {SANS:.0%} eşikle yaklaşık {sinanan * SANS:.0f} tanesi yalnız şansla kalın çıkabilir."]
    s += ["", "ortanca kat (v = video, k = kanal) · kalın = rastlantıdan ayrılıyor · `?` = az video ya da tek kanal · `·` = boş"]
    for ad, baslik in (("tutan", "Tutan"), ("acik", "Açık boşluk (satırı da sütunu da tutuyor, hücre boş)"),
                       ("odunc", "Komşudan ödünç"), ("kalabalik", "Kalabalık ve düşük")):
        s += ["", f"**{baslik}**"]
        for i, g in t[ad]:
            h = t["hucreler"][i, g]
            ornek = f": {h['orta']:.2f}×, en iyisi {h['en_iyi']['kat']:.1f}× {h['en_iyi']['kanal']} — {h['en_iyi']['baslik']} {h['en_iyi']['url']}" if h else ""
            s.append(f"- {i} × {g}{ornek}")
        if not t[ad]:
            s.append("- yok")
    if t["tek_bicim"]:
        s += ["", "**Neredeyse tek görünüşle çalışan kanal** (o görünüşün değeri 1'e yapışır, biçim hakkında bilgi vermez): "
              + ", ".join(f"{a} ({g})" for a, g in t["tek_bicim"])]
    if atlanan:
        s += ["", f"Atlanan kanal (izlenmesi bilinen {EN_AZ_KANAL_VIDEO} videodan az): "
              + ", ".join(f"{a} ({n})" for a, n in atlanan)]
    return "\n".join(s)


def main(argv):
    dosyalar = [a for a in argv if not a.startswith("--")]
    if len(dosyalar) != 1 or set(argv) - set(dosyalar) - {"--json"}:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(dosyalar[0], encoding="utf-8-sig") as f:
            veri = json.load(f)
        if isinstance(veri, dict):
            veri = veri.get("videos")
        if not isinstance(veri, list):
            raise GirdiHatasi("video listesi bekleniyordu")
        satirlar, atlanan = katla(veri)
        if not satirlar:
            raise GirdiHatasi("yeterli videosu olan kanal yok")
    except (OSError, ValueError, GirdiHatasi) as e:
        print(f"girdi okunamadı: {e}", file=sys.stderr)
        return 2
    t = tablo(satirlar)
    if "--json" in argv:
        duz = lambda d: {" × ".join(k) if isinstance(k, tuple) else k: v for k, v in d.items() if v}
        print(json.dumps({**t, "satir": duz(t["satir"]), "sutun": duz(t["sutun"]), "hucreler": duz(t["hucreler"]),
                          "atlanan": atlanan}, ensure_ascii=False, indent=1))
    else:
        print(markdown(t, atlanan))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
