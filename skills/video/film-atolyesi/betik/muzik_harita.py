#!/usr/bin/env python3
"""Müziğin haritası: tempo, vuruşlar, ölçü başları, darbeler, bölümler ve sessizlikler. Yalnız standart kütüphane + ffmpeg.
python3 muzik_harita.py sarki.wav [--cikti harita.json] [--olcu 4]"""
import argparse, array, json, math, operator, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HZ, ADIM = 100, 80  # 8 kHz'de 10 ms

def bant(yol, suzgec):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-vn', '-af', suzgec, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True)
    if r.returncode or not r.stdout: sys.exit(f"ses okunamadı: {yol}\n{r.stderr.decode()[-300:]}")
    a = array.array('h', r.stdout); return [math.sqrt(sum(map(operator.mul, d, d)) / ADIM) / 32768 for i in range(0, len(a) - ADIM, ADIM) for d in (a[i:i + ADIM],)]

def harita(yol, olcu=4):
    with ThreadPoolExecutor(4) as h: hepsi, *b = h.map(lambda s: bant(yol, s), ['anull', 'lowpass=f=160', 'highpass=f=200,lowpass=f=1200', 'highpass=f=2000'])
    n = min(map(len, b)); tepe = max(hepsi) or 1
    if n < 4 * HZ: sys.exit('en az 4 saniyelik ses gerekir')
    # Darbe eğrisi: her bandın logaritmik enerjisindeki artış
    akis = [0.0] * n; dusuk = [0.0] * n
    for k, e in enumerate(b):
        l = [math.log10(max(v / tepe, 1e-3)) for v in e]
        for i in range(2, n):
            f = max(0, l[i] - l[i - 2]); akis[i] += f
            if k == 0: dusuk[i] = f
    ort = [0.0] * n; top = sum(akis[:50])
    for i in range(n):
        top += (akis[i + 50] if i + 50 < n else 0) - (akis[i - 50] if i >= 50 else 0); ort[i] = max(0, akis[i] - top / 100)
    oz = lambda g: sum(map(operator.mul, ort, ort[g:])) / (n - g)
    enerji = oz(0) or 1; puan = {}
    for g in range(30, 101):  # 60-200 bpm; 120 çevresi hafif öncelikli, katları da destekler
        puan[g] = (oz(g) + .5 * max(oz(k) for k in range(2 * g - 1, min(n - 1, 2 * g + 2)))) * math.exp(-.5 * (math.log2(6000 / g / 120) / .9) ** 2)
    g = max(puan, key=puan.get)
    # Vuruş izleme: darbeye otur, aralığı koru
    skor, once = ort[:], [-1] * n; logs = {k: 6 * math.log(k / g) ** 2 * (statistics.pstdev(ort) or 1) * 10 for k in range(g // 2, 2 * g)}
    for i in range(g // 2, n):
        en, kim = max(((skor[i - k] - c, i - k) for k, c in logs.items() if i >= k), default=(0, -1))
        if en > 0: skor[i] += en; once[i] = kim
    i = max(range(max(0, n - 2 * g), n), key=skor.__getitem__); v = []
    while i >= 0: v.append(i); i = once[i]
    v = [x / HZ for x in reversed(v)]; ar = sorted(q - p for p, q in zip(v, v[1:])); c = len(ar) // 4; per = statistics.fmean(ar[c:len(ar) - c] or [g / HZ])
    guven = min(1, max(0, oz(round(per * HZ)) / enerji))
    vur = lambda s: max(dusuk[max(0, int(s * HZ) - 3):int(s * HZ) + 4], default=0)
    faz = max(range(olcu), key=lambda k: statistics.fmean([vur(s) for s in v[k::olcu]] or [0]))
    esik = 2.2 * (statistics.fmean(ort) or 1); darbe = [i / HZ for i in range(3, n - 3) if ort[i] > esik and ort[i] == max(ort[i - 3:i + 4])]
    # Bölümler: önceki ve sonraki 5 sn arasında kalıcı düzey sıçraması
    db = [20 * math.log10(max(statistics.fmean(hepsi[i:i + HZ]), 1e-5)) for i in range(0, n - HZ + 1, HZ)]; bolum = [0]
    for s in range(5, len(db) - 4):
        fark = statistics.median(db[s:s + 5]) - statistics.median(db[s - 5:s])
        if abs(fark) > 5 and s - bolum[-1] >= 8: bolum.append(s)
    ses = [{'bas': a, 'son': c, 'dB': round(statistics.fmean(db[a:c]), 1)} for a, c in zip(bolum, bolum[1:] + [len(db)])]
    sus, a = [], None
    for i, e in enumerate(hepsi + [1]):
        if e < .003 and a is None: a = i
        elif e >= .003 and a is not None:
            if i - a >= 25: sus.append([a / HZ, i / HZ])
            a = None
    return {'sure': round(n / HZ, 2), 'bpm': round(60 / per, 1), 'guven': round(guven, 2), 'vuruslar': v, 'olcuBaslari': v[faz::olcu], 'darbeler': darbe, 'bolumler': ses, 'sessizlikler': sus}

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('ses'); p.add_argument('--cikti'); p.add_argument('--olcu', type=int, default=4); a = p.parse_args()
    if a.olcu < 1: p.error('--olcu en az 1 olmalı (ölçüdeki vuruş sayısı)')  # çıkış 2
    h = harita(a.ses, a.olcu)
    if a.cikti:
        with open(a.cikti, 'w', encoding='utf-8') as d: json.dump(h, d)
    print(f"{h['bpm']} bpm (güven {h['guven']}), {len(h['vuruslar'])} vuruş, {len(h['darbeler'])} darbe"); [print(f"  {b['bas']}-{b['son']} sn: {b['dB']} dB") for b in h['bolumler']]
    if h['guven'] < .25: print('UYARI: düzenli vuruş zayıf; kesimleri darbelere göre yap, bpm değerine güvenme')
