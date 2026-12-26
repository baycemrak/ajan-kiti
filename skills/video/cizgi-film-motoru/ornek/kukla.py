"""Deneme kuklası: motoru denemek için kodla çizilmiş poz sayfaları.

Gerçek filmde bu dosyanın yerini SENİN çizdirdiğin sayfalar alır (SKILL.md → "Kendi karakterini çizdir"). Kukla yalnız
hattı göstermek içindir: düz zemin üstünde yan yana pozlar, ayrı ağız sayfası, ayrı eşya sayfası ve çapa noktaları.

    python3 kukla.py <klasör>        # <klasör>/sayfa/*.png ve <klasör>/capalar.json

Çapalar sayfa pikselindedir: ad → {çapa: [x, y]}. Yürüyüşte giris/cikis = önceki ve sonraki çizimle ortak yer noktası.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ZEMIN = (156, 203, 234)                      # sayfa zemini: karakterde olmayan düz bir renk
HAT = (38, 30, 40)
YAKIN, UZAK = (92, 182, 186), (58, 126, 138)  # yakın ve uzak uzuv
GOVDE, BAS, PABUC, TOP = (236, 122, 72), (246, 232, 204), (62, 72, 124), (222, 62, 62)
UYLUK, BALDIR, KOL, ONKOL = 84, 84, 70, 66
BOY = 470                                    # ayakta kuklanın boyu (sayfa pikseli): hücrelerin "birim"i
YER = 560                                    # sayfada ayakların bastığı satır


def _uc(p, aci, boy):
    """p'den, düşeyden `aci` derece (öne artı) dönmüş `boy` uzunluğundaki kemiğin ucu."""
    a = math.radians(aci)
    return (p[0] + boy * math.sin(a), p[1] + boy * math.cos(a))


def _kemik(d, noktalar, renk, en=30):
    d.line(noktalar, fill=HAT, width=en + 10, joint='curve')
    for x, y in noktalar:
        d.ellipse((x - en / 2 - 5, y - en / 2 - 5, x + en / 2 + 5, y + en / 2 + 5), fill=HAT)
    d.line(noktalar, fill=renk, width=en, joint='curve')
    for x, y in noktalar:
        d.ellipse((x - en / 2, y - en / 2, x + en / 2, y + en / 2), fill=renk)


def _pabuc(bilek, egim):
    """Bilekten asılı pabuç → (köşeler, topuk, burun). egim: derece, artı = burun yukarı."""
    a = math.radians(-egim)
    c, s = math.cos(a), math.sin(a)
    don = lambda x, y: (bilek[0] + x * c - y * s, bilek[1] + x * s + y * c)
    return [don(-22, -6), don(46, -6), don(58, 12), don(58, 22), don(-22, 22)], don(-22, 22), don(58, 22)


def bacak(kalca, uyluk, baldir, egim):
    diz = _uc(kalca, uyluk, UYLUK)
    bilek = _uc(diz, baldir, BALDIR)
    return [kalca, diz, bilek], *_pabuc(bilek, egim)


def kukla(d, x, poz):
    """Bir pozu çizer; kalça x'i `x`. poz: yakin/uzak = (uyluk, baldır, pabuç eğimi), kol/kol2 = (üst kol, ön kol), egil, bas.
    Yere en alçak pabuç noktası basar. → çapalar (sayfa pikseli)."""
    B = {k: bacak((0., 0.), *poz[k]) for k in ('yakin', 'uzak')}
    alt = max(max(p[1] for p in B[k][1]) for k in B)
    ky = YER - alt                                               # kalça yüksekliği: en alçak pabuç yere değsin
    B = {k: bacak((x, ky), *poz[k]) for k in B}
    eg = poz.get('egil', 0.)
    omuz = _uc((x, ky), 180 - eg, 150)
    bas = _uc(omuz, 180 - eg - poz.get('bas', 0.), 78)
    kol = lambda k: [omuz, _uc(omuz, poz[k][0], KOL), _uc(_uc(omuz, poz[k][0], KOL), poz[k][1], ONKOL)]

    def pabuc_ciz(k):
        d.polygon(B[k][1], fill=PABUC, outline=HAT, width=6)

    _kemik(d, kol('kol2'), UZAK, 26)
    _kemik(d, B['uzak'][0], UZAK)
    pabuc_ciz('uzak')
    _kemik(d, [(x, ky - 8), omuz], HAT, 118)                     # gövde: kalın, yuvarlak uçlu
    _kemik(d, [(x, ky - 8), omuz], GOVDE, 104)
    d.line([_uc((x, ky - 8), 180 - eg, 40), _uc((x, ky - 8), 180 - eg, 96)], fill=(250, 196, 150), width=16)   # göğüs şeridi
    _kemik(d, B['yakin'][0], YAKIN)
    pabuc_ciz('yakin')
    bx, by = bas
    d.line([bas, (bx - 14, by - 118)], fill=HAT, width=8)        # anten
    d.ellipse((bx - 32, by - 146, bx + 4, by - 110), fill=TOP, outline=HAT, width=6)
    d.ellipse((bx - 74, by - 74, bx + 74, by + 74), fill=BAS, outline=HAT, width=7)
    d.ellipse((bx + 14, by - 34, bx + 50, by + 6), fill='white', outline=HAT, width=5)
    d.ellipse((bx + 34, by - 20, bx + 48, by - 4), fill=HAT)
    _kemik(d, kol('kol'), YAKIN, 26)
    el = kol('kol')[2]
    return {'ayak': [x + 8., float(YER)], 'el': list(el), 'agiz': [bx + 34., by + 40.],
            'giris': None, 'cikis': None, '_b': B}


DIK = (0, 0, 0)
YURU = [                                     # yarım döngü: (öndeki bacak, arkadaki bacak, giris, cikis)
    ((30, 14, 16), (-22, -34, -30), ('arka', 'burun'), ('on', 'topuk')),      # temas
    ((12, -8, 0), (-6, -62, -30), ('on', 'topuk'), ('on', 'topuk')),          # düz basış, öbür bacak kalkar
    ((-8, -12, 0), (30, -34, -8), ('on', 'topuk'), ('on', 'burun')),          # geçiş: gövde basan ayağın üstünden aşar
    ((-24, -44, -34), (36, 2, 8), ('on', 'burun'), ('on', 'burun')),          # itiş: burun üstünde
]
POZ = {
    'dur': dict(yakin=DIK, uzak=(4, 0, 0), kol=(6, 14), kol2=(-8, 4)),
    'konus': dict(yakin=DIK, uzak=(4, 0, 0), kol=(62, 150), kol2=(-14, 10), bas=-6),
    'hazir': dict(yakin=(44, -44, 0), uzak=(48, -40, 0), kol=(-50, -10), kol2=(-40, -4), egil=18),
    'uzan': dict(yakin=(-10, -10, 0), uzak=(14, 10, 0), kol=(96, 104), kol2=(-34, -10), egil=22, bas=-10),
    'kaldir': dict(yakin=DIK, uzak=(4, 0, 0), kol=(98, 128), kol2=(-18, 26), egil=-4, bas=-12),
}
AGIZ = {                                     # ad → (en, boy, diş, dil)
    'IDLE': (86, 0, 0, 0), 'MBP': (58, 0, 0, 0), 'FV': (78, 26, 1, 0), 'S': (100, 30, 1, 0), 'L': (76, 54, 0, 1),
    'A': (78, 92, 0, 1), 'E': (108, 52, 1, 0), 'O': (56, 70, 0, 0), 'U': (40, 46, 0, 0),
}


def _sayfa(w, h):
    im = Image.new('RGB', (w, h), ZEMIN)
    return im, ImageDraw.Draw(im)


def ciz(klasor):
    klasor = Path(klasor)
    (klasor / 'sayfa').mkdir(parents=True, exist_ok=True)
    C = {}
    im, d = _sayfa(8 * 330 + 60, 640)                           # yürüyüş: sekiz çizim, ikinci yarıda bacaklar yer değiştirir
    for n in range(8):
        on, arka, gir, cik = YURU[n % 4]
        poz = dict(yakin=on, uzak=arka) if n < 4 else dict(yakin=arka, uzak=on)
        sal = (-26, 30)[n % 4 in (0, 3)] * (1 if n < 4 else -1)   # kollar bacakların tersine sallanır
        c = kukla(d, 190 + n * 330, poz | dict(kol=(-sal, -sal + 26), kol2=(sal, sal + 26), egil=6))
        B = c.pop('_b')
        hangi = {'on': 'yakin', 'arka': 'uzak'} if n < 4 else {'on': 'uzak', 'arka': 'yakin'}
        for ad, (bcak, uc) in (('giris', gir), ('cikis', cik)):
            c[ad] = list(B[hangi[bcak]][2 if uc == 'topuk' else 3])
        C[f'y{n + 1}'] = c
    im.save(klasor / 'sayfa' / 'yuruyus.png')
    im, d = _sayfa(len(POZ) * 400 + 60, 760)
    for n, (ad, poz) in enumerate(POZ.items()):
        c = kukla(d, 200 + n * 400, poz)
        c.pop('_b')
        C[ad] = {k: v for k, v in c.items() if v}
    im.save(klasor / 'sayfa' / 'poz.png')
    im, d = _sayfa(9 * 170 + 40, 180)                           # ağız seti: dokuz Türkçe ağız şekli, soldan sağa
    for n, (ad, (en, boy, dis, dil)) in enumerate(AGIZ.items()):
        cx, cy = 105 + n * 170, 90
        if not boy:
            d.arc((cx - en / 2, cy - 30, cx + en / 2, cy + 12), 20, 160, fill=HAT, width=12)
        else:
            k = (cx - en / 2, cy - boy / 2, cx + en / 2, cy + boy / 2)
            d.ellipse(k, fill=(112, 36, 48), outline=HAT, width=7)
            if dis:
                d.chord((k[0] + 8, k[1] + 5, k[2] - 8, k[1] + boy * .9), 180, 360, fill='white')
            if dil:
                d.chord((k[0] + 12, cy, k[2] - 12, k[3] - 6), 0, 180, fill=(226, 112, 120))
        C['agiz-' + ad] = {'merkez': [float(cx), float(cy)]}
    im.save(klasor / 'sayfa' / 'agiz.png')
    im, d = _sayfa(300, 300)                                    # eşya: saplı kova
    d.arc((92, 40, 208, 210), 180, 360, fill=HAT, width=10)
    d.polygon([(78, 120), (222, 120), (204, 250), (96, 250)], fill=(208, 78, 70), outline=HAT, width=7)
    d.polygon([(86, 150), (214, 150), (211, 176), (89, 176)], fill=(244, 206, 110))
    C['kova'] = {'ust': [150., 42.], 'ayak': [150., 250.]}
    im.save(klasor / 'sayfa' / 'kova.png')
    (klasor / 'capalar.json').write_text(json.dumps(C, indent=1))
    return C


if __name__ == '__main__':
    ciz(sys.argv[1] if len(sys.argv) > 1 else 'cizgi-film-ornek')
    print('sayfalar yazıldı')
