#!/usr/bin/env python3
"""Kapak adaylarını rakip kapakların arasına karıştırıp telefon akışı boyunda tek pano yapar (kör sınav için).

python3 akis.py --aday a1.jpg a2.jpg a3.jpg a4.jpg --rakip rakipler/*.jpg --cikti akis.png [--tohum 7] [--sutun 3]

Pano: koyu zemin, her kapak 320x180, sırası tohumla karışık. Anahtar `akis.anahtar.json`'a yazılır
(satır, sütun -> dosya, aday mı); izleyiciye yalnız pano verilir. Yalnız ffmpeg ister.
"""
import argparse, json, math, os, random, subprocess, sys

EN, BOY, BOSLUK, ZEMIN = 320, 180, 16, "0x0f0f0f"


def diz(adaylar, rakipler, tohum=7, sutun=3):
    hepsi = [(y, True) for y in adaylar] + [(y, False) for y in rakipler]
    random.Random(tohum).shuffle(hepsi)
    return [{"satir": i // sutun + 1, "sutun": i % sutun + 1, "dosya": y, "aday": a} for i, (y, a) in enumerate(hepsi)]


def pano(dizi, cikti, sutun=3):
    satir = math.ceil(len(dizi) / sutun)
    girdi, suzgec, yerlesim = [], [], []
    for i, k in enumerate(dizi):
        girdi += ["-i", k["dosya"]]
        suzgec.append(f"[{i}:v]scale={EN}:{BOY}:force_original_aspect_ratio=decrease:flags=area,"
                      f"pad={EN + BOSLUK}:{BOY + BOSLUK}:(ow-iw)/2:(oh-ih)/2:color={ZEMIN},setsar=1[k{i}]")
        yerlesim.append(f"{(k['sutun'] - 1) * (EN + BOSLUK)}_{(k['satir'] - 1) * (BOY + BOSLUK)}")
    if len(dizi) == 1:
        suzgec.append("[k0]copy[p]")
    else:
        suzgec.append("".join(f"[k{i}]" for i in range(len(dizi))) + f"xstack=inputs={len(dizi)}:layout={'|'.join(yerlesim)}:fill={ZEMIN}[x];"
                      f"[x]pad={sutun * (EN + BOSLUK)}:{satir * (BOY + BOSLUK)}:0:0:color={ZEMIN}[p]")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *girdi, "-filter_complex", ";".join(suzgec), "-map", "[p]", "-frames:v", "1", cikti],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("pano yapılamadı: " + r.stderr.strip()[-400:])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--aday", nargs="+", required=True)
    p.add_argument("--rakip", nargs="*", default=[])
    p.add_argument("--cikti", default="akis.png")
    p.add_argument("--tohum", type=int, default=7)
    p.add_argument("--sutun", type=int, default=3)
    a = p.parse_args()
    eksik = [y for y in a.aday + a.rakip if not os.path.isfile(y)]
    if eksik:
        sys.exit("dosya yok: " + ", ".join(eksik))
    if len(a.rakip) < 2 * len(a.aday):
        print(f"UYARI: {len(a.aday)} adaya {len(a.rakip)} rakip; aday başına en az 2 rakip olmadan sınav akışa benzemez.")
    dizi = diz(a.aday, a.rakip, a.tohum, a.sutun)
    pano(dizi, a.cikti, a.sutun)
    anahtar = os.path.splitext(a.cikti)[0] + ".anahtar.json"
    json.dump(dizi, open(anahtar, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.cikti}: {len(dizi)} kapak, {a.sutun} sütun. Anahtar: {anahtar} (izleyiciye verme).")
