#!/usr/bin/env python3
"""Teslim denetimi: ölçü, süre, renk etiketi, siyah ve donuk kare, ses düzeyi, tepe, sessizlik, hızlı açılış.
python3 teslim.py film.mp4 [--donuk 2] [--sessiz-olabilir]   Çıkış kodu 1: düzeltilecek şey var."""
import argparse, json, re, subprocess, sys
def denetle(yol, donuk=2, sessiz=False):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', yol], capture_output=True, text=True)
    if r.returncode: return ['dosya açılamadı: ' + r.stderr.strip()], {}
    d = json.loads(r.stdout); v = next((s for s in d['streams'] if s['codec_type'] == 'video'), None); a = next((s for s in d['streams'] if s['codec_type'] == 'audio'), None); k = []
    if not v: return ['görüntü yok'], {}
    en, boy = v['width'], v['height']; p, q = map(int, v['avg_frame_rate'].split('/')); fps = p / q if q else 0; sure = float(d['format']['duration']); bil = {'olcu': f'{en}x{boy}', 'fps': round(fps, 2), 'sure': round(sure, 2)}
    if min(en, boy) < 1080: k.append(f'çözünürlük {en}x{boy}; kısa kenar en az 1080 olmalı')
    if not 23.9 <= fps <= 60.1: k.append(f'kare hızı {fps:.2f}')
    if v.get('pix_fmt') != 'yuv420p': k.append(f"piksel biçimi {v.get('pix_fmt')}; bazı oynatıcılar açmaz (yuv420p olmalı)")
    if v.get('color_space') != 'bt709': k.append('renk etiketi bt709 değil; renkler oynatıcıya göre kayabilir')
    with open(yol, 'rb') as f:
        yer, sira = 0, []
        while len(b := f.read(8)) == 8:
            n = int.from_bytes(b[:4], 'big'); sira.append(b[4:]); n = int.from_bytes(f.read(8), 'big') if n == 1 else n
            if n < 8: break
            yer += n; f.seek(yer)
    if b'moov' in sira and b'mdat' in sira and sira.index(b'moov') > sira.index(b'mdat'): k.append('hızlı açılış yok; -movflags +faststart ile yeniden paketle')
    c = ['ffmpeg', '-hide_banner', '-nostats', '-i', yol, '-map', '0:v:0', '-vf', f'scale=320:-2,blackdetect=d=0.4:pix_th=0.08,freezedetect=n=-60dB:d={donuk}']
    if a: c += ['-map', '0:a:0', '-af', 'silencedetect=n=-50dB:d=1.5,ebur128=peak=true']
    m = subprocess.run(c + ['-f', 'null', '-'], capture_output=True, text=True).stderr
    for x in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', m): k.append(f'siyah ekran {float(x[0]):.1f}-{float(x[1]):.1f} sn')
    for x in re.findall(r'freeze_start: ([\d.]+)', m): k.append(f'görüntü {float(x):.1f} sn\'de {donuk} sn\'den uzun donuyor')
    if not a: return k + ([] if sessiz else ['ses yok']), bil
    for x in re.findall(r'silence_start: (-?[\d.]+)', m): k.append(f'sessizlik {max(0, float(x)):.1f} sn\'de başlıyor')
    o = m[m.rfind('Summary:'):]; lufs, tepe = (re.search(p, o) for p in (r'I:\s+(-?[\d.]+|-inf) LUFS', r'Peak:\s+(-?[\d.]+|-inf) dBFS')); bil |= {'LUFS': lufs and float(lufs[1]), 'tepe': tepe and float(tepe[1])}
    if lufs and not -16 <= float(lufs[1]) <= -12: k.append(f'ses düzeyi {lufs[1]} LUFS; hedef -14 (±2)')
    if tepe and float(tepe[1]) > -0.9: k.append(f'ses tepesi {tepe[1]} dBFS; en çok -1 olmalı')
    if a.get('sample_rate') != '48000': k.append(f"ses {a.get('sample_rate')} Hz; 48000 olmalı")
    if abs(float(a.get('duration', sure)) - float(v.get('duration', sure))) > .25: k.append('ses ve görüntü süresi farklı')
    return k, bil
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('film'); p.add_argument('--donuk', type=float, default=2); p.add_argument('--sessiz-olabilir', action='store_true'); a = p.parse_args()
    k, b = denetle(a.film, a.donuk, a.sessiz_olabilir); print(' · '.join(f'{x} {y}' for x, y in b.items())); print('KALDI\n- ' + '\n- '.join(k) if k else 'GEÇTİ'); sys.exit(bool(k))
