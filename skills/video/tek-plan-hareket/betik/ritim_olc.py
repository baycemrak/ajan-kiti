#!/usr/bin/env python3
"""Bitmiş videonun ritmini ve kesmelerde taşınan görüntüyü ölçer. Yalnız ffmpeg ister.

python3 ritim_olc.py film.mp4 [--serit serit.png] [--json]

- Plan süreleri: sert kesmeler arası. "tekdüze" = 4+ plan ve değişim katsayısı < 0,25.
- Durgun pay: kare farkının çok düşük olduğu sürenin oranı.
- Taşıma (0–1): kesmenin iki yanındaki küçük karelerin en iyi kaydırmada benzerliği. Düşükse ekranda bir şey taşınmıyor.
Ölçmez: yumuşak geçişler kesme sayılmaz, sesin ritmi, güzellik. Eşikler başlangıç değeridir; kabul edilmiş kendi filminle kıyasla.
"""
import argparse, json, statistics as ist, subprocess, sys

FPS, W, H = 30, 48, 48


def kareler(yol):
    cikti = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-an", "-vf", f"fps={FPS},scale={W}:{H}:flags=area,format=gray",
                            "-f", "rawvideo", "-"], capture_output=True)
    if cikti.returncode or len(cikti.stdout) < W * H * 2:
        sys.exit("video okunamadı: " + (cikti.stderr.decode().strip() or yol))
    return [cikti.stdout[i:i + W * H] for i in range(0, len(cikti.stdout) - W * H + 1, W * H)]


def fark(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def benzerlik(a, b):
    """±8 pikselde en iyi normalleştirilmiş ilinti (0–1)."""
    eniyi = 0.0
    for dy in range(-8, 9, 2):
        for dx in range(-8, 9, 2):
            x, y = [], []
            for s in range(max(0, dy), min(H, H + dy), 2):
                x += a[s * W + max(0, dx):s * W + min(W, W + dx)]
                y += b[(s - dy) * W + max(0, -dx):(s - dy) * W + min(W, W - dx)]
            mx, my = sum(x) / len(x), sum(y) / len(y)
            sx, sy = sum((i - mx) ** 2 for i in x), sum((j - my) ** 2 for j in y)
            if sx > len(x) and sy > len(y):  # düz renk karede ilinti anlamsız
                eniyi = max(eniyi, sum((i - mx) * (j - my) for i, j in zip(x, y)) / (sx * sy) ** .5)
    return eniyi


def olc(k):
    f = [0.0] + [fark(a, b) for a, b in zip(k, k[1:])]
    kesme = []
    for i in range(1, len(f)):
        cevre = f[max(1, i - 6):i] + f[i + 1:i + 7]
        if f[i] > 12 and f[i] > 4 * (ist.median(cevre) + .5) and (not kesme or i - kesme[-1] > 2):
            kesme.append(i)
    sinir = [0, *kesme, len(k)]
    sure = [(b - a) / FPS for a, b in zip(sinir, sinir[1:])]
    cv = ist.pstdev(sure) / ist.mean(sure)
    return {
        "sure_sn": round(len(k) / FPS, 2),
        "plan_sayisi": len(sure),
        "plan_sn": [round(s, 2) for s in sure],
        "en_uzun_en_kisa": round(max(sure) / min(sure), 1),
        "degisim_katsayisi": round(cv, 2),
        "tekduze": len(sure) >= 4 and cv < .25,
        "durgun_pay": round(sum(x < .35 for x in f[1:]) / (len(f) - 1), 2),
        "hareket": [round(ist.mean(f[i:i + FPS]), 1) for i in range(0, len(f), FPS)],
        "kesmeler": [{"sn": round(i / FPS, 2), "tasima": round(benzerlik(k[i - 1], k[i]), 2)} for i in kesme],
    }


def serit(yol, kesmeler, cikti):
    """Her kesme için bir satır: kesmeden önceki 3 ve sonraki 3 kare."""
    n = [round(c["sn"] * FPS) + d for c in kesmeler[:12] for d in (-3, -2, -1, 0, 1, 2)]
    if not n:
        return print("şerit yok: sert kesme bulunmadı")
    sec = "+".join(f"eq(n,{i})" for i in n)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol, "-vf", f"fps={FPS},select='{sec}',scale=320:-2,tile=6x{len(n) // 6}:padding=4",
                    "-frames:v", "1", cikti], check=True)
    print("şerit:", cikti)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video"); p.add_argument("--serit"); p.add_argument("--json", action="store_true")
    a = p.parse_args()
    s = olc(kareler(a.video))
    if a.json:
        print(json.dumps(s, ensure_ascii=False))
    else:
        print(f"{s['sure_sn']} sn · {s['plan_sayisi']} plan · en uzun/en kısa {s['en_uzun_en_kisa']} · durgun %{s['durgun_pay'] * 100:.0f}")
        print("planlar (sn):", *s["plan_sn"]); print("hareket (her sn):", *s["hareket"])
        for c in s["kesmeler"]:
            print(f"kesme {c['sn']:>6} sn · taşıma {c['tasima']}" + ("  ← iki yanda ortak görüntü yok" if c["tasima"] < .4 else ""))
        if s["tekduze"]:
            print("UYARI: plan süreleri tekdüze, slayt gibi okunur")
    if a.serit:
        serit(a.video, s["kesmeler"], a.serit)
