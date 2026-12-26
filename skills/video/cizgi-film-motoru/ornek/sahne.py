"""Örnek sahne: deneme kuklası yürür, durur, konuşur, masadaki kovaya uzanır ve kaldırır; kamera kayar ve yaklaşır.

    python3 sahne.py [klasör]            # <klasör>/sahne.mp4 + olcum.json (varsayılan klasör: ./cizgi-film-ornek)
    python3 sahne.py [klasör] pano       # <klasör>/pano.jpg: her yarım saniyeden bir kare
    python3 sahne.py [klasör] serit 60 120 2     # <klasör>/serit.jpg: 60–120 arası ikişer kare

Kendi filminde değişecek yerler: sayfalar (kukla.py yerine çizdirdiğin sayfalar), çapalar, poz çizelgesi, replik, yerleşim.
Bu dosyayı başka klasöre kopyaladıysan motorun yerini ver: CIZGIFILM_BETIK=<…/cizgi-film-motoru/betik> python3 sahne.py
Klasörde hucre/*.json ve agiz.json hazırsa onlar kullanılır; yoksa deneme kuklası çizilir.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BURASI = Path(__file__).resolve().parent
BETIK = Path(os.environ.get('CIZGIFILM_BETIK') or BURASI.parent / 'betik').expanduser().resolve()
if not (BETIK / 'cizgifilm.py').is_file():
    print(f'motor klasörü bulunamadı: {BETIK} içinde cizgifilm.py yok. CIZGIFILM_BETIK=<…/cizgi-film-motoru/betik> ver', file=sys.stderr)
    sys.exit(2)
sys.path[:0] = [str(BURASI), str(BETIK), str(BETIK.parent / 'ornek')]      # kopyada kukla.py yoksa skill'in ornek/ klasöründeki kullanılır
import iz  # noqa: E402
import kukla  # noqa: E402
from cizgifilm import Cizelge, Film, Hucre, Kamera, Yuruyus, agiz_cizelgesi, ara, denetle, oran, uygula, yumusa  # noqa: E402

W, H, FPS = 1920, 1080, 24
ZEMIN, BOY = 900, 520                        # ayakların bastığı y; kuklanın boyu (dünya pikseli)
DUR_X = 1080                                 # kuklanın durduğu yer (ayak çapası)
REPLIK = 'Merhaba! Şu kovayı alayım.'
ADIM = 13                                    # yürüyüş çizimi sayısı; her çizim iki kare tutulur
T_DUR, T_SOZ, T_HAZIR, T_UZAN, T_KALDIR, SON = ADIM * 2, 40, 104, 112, 126, 192
poz = Cizelge([(T_DUR, 'dur'), (T_SOZ - 4, 'konus'), (96, 'dur'), (T_HAZIR, 'hazir'), (T_UZAN, 'uzan'), (T_KALDIR, 'kaldir')])
SERT = {'dur': .94, 'konus': 1.05, 'hazir': .92, 'uzan': 1.06, 'kaldir': 1.07}      # poza girişte ezme (<1) ya da uzatma (>1)
GOLGE = '#4A3A2E'


def hazirla(klasor):
    """Sayfaları çizer, iz sürer, çapaları hücre pikseline çevirip hucre/*.json yazar; ağız çizelgesini üretir."""
    C = kukla.ciz(klasor)
    (klasor / 'hucre').mkdir(exist_ok=True)
    adlar = {'yuruyus': [f'y{n}' for n in range(1, 9)], 'poz': list(kukla.POZ), 'agiz': ['agiz-' + a for a in kukla.AGIZ], 'kova': ['kova']}
    for sayfa, L in adlar.items():
        im = np.asarray(Image.open(klasor / 'sayfa' / f'{sayfa}.png').convert('RGB')).astype(float)
        K = iz.karakterler(im, en_kucuk=300, taban=False)
        assert len(K) == len(L), f'{sayfa}: {len(K)} çizim bulundu, {len(L)} bekleniyordu'
        for ad, (m, (x0, y0, x1, y1)) in zip(L, K):
            v = iz.hucre(im[y0:y1, x0:x1], m, en_kucuk=20)
            capa = {k: [p[0] - x0, p[1] - y0] for k, p in C[ad].items() if p}
            v |= {'birim': v['boy'][1] if sayfa == 'kova' else kukla.BOY, 'capa': capa} | ({'ayak': capa['ayak']} if 'ayak' in capa else {})
            (klasor / 'hucre' / f'{ad}.json').write_text(json.dumps(v, separators=(',', ':')))
    dudak = BETIK.parents[1] / 'dudak-senkronu' / 'betik' / 'dudak.py'             # komşu skill; kendi ağız çizelgen varsa bu adım çalışmaz
    if not dudak.is_file():
        print(f'dudak-senkronu skill\'i bulunamadı: {dudak}. Kur ya da çizelgeyi kendin üret: dudak.py cevir … -o {klasor / "agiz.json"}', file=sys.stderr)
        sys.exit(2)
    subprocess.run([sys.executable, str(dudak), 'cevir', '--metin', REPLIK, '--sure', '2.2', '--fps', str(FPS), '-o', str(klasor / 'agiz.json')],
                   check=True, stdout=subprocess.DEVNULL)


def kur(klasor):
    klasor = Path(klasor)
    if not (klasor / 'agiz.json').exists():
        hazirla(klasor)
    h = {p.stem: Hucre.yukle(p) for p in (klasor / 'hucre').glob('*.json')}
    agiz = agiz_cizelgesi(klasor / 'agiz.json', FPS)
    yuru = Yuruyus([h[f'y{n}'] for n in range(1, 9)])
    _c, _x = yuru.yer(ADIM - 1, 0., BOY)                         # son yürüyüş çiziminde gövde DUR_X'e gelsin
    x0 = DUR_X - (_x + (_c.capa['ayak'][0] - _c.capa['giris'][0]) * BOY / _c.birim)
    el = h['uzan'].nokta('el', x=DUR_X, y=ZEMIN, boy=BOY)        # uzanınca elin geldiği yer: kovanın sapı burada durur
    sap = (float(el[0]), float(el[1]) + 6)
    kova_boy = .2 * BOY
    masa_y = sap[1] + kova_boy * (h['kova'].capa['ayak'][1] - h['kova'].capa['ust'][1]) / h['kova'].birim
    kam = Kamera(W, H, 760, 520)
    film = Film(W, H, FPS, kare_say=SON)
    olcum = {}

    @film.ciz
    def kare(t, i):
        u, v = yumusa(oran(i, 0, T_DUR + 10)), yumusa(oran(i, T_UZAN, SON - 20))
        cx, cy, z = ara(ara(760, 1080, u), 1180, v), ara(520, 560, v), ara(1., 1.25, v)
        K, UZAK, YAKIN = kam.matris(cx, cy, z), kam.matris(cx, cy, z, .55), kam.matris(cx, cy, z, 1.6)
        kayit = olcum.setdefault(i, {})
        t.temizle('#EAD9B8')
        for x in (300, 1000, 1700):                              # uzak katman: duvardaki pencereler (az kayar)
            t.cokgen([(x, 150), (x + 300, 150), (x + 300, 520), (x, 520)], '#6E5A48', UZAK)
            t.cokgen([(x + 16, 166), (x + 284, 166), (x + 284, 504), (x + 16, 504)], '#BFE0EE', UZAK)
            t.cizgi([(x + 150, 166), (x + 150, 504)], 6, '#6E5A48', UZAK)
        t.cokgen([(-2000, ZEMIN - 60), (5000, ZEMIN - 60), (5000, 3000), (-2000, 3000)], '#B9966C', K)      # zemin
        t.cizgi([(-2000, ZEMIN - 60), (5000, ZEMIN - 60)], 5, '#6E5A48', K)
        mx = sap[0] - 110                                        # masa: kova tam elin uzandığı yerde durur
        for bx in (mx + 30, mx + 400):
            t.cokgen([(bx, masa_y), (bx + 34, masa_y), (bx + 34, ZEMIN + 10), (bx, ZEMIN + 10)], '#7A5234', K)
        t.cokgen([(mx, masa_y), (mx + 470, masa_y), (mx + 470, masa_y + 38), (mx, masa_y + 38)], '#9A6A44', K)
        t.cizgi([(mx, masa_y), (mx + 470, masa_y), (mx + 470, masa_y + 38), (mx, masa_y + 38)], 4, '#3A2A1E', K, kapali=True)

        if i < T_DUR:                                            # yürüyüş: basan ayak yere kilitli, çizim ikişer kare
            c, xg = yuru.yer(i // 2, x0, BOY)
            ad, yer = c.ad, dict(x=xg, y=ZEMIN, boy=BOY, capa='giris')
            kayit['basan'] = [float(xg), float(ZEMIN)]
        else:                                                    # pozdan poza: girişte iki kare ezme/uzatma, iki kare geri tepme
            ad, yas, _ = poz.al(i)
            c, s = h[ad], SERT.get(ad, 1.)
            yer = dict(x=DUR_X, y=ZEMIN, boy=BOY, capa='ayak', ez=s if yas < 2 else 1 - (s - 1) * .35 if yas < 4 else 1.)
        tasiyor = i >= T_KALDIR
        if not tasiyor:                                          # kova masada
            h['kova'].ciz(t, K, x=sap[0], y=sap[1], boy=kova_boy, capa='ust')
        ayak = c.nokta('ayak', **yer)
        t.elips(ayak[0], ZEMIN + 4, 120, 16, GOLGE, K, .25)      # temas gölgesi
        c.ciz(t, K, **yer)
        s = agiz(i - T_SOZ)
        h['agiz-' + s].uste(t, c, 'agiz', yer, K, kat=.3)       # ağız: başın çapasına oturur, başla birlikte ezilir
        if 'el' in c.capa and i >= T_UZAN:
            e = c.nokta('el', **yer)
            kayit['el'], kayit['sap'] = [float(e[0]), float(e[1])], list(sap)
            if tasiyor:                                          # kova elde: çapaya asılı, sönerek sallanır
                sn = (i - T_KALDIR) / FPS
                h['kova'].ciz(t, K, x=e[0], y=e[1] + 6, boy=kova_boy, capa='ust', aci=14 * math.exp(-sn / .5) * math.cos(2 * math.pi * 1.4 * sn))
        t.elips(cx - 620, ZEMIN + 250, 230, 200, '#5E8A54', YAKIN)                # ön plan: saksı bitkisi (çok kayar)
        t.elips(cx - 470, ZEMIN + 320, 200, 190, '#4C7646', YAKIN)

    return film, olcum


if __name__ == '__main__':
    A = sys.argv[1:]
    klasor = Path(A.pop(0)) if A and A[0] not in ('pano', 'serit') else Path('cizgi-film-ornek')
    klasor.mkdir(parents=True, exist_ok=True)
    film, olcum = kur(klasor)
    if A[:1] == ['pano']:
        film.pano(range(0, SON, 12), klasor / 'pano.jpg')
    elif A[:1] == ['serit']:
        a, b, d = (int(v) for v in A[1:4])
        film.pano(range(a, b + 1, d), klasor / 'serit.jpg', sutun=8, en=420)
    else:
        o = film.video(klasor / 'sahne.mp4')
        (klasor / 'olcum.json').write_text(json.dumps({'kare': o, 'nokta': {str(i): v for i, v in olcum.items()}}))
        print(f'{klasor / "sahne.mp4"}  {SON / FPS:.1f} sn · bulgular:', denetle(o, FPS) or 'yok')
