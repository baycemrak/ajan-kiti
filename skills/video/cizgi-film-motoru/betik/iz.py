"""İz sürme: düz zemin üstüne çizilmiş karakter sayfasını vektör hücrelere çevirir; motor onları kendi kalemiyle yeniden çizer.

    iz.py <sayfa.png> <çıktı klasörü> --ad a,b,c [--kalin 1] [--izgara] [--capa capalar.json] [--birim 470]

--ad       soldan sağa çizim adları ('-' = bu çizimi atla; '-' ile başlıyorsa --ad=-,b diye yaz); verilmezse <sayfa>-1, <sayfa>-2 ...
--kalin    çizgiyi bu kadar piksel kalınlaştırır (dış kontur iki piksel daha kalın)
--izgara   <çıktı>/<sayfa>-izgara.jpg: 100 piksellik ızgara ve bulunan çizimlerin kutuları; çapa koordinatı okumak için
--capa     sayfa pikselinde çapalar: {"ad": {"el": [x, y], "giris": [x, y]}}; hücre pikseline çevrilip hücreye yazılır
--birim    bir "boy"un (ayakta karakter boyu) sayfa pikseli; verilmezse çizimin kendi yüksekliği

Yöntem. Zemin = kenar piksellerinin ortanca rengi; zemine bağlı olmayan her ada bir çizimdir (soldan sağa).
Çizimin içi: mürekkep = koyu pikseller; kalan pikseller renk kümelerine ayrılır, her kümenin her adası bir çokgendir.
Çizim sırası: mürekkep rengiyle bütün siluet → renk adaları büyükten küçüğe. Çizgiler alttaki siluetten görünür; kapalı kontur gerekmez,
bu yüzden kesik fırça çizgisi de izlenir. Çıktı: çizim başına <ad>.json (hücre pikseli, y aşağı; 'ayak' = taban ortası).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

KOMSU = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]       # (dy, dx), saat yönünde


def sinir(m):
    """Tek parça ikili maskenin dış sınırı (Moore komşu izi) → sıralı [(x, y)]."""
    ys, xs = np.nonzero(m)
    if not len(ys):
        return np.zeros((0, 2))
    i = np.lexsort((xs, ys))[0]
    y0, x0 = int(ys[i]), int(xs[i])
    H, W = m.shape
    yol, y, x, g, ilk = [(x0, y0)], y0, x0, 6, None
    for _ in range(8 * int(m.sum()) + 10):
        for k in range(8):
            d = (g + k) % 8
            yy, xx = y + KOMSU[d][0], x + KOMSU[d][1]
            if 0 <= yy < H and 0 <= xx < W and m[yy, xx]:
                break
        else:
            break                                                            # tek piksel
        if (y, x) == (y0, x0):
            if ilk is None:
                ilk = d
            elif d == ilk:
                break                                                        # başlangıca aynı yönle dönüldü: tur bitti (ince çıkıntıda erken durmaz)
        y, x, g = yy, xx, (d + 6) % 8 if d % 2 == 0 else (d + 5) % 8        # aramaya son bakılan boş komşudan devam
        yol.append((x, y))
    if len(yol) > 1 and yol[-1] == yol[0]:
        yol.pop()
    return np.array(yol, float)


def duzle(p, sig=1.2, adim=1.5):
    """Piksel basamağını yumuşatır (dairesel Gauss), eşit aralıkla yeniden örnekler."""
    if len(p) < 8:
        return p
    r = int(sig * 3) + 1
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sig * sig))
    k /= k.sum()
    q = np.c_[[np.convolve(np.r_[p[-r:, i], p[:, i], p[:r, i]], k, 'valid') for i in (0, 1)]].T
    qq = np.vstack([q, q[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(qq, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(8, int(s[-1] / adim)), endpoint=False)
    return np.c_[np.interp(t, s, qq[:, 0]), np.interp(t, s, qq[:, 1])]


def _alan(q):
    return float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) / 2


def delikli(dis, delikler):
    """Delikli şekli tek çokgen yapar: her deliğe sıfır genişlikli köprü; delik ters yönde döner, dolgu onu boş bırakır."""
    p = np.asarray(dis, float)
    for h in delikler:
        h = np.asarray(h, float)
        if _alan(p) * _alan(h) > 0:
            h = h[::-1]
        d = ((p[:, None] - h[None]) ** 2).sum(2)
        i, j = np.unravel_index(np.argmin(d), d.shape)
        hh = np.roll(h, -j, 0)
        p = np.vstack([p[:i + 1], hh, hh[:1], p[i:]])
    return p


def cokgen(m, sig=1.2, en_kucuk_delik=12):
    """Tek parça maske → delikleri köprülenmiş tek çokgen."""
    ml, mn = nd.label(m, np.ones((3, 3)))                                    # sınır izi tek adayı dolaşır: en büyüğü
    if mn > 1:
        m = ml == np.argmax(np.bincount(ml.ravel())[1:]) + 1
    dolu = nd.binary_fill_holes(m)
    hl, hn = nd.label(dolu & ~m)
    D = [duzle(sinir(hl == h), min(sig, .9)) for h in range(1, hn + 1) if (hl == h).sum() >= en_kucuk_delik]
    return delikli(duzle(sinir(m), sig), [d for d in D if len(d) > 2])


def kumele(x, k, birles, tur=14):
    """Belirleyici k-ortalama; birbirine yakın merkezler birleşir → merkezler."""
    R = np.random.default_rng(1)
    x0 = x[R.choice(len(x), min(len(x), 20000), replace=False)].astype(float)
    c = x0[R.choice(len(x0), min(k, len(x0)), replace=False)]
    for _ in range(tur):
        e = np.argmin(((x0[:, None] - c[None]) ** 2).sum(2), 1)
        c = np.array([x0[e == j].mean(0) if (e == j).any() else c[j] for j in range(len(c))])
    while len(c) > 1:
        d = np.linalg.norm(c[:, None] - c[None], axis=2) + np.eye(len(c)) * 1e9
        i, j = np.unravel_index(np.argmin(d), d.shape)
        if d[i, j] > birles:
            break
        c = np.delete(np.vstack([c, (c[i] + c[j]) / 2]), [i, j], 0)
    return c


def zemin_maskesi(im, pay=26, genis=52):
    """Zemin pikselleri: kenara bağlı bölge geniş payla (ayak altı gölgesi de gider), çizgiyle kapanmış adalar dar payla."""
    kenar = np.vstack([im[0], im[-1], im[:, 0], im[:, -1]])
    z = np.median(kenar, 0)
    uzak = np.linalg.norm(im - z, axis=2)
    lab, _ = nd.label(uzak < genis)
    ids = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    dis = np.isin(lab, ids[ids > 0])
    lab, _ = nd.label((uzak < pay) & ~dis)
    buyuk = np.nonzero(np.bincount(lab.ravel()) >= 120)[0]                   # bacak arası, kol altı
    return dis | np.isin(lab, buyuk[buyuk > 0]), z


def karakterler(im, en_kucuk=4000, taban=True):
    """Zemine bağlı olmayan büyük adalar, soldan sağa → [(maske, (x0, y0, x1, y1))]. taban: ayak altındaki yer karalamasını siler."""
    zemin, _ = zemin_maskesi(im)
    lab, n = nd.label(nd.binary_opening(~zemin, iterations=1))
    L = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == i
        if m.sum() < en_kucuk:
            continue
        if taban:
            h = m.shape[0]
            alt = int(h * .93)                                               # ince yatay karalama: dikey açma ile silinir
            m[alt:] = nd.binary_opening(m[alt:], structure=np.ones((max(3, h // 60), 1), bool))
            ml, mn = nd.label(m)
            if mn > 1:
                m = ml == np.argmax(np.bincount(ml.ravel())[1:]) + 1
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        L.append((m[y0:y1, x0:x1], (sl[1].start + x0, sl[0].start + y0, sl[1].start + x1, sl[0].start + y1)))
    return sorted(L, key=lambda t: t[1][0])


def hucre(im, m, renk=24, murekkep=44, en_kucuk=90, birles=15., sil=None, kalin=0):
    """Karakter kırpımı (RGB float) + maskesi → hücre sözlüğü. sil: bu maskedeki çizim (ör. ağız) silinir, yeri komşu boyayla dolar.
    kalin: çizgiyi bu kadar piksel kalınlaştırır; dış kontur iki piksel daha kalın olur (fırça mürekkebi ağırlığı)."""
    H, W = m.shape
    lum = im @ [.299, .587, .114]
    kagit = nd.grey_closing(lum, size=(13, 13))                             # ince koyu çizgiler silinmiş hâli: çizginin altındaki boya
    ink = m & ((lum < murekkep) | ((lum < .74 * kagit) & (lum < 150)))       # koyu ya da çevresinden belirgin koyu (kahverengi ağız, burun çizgisi)
    il, _ = nd.label(ink)
    ia = np.bincount(il.ravel())
    ink &= ia[il] >= 14                                                      # doku beneği çizgi değildir
    kiyi = m & ~nd.binary_erosion(m, iterations=2)                           # zeminle karışmış kenar pikselleri
    ink |= kiyi & nd.binary_dilation(ink, iterations=2)
    if kalin:
        ink = (nd.binary_dilation(ink, iterations=kalin) & m) | (m & ~nd.binary_erosion(m, iterations=kalin + 2))
    if sil is not None:
        ink &= ~sil
    yum = nd.median_filter(im, size=(9, 9, 1))
    boya = m & ~nd.binary_dilation(ink, iterations=1) & ~kiyi                # çizginin ve kenarın karışık pikselleri kümeye girmez
    if sil is not None:
        boya &= ~sil
    c = kumele(yum[boya], renk, birles) if boya.any() else np.zeros((0, 3))   # hepsi çizgi olabilir (kapalı ağız)
    Q = np.full((H, W), -1)
    if len(c):
        Q[boya] = np.argmin(((yum[boya][:, None] - c[None]) ** 2).sum(2), 1)
    for j in range(len(c)):                                                  # benek: küçük ada en yakın komşu renge katılır
        cl, cn = nd.label(Q == j)
        if cn:
            a = np.bincount(cl.ravel())
            kucuk = np.nonzero(a < en_kucuk)[0]
            Q[np.isin(cl, kucuk[kucuk > 0])] = -2
    bilinmeyen = m & ~ink & (Q < 0)
    if bilinmeyen.any() and len(c):
        _, (iy, ix) = nd.distance_transform_edt((Q < 0) | ~m, return_indices=True)
        Q[bilinmeyen] = Q[iy[bilinmeyen], ix[bilinmeyen]]
    Q[~m | ink] = -1
    A = []                                                                   # (dolu alan, kutu, maske, renk)
    for j in range(len(c)):
        cl, cn = nd.label(Q == j)
        for q, sl in enumerate(nd.find_objects(cl), 1):
            sl = tuple(slice(max(0, v.start - 4), v.stop + 4) for v in sl)
            r = cl[sl] == q
            if r.sum() >= 6:
                A.append((int(nd.binary_fill_holes(r).sum()), sl, r, np.median(im[sl][r], 0)))
    A.sort(key=lambda t: -t[0])
    sira = np.full((H, W), -1)
    for i, (_, sl, r, _) in enumerate(A):
        sira[sl][r] = i
    P = []
    for i, (_, sl, r, rgb) in enumerate(A):
        r = r | (nd.binary_dilation(r, iterations=2) & (sira[sl] > i))        # sonra çizilecek komşunun altına taşar: arada çizgi rengi sızmaz
        P.append({'renk': '#%02X%02X%02X' % tuple(int(round(v)) for v in rgb), 'dis': np.round(cokgen(r) + [sl[1].start, sl[0].start], 2).tolist()})
    koyu = ink & (lum < murekkep)
    mr = np.median(im[koyu if koyu.any() else ink if ink.any() else m], 0)
    renkli = ink & (np.linalg.norm(yum - mr, axis=2) > 70) & ~kiyi           # ana mürekkepten uzak tonlu çizgi (ağız, burun, kırışık): üstte ayrı parça
    cl, cn = nd.label(nd.binary_opening(renkli, iterations=1) | (renkli & nd.binary_erosion(m, iterations=4)))
    for q, sl in enumerate(nd.find_objects(cl), 1):
        sl = tuple(slice(max(0, v.start - 4), v.stop + 4) for v in sl)
        r = cl[sl] == q
        if r.sum() >= 10:
            P.append({'renk': '#%02X%02X%02X' % tuple(int(round(v)) for v in np.percentile(im[sl][r], 30, 0)),
                      'dis': np.round(cokgen(r, .8) + [sl[1].start, sl[0].start], 2).tolist()})
    mh = '#%02X%02X%02X' % tuple(int(round(v)) for v in mr)
    ml, mn = nd.label(m)                                                     # siluet: her ada ayrı çokgen, en büyüğü başta
    S = [np.round(cokgen(ml == q, 1.0), 2).tolist() for q in np.argsort(-np.bincount(ml.ravel())[1:]) + 1]
    ys, xs = np.nonzero(m)
    alt = ys.max()
    ayak = [float(xs[ys > alt - max(2, H // 50)].mean()), float(alt)]
    return {'boy': [W, H], 'ayak': ayak, 'murekkep': mh,
            'siluet': S[0], 'parcalar': [{'renk': mh, 'dis': q} for q in S[1:]] + P}


def iz(yol, **k):
    im = np.asarray(Image.open(yol).convert('RGB')).astype(float)
    return [hucre(im[y0:y1, x0:x1], m, **k) | {'kaynak': [int(x0), int(y0)]} for m, (x0, y0, x1, y1) in karakterler(im)]


def izgara(im, K, adlar, yol, adim=100):
    """Sayfanın üstüne ızgara ve çizim kutuları: çapa koordinatları buradan okunur."""
    from PIL import ImageDraw
    P = Image.fromarray(im.astype(np.uint8))
    d = ImageDraw.Draw(P)
    for x in range(0, P.width, adim):
        d.line((x, 0, x, P.height), fill=(255, 255, 255), width=1)
        d.text((x + 3, 2), str(x), fill=(0, 0, 0))
    for y in range(0, P.height, adim):
        d.line((0, y, P.width, y), fill=(255, 255, 255), width=1)
        d.text((3, y + 2), str(y), fill=(0, 0, 0))
    for ad, (_, (x0, y0, x1, y1)) in zip(adlar, K):
        d.rectangle((x0, y0, x1, y1), outline=(220, 30, 30), width=2)
        d.text((x0 + 4, y1 + 4), ad, fill=(160, 0, 0))
    P.save(yol, quality=88)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('sayfa'); a.add_argument('cikti'); a.add_argument('--renk', type=int, default=24)
    a.add_argument('--murekkep', type=int, default=44); a.add_argument('--en-kucuk', type=int, default=90); a.add_argument('--ad')
    a.add_argument('--kalin', type=int, default=0); a.add_argument('--izgara', action='store_true'); a.add_argument('--capa')
    a.add_argument('--birim', type=float); a.add_argument('--en-kucuk-cizim', type=int, default=4000)
    g = a.parse_args()
    im = np.asarray(Image.open(g.sayfa).convert('RGB')).astype(float)
    K = karakterler(im, en_kucuk=g.en_kucuk_cizim, taban=False)
    if not K:
        raise SystemExit('çizim bulunamadı: zemin düz renk mi, çizim --en-kucuk-cizim pikselden büyük mü?')
    adlar = g.ad.split(',') if g.ad else [f'{Path(g.sayfa).stem}-{i + 1}' for i in range(len(K))]
    if len(adlar) != len(K):
        raise SystemExit(f'{len(K)} çizim bulundu, {len(adlar)} ad verildi')
    kotu = [ad for ad in adlar if not ad or ad in ('.', '..') or '/' in ad or '\\' in ad]      # ad dosya adı olur: çıktı klasöründen çıkamaz
    if kotu:
        print(f"--ad: geçersiz ad {', '.join(map(repr, kotu))}. Ad boş olamaz, yol ayracı (/ \\) ve '..' içeremez; "
              'hücre <çıktı>/<ad>.json olarak yazılır.', file=sys.stderr)
        raise SystemExit(2)
    C = json.loads(Path(g.capa).read_text()) if g.capa else {}
    if set(C) - set(adlar):
        raise SystemExit(f"çapa dosyasındaki ad çizimlerde yok: {', '.join(sorted(set(C) - set(adlar)))} (adlar: {', '.join(adlar)})")
    Path(g.cikti).mkdir(parents=True, exist_ok=True)
    if g.izgara:
        izgara(im, K, adlar, Path(g.cikti) / f'{Path(g.sayfa).stem}-izgara.jpg')
    for ad, (m, (x0, y0, x1, y1)) in zip(adlar, K):
        if ad == '-':
            continue
        h = hucre(im[y0:y1, x0:x1], m, renk=g.renk, murekkep=g.murekkep, en_kucuk=g.en_kucuk, kalin=g.kalin)
        capa = {k: [float(p[0] - x0), float(p[1] - y0)] for k, p in C.get(ad, {}).items()}
        h |= {'kaynak': [int(x0), int(y0)], 'birim': g.birim or h['boy'][1], 'capa': capa} | ({'ayak': capa['ayak']} if 'ayak' in capa else {})
        (Path(g.cikti) / f'{ad}.json').write_text(json.dumps(h, separators=(',', ':')))
        print(ad, len(h['parcalar']), 'parça', sum(len(p['dis']) for p in h['parcalar']), 'nokta', 'çapalar:', ', '.join(['ayak', *capa]))
