#!/usr/bin/env python3
"""Aday metinleri (öncül, espri, son vuruş, başlık, kanca) ölçer ve kör ikili turnuvaya dizer.

  python3 aday.py cesit adaylar.md [--kontrol]        # kaç aday gerçekten ayrı fikir; aynı kalıptakiler küme küme
  python3 aday.py tur adaylar.md --tohum 3 --cikti tur.json   # sırası karışık, numarasız ikililer (okura bu verilir)
  python3 aday.py sonuc tur.json ABBA…                # her ikilide seçilen harf → sıralama, döngü varsa söyler

Aday dosyası: her satır bir aday; çok satırlı adaylar `---` satırıyla ayrılır. Baştaki "1." / "2)" / "-" atılır.
`cesit` sözcük ve iskelet benzerliğine bakar: aynı fikri başka sözcüklerle yazan iki adayı ayrı sayar, anlamı ölçmez.
`--kontrol`: ayrı kalıp sayısı adayların yarısını geçmiyorsa çıkış 1. Okunamayan dosya ya da bozuk seçenek: HATA, çıkış 2. Turnuvada yazan seçmez; harfleri kör okur ya da kullanıcı verir.
"""
import itertools
import json
import random
import re
import sys

ESIK = 0.5          # iki adayın kök kümesi bu kadar örtüşüyorsa aynı kalıp
DURAK = set('bir bu şu o ve ile de da ki mi mı mu mü ama için gibi çok daha en ne diye'.split())


def ayir(metin):
    parca = re.split(r'^\s*---\s*$', metin, flags=re.M) if re.search(r'^\s*---\s*$', metin, flags=re.M) else metin.split('\n')
    return [a for a in (re.sub(r'^\s*(\d+[.)]|[-*•])\s+', '', p.strip()) for p in parca) if a]


def kokler(aday):
    s = re.findall(r'[\wçğıöşü]+', aday.replace('I', 'ı').replace('İ', 'i').lower())
    return {k[:5] for k in s if k not in DURAK}


def benzerlik(a, b):
    ka, kb = kokler(a), kokler(b)
    return len(ka & kb) / max(len(ka | kb), 1)


def cesit(adaylar):
    n = len(adaylar)
    ust = list(range(n))  # birleşik küme (union-find)

    def kok(i):
        while ust[i] != i:
            i = ust[i]
        return i
    ciftler = []
    for i, j in itertools.combinations(range(n), 2):
        b = benzerlik(adaylar[i], adaylar[j])
        if b >= ESIK:
            ciftler.append((i + 1, j + 1, round(b, 2)))
            ust[kok(j)] = kok(i)
    grup = {}
    for i in range(n):
        grup.setdefault(kok(i), []).append(i + 1)
    ilk = [a.split()[0].lower() for a in adaylar if a.split()]
    enCok = max(set(ilk), key=ilk.count) if ilk else ''
    return {'aday': n, 'ozgun': len(grup), 'kumeler': [g for g in grup.values() if len(g) > 1], 'ciftler': ciftler,
            'ortak_acilis': (enCok, ilk.count(enCok)) if ilk and ilk.count(enCok) > max(2, n // 3) else None}


def tur(adaylar, tohum):
    z = random.Random(tohum)
    ikili = [list(c) for c in itertools.combinations(range(len(adaylar)), 2)]
    z.shuffle(ikili)
    return {'tohum': tohum, 'adaylar': adaylar, 'ikililer': [c if z.random() < .5 else c[::-1] for c in ikili]}


def sonuc(t, secim):
    secim = re.sub(r'[^AB]', '', secim.upper())
    if len(secim) != len(t['ikililer']):
        raise ValueError(f"{len(t['ikililer'])} ikili var, {len(secim)} seçim verildi")
    galibiyet, yenen = [0] * len(t['adaylar']), set()
    for (a, b), s in zip(t['ikililer'], secim):
        k, y = (a, b) if s == 'A' else (b, a)
        galibiyet[k] += 1
        yenen.add((k, y))
    dongu = any((a, b) in yenen and (b, c) in yenen and (c, a) in yenen for a, b, c in itertools.permutations(range(len(galibiyet)), 3))
    return {'sira': sorted(enumerate(galibiyet), key=lambda x: -x[1]), 'dongu': dongu}


def main(arg):
    try:
        return calis(arg)
    except OSError as e:
        print(f'HATA: {e}', file=sys.stderr)
    except (ValueError, KeyError, TypeError, IndexError) as e:  # bozuk tur.json, sayı olmayan --tohum, değersiz seçenek
        print(f'HATA: girdi okunamadı ({type(e).__name__}: {e})', file=sys.stderr)
    return 2


def oku(yol):
    with open(yol, encoding='utf-8') as d:
        return d.read()


def calis(arg):
    if len(arg) < 2 or arg[0] not in ('cesit', 'tur', 'sonuc'):
        print(__doc__)
        return 2
    sec = lambda ad, vars=None: arg[arg.index(ad) + 1] if ad in arg else vars
    if arg[0] == 'sonuc':
        if len(arg) < 3:
            print('kullanım: aday.py sonuc tur.json ABBA…')
            return 2
        t = json.loads(oku(arg[1]))
        try:
            r = sonuc(t, arg[2])
        except ValueError as e:
            print(f'HATA: {e}', file=sys.stderr)
            return 2
        for sira, (i, g) in enumerate(r['sira'], 1):
            print(f"{sira}. ({g} galibiyet) aday {i + 1}: {t['adaylar'][i][:90]}")
        if r['dongu']:
            print('UYARI: seçimler döngülü (A>B>C>A); ilk sıralar yakın, başka bir okurla bir tur daha')
        return 0
    adaylar = ayir(oku(arg[1]))
    if len(adaylar) < 2:
        print('HATA: en az iki aday gerek')
        return 2
    if arg[0] == 'cesit':
        r = cesit(adaylar)
        print(f"{r['aday']} aday, {r['ozgun']} ayrı kalıp")
        for g in r['kumeler']:
            print('aynı kalıp: ' + ', '.join(f'aday {i}' for i in g))
        if r['ortak_acilis']:
            print(f"ortak açılış: {r['ortak_acilis'][1]} aday \"{r['ortak_acilis'][0]}\" ile başlıyor")
        return 1 if '--kontrol' in arg and r['ozgun'] * 2 <= r['aday'] else 0
    if len(adaylar) > 8:
        print(f'HATA: {len(adaylar)} aday {len(adaylar) * (len(adaylar) - 1) // 2} ikili eder; önce en çok 8 adaya indir')
        return 2
    t = tur(adaylar, int(sec('--tohum', 1)))
    for no, (a, b) in enumerate(t['ikililer'], 1):
        print(f'— {no} —\nA: {adaylar[a]}\nB: {adaylar[b]}\n')
    if sec('--cikti'):
        with open(sec('--cikti'), 'w', encoding='utf-8') as d:
            json.dump(t, d, ensure_ascii=False, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
