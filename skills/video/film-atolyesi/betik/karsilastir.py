#!/usr/bin/env python3
"""Eski ve yeni sürümü kare kare karşılaştırır; onaylı bölümün değişmediğini kanıtlar.
python3 karsilastir.py eski.mp4 yeni.mp4 [--koru 0-3.5,8-12] [--esik 0.97] [--serit fark.png]   Korunan bölüm değiştiyse çıkış kodu 1."""
import argparse, os, re, subprocess, sys, tempfile
def olc(eski, yeni, fps=30):
    with tempfile.TemporaryDirectory() as g:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.abspath(eski), '-i', os.path.abspath(yeni), '-filter_complex',
            f'[0:v]fps={fps},scale=540:-2,setsar=1[a];[1:v]fps={fps},scale=540:-2,setsar=1[b];[a][b]ssim=stats_file=s.txt:shortest=1', '-f', 'null', '-'], capture_output=True, text=True, cwd=g)
        if r.returncode: sys.exit('karşılaştırılamadı (en-boy oranı farklı olabilir): ' + r.stderr[-300:])
        return [float(x) for x in re.findall(r'All:([\d.]+)', open(g + '/s.txt').read())]
def sure(y): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', y], capture_output=True, text=True, check=True).stdout)
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('eski'); p.add_argument('yeni'); p.add_argument('--koru', default=''); p.add_argument('--esik', type=float, default=.97); p.add_argument('--serit'); a = p.parse_args()
    koru = []
    for k in filter(None, a.koru.split(',')):
        m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\s*', k)
        if not m or float(m[2]) <= float(m[1]): p.error(f'--koru "{k}": başlangıç-bitiş saniye olmalı, bitiş büyük (ör. 0-3.5,8-12)')  # çıkış 2
        koru.append((k.strip(), float(m[1]), float(m[2])))
    s, F = olc(a.eski, a.yeni), 30; se, sy = sure(a.eski), sure(a.yeni); aralik, bas = [], None
    for i, x in enumerate(s + [1]):
        if x < a.esik and bas is None: bas = i
        elif x >= a.esik and bas is not None:
            if aralik and bas - aralik[-1][1] < F // 3: aralik[-1][1] = i
            else: aralik.append([bas, i])
            bas = None
    print(f'eski {se:.2f} sn, yeni {sy:.2f} sn, {len(s)} kare karşılaştırıldı'); print('değişen bölüm yok' if not aralik else 'değişen: ' + ', '.join(f'{b / F:.1f}-{e / F:.1f} sn (en düşük benzerlik {min(s[b:e]):.2f})' for b, e in aralik)); bozuk = []
    for k, b, e in koru:
        if e > min(se, sy) + .05: bozuk.append(f'{k} sn: bölüm sürümlerden birinde yok'); continue
        d = s[int(b * F):int(e * F)]
        if d and min(d) < a.esik: i = d.index(min(d)); bozuk.append(f'{k} sn: {b + i / F:.1f} sn\'de değişmiş (benzerlik {min(d):.2f})')
    if a.serit and aralik:
        z = [(b + e) / 2 / F for b, e in sorted(aralik, key=lambda q: min(s[q[0]:q[1]]))[:6]]; g = [x for t in z for y in (a.eski, a.yeni) for x in ('-ss', f'{t:.3f}', '-i', y)]; n = len(z)
        f = ''.join(f'[{i}:v]scale=320:-2,setsar=1[k{i}];' for i in range(2 * n)) + ''.join(f'[k{2 * i}][k{2 * i + 1}]vstack[s{i}];' for i in range(n)) + (''.join(f'[s{i}]' for i in range(n)) + f'hstack=inputs={n}' if n > 1 else '[s0]null')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *g, '-filter_complex', f, '-frames:v', '1', a.serit], check=True); print(f'{a.serit}: üstte eski, altta yeni; saniyeler ' + ', '.join(f'{t:.1f}' for t in z))
    if bozuk: print('KORUNAN BÖLÜM BOZULDU\n- ' + '\n- '.join(bozuk)); sys.exit(1)
    if a.koru: print('korunan bölümler aynı')
