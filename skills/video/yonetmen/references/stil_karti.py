#!/usr/bin/env python3
"""Çizim stil kartını doğrular, bir kareyi karta karşı ölçer, iki karenin stilini karşılaştırır.

  python3 stil_karti.py dogrula stil-kartlari/boyali-guaj.json [öbür.json …]
  python3 stil_karti.py olc kare.png kart.json [--ozne 0.25,0.15,0.75,0.85]
  python3 stil_karti.py karsilastir onayli.png yeni.png

Çıkış: 0 bulgu yok · 1 bulgu var · 2 kullanım ya da okuma hatası (bozuk kartla `olc` da 2 verir).
Ölçülen yalnız kaba renk ve çizgi istatistiğidir: palet, ayrık renk sayısı, ince çizgi payı, merkez–kenar ayrışması.
Biçim dili, yüz, anatomi, hareket ve "bu kare güzel mi" ölçülmez; temiz çıktı "stil tuttu" demek değildir, bulgu
yalnız bakılacak yeri gösterir. Kareyi kurulu ffmpeg/ffprobe okur; şeffaf PNG'de yalnız uyarır, önce fonuyla sen birleştir.
`--ozne`: öznenin durduğu kutu (sol,üst,sağ,alt; 0–1). Varsayılan orta kutu; özne kenardaysa ver.
"""
import json
import os
import re
import subprocess
import sys

# Eşikler. Hepsi başlangıç değeridir: sentetik karelerle sınandı, gerçek filmlerle ayarlanmadı.
# Projede onaylı karenin `olc` çıktısına bakıp karta `olcu` alanıyla kendi aralığını yaz.
ESIK = {
    'en': 256,            # çalışma genişliği (px): alan oranı ve renk için yeter, saf Python'da ~1 sn sürer
    'kova': 16,           # kanal başına renk basamağı: sıkıştırma gürültüsünü yutar, ayrı boyaları ayırır
    'kapsam': 0.95,       # ayrık renk sayılırken örtülen piksel payı: kenar yumuşatma artığı dışarıda kalır
    'kume_dE': 10,        # bu kadar yakın kovalar tek baskın renk sayılır (aynı boyanın gürültüsü)
    'baskin_pay': 0.03,   # karenin %3'ünden küçük renk baskın değildir (göz parıltısı, küçük eşya)
    'palet_dE': 25,       # kart rengine bu kadar yakın renk palette sayılır: ışık/gölge tonu girer, başka boya girmez
    'palet_disi': {'duz': .20, 'tek-golge': .25, 'kademeli': .35, 'boyali': .45},  # palet dışı piksel payı üst sınırı; ton sayısı arttıkça gevşer
    'ayrik_renk': {'duz': (1, 16), 'tek-golge': (2, 24), 'kademeli': (6, 80), 'boyali': (40, 4096)},  # düz boya az kova doldurur, fırça işi çok
    'ince_k': 3,          # iki yanında 3 px ötesi farklıysa ince yapı: 256 px'te ≤5 px, yani 1080p'de ≤~38 px çizgi
    'cizgi_dE': 22,       # `olc`: kartın çizgi rengine bu kadar yakın piksel çizgi adayıdır (kenar yumuşatma payı)
    'ince_dE': 20,        # ince yapının iki yanından farkı: doku gürültüsü altında, kontur üstünde kalır
    'cizgi_orani': {'yok': (0, .015), 'ince': (.003, .06), 'kalin': (.015, .15), 'tarama': (.08, .50)},  # çizgi pikseli / kare; tek figürlü orta plan varsayımı
    'kontrast': 3.0,      # özne–fon göreli parlaklık oranı: erişilebilirlikte metin dışı grafik nesnenin alt sınırı; altında siluet küçük ekranda ve gri tonda kaybolur
    'kontrast_cizgili': 1.5,  # karede kontur varsa dolgu farkı buna inebilir; ayrımı çizgi taşır
    'rol_dE': 10,         # kartta özne ile fon bu kadar yakınsa özne çizgiyle tanımlıdır (tek çizgi, gravür); kütle ölçüsü atlanır
    'fon_dE': 15,         # merkezde fondan bu kadar ayrılan piksel özne adayıdır
    'ozne_pay': 0.05,     # özne kutusunun en az %5'i fondan ayrışmalı; altı "özne yok ya da fona karışmış"
    'kenar': 0.10,        # fon rengi karenin dış %10'luk çerçevesinden okunur
    'ayni_palet': 12,     # iki karenin baskın renkleri arası ağırlıklı ΔE; aynı boyanın farklı ışığı altında, başka boya üstünde kalır
    'ayni_ayrik': (2.0, 8),   # ayrık renk sayısı en az 2 kat ve 8 kova ayrışırsa gölgeleme modeli değişmiştir
    'ayni_cizgi': (0.5, 0.01),  # ince yapı payı büyüğün yarısından ve 1 puandan çok ayrışırsa çizgi dili değişmiştir
}

ROLLER = ('ozne', 'golge', 'fon', 'vurgu', 'cizgi')
METIN = ('ad', 'baslik', 'bicim', 'golge_notu', 'doku', 'fon_islemi', 'goz_yuz', 'en_iyi', 'en_kotu', 'istem_eki')
HAREKET = ('kare', 'tutma', 'smear', 'ikincil', 'malzeme')
KARE = ('birler', 'ikiler', 'ucler', 'karisik')
HEX = re.compile(r'^#[0-9A-Fa-f]{6}$')
BUYUK = r'[A-ZÇĞİÖŞÜ][a-zçğıöşü]+'


class Hata(Exception):
    pass


# --- renk ---

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _dogrusal(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def parlaklik(c):
    r, g, b = (_dogrusal(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def kontrast(a, b):
    la, lb = sorted((parlaklik(a), parlaklik(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


_LAB = {}


def lab(c):
    if c not in _LAB:
        r, g, b = (_dogrusal(v) for v in c)
        x, y, z = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
        fx, fy, fz = (t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in (x, y, z))
        _LAB[c] = (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))
    return _LAB[c]


def dE(a, b):
    """CIE76: iki Lab rengi arasındaki düz uzaklık. ~2 zor fark edilir, ~10 aynı ailenin başka tonu, 25+ başka renk."""
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def hexle(c):
    return '#%02X%02X%02X' % tuple(c)


# --- kart ---

def ozel_ad(metin):
    """İstem ekinde özel ad sezgisi. Tek sözcüklü adı kaçırır; eki küçük harfle yazmak yanlış alarmı sıfırlar."""
    b = [f'ardışık büyük harfli sözcükler "{m.group(0)}"' for m in re.finditer(rf'\b{BUYUK}(?: {BUYUK})+\b', metin)]
    b += [f'ad çağıran kalıp "{m.group(0)}"' for m in re.finditer(rf"(?i:\b(?:in the )?style of\b|\binspired by\b|\btarzında\b)|\b{BUYUK}'s\b", metin)]
    return b


def kart_paleti(kart):
    p = kart['palet']
    return [(r, p[r]) for r in ROLLER] + [(f'ek{i + 1}', h) for i, h in enumerate(p.get('ek', []))]


def aralik(kart, ad, anahtar):
    return tuple(kart.get('olcu', {}).get(ad) or ESIK[ad][anahtar])


def dogrula(kart):
    b = []
    if not isinstance(kart, dict):
        return ['kart bir JSON nesnesi olmalı']
    b += [f'eksik ya da boş alan: {a}' for a in METIN if not (isinstance(kart.get(a), str) and kart[a].strip())]
    cizgi, hareket, palet = kart.get('cizgi'), kart.get('hareket'), kart.get('palet')
    if not (isinstance(cizgi, dict) and isinstance(cizgi.get('tip'), str) and cizgi['tip'] in ESIK['cizgi_orani'] and all(isinstance(cizgi.get(a), str) and cizgi[a].strip() for a in ('kalinlik', 'incelme'))):
        b.append('cizgi: tip (' + ' / '.join(ESIK['cizgi_orani']) + '), kalinlik ve incelme gerek')
        cizgi = None
    if not (isinstance(hareket, dict) and isinstance(hareket.get('kare'), str) and hareket['kare'] in KARE and all(isinstance(hareket.get(a), str) and hareket[a].strip() for a in HAREKET)):
        b.append('hareket: kare (' + ' / '.join(KARE) + '), tutma, smear, ikincil ve malzeme gerek')
    if not (isinstance(kart.get('golgeleme'), str) and kart['golgeleme'] in ESIK['ayrik_renk']):
        b.append('golgeleme: ' + ' / '.join(ESIK['ayrik_renk']) + ' olmalı')
    boz = kart.get('bozulma')
    if not (isinstance(boz, list) and 3 <= len(boz) <= 4 and all(isinstance(s, str) and s.strip() for s in boz)):
        b.append('bozulma: 3–4 somut belirti gerek')
    olcu = kart.get('olcu', {})
    sayi = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if not (isinstance(olcu, dict) and all(ad in ('ayrik_renk', 'cizgi_orani') and isinstance(v, list) and len(v) == 2 and sayi(v[0]) and sayi(v[1]) and v[0] <= v[1]
                                           for ad, v in olcu.items())):
        b.append('olcu: yalnız ayrik_renk ve cizgi_orani, her biri [alt, üst]')
    if isinstance(kart.get('istem_eki'), str):
        b += [f'istem_eki: {s}; yalnız özellik tarif et' for s in ozel_ad(kart['istem_eki'])]
    if not (isinstance(palet, dict) and all(isinstance(palet.get(r), str) and HEX.match(palet[r]) for r in ROLLER)
            and isinstance(palet.get('ek', []), list) and all(isinstance(h, str) and HEX.match(h) for h in palet.get('ek', []))):
        return b + ['palet: ' + ', '.join(ROLLER) + ' rolleri #RRGGBB olmalı (isteğe bağlı ek: [#RRGGBB…])']
    renk = {h.upper() for _, h in kart_paleti(kart)}
    n = kart.get('en_cok_renk')
    if not (isinstance(n, int) and not isinstance(n, bool) and n >= 2):
        b.append('en_cok_renk: 2 ya da daha büyük tam sayı olmalı')
    elif len(renk) > n:
        b.append(f'palette {len(renk)} ayrı renk var, en_cok_renk {n}')
    ozne, fon, cz = rgb(palet['ozne']), rgb(palet['fon']), rgb(palet['cizgi'])
    k = kontrast(ozne, fon)
    konturlu = cizgi and cizgi['tip'] != 'yok' and min(kontrast(cz, fon), kontrast(cz, ozne)) >= ESIK['kontrast']
    if k < ESIK['kontrast'] and not konturlu:
        b.append(f"özne–fon kontrastı {k:.2f}, en az {ESIK['kontrast']} olmalı (ya da çizgi hem özneden hem fondan {ESIK['kontrast']} ayrışmalı)")
    return b


# --- kare ---

def oku(yol):
    """Kareyi en yakın komşuyla küçültüp ham RGB alır: yeni renk üretmez, alan oranlarını korur."""
    if not os.path.isfile(yol):
        raise Hata(f'{yol}: dosya yok')
    try:
        c = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,pix_fmt', '-of', 'json', yol],
                           capture_output=True, text=True)
        s = (json.loads(c.stdout or '{}').get('streams') or [None])[0]
        if c.returncode or not s:
            raise Hata(f'{yol}: görüntü olarak okunamadı')
        en = min(ESIK['en'], s['width'])
        boy = max(1, round(s['height'] * en / s['width']))
        c = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-frames:v', '1', '-vf', f'scale={en}:{boy}:flags=neighbor',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    except FileNotFoundError:
        raise Hata('ffmpeg/ffprobe bulunamadı; kurulu olmalı')
    if c.returncode or len(c.stdout) != en * boy * 3:
        raise Hata(f'{yol}: ffmpeg kareyi çözemedi')
    if re.search(r'rgba|bgra|argb|abgr|^ya|yuva|gbrap', s.get('pix_fmt', '')):
        print(f'UYARI: {yol} şeffaflık taşıyor; saydam yerler rastgele renk okunur, fonuyla birleştirip ölç')
    v = c.stdout
    return en, boy, [(v[i], v[i + 1], v[i + 2]) for i in range(0, len(v), 3)]


def kovala(px):
    adim = 256 // ESIK['kova']
    kova = {}
    for p in px:
        k = kova.setdefault((p[0] // adim, p[1] // adim, p[2] // adim), [0, 0, 0, 0])
        k[0] += 1
        k[1] += p[0]
        k[2] += p[1]
        k[3] += p[2]
    return sorted(((n, (r // n, g // n, b // n)) for n, r, g, b in kova.values()), reverse=True)


def ayrik_renk(kovalar, n):
    toplam = 0
    for i, (adet, _) in enumerate(kovalar, 1):
        toplam += adet
        if toplam >= ESIK['kapsam'] * n:
            return i
    return len(kovalar)


def kumele(px):
    """Baskın renkler: dolu kovadan boşa doğru, yakın kova öncekine katılır. → [(pay, renk)], büyükten küçüğe."""
    kume = []
    for adet, renk in kovala(px):
        for k in kume:
            if dE(lab(k[1]), lab(renk)) < ESIK['kume_dE']:
                k[0] += adet
                break
        else:
            kume.append([adet, renk])
    n = max(len(px), 1)
    return sorted(((adet / n, renk) for adet, renk in kume), reverse=True)


def ince_yapi(en, boy, aday, farkli):
    """Bir eksende k px ötedeki iki komşusundan da ayrışan pikseller: çizgi, tarama, ince doku.
    Dolgu ve tek taraflı kenar sayılmaz. aday(i): piksel sayılmaya değer mi; farkli(i, j): j, i'den ayrışıyor mu."""
    k = ESIK['ince_k']
    ince = bytearray(en * boy)
    for y in range(boy):
        for x in range(en):
            i = y * en + x
            if aday(i) and ((k <= x < en - k and farkli(i, i - k) and farkli(i, i + k)) or
                            (k <= y < boy - k and farkli(i, i - k * en) and farkli(i, i + k * en))):
                ince[i] = 1
    return ince


def cozumle(yol):
    en, boy, px = oku(yol)
    return {'en': en, 'boy': boy, 'px': px, 'lab': [lab(p) for p in px], 'ayrik': ayrik_renk(kovala(px), len(px)), 'kume': kumele(px)}


def olc(kare, kart, kutu=(0.25, 0.15, 0.75, 0.85)):
    c = cozumle(kare)
    en, boy, px, n = c['en'], c['boy'], c['px'], len(c['px'])
    palet = [(rol, lab(rgb(h))) for rol, h in kart_paleti(kart)]
    satir, bulgu = [], []

    def yaz(ad, deger, beklenen, tamam):
        satir.append(f"{'GEÇTİ' if tamam else 'BULGU'}  {ad}: {deger} (beklenen {beklenen})")
        if not tamam:
            bulgu.append(ad)

    disi = 0
    for pay, renk in c['kume']:
        rol, uzak = min(((r, dE(lab(renk), l)) for r, l in palet), key=lambda t: t[1])
        if uzak > ESIK['palet_dE']:
            disi += pay
        if pay >= ESIK['baskin_pay']:
            satir.append(f"       baskın {hexle(renk)} %{pay * 100:.0f} → en yakın {rol}, ΔE {uzak:.0f}" + ('  PALET DIŞI' if uzak > ESIK['palet_dE'] else ''))
    sinir = ESIK['palet_disi'][kart['golgeleme']]
    yaz('palet dışı piksel payı', f'%{disi * 100:.0f}', f'≤ %{sinir * 100:.0f}', disi <= sinir)
    alt, ust = aralik(kart, 'ayrik_renk', kart['golgeleme'])
    yaz(f"ayrık renk sayısı ({kart['golgeleme']})", c['ayrik'], f'{alt}–{ust}', alt <= c['ayrik'] <= ust)
    # çizgi: kartın çizgi rengine yakın, iki yanı ise o renkte olmayan ve ondan açıkça ayrışan piksel
    # (koyu dolgu, koyu fon ve çizgi rengine yakın doku gürültüsü çizgi sayılmaz)
    cz, L = lab(rgb(kart['palet']['cizgi'])), c['lab']
    uye = [dE(l, cz) <= ESIK['cizgi_dE'] for l in L]
    ince = ince_yapi(en, boy, uye.__getitem__, lambda i, j: not uye[j] and dE(L[i], L[j]) > ESIK['ince_dE'])
    cizgi = sum(ince) / n
    alt, ust = aralik(kart, 'cizgi_orani', kart['cizgi']['tip'])
    yaz(f"çizgi piksel payı ({kart['cizgi']['tip']})", f'%{cizgi * 100:.1f}', f'%{alt * 100:.1f}–{ust * 100:.1f}', alt <= cizgi <= ust)

    if dE(lab(rgb(kart['palet']['ozne'])), lab(rgb(kart['palet']['fon']))) < ESIK['rol_dE']:
        satir.append('       özne–fon ayrışması: kartta özne çizgiyle tanımlı, kütle ölçüsü atlandı')
    else:
        m = ESIK['kenar']
        halka = [px[y * en + x] for y in range(boy) for x in range(en) if not (m * en <= x < (1 - m) * en and m * boy <= y < (1 - m) * boy)]
        fon = kumele(halka)[0][1]
        x0, y0, x1, y1 = (round(kutu[0] * en), round(kutu[1] * boy), round(kutu[2] * en), round(kutu[3] * boy))
        ic = [i for y in range(y0, y1) for i in range(y * en + x0, y * en + x1)]
        aday = [px[i] for i in ic if not ince[i] and dE(c['lab'][i], lab(fon)) > ESIK['fon_dE']]
        pay = len(aday) / max(len(ic), 1)
        if pay < ESIK['ozne_pay']:
            yaz('özne kutusunda fondan ayrışan kütle', f'%{pay * 100:.0f}', f"≥ %{ESIK['ozne_pay'] * 100:.0f}", False)
        else:
            ozne = kumele(aday)[0][1]
            gerek = ESIK['kontrast'] if kart['cizgi']['tip'] == 'yok' else ESIK['kontrast_cizgili']
            k = kontrast(ozne, fon)
            yaz(f'özne–fon kontrastı (özne {hexle(ozne)}, fon {hexle(fon)})', f'{k:.2f}', f'≥ {gerek}', k >= gerek)
    return satir, bulgu


def palet_uzakligi(a, b):
    def yon(x, y):
        return sum(pay * min(dE(lab(r), lab(s)) for _, s in y) for pay, r in x) / sum(pay for pay, _ in x)
    a, b = ([k for k in x if k[0] >= 0.01] or x[:1] for x in (a, b))
    return max(yon(a, b), yon(b, a))


def karsilastir(yol_a, yol_b):
    a, b = cozumle(yol_a), cozumle(yol_b)
    for c in (a, b):  # renkten bağımsız: iki yanından ΔE ile ayrışan her ince yapı
        L = c['lab']
        c['ince_pay'] = sum(ince_yapi(c['en'], c['boy'], lambda i: True, lambda i, j: dE(L[i], L[j]) > ESIK['ince_dE'])) / len(L)
    satir, bulgu = [], []

    def yaz(ad, deger, sinir, tamam):
        satir.append(f"{'AYNI ' if tamam else 'FARK '}  {ad}: {deger} (sınır {sinir})")
        if not tamam:
            bulgu.append(ad)

    u = palet_uzakligi(a['kume'], b['kume'])
    yaz('palet uzaklığı (ağırlıklı ΔE)', f'{u:.1f}', f"≤ {ESIK['ayni_palet']}", u <= ESIK['ayni_palet'])
    kat, fark = ESIK['ayni_ayrik']
    x, y = sorted((a['ayrik'], b['ayrik']))
    yaz('ayrık renk sayısı', f"{a['ayrik']} / {b['ayrik']}", f'< {kat} kat ya da ≤ {fark} kova fark', not (y > kat * x and y - x > fark))
    oran, taban = ESIK['ayni_cizgi']
    x, y = sorted((a['ince_pay'], b['ince_pay']))
    yaz('ince yapı (çizgi) payı', f"%{a['ince_pay'] * 100:.1f} / %{b['ince_pay'] * 100:.1f}", f'fark ≤ %{max(taban, oran * y) * 100:.1f}', y - x <= max(taban, oran * y))
    return satir, bulgu


def main(arg):
    if not arg or arg[0] not in ('dogrula', 'olc', 'karsilastir'):
        print(__doc__)
        return 2
    try:
        if arg[0] == 'dogrula':
            if len(arg) < 2:
                print('kullanım: stil_karti.py dogrula kart.json [öbür.json …]')
                return 2
            kotu = 0
            for yol in arg[1:]:
                b = dogrula(kart_oku(yol))
                kotu += bool(b)
                print(f"{'BULGU' if b else 'GEÇTİ'}  {yol}" + ''.join(f'\n       {s}' for s in b))
            return 1 if kotu else 0
        kutu = (0.25, 0.15, 0.75, 0.85)
        if '--ozne' in arg:
            i = arg.index('--ozne')
            try:
                kutu = tuple(float(s) for s in arg[i + 1].split(','))
                assert len(kutu) == 4 and 0 <= kutu[0] < kutu[2] <= 1 and 0 <= kutu[1] < kutu[3] <= 1
            except (IndexError, ValueError, AssertionError):
                raise Hata('--ozne sol,üst,sağ,alt biçiminde 0–1 arası dört sayı ister')
            arg = arg[:i] + arg[i + 2:]
        if len(arg) != 3:
            print('kullanım: stil_karti.py olc kare.png kart.json [--ozne …]  |  stil_karti.py karsilastir onayli.png yeni.png')
            return 2
        if arg[0] == 'olc':
            kart = kart_oku(arg[2])
            b = dogrula(kart)
            if b:
                raise Hata(f'{arg[2]} geçerli kart değil: ' + '; '.join(b))
            satir, bulgu = olc(arg[1], kart, kutu)
            ozet = f"{len(bulgu)} bulgu: kare \"{kart['baslik']}\" kartının sayılarıyla uyuşmuyor" if bulgu else 'bulgu yok (renk ve çizgi sayıları kartla uyuşuyor; stilin tuttuğunu göz söyler)'
        else:
            satir, bulgu = karsilastir(arg[1], arg[2])
            ozet = f'{len(bulgu)} fark: iki kare aynı çizim dilinde görünmüyor' if bulgu else 'fark yok (palet ve çizgi sayıları yakın; aynı stil olduğunu göz söyler)'
    except Hata as e:
        print(f'HATA: {e}')
        return 2
    print('\n'.join(satir) + '\n' + ozet)
    return 1 if bulgu else 0


def kart_oku(yol):
    try:
        with open(yol, encoding='utf-8') as d:
            return json.load(d)
    except (OSError, ValueError) as e:
        raise Hata(f'{yol}: kart okunamadı ({e})')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
