#!/usr/bin/env python3
"""Video istemini kredi harcamadan önce denetler. python3 istem_denetle.py istem.txt [--sure 10]
Çıkış: 0 geçti · 1 bulgu var · 2 dosya okunamadı ya da kullanım hatası"""
import argparse, re, sys
# crane her bağlamda kamera hareketidir ("slow crane", "crane-up", "the crane lifts"); kuş olan turna KUS ile önce ayıklanır.
# handheld tutuş biçimi, hareket değil. Sınır: KUS listesinde olmayan kuş cümlesi ("a crane sleeps") hareket sayılır.
KAMERA = r'\b(pan|tilt|dolly|push(?:es)?[ -]in|pull(?:s)?[ -](?:back|out)|track(?:s|ing)?|cranes?|orbit(?:s)?|zoom(?:s)?|whip)\b'
KUS = (r'\b(?:paper|origami|folded|flying|white|gr[ae]y|red-crowned|sandhill|whooping|flock of)\s+cranes?\b'
       r"|\bcranes?(?:'s?)?\s+(?:fl(?:y|ies|ew|ying|aps?)|wades?|soars?|perche?s?|nests?|calls?|birds?|wings?|feathers?|takes? flight)\b")
BOS = r'\b(epic|dynamic|stunning|breathtaking|masterpiece|amazing|beautiful|cinematic|ultra[- ]?realistic|8k|award[- ]winning)\b'
def denetle(m, sure=None):
    k = []; bol = {b: re.search(rf'^{b}:\s*(.+)$', m, re.M) for b in ('REFERENCES', 'LOOK', 'STORY', 'SOUND', 'KEEP')}
    k += [f'{b} satırı yok' for b, v in bol.items() if not v]
    if bol['LOOK'] and len(bol['LOOK'][1].split()) < 15: k.append('LOOK çok kısa; boya, kenar, renk, ışık ve doku yazılmalı')
    if bol['REFERENCES'] and 'only' not in bol['REFERENCES'][1]: k.append('REFERENCES: her görselin görevi "… only" ile sınırlanmalı')
    p = []
    for a, b, s in re.findall(r'^\s*([\d.]+)\s*[–-]\s*([\d.]+)\s*s\b[:\s]*(.+)$', m, re.M):
        try: p.append((float(a), float(b), s))
        except ValueError: k.append(f'{a}–{b}s: zaman kodu okunamadı (ör. 2.5–5.0s)')
    if not p: return k + ['zaman kodlu plan yok (0.0–2.5s …)']
    if p[0][0]: k.append('ilk plan 0. saniyeden başlamalı')
    for (a, b, s), o in zip(p, [None] + p):
        ad = f'{a}–{b}s'
        if b <= a: k.append(f'{ad}: bitiş başlangıçtan önce')
        elif b - a < 1: k.append(f'{ad}: bir saniyeden kısa plan modelde kaybolur')
        if o and abs(o[1] - a) > .01: k.append(f'{ad}: önceki plan {o[1]}s\'de bitiyor, arada boşluk ya da çakışma var')
        if 'ends on' not in s.lower(): k.append(f'{ad}: "Ends on" duruşu yok')
        if len(set(x.lower() for x in re.findall(KAMERA, re.sub(KUS, '', s, flags=re.I), re.I))) > 1: k.append(f'{ad}: birden çok kamera hareketi')
        if len(re.findall(r'\b(?:and )?then\b|, before\b|\bwhile also\b', s, re.I)): k.append(f'{ad}: art arda iki eylem; satırı böl')
    if sure and abs(p[-1][1] - sure) > .01: k.append(f'planlar {p[-1][1]} sn sürüyor, istenen {sure} sn')
    if bol['REFERENCES']:
        var = set(re.findall(r'image (\d+)', bol['REFERENCES'][1], re.I))
        for n in sorted(set(re.findall(r'image (\d+)', m, re.I)) - var): k.append(f'"image {n}" geçiyor ama REFERENCES satırında yok')
    if re.search(r'\b(one|single)[ -](continuous )?(shot|take)\b|\bcontinuous shot\b', m, re.I) and re.search(r'\bcuts? to\b|\bhard cut\b|\bsmash cut\b', m, re.I):
        k.append('tek kesintisiz plan denmiş ama kesme sözü var; ya tek plan ya kesmeli kurgu')
    for x in sorted({x.lower() for x in re.findall(BOS, m, re.I)}): k.append(f'"{x}" ölçülemez; yerine görünen hareketi ya da ışığı yaz')
    for x in re.findall(r'(?:in the style of|inspired by|à la)\s+[^,.\n]+', m, re.I): k.append(f'"{x.strip()}": ad yerine malzeme ve fırça izini tarif et')
    if len(re.findall(r'\b(?:no|without|don\'t|avoid)\b', m, re.I)) > 6: k.append('yasak listesi uzun; istediğini olumlu yaz')
    return k
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('istem'); p.add_argument('--sure', type=float); a = p.parse_args()
    try:
        with open(a.istem, encoding='utf-8-sig') as d: m = d.read()
    except (OSError, UnicodeError) as e: print(f'HATA: {e}', file=sys.stderr); sys.exit(2)
    k = denetle(m, a.sure); print('KALDI\n- ' + '\n- '.join(k) if k else 'GEÇTİ'); sys.exit(bool(k))
