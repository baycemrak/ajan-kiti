"""Çizgi film motoru: izlenmiş vektör hücreleri (iz.py) pozdan poza oynatır, kareleri kendi kalemiyle (kalem.cpp, Cairo) çizer.

Çizim yeniden yapılır, resim kaydırılmaz: her karede her hücrenin çokgenleri o karenin dönüşümüyle baştan boyanır.
Hareket TV usulüdür: ayrı çizilmiş pozlar, çekim çizelgesi, ikişer kare tutuş, hazırlık ve aşma, ezme-uzatma.

    f = Film(1920, 1080, 24, kare_say=240)
    @f.ciz
    def kare(t, i): ...            # t: Tuval, i: kare numarası
    f.video('cikti.mp4', ses='ses.wav')

Birimler: dünya = piksel (y aşağı). Hücrenin içi kendi pikseli; `birim` = bir "boy"un (ayakta karakter boyu) kaç hücre pikseli olduğu.
"""
import ctypes
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parent
_L = None


def _kalem():
    """kalem.cpp'yi gerekirse derler, kitaplığı yükler."""
    global _L
    if _L is not None:
        return _L
    kaynak = KOK / 'kalem.cpp'
    hedef = KOK / '.derleme' / ('kalem.dylib' if sys.platform == 'darwin' else 'kalem.so')
    if not hedef.exists() or hedef.stat().st_mtime < kaynak.stat().st_mtime:
        hedef.parent.mkdir(exist_ok=True)
        if not shutil.which('c++'):
            raise SystemExit('C++ derleyicisi gerekli. macOS: xcode-select --install · Debian/Ubuntu: sudo apt install g++')
        # Cairo'nun yeri: önce pkg-config, sonra bilinen kökler. Bir makinede iki mimarinin Cairo'su birlikte durabilir
        # (ör. Apple Silicon'da eski Intel kurulumu); Python'un mimarisine uymayan bağlanmaz, sıradaki denenir.
        aday = []
        if shutil.which('pkg-config'):
            for yol in ('/opt/homebrew/lib/pkgconfig', None):
                env = dict(os.environ, PKG_CONFIG_PATH=yol + ':' + os.environ.get('PKG_CONFIG_PATH', '')) if yol else None
                b = subprocess.run(['pkg-config', '--cflags', '--libs', 'cairo'], capture_output=True, text=True, env=env)
                if not b.returncode and b.stdout.split() not in aday:
                    aday.append(b.stdout.split())
        aday += [[f'-I{k}/include/cairo', f'-L{k}/lib', '-lcairo'] for k in ('/opt/homebrew', '/usr/local', '/usr')]
        hata = ''
        for bayrak in aday:
            d = subprocess.run(['c++', '-O2', '-std=c++17', '-shared', '-fPIC', str(kaynak), *bayrak, '-o', str(hedef)], capture_output=True, text=True)
            if not d.returncode:
                break
            hata = d.stderr
        else:
            raise SystemExit('kalem.cpp derlenemedi. Cairo kurulu mu? macOS: brew install cairo pkg-config · '
                             'Debian/Ubuntu: sudo apt install libcairo2-dev pkg-config\n' + hata[-1500:])
    L = ctypes.CDLL(str(hedef))
    u8, f8, u4 = (np.ctypeslib.ndpointer(t, flags='C_CONTIGUOUS') for t in (np.uint8, np.float64, np.uint32))
    i, d = ctypes.c_int, ctypes.c_double
    L.dolgu.argtypes = [u8, i, i, f8, u4, u4, i, f8, d]
    L.cizgi.argtypes = [u8, i, i, f8, f8, i, ctypes.c_uint32, i, f8]
    L.resim.argtypes = [u8, i, i, u8, i, i, i, f8, d, i]
    for f in (L.dolgu, L.cizgi, L.resim):
        f.restype = i
    _L = L
    return L


# ── dönüşümler (3×3) ─────────────────────────────────────────────────────────
def tasi(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def olcekle(sx, sy=None):
    return np.array([[sx, 0, 0], [0, sx if sy is None else sy, 0], [0, 0, 1]], float)


def dondur(derece):
    a = math.radians(derece)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], float)


def uygula(M, p):
    """M'yi (x, y) noktasına ya da (N, 2) dizisine uygular."""
    p = np.asarray(p, float)
    return p @ M[:2, :2].T + M[:2, 2]


def _m6(M):
    return np.array([M[0, 0], M[1, 0], M[0, 1], M[1, 1], M[0, 2], M[1, 2]], float)


def rgba(renk, alfa=1.):
    """'#RRGGBB' ya da (r, g, b) → 0xRRGGBBAA."""
    if isinstance(renk, str):
        renk = tuple(int(renk[k:k + 2], 16) for k in (1, 3, 5))
    r, g, b = (int(round(v)) for v in renk[:3])
    return (r << 24) | (g << 16) | (b << 8) | int(round(255 * alfa))


# ── zamanlama ────────────────────────────────────────────────────────────────
def ara(a, b, u):
    return a + (b - a) * u


def sinirla(u, a=0., b=1.):
    return max(a, min(b, u))


def yumusa(u):
    """Yavaş çık, yavaş gir."""
    u = sinirla(u)
    return u * u * (3 - 2 * u)


def hizlan(u):
    u = sinirla(u)
    return u * u


def yavasla(u):
    u = sinirla(u)
    return 1 - (1 - u) ** 2


def asim(u, pay=1.6):
    """Hedefi geçip geri oturur (aşma)."""
    u = sinirla(u) - 1
    return 1 + u * u * ((pay + 1) * u + pay)


def oran(i, bas, son):
    """i karesinin [bas, son] aralığındaki yeri, 0..1."""
    return sinirla((i - bas) / max(1, son - bas))


class Cizelge:
    """Çekim çizelgesi: [(kare, değer), ...]. al(i) → (değer, o değerin kaçıncı karesi, sıra)."""

    def __init__(self, satirlar):
        self.s = sorted(satirlar, key=lambda t: t[0])

    def al(self, i):
        k = 0
        for j, (b, _) in enumerate(self.s):
            if i >= b:
                k = j
        return self.s[k][1], i - self.s[k][0], k


# ── çizim ────────────────────────────────────────────────────────────────────
class Tuval:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = np.zeros((h, w, 4), np.uint8)

    def temizle(self, renk='#000000'):
        v = rgba(renk)
        self.px[:] = ((v >> 8) & 255, (v >> 16) & 255, v >> 24, 255)

    def dolgu(self, pts, say, renkler, M=np.eye(3), alfa=1.):
        """Çokgenleri sırayla boyar. pts (N, 2); say: çokgen başına nokta sayısı; renkler: 0xRRGGBBAA."""
        pts = np.ascontiguousarray(pts, np.float64)
        say = np.ascontiguousarray(say, np.uint32)
        renkler = np.ascontiguousarray(renkler, np.uint32)
        if pts.ndim != 2 or pts.shape[1] != 2 or int(say.sum()) != len(pts) or len(renkler) != len(say):
            raise ValueError(f'dolgu: {len(say)} çokgen için nokta ({pts.shape}) ya da renk ({len(renkler)}) sayısı tutmuyor')
        if _kalem().dolgu(self.px, self.w, self.h, pts, say, renkler, len(say), _m6(M), alfa):
            raise RuntimeError('kalem: dolgu çizilemedi')

    def cokgen(self, noktalar, renk, M=np.eye(3), alfa=1.):
        self.dolgu(noktalar, [len(noktalar)], [rgba(renk)], M, alfa)

    def elips(self, x, y, rx, ry, renk, M=np.eye(3), alfa=1., n=48):
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        self.cokgen(np.c_[x + rx * np.cos(a), y + ry * np.sin(a)], renk, M, alfa)

    def cizgi(self, noktalar, r, renk, M=np.eye(3), kapali=False, alfa=1.):
        """Kalınlığı değişen çizgi. r: tek sayı ya da nokta başına yarıçap."""
        p = np.ascontiguousarray(noktalar, np.float64)
        if p.ndim != 2 or p.shape[1] != 2:
            raise ValueError(f'cizgi: noktalar (N, 2) olmalı, gelen {p.shape}')
        r = np.ascontiguousarray(np.broadcast_to(np.asarray(r, np.float64), (len(p),)))
        if _kalem().cizgi(self.px, self.w, self.h, p, r, len(p), rgba(renk, alfa), int(kapali), _m6(M)):
            raise RuntimeError('kalem: çizgi çizilemedi')

    def resim(self, r, M=np.eye(3), alfa=1., yumusak=True):
        if _kalem().resim(self.px, self.w, self.h, r.px, r.w, r.h, int(r.alfasiz), _m6(M), alfa, int(yumusak)):
            raise RuntimeError('kalem: resim çizilemedi')

    def rgb(self):
        return self.px[:, :, 2::-1]


class Resim:
    """Boyalı fon ya da hazır resim. Hareket ettirilen karakter için değil: karakter hücredir."""

    def __init__(self, yol):
        from PIL import Image
        im = Image.open(yol)
        self.alfasiz = im.mode not in ('RGBA', 'LA', 'PA') and 'transparency' not in im.info
        a = np.asarray(im.convert('RGBA')).astype(np.float32)
        a[:, :, :3] *= a[:, :, 3:] / 255
        self.px = np.ascontiguousarray(a[:, :, [2, 1, 0, 3]].round().astype(np.uint8))
        self.h, self.w = self.px.shape[:2]


class CapaYok(KeyError):
    """Hücrede istenen çapa yok. İletisi düz okunur (KeyError iletiyi tırnak içinde, kaçışlı yazar)."""

    def __str__(self):
        return str(self.args[0])


class Hucre:
    """Tek çizim: mürekkep renkli siluet + üstüne boya adaları. Çapalar hücre pikselindedir."""

    def __init__(self, veri, ad=''):
        self.ad = ad
        P = [veri['siluet']] + [p['dis'] for p in veri['parcalar']]
        R = [veri['murekkep']] + [p['renk'] for p in veri['parcalar']]
        tut = [k for k, p in enumerate(P) if len(p) >= 3]
        self.pts = np.concatenate([np.asarray(P[k], float) for k in tut])
        self.say = np.array([len(P[k]) for k in tut], np.uint32)
        self.rgba = np.array([rgba(R[k]) for k in tut], np.uint32)
        self.boy = veri['boy']
        self.birim = float(veri.get('birim', veri['boy'][1]))
        self.capa = {'ayak': veri['ayak'], **veri.get('capa', {})}
        self.ek = veri.get('ek', {})

    @classmethod
    def yukle(cls, yol):
        yol = Path(yol)
        return cls(json.loads(yol.read_text()), yol.stem)

    def capa_al(self, ad):
        """Çapanın hücre pikselindeki yeri; yoksa hangi hücrede hangisinin eksik olduğunu ve nasıl verileceğini söyler."""
        if ad not in self.capa:
            kim = self.ad or '<hücre adı>'
            raise CapaYok(f"'{kim}' hücresinde '{ad}' çapası yok (olanlar: {', '.join(self.capa)}). Yerini sayfa pikseliyle çapa dosyasına yaz, "
                          f"iz.py'ye --capa ile ver: {{\"{kim}\": {{\"{ad}\": [x, y]}}}}")
        return self.capa[ad]

    def matris(self, x, y, boy=1., capa='ayak', ayna=False, ez=1., aci=0.):
        """Hücre pikseli → dünya. (x, y): çapanın dünyadaki yeri; boy: bir "boy"un dünyadaki uzunluğu.
        ez > 1 uzatır, < 1 ezer; en 1/√ez olur (hacim korunur: derinlik de aynı oranda değişmiş sayılır). ayna: yatay çevirir. aci: çapa etrafında derece."""
        k = boy / self.birim
        sx = k / math.sqrt(ez)
        c = self.capa_al(capa) if isinstance(capa, str) else capa
        return tasi(x, y) @ dondur(aci) @ olcekle(-sx if ayna else sx, k * ez) @ tasi(-c[0], -c[1])

    def nokta(self, ad, **yer):
        """Bir çapanın dünyadaki yeri."""
        return uygula(self.matris(**yer), self.capa_al(ad))

    def ciz(self, tuval, K=np.eye(3), alfa=1., **yer):
        tuval.dolgu(self.pts, self.say, self.rgba, K @ self.matris(**yer), alfa)

    def uste(self, tuval, ev, ev_capa, ev_yer, K=np.eye(3), kat=1., cevir=False, egim=0., kendi='merkez'):
        """Bu hücreyi (ağız, göz, eşya) `ev` hücresinin bir çapasına oturtur; ev nasıl dönüşüyorsa onunla dönüşür.
        ev_yer: ev'in ciz() için aldığı yer sözlüğü. kat: bu hücrenin pikseli başına ev pikseli. cevir: yatay çevirir.
        egim: derece. kendi: bu hücrenin ev çapasına gelecek çapası."""
        c = ev.capa_al(ev_capa) if isinstance(ev_capa, str) else ev_capa
        m = self.capa_al(kendi)
        M = ev.matris(**ev_yer) @ tasi(c[0], c[1]) @ dondur(egim) @ olcekle(-kat if cevir else kat, kat) @ tasi(-m[0], -m[1])
        tuval.dolgu(self.pts, self.say, self.rgba, K @ M)


class Kamera:
    """Yatay/dikey kaydırma ve yakınlaşma. derinlik: 1 = oyun düzlemi; küçüğü uzak (az kayar), büyüğü yakın (çok kayar)."""

    def __init__(self, w, h, x=None, y=None):
        self.w, self.h = w, h
        self.kok = (w / 2 if x is None else x, h / 2 if y is None else y)

    def matris(self, x, y, yakinlik=1., derinlik=1.):
        z = 1 + (yakinlik - 1) * derinlik
        bx = self.kok[0] + (x - self.kok[0]) * derinlik
        by = self.kok[1] + (y - self.kok[1]) * derinlik
        return tasi(self.w / 2, self.h / 2) @ olcekle(z) @ tasi(-bx, -by)


class Yuruyus:
    """Basan ayağı yere kilitleyen yürüyüş döngüsü.

    hucreler: döngünün çizimleri, sırayla. Her birinde iki çapa: 'giris' (bir önceki çizimle ortak yer noktası) ve
    'cikis' (bir sonrakiyle ortak yer noktası). Örnek: temas pozunda giris = arkadaki ayağın burnu, cikis = öndeki ayağın topuğu;
    düz basışta ikisi de topuk; itişte ikisi de burun. Ortak nokta dünyada kıpırdamaz; adım uzunluğu çizimden okunur."""

    def __init__(self, hucreler):
        self.h = list(hucreler)

    def _ileri(self, c, boy):
        return (c.capa_al('cikis')[0] - c.capa_al('giris')[0]) * boy / c.birim

    def yer(self, n, x0, boy, ayna=False):
        """n. çizim için (hücre, 'giris' çapasının dünya x'i). x0: ilk çizimde giris'in x'i. Çizim capa='giris' ile yere konur."""
        x = x0 + sum(self._ileri(self.h[j % len(self.h)], boy) for j in range(n)) * (-1 if ayna else 1)
        return self.h[n % len(self.h)], x

    def adim(self, boy):
        """Bir döngüde gidilen yol (dünya pikseli)."""
        return sum(self._ileri(c, boy) for c in self.h)


def agiz_cizelgesi(yol, fps):
    """dudak-senkronu çizelgesini (dudak.py cevir çıktısı) okur → işlev: konuşmanın kaçıncı karesi → ağız adı.
    Çizelgenin dışında 'IDLE' (kapalı ağız) döner."""
    v = json.loads(Path(yol).read_text())
    if v.get('kareler') and abs(float(v.get('fps', fps)) - fps) < 1e-6:
        K = v['kareler']
    else:
        K = ['IDLE'] * int(math.ceil(float(v['sure']) * fps))
        for s in v['cizelge']:
            for i in range(int(round(s['t'] * fps)), min(len(K), int(round((s['t'] + s['sure']) * fps)))):
                K[i] = s['sekil']
    return lambda i: K[i] if 0 <= i < len(K) else 'IDLE'


# ── film ─────────────────────────────────────────────────────────────────────
class Film:
    def __init__(self, w=1920, h=1080, fps=24, kare_say=240):
        self.w, self.h, self.fps, self.n = w, h, fps, kare_say
        self._f = None

    def ciz(self, f):
        """Kare işlevini kaydeder: f(tuval, kare_no)."""
        self._f = f
        return f

    def kare(self, i):
        t = Tuval(self.w, self.h)
        self._f(t, i)
        return t

    def png(self, i, yol):
        from PIL import Image
        Image.fromarray(np.ascontiguousarray(self.kare(i).rgb())).save(yol)

    def pano(self, kareler, yol, sutun=4, en=480, kirp=None):
        """Kare panosu ya da hareket şeridi: seçilen kareler küçültülüp numarasıyla dizilir. kirp = (x0, y0, x1, y1)."""
        from PIL import Image, ImageDraw
        K = []
        for i in kareler:
            im = Image.fromarray(np.ascontiguousarray(self.kare(i).rgb()))
            if kirp:
                im = im.crop(kirp)
            im = im.resize((en, round(en * im.height / im.width)), Image.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 64, 16), fill='black')
            d.text((3, 2), f'{i} · {i / self.fps:.2f}', fill='white')
            K.append(im)
        sutun = min(sutun, len(K))
        P = Image.new('RGB', (sutun * en, -(-len(K) // sutun) * K[0].height), 'white')
        for k, im in enumerate(K):
            P.paste(im, (k % sutun * en, k // sutun * im.height))
        P.save(yol, quality=88)

    def video(self, yol, ses=None, crf=16):
        """Bütün kareleri çizer, ffmpeg ile H.264 (yuv420p, bt709) yazar. Ölçüm için kare farklarını döndürür."""
        if not shutil.which('ffmpeg'):
            raise SystemExit('ffmpeg gerekli. macOS: brew install ffmpeg · Debian/Ubuntu: sudo apt install ffmpeg')
        k = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{self.w}x{self.h}', '-r', str(self.fps), '-i', '-']
        if ses:
            k += ['-i', str(ses)]
        k += ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
              '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-movflags', '+faststart']
        if ses:
            k += ['-c:a', 'aac', '-ar', '48000', '-b:a', '192k', '-t', f'{self.n / self.fps:.6f}']   # süreyi film belirler: kısa ses videoyu kesmez
        p = subprocess.Popen(k + [str(yol)], stdin=subprocess.PIPE)
        olcum, once = [], None
        for i in range(self.n):
            t = self.kare(i)
            p.stdin.write(t.px.tobytes())
            g = t.px[::4, ::4, :3].astype(np.int16)
            olcum.append({'kare': i, 'parlaklik': float(g.mean()), 'fark': 0. if once is None else float(np.abs(g - once).mean())})
            once = g
        p.stdin.close()
        if p.wait():
            raise RuntimeError('ffmpeg başarısız')
        return olcum


def denetle(olcum, fps, donuk_sn=1.25, siyah=6., esik=.02):
    """Ölçümden bulgu listesi: siyah kare, uzun donukluk. Boş liste = temiz."""
    B = [f"SİYAH kare {o['kare']}" for o in olcum if o['parlaklik'] < siyah]
    bas = None
    for o in olcum[1:] + [{'kare': len(olcum), 'fark': 1.}]:
        if o['fark'] < esik:
            bas = o['kare'] - 1 if bas is None else bas
        else:
            if bas is not None and (o['kare'] - bas) / fps > donuk_sn:
                B.append(f"DONUK kare {bas}–{o['kare'] - 1} ({(o['kare'] - bas) / fps:.2f} sn)")
            bas = None
    return B
