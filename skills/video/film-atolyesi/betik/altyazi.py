#!/usr/bin/env python3
"""SRT, VTT ya da Whisper JSON'unu filmin altyazı biçimine çevirir; uzun satırı böler, okunma hızını denetler.
python3 altyazi.py kaynak.srt|.vtt|.json --cikti altyazi.json [--harf 34] [--kaydir 0]"""
import argparse, json, re, sys
def sn(s):
    p = s.replace(',', '.').split(':'); return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))
def oku(yol):
    with open(yol, encoding='utf-8-sig') as f: m = f.read()
    if yol.endswith('.json'):
        d = json.loads(m); out = []
        for s in d.get('segments', d.get('transcription', [])):
            if 'offsets' in s: b, e = s['offsets']['from'] / 1000, s['offsets']['to'] / 1000  # whisper.cpp
            else: b, e = s['start'], s['end']
            k = [{'bas': w['start'], 'son': w['end'], 'metin': w['word'].strip()} for w in s.get('words', []) if 'start' in w]
            out.append({'bas': b, 'son': e, 'metin': s['text'].strip(), **({'kelimeler': k} if k else {})})
        return out
    out = []
    for blok in re.split(r'\n\s*\n', m.replace('\r', '')):
        z = re.search(r'([\d:]+[.,]\d+)\s*-->\s*([\d:]+[.,]\d+)[^\n]*\n(.+)', blok, re.S)
        if z: out.append({'bas': sn(z[1]), 'son': sn(z[2]), 'metin': ' '.join(re.sub(r'<[^>]+>', '', z[3]).split())})
    return out
def bol(a, harf):
    """Satırı kelime sınırından böler; kelime zamanı yoksa süreyi harf sayısına göre paylaştırır."""
    k = a.get('kelimeler')
    if not k:
        ks = a['metin'].split(); top = sum(len(x) + 1 for x in ks) or 1; t = a['bas']; k = []
        for x in ks: u = (a['son'] - a['bas']) * (len(x) + 1) / top; k.append({'bas': t, 'son': t + u, 'metin': x}); t += u
    par = [[]]
    for x in k:
        if par[-1] and len(' '.join(y['metin'] for y in par[-1])) + 1 + len(x['metin']) > harf: par.append([])
        par[-1].append(x)
    if len(par) > 1 and len(par[-1]) == 1 and len(par[-2]) > 2: par[-1].insert(0, par[-2].pop())  # tek kelime yetim kalmasın
    y = [{'bas': round(p[0]['bas'], 3), 'son': round(p[-1]['son'], 3), 'metin': ' '.join(x['metin'] for x in p), 'kelimeler': [{'bas': round(x['bas'], 3), 'metin': x['metin']} for x in p]} for p in par if p]
    return y
def cevir(l, harf=34, kaydir=0):
    out = [y for a in l for y in bol(a, harf)]
    for y in out:
        y['bas'] += kaydir; y['son'] += kaydir
        for k in y['kelimeler']: k['bas'] += kaydir
    for a, b in zip(out, out[1:]):
        if b['bas'] < a['bas']: raise ValueError(f"altyazı zamanları geriye gidiyor: {b['metin']}")
        a['son'] = min(max(a['son'], min(a['bas'] + .8, b['bas'])), b['bas'])
    return out
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('kaynak'); p.add_argument('--cikti', required=True); p.add_argument('--harf', type=int, default=34); p.add_argument('--kaydir', type=float, default=0); a = p.parse_args()
    try:
        o = cevir(oku(a.kaynak), a.harf, a.kaydir)
        if not o: raise ValueError('altyazı bulunamadı')
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e: print(f'HATA: {a.kaynak}: {e}', file=sys.stderr); sys.exit(2)  # yok, bozuk ya da sırasız kaynak
    with open(a.cikti, 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False, indent=1)
    hiz = [y for y in o if len(y['metin']) / max(.01, y['son'] - y['bas']) > 21]
    print(f"{len(o)} satır yazıldı"); [print(f"  hızlı ({len(y['metin']) / max(.01, y['son'] - y['bas']):.0f} harf/sn) {y['bas']:.1f} sn: {y['metin']}") for y in hiz]
