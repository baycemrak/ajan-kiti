// Nesne filminin küçük alet kutusu. Her görüntü işlevi zamanın saf fonksiyonudur.
export const sik = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ara = (a, b, k) => a + (b - a) * k;
export const oran = (t, a, b) => sik((t - a) / (b - a));
export const egri = {
  yumusak: k => k * k * (3 - 2 * k),
  hizlan: k => k ** 3,
  yavasla: k => 1 - (1 - k) ** 3,
  carp: k => k >= 1 ? 1 : 1 - 2 ** (-10 * k),
  /** Fırlama: hızlı çıkar, yavaş varır. */
  firla: k => 1 - (1 - k) ** 5,
  /** Düşme: yerçekimiyle hızlanır; sekme = yere vurup kaç kez zıplar, geri = her sekmede kalan hız (0–1 arası). */
  dus(k, sekme = 0, geri = .5) {
    if (k <= 0) return 0; if (k >= 1) return 1;
    const d = 1 / (1 + 2 * geri * (1 - geri ** sekme) / (1 - geri)); if (k < d) return (k / d) ** 2;
    for (let i = 1, z = d; ; i++) { const u = 2 * d * geri ** i, q = Math.min(1, (k - z) / u); if (q < 1 || i === sekme) return 1 - geri ** (2 * i) * 4 * q * (1 - q); z += u; }
  },
  /** Oturma: hedefi biraz aşar, yerine iner. asma 1.7 ≈ %10 aşma. */
  otur: (k, asma = 1.7) => { const u = 1 - k; return 1 - u * u * (u + asma * (u - 1)); },
};
/** Yay: 0'dan 1'e gider, hedefi biraz aşar. sn = başlangıçtan beri geçen süre. */
export const yay = (sn, frekans = 2.4, sonum = 5) => sn <= 0 ? 0 : 1 - Math.exp(-sonum * sn) * Math.cos(2 * Math.PI * frekans * sn);
/** Anahtar kareler: anahtar(t, [[0, 1], [2, 5, egri.carp]]). Eğri, o anahtara varışa aittir. */
export function anahtar(t, liste) {
  if (t <= liste[0][0]) return liste[0][1];
  for (let i = 1; i < liste.length; i++) {
    const [z, d, e = egri.yumusak] = liste[i], [z0, d0] = liste[i - 1];
    if (t < z) return ara(d0, d, e((t - z0) / (z - z0)));
  }
  return liste.at(-1)[1];
}
/** Hamle: a'dan b'ye bas anında başlar, sure kadar sürer. hazirlik = önce ters yöne çekilme (yolun oranı, sürenin ilk çeyreği);
 *  artci = varınca hedefin çevresinde sönen salınım (yolun oranı), artciSure bitince tam b'de durur. İkisi de 0 iken düz geçiştir. */
export function hamle(t, a, b, bas, sure, {hazirlik = 0, artci = 0, frekans = 3, sonum = 5, artciSure = .6, e = egri.yumusak} = {}) {
  if (t <= bas) return a;
  const s = t - bas - sure, kur = hazirlik ? sure * .25 : 0, geri = a - (b - a) * hazirlik;
  if (s >= 0) return artci && s < artciSure ? b + (b - a) * artci * Math.exp(-sonum * s) * Math.sin(2 * Math.PI * frekans * s) * (1 - s / artciSure) : b;
  return t < bas + kur ? ara(a, geri, egri.yumusak((t - bas) / kur)) : ara(geri, b, e((t - bas - kur) / (sure - kur)));
}
/** Tohumlu rastgele: aynı tohum, aynı dizi. */
export function zar(tohum) {
  let s = tohum >>> 0;
  return () => { s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
}
/** El kamerası: üç uyumsuz sinüs. Dönen değer kabaca -1..1. */
export const el = (t, faz = 0) => (Math.sin(t * 1.3 + faz) + .6 * Math.sin(t * 2.9 + faz * 2.1) + .3 * Math.sin(t * 5.3 + faz * .7)) / 1.9;

/** Tek oda: bütün sesler aynı yankıdan geçer. o.ton / o.nefes çağrıları zaman, süre ve düzey alır. */
export function oda(ctx, {yanki = 1.6, islak = .22, tohum = 7} = {}) {
  const cik = ctx.createGain(), don = ctx.createConvolver(), isl = ctx.createGain(), r = zar(tohum), n = Math.ceil(yanki * ctx.sampleRate);
  const d = ctx.createBuffer(2, n, ctx.sampleRate);
  for (let c = 0; c < 2; c++) { const v = d.getChannelData(c); for (let i = 0; i < n; i++) v[i] = (r() * 2 - 1) * (1 - i / n) ** 3; }
  don.buffer = d; isl.gain.value = islak; cik.connect(ctx.destination); cik.connect(don).connect(isl).connect(ctx.destination);
  const zarf = (t, sure, duzey, atak) => { const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(duzey, t + atak); g.gain.exponentialRampToValueAtTime(1e-4, t + sure); g.connect(cik); return g; };
  return {
    ton(t, {hz = 220, son = hz, sure = .5, duzey = .3, atak = .005, tur = 'sine'} = {}) {
      const o = ctx.createOscillator(); o.type = tur; o.frequency.setValueAtTime(hz, t); o.frequency.exponentialRampToValueAtTime(son, t + sure);
      o.connect(zarf(t, sure, duzey, atak)); o.start(t); o.stop(t + sure);
    },
    nefes(t, {hz = 900, son = hz, sure = .4, duzey = .2, atak = .05, q = .8} = {}) {
      const b = ctx.createBuffer(1, Math.ceil(sure * ctx.sampleRate), ctx.sampleRate), v = b.getChannelData(0); for (let i = 0; i < v.length; i++) v[i] = r() * 2 - 1;
      const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(); s.buffer = b; f.type = 'bandpass'; f.Q.value = q;
      f.frequency.setValueAtTime(hz, t); f.frequency.exponentialRampToValueAtTime(son, t + sure); s.connect(f).connect(zarf(t, sure, duzey, atak)); s.start(t);
    },
  };
}
