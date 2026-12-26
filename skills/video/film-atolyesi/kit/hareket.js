// Film kurucu: hareketler bir kez bildirilir, her kare zamandan baştan hesaplanır, sesler hareketlerden çıkar.
import {anahtar, oran, egri, yay, el as elSalinimi, oda, sik, zar} from './kit.js';
import {giydir} from './gorunumler.js';
const BICIM = {dikey: [1080, 1920], yatay: [1920, 1080], kare: [1080, 1080]};
const HUY = {sert: {sure: .45, e: egri.carp}, yumusak: {sure: .7, e: egri.yavasla}, agir: {sure: .95, e: egri.yavasla}, yayli: {sure: .8, e: k => k >= 1 ? 1 : yay(k * .9, 1.6, 6)}};
// Ses malzemesi: [temas tonu Hz, tınlama sn, gürültü süzgeci Hz, dalga]
const MALZEME = {kagit: [150, .09, 3200, 'triangle'], ahsap: [230, .13, 1500, 'triangle'], cam: [1320, .5, 5200, 'sine'], metal: [620, .6, 3800, 'triangle'], tas: [110, .16, 900, 'triangle'],
  plastik: [420, .07, 2400, 'square'], su: [380, .22, 1100, 'sine'], daktilo: [300, .05, 4200, 'square']};

export function film({sure, fps = 30, bicim = 'dikey', gorunum = 'matbaa', metin, dil = 'tr', adim = 0, yavaslat}) {
  const q = new URLSearchParams(location.search); bicim = q.get('bicim') || bicim; dil = q.get('dil') || dil;
  if (!BICIM[bicim]) throw new Error('biçim: dikey, yatay ya da kare'); if (!(sure > 0)) throw new Error('film süresi gerekli');
  const [en, boy] = BICIM[bicim], b = Math.min(en, boy) / 100, kok = document.getElementById('film'), sahne = document.getElementById('sahne');
  document.documentElement.style.setProperty('--b', b + 'px'); kok.style.setProperty('--en', en + 'px'); kok.style.setProperty('--boy', boy + 'px'); kok.classList.add(bicim); document.documentElement.lang = dil;
  const G = giydir(kok, gorunum), huy = HUY[G.hareket];
  if (metin) for (const e of document.querySelectorAll('[data-m]')) { const m = metin[dil]?.[e.dataset.m]; if (m === undefined) throw new Error(`metin eksik: ${dil}.${e.dataset.m}`); e.textContent = m; }
  // Dil ya da anlatım süreyi değiştirirse: yavaslat = {en: [[anaSn, yeniSn], …]}
  const buk = yavaslat?.[dil], bukulmus = t => { if (!buk) return t; const ters = buk.map(([a, y]) => [y, a, k => k]); return t > ters.at(-1)[0] ? ters.at(-1)[1] + t - ters.at(-1)[0] : anahtar(t, ters); };
  const filmSn = t => !buk ? t : t > buk.at(-1)[0] ? buk.at(-1)[1] + t - buk.at(-1)[0] : anahtar(t, buk.map(([a, y]) => [a, y, k => k]));
  const isler = [], olaylar = [], ekSes = [], sus = [], durum = new Map(); let kam = [], sars = [], elK = .25, temel; const olculer = [], ustler = [];
  const sec = s => { const l = typeof s === 'string' ? [...document.querySelectorAll(s)] : s instanceof Element ? [s] : [...s]; if (!l.length) throw new Error('öğe bulunamadı: ' + s); return l; };
  const D = e => { let d = durum.get(e); if (!d) durum.set(e, d = {iz: {}}); return d; };
  const olay = (t, tur, e, guc = 1) => olaylar.push({t: +filmSn(t).toFixed(3), tur, guc, e});
  const yer = e => { let x = e.offsetWidth / 2, y = e.offsetHeight / 2, w = e.offsetWidth, h = e.offsetHeight; if (e.offsetWidth === undefined) { const r = e.getBoundingClientRect(), s = sahne.getBoundingClientRect(); return {x: r.left - s.left + r.width / 2, y: r.top - s.top + r.height / 2, w: r.width, h: r.height}; }
    for (let p = e; p && p !== sahne && p !== kok; p = p.offsetParent) { x += p.offsetLeft; y += p.offsetTop; } return {x, y, w, h}; };
  const nokta = h => Array.isArray(h) ? {x: h[0] * en, y: h[1] * boy, w: 0, h: 0} : yer(sec(h)[0]);
  function bol(e, tur) {
    if (e.dataset.bolundu) return [...e.querySelectorAll('[data-parca]:not(:has([data-parca]))')];
    const dizi = [], dilim = new Intl.Segmenter(dil, {granularity: 'grapheme'}); e.dataset.bolundu = tur;
    const gez = n => { for (const c of [...n.childNodes]) { if (c.nodeType === 1) { gez(c); continue; } if (c.nodeType !== 3) continue;
      const y = document.createDocumentFragment();
      for (const p of c.data.split(/(\s+)/)) { if (!p) continue; if (/^\s+$/.test(p)) { y.append(' '); continue; }
        const k = document.createElement('span'); k.dataset.parca = 'kelime'; if (tur === 'kelime') { k.textContent = p; dizi.push(k); }
        else for (const {segment} of dilim.segment(p)) { const h = document.createElement('span'); h.dataset.parca = 'harf'; h.textContent = segment; k.append(h); dizi.push(h); } y.append(k); }
      c.replaceWith(y); } }; gez(e); return dizi;
  }
  const TUR = {  // k: 0 gizli, 1 yerinde
    yuksel: (d, k) => { d.y += (1 - k) * b * 9; d.o *= sik(k * 1.6); }, in: (d, k) => { d.y -= (1 - k) * b * 9; d.o *= sik(k * 1.6); },
    sol: (d, k) => { d.x -= (1 - k) * b * 16; d.o *= sik(k * 1.6); }, sag: (d, k) => { d.x += (1 - k) * b * 16; d.o *= sik(k * 1.6); },
    buyu: (d, k) => { d.s *= .4 + .6 * k; d.o *= sik(k * 2); }, carp: (d, k) => { d.s *= 1 + (1 - k) * 1.4; d.o *= sik(k * 2.5); },
    maske: (d, k) => { if (k <= 0) d.o = 0; d.klip = `inset(-10% ${100 - k * 110}% -10% -10%)`; }, perde: (d, k) => { if (k <= 0) d.o = 0; d.klip = `inset(${100 - k * 110}% -10% -10% -10%)`; }, iris: (d, k) => { if (k <= 0) d.o = 0; d.klip = `circle(${k * 75}% at 50% 50%)`; },
    odak: (d, k) => { d.bul += (1 - k) * b * 1.6; d.o *= sik(k * 1.4); }, devril: (d, k) => { d.rx += (1 - k) * -85; d.o *= sik(k * 2); }, savrul: (d, k) => { d.don += (1 - k) * -18; d.y += (1 - k) * b * 12; d.o *= sik(k * 2); },
    soluk: (d, k) => { d.o *= k; },
  };
  const parcala = (s, p) => p ? sec(s).flatMap(e => bol(e, p)) : sec(s);
  const gecis = yon => (s, t, {tur = 'yuksel', sure: u = huy.sure, gecikme, parca, e = yon > 0 ? huy.e : egri.hizlan, ses = yon > 0 ? 'gel' : 'git', guc = .6} = {}) => {
    if (!TUR[tur]) throw new Error('hareket türü yok: ' + tur + '. Olanlar: ' + Object.keys(TUR).join(', '));
    const l = parcala(s, parca), g = gecikme ?? (parca === 'harf' ? .025 : parca ? .07 : .09);
    l.forEach((x, i) => { D(x); isler.push([x, (d, z) => { const k = e(oran(z, t + i * g, t + i * g + u)); TUR[tur](d, yon > 0 ? k : 1 - k); }]); });
    if (ses) olay(t, ses, l[0], guc); return f;
  };
  const f = {en, boy, b, bicim, dil, gorunum: G,
    giris: gecis(1), cikis: gecis(-1),
    /** Öğeyi yeni bir hâle götürür; verilen özellikler o andan sonra orada kalır. */
    git(s, t, {x, y, olcek, don, opak, sure: u = huy.sure, e = huy.e, ses, guc = .6} = {}) { for (const n of sec(s)) { const iz = D(n).iz; for (const [k, v, i0] of [['x', x, 0], ['y', y, 0], ['olcek', olcek, 1], ['don', don, 0], ['opak', opak, 1]]) if (v !== undefined) { const l = iz[k] ??= [[0, i0]]; if (t < l.at(-1)[0]) throw new Error(`git: ${k} hareketleri zaman sırasıyla ve çakışmadan yazılır (${t} sn)`); l.push([t, l.at(-1)[1]], [t + u, v, e]); } } if (ses) olay(t, ses, sec(s)[0], guc); return f; },
    /** Ortak öğe geçişi: A, B'nin yerine ve boyuna dönüşür. Bir sahneyi öbürüne taşır. */
    tasi(a, c, t, {sure: u = .8, e = egri.yumusak} = {}) { const A = sec(a)[0], C = sec(c)[0]; D(A); D(C); let ra, rc; olculer.push(() => { ra = yer(A); rc = yer(C); });
      const k = z => e(oran(z, t, t + u)), ara = (p, r, q) => p + (r - p) * q;
      isler.push([A, (d, z) => { const q = k(z); d.x += (rc.x - ra.x) * q; d.y += (rc.y - ra.y) * q; d.sx *= ara(1, rc.w / ra.w, q); d.sy *= ara(1, rc.h / ra.h, q); d.o *= 1 - oran(q, .1, .4); }],
        [C, (d, z) => { const q = k(z); d.x += (ra.x - rc.x) * (1 - q); d.y += (ra.y - rc.y) * (1 - q); d.sx *= ara(ra.w / rc.w, 1, q); d.sy *= ara(ra.h / rc.h, 1, q); d.o *= oran(q, .12, .4); }]); olay(t, 'gecis', C); return f; },
    /** Kamera: [[sn, hedef ya da [0-1, 0-1], yakınlık, dönüş?, eğri?], …] */
    kamera(l, {el = .25} = {}) { kam = l; elK = el; l.forEach(([t], i) => i && olay(Math.max(0, l[i - 1][0]), 'gecis', null, .35)); return f; },
    sarsinti(t, guc = 1) { sars.push([t, guc]); olay(t, 'carp', null, guc); return f; },
    sayac(s, t, {bas = 0, son, sure: u = 1.4, ondalik = 0, on = '', ek = '', e = egri.yavasla} = {}) { const n = sec(s)[0], y = new Intl.NumberFormat(dil, {minimumFractionDigits: ondalik, maximumFractionDigits: ondalik}); n.style.fontVariantNumeric = 'tabular-nums'; n.textContent = on + y.format(son) + ek; D(n);
      isler.push([n, (d, z) => { const m = on + y.format(bas + (son - bas) * e(oran(z, t, t + u))) + ek; if (n.textContent !== m) n.textContent = m; }]); for (let i = 0; i < 6; i++) olay(t + u * (i / 6) ** 1.6, 'tik', n, .25); olay(t + u, 'bas', n, .6); return f; },
    daktilo(s, t, {hiz = 18} = {}) { for (const n of sec(s)) bol(n, 'harf').forEach((h, i) => { D(h); isler.push([h, (d, z) => { if (z < t + i / hiz) d.o = 0; }]); if (i % 2 === 0) olay(t + i / hiz, 'tus', n, .35); }); return f; },
    cizgi(s, t, {sure: u = 1, e = egri.yumusak} = {}) { sec(s).forEach((n, i) => { n.setAttribute('pathLength', 1); n.style.strokeDasharray = '1 1'; D(n).svg = true; isler.push([n, (d, z) => { const k = e(oran(z, t + i * .12, t + i * .12 + u)); n.style.strokeDashoffset = 1 - k; n.style.visibility = k ? '' : 'hidden'; }]); }); olay(t, 'cizgi', null, .5); return f; },
    vurgula(s, t, {renk = 'var(--vurgu)', sure: u = .5} = {}) { const kalin = G.vurguAltinda ? '42%' : '.09em'; for (const n of sec(s)) { n.style.background = `linear-gradient(${renk},${renk}) no-repeat 0 ${G.vurguAltinda ? 88 : 98}%`; D(n); isler.push([n, (d, z) => { n.style.backgroundSize = `${100 * egri.yavasla(oran(z, t, t + u))}% ${kalin}`; }]); } olay(t, 'cizgi', sec(s)[0], .5); return f; },
    cubuk(s, t, {yon = 'dikey', gecikme = .08, sure: u = .8} = {}) { sec(s).forEach((n, i) => { D(n).koken = yon === 'dikey' ? '50% 100%' : '0 50%'; isler.push([n, (d, z) => { const k = huy.e(oran(z, t + i * gecikme, t + i * gecikme + u)); d[yon === 'dikey' ? 'sy' : 'sx'] *= Math.max(.0001, k); }]); olay(t + i * gecikme, 'bas', n, .35); }); return f; },
    /** Önce/sonra: üstteki öğe soldan sağa açılır. */
    karsilastir(s, t, {sure: u = 1.4, kadar = 1} = {}) { const n = sec(s)[0]; D(n); isler.push([n, (d, z) => { d.klip = `inset(0 ${100 - 100 * kadar * egri.yumusak(oran(z, t, t + u))}% 0 0)`; }]); olay(t, 'gecis', n, .7); return f; },
    akis(s, {hiz = 10, yon = -1} = {}) { for (const n of sec(s)) { D(n); isler.push([n, (d, z) => { d.x += yon * hiz * b * z; }]); } return f; },
    yuz(s, {genlik = 1, faz = 0} = {}) { sec(s).forEach((n, i) => { D(n); isler.push([n, (d, z) => { d.y += elSalinimi(z * .7, faz + i * 2.3) * b * genlik; d.don += elSalinimi(z * .5, faz + i) * genlik * .8; }]); }); return f; },
    bas(s, t) { const n = sec(s)[0]; D(n); isler.push([n, (d, z) => { const k = z - t; if (k > -.08 && k < .5) d.s *= 1 - .08 * (k < 0 ? 1 + k / .08 : Math.exp(-k * 12)); }]); return f; },
    /** İmleç: [[sn, hedef, 'tik'?], …]. Yay çizerek gider, tıkladığı öğeyi bastırır. */
    imlec(l) { const n = document.createElement('div'); n.dataset.imlec = ''; n.setAttribute('aria-hidden', 'true'); n.innerHTML = `<svg viewBox="0 0 24 24" width="100%"><circle cx="4" cy="3" r="9" fill="none" stroke="var(--ana)" stroke-width="1.4"/><path d="M4 3l14 6.5-6 1.9-2.6 6z" fill="#111" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>`; sahne.append(n); D(n); const halka = n.querySelector('circle');
      for (const [t, h, w] of l) if (w === 'tik') { olay(t, 'tik', Array.isArray(h) ? null : sec(h)[0]); if (!Array.isArray(h)) f.bas(h, t); } let P; olculer.push(() => { P = l.map(([t, h]) => { const q = nokta(h); return [t, {x: q.x + q.w * .32, y: q.y + q.h * .3}]; }); });
      isler.push([n, (d, z) => { let i = P.findIndex(([t]) => t > z); if (i < 0) i = P.length; const [t1, q] = P[Math.min(i, P.length - 1)], [t0, p] = P[Math.max(0, i - 1)], u = Math.min(.9, (t1 - t0) * .8), k = i && i < P.length ? egri.yumusak(oran(z, t1 - u, t1 - .06)) : 1, uz = Math.hypot(q.x - p.x, q.y - p.y);
        d.x = p.x + (q.x - p.x) * k - uz * .12 * Math.sin(Math.PI * k) * Math.sign(q.y - p.y || 1) - b; d.y = p.y + (q.y - p.y) * k - uz * .08 * Math.sin(Math.PI * k) - b; d.o *= oran(z, P[0][0] - .3, P[0][0]);
        const r = l.filter(([t, , w]) => w === 'tik' && z >= t && z < t + .45).map(([t]) => (z - t) / .45)[0]; halka.setAttribute('r', r === undefined ? 0 : 2 + 12 * r); halka.style.opacity = r === undefined ? 0 : 1 - r; }]); return f; },
    /** Ekran kaydını oynatır (betik/ekran_kaydet.mjs çıktısı): kare + imleç + tıklamaya yakınlaşma. */
    kayit(s, klasor, t, {bas: ilk = 0, hiz = 1, yakin = 1.5} = {}) { const n = sec(s)[0], x = n.getContext('2d'); D(n); f.bekle(fetch(`${klasor}/kayit.json`).then(r => { if (!r.ok) throw new Error('kayıt yok: ' + klasor); return r.json(); }).then(async K => {
        // Kareler gerektikçe açılır; uzun kayıt belleği doldurmaz.
        const bellek = new Map(), al = i => { if (!bellek.has(i)) { const g = new Image(); g.src = `${klasor}/${K.kareler[i].dosya}`; bellek.set(i, g.decode().then(() => g)); if (bellek.size > 24) bellek.delete(bellek.keys().next().value); } return bellek.get(i); }; let istek = 0; n.width = K.en * K.olcek; n.height = K.boy * K.olcek;
        const tik = K.olaylar.filter(o => o.tur === 'tik'), yol = K.olaylar.filter(o => o.x !== undefined); for (const o of tik) olay(t + (o.t - ilk) / hiz, 'tik', n); for (const o of K.olaylar) if (o.tur === 'tus') olay(t + (o.t - ilk) / hiz, 'tus', n, .3);
        const odak = [[0, 0]]; for (const o of tik) { const a = Math.max(odak.at(-1)[0] + .01, o.t - .7); odak.push([a, odak.at(-1)[1]], [a + .6, 1, egri.yumusak], [Math.max(a + .6, o.t + 1.1), 1], [Math.max(a + .6, o.t + 1.1) + .7, 0, egri.yumusak]); }
        isler.push([n, async (d, z) => { const u = Math.max(0, ilk + (z - t) * hiz), no = ++istek, g = await al(Math.max(0, K.kareler.findLastIndex(k => k.t <= u))); if (no !== istek) return;
          const son = yol.findIndex(o => o.t > u), q = yol[son < 0 ? yol.length - 1 : son], p = yol[Math.max(0, (son < 0 ? yol.length : son) - 1)] ?? q; let X = K.en / 2, Y = K.boy / 2; if (q) { const w = son < 0 ? 1 : egri.yumusak(oran(u, Math.max(p.t, q.t - .7), q.t)); X = p.x + (q.x - p.x) * w; Y = p.y + (q.y - p.y) * w; }
          const m = 1 + (yakin - 1) * anahtar(u, odak), W = K.en / m, H = K.boy / m, L = sik(X - W / 2, 0, K.en - W), T = sik(Y - H / 2, 0, K.boy - H), o = K.olcek; x.imageSmoothingQuality = 'high'; x.drawImage(g, L * o, T * o, W * o, H * o, 0, 0, n.width, n.height);
          if (q) { const cx = (X - L) * m * o, cy = (Y - T) * m * o, B = K.en * o / 32, r = tik.find(e => u >= e.t && u < e.t + .4); if (r) { const k = (u - r.t) / .4; x.globalAlpha = 1 - k; x.strokeStyle = G.ana; x.lineWidth = B / 5; x.beginPath(); x.arc(cx, cy, B * (.5 + 1.8 * k), 0, 7); x.stroke(); x.globalAlpha = 1; }
            x.save(); x.translate(cx, cy); x.scale(B / 10, B / 10); x.beginPath(); x.moveTo(0, 0); x.lineTo(14, 6.5); x.lineTo(8, 8.4); x.lineTo(5.4, 14.4); x.closePath(); x.fillStyle = '#111'; x.strokeStyle = '#fff'; x.lineWidth = 1.4; x.fill(); x.stroke(); x.restore(); } }]); })); return f; },
    /** Kendi çizimin: her karede fn(t) çağrılır (canvas, three.js, veri grafiği). */
    ciz(fn) { isler.push([null, (d, z) => fn(z)]); return f; },
    ses(fn) { ekSes.push(fn); return f; }, sus(a, c) { sus.push([a, c]); return f; }, olay,
    /** Müzik ya da anlatım dosyası. kis: anlatımın geçtiği aralıklarda müzik kısılır. */
    dosyaSes(url, t = 0, {duzey = 1, kis = [], cik = .8} = {}) { let v; f.bekle(fetch(url).then(r => { if (!r.ok) throw new Error('ses yok: ' + url); return r.arrayBuffer(); }).then(x => { v = x; })); ekSes.push(async (o, ctx) => { const k = ctx.createBufferSource(), g = ctx.createGain(); k.buffer = await ctx.decodeAudioData(v.slice(0)); g.gain.setValueAtTime(duzey, 0);
        for (const [a, c] of kis) { g.gain.setTargetAtTime(duzey * .25, Math.max(0, a - .15), .08); g.gain.setTargetAtTime(duzey, c, .25); } const s2 = window.FILM.sure; g.gain.setTargetAtTime(0, Math.max(0, s2 - cik), cik / 4); k.connect(g).connect(ctx.destination); k.start(t); }); return f; },
    /** Altyazı: [{bas, son, metin, kelimeler?: [{bas, metin}]}] ya da betik/altyazi.py'nin JSON yolu. Kamerayla oynamaz, film saatini (bükülmemiş) izler. */
    altyazi(l) { const n = document.createElement('div'); n.className = 'altyazi'; kok.append(n); let L = typeof l === 'string' ? [] : l; if (typeof l === 'string') f.bekle(fetch(l).then(r => { if (!r.ok) throw new Error('altyazı yok: ' + l); return r.json(); }).then(x => { L = x; }));
      ustler.push(T => { const a = L.find(x => T >= x.bas && T < x.son); n.replaceChildren(); n.style.visibility = a ? '' : 'hidden'; if (!a) return; if (!a.kelimeler) { n.textContent = a.metin; return; } const e = a.kelimeler.findLastIndex(k => T >= k.bas); a.kelimeler.forEach((k, i) => { const s = document.createElement('span'); s.textContent = k.metin; if (i === e) s.className = 'simdi'; n.append(s, ' '); }); }); return f; },
    bekle(p) { window.hazir = Promise.all([window.hazir, p]); return f; },
  };
  const TON = {gel: .5, git: .35, tik: .8, bas: .9, tus: .4, cizgi: .4, gecis: .7, carp: 1.2};
  const sesYaz = async ctx => { const o = oda(ctx, {yanki: G.hareket === 'agir' ? 2.4 : 1.1, islak: .18}), [hz, tin, suz, dalga] = MALZEME[G.malzeme], r = zar(3); let son = -1;
    // Üst üste binen küçük sesler elenir: her olaya bir ses değil, duyulan her ana bir ses.
    for (const e of olaylar.toSorted((a, c) => a.t - c.t || c.guc - a.guc)) { if (e.t < 0 || e.t > window.FILM.sure || sus.some(([a, c]) => e.t >= a && e.t < c) || e.t - son < (e.tur === 'tus' ? .05 : .09)) continue; son = e.t; const d = TON[e.tur] * e.guc * .5, k = 1 + (r() - .5) * .12;
      if (e.tur === 'gel') o.nefes(e.t, {hz: suz * .4 * k, son: suz * k, sure: huy.sure * .7, duzey: d * .5, atak: huy.sure * .3}); if (e.tur === 'git') o.nefes(e.t, {hz: suz * k, son: suz * .3, sure: huy.sure * .6, duzey: d * .5, atak: .04});
      if (e.tur === 'tik' || e.tur === 'tus') { o.nefes(e.t, {hz: suz * k, sure: .03, duzey: d, atak: .002}); o.ton(e.t, {hz: hz * 1.5 * k, son: hz * k, sure: tin * .6, duzey: d * .35, tur: dalga}); }
      if (e.tur === 'bas') { o.ton(e.t, {hz: hz * k, son: hz * .8, sure: tin, duzey: d * .6, tur: dalga}); o.nefes(e.t, {hz: suz * .6, sure: .05, duzey: d * .6, atak: .002}); }
      if (e.tur === 'cizgi') o.nefes(e.t, {hz: suz * .9, son: suz * 1.3, sure: .4, duzey: d * .5, atak: .08, q: 2}); if (e.tur === 'gecis') o.nefes(e.t, {hz: 260, son: 1300 * k, sure: .7, duzey: d * .7, atak: .3});
      if (e.tur === 'carp') { o.ton(e.t, {hz: 95, son: 38, sure: .7, duzey: d}); o.nefes(e.t, {hz: suz * .5, son: 200, sure: .3, duzey: d * .8, atak: .003}); } }
    for (const fn of ekSes) await fn(o, ctx); };
  Object.defineProperty(window, 'ses', {get: () => olaylar.length || ekSes.length ? sesYaz : undefined});
  window.ciz = T => {
    let t = bukulmus(T); const z = adim ? Math.floor(t * adim + 1e-6) / adim : t, top = new Map();
    for (const [e, d] of durum) top.set(e, {x: d.iz.x ? anahtar(z, d.iz.x) * b : 0, y: d.iz.y ? anahtar(z, d.iz.y) * b : 0, s: d.iz.olcek ? anahtar(z, d.iz.olcek) : 1, sx: 1, sy: 1, don: d.iz.don ? anahtar(z, d.iz.don) : 0, rx: 0, o: d.iz.opak ? anahtar(z, d.iz.opak) : 1, bul: 0, klip: ''});
    const bekleyen = []; for (const [e, fn] of isler) { const r = fn(e && top.get(e), z); if (r?.then) bekleyen.push(r); }
    for (const [e, d] of top) { if (durum.get(e).svg) continue; const s = e.style; s.transformOrigin = durum.get(e).koken ?? '50% 50%'; s.opacity = sik(d.o); s.visibility = d.o <= 0.001 ? 'hidden' : ''; s.clipPath = d.klip; s.filter = d.bul > .05 ? `blur(${d.bul}px)` : '';
      s.transform = `translate(${d.x}px,${d.y}px)${d.rx ? ` perspective(${b * 60}px) rotateX(${d.rx}deg)` : ''} rotate(${d.don}deg) scale(${d.s * d.sx},${d.s * d.sy})`; }
    let X = en / 2, Y = boy / 2, y = 1, r = 0;
    if (kam.length) { const iz = i => kam.map((k, n) => [k[0], i === 0 ? temel[n].x : i === 1 ? temel[n].y : i === 2 ? Math.min(k[2] ?? 1, temel[n].w ? Math.max(1, en / (temel[n].w * 1.12)) : 99, temel[n].h ? Math.max(1, boy / (temel[n].h * 1.12)) : 99) : k[3] ?? 0, k[4] ?? egri.yumusak]); X = anahtar(t, iz(0)); Y = anahtar(t, iz(1)); y = anahtar(t, iz(2)); r = anahtar(t, iz(3));
      const px = en / 2 / y, py = boy / 2 / y; if (y >= 1) { X = sik(X, px, en - px); Y = sik(Y, py, boy - py); } }
    let hx = elSalinimi(t) * b * elK * (kam.length ? 1 : 0), hy = elSalinimi(t, 4) * b * elK * (kam.length ? 1 : 0);
    for (const [a, g] of sars) if (t >= a && t < a + .5) { const k = Math.exp(-(t - a) * 9) * g * b * 1.8; hx += k * Math.sin((t - a) * 71); hy += k * Math.cos((t - a) * 59); }
    sahne.style.transform = `translate(${en / 2 + hx}px,${boy / 2 + hy}px) rotate(${r}deg) scale(${y}) translate(${-X}px,${-Y}px)`;
    // Tarayıcı hareketi biten yazının eski yarım piksel kaymasını saklar; ağaç yeniden kurulunca kare yalnız t'ye bağlı kalır.
    for (const fn of ustler) fn(T);
    kok.style.display = 'none'; void kok.offsetWidth; kok.style.display = '';
    if (bekleyen.length) return Promise.all(bekleyen);
  };
  // Ölçüler yazı tipleri yüklendikten sonra, ilk kareden önce bir kez alınır; yoksa aynı an iki farklı kare verir.
  const yaziTipi = [G.baslik, G.govde].filter(y => y.startsWith("'")).map(y => document.fonts.load(`${G.agirlik} 20px ${y}`, 'ğşıİ'));
  f.bekle(new Promise(r => setTimeout(r)).then(() => Promise.all(yaziTipi)).then(() => { olculer.push(() => { temel = kam.map(([, h]) => nokta(h)); }); olculer.forEach(o => o()); }));
  window.FILM = {en, boy, fps, sure: buk ? +filmSn(sure).toFixed(3) : sure, get olaylar() { return olaylar.map(({e, ...o}) => o).toSorted((a, c) => a.t - c.t); }};
  return f;
}
