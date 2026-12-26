// Düz haritanın stil ailesi: duzHarita(tuval, {…, stil: 'antika'}). Her stil renkleriyle birlikte kendi çizim dilini taşır:
// kıyı efekti, kara dolgusu, sınır, rota, yer işareti ve etiket. Hepsi canvas 2B'dir ve zamanın saf fonksiyonudur.
// Taramalar ve titrek çizgiler ekrana değil haritaya çapalıdır: kamera kayınca çizimle birlikte kayar, kareden kareye oynamaz.
import {anahtar, oran, egri, sik, zar} from './kit.js';

const AR = 'Archivo', FR = 'Fraunces', IN = 'Inter', MO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace";
/** Stil tablosu. Renkler altı haneli onaltılıktır (karşıtlık testi okur); kalınlıklar b birimidir (kısa kenarın %1'i), tarama aralıkları ortalama görüş genişliğinin oranı.
 *  yaziTipi: [ağırlık, aile, boy]. rota: {kalin, kesik, yuvarlak, ok, dis: [renk anahtarı, kalınlık], isilti, titrek, uc}. */
export const STILLER = {
  atlas: {aciklama: 'Basılı okul atlası: komşusundan ayrı pastel ülkeler, kıyıda açılan mavi halkalar',
    zemin: '#bcd6e6', kara: ['#f3dcc4', '#e1ebc6', '#f5ebb9', '#e8d6e4', '#d3e8dc', '#f1cfc9'], sinir: '#7d6f66', kiyi: '#4f7289', iz: '#b3261e', yer: '#b3261e', yazi: '#2a2420', yaziZemin: '#fbf7ec', vurgu: '#e8875f', vurgu2: '#6fae9a',
    yaziTipi: [600, FR, 4.2], etiket: 'hale', isaret: 'nokta', halka: [[4.5, 26], [3, 50], [1.5, 76]], icBant: true, sinirCizgi: [.12, .8], kiyiCizgi: [.22, 1], rota: {kalin: .7, kesik: [1.8, 1.3], uc: 1}},
  antika: {aciklama: 'Eskitilmiş kâğıt, sepya mürekkep: kıyıda gravür taraması, lekeler, kat izi, çift çerçeve',
    zemin: '#e8d7b0', kara: '#dfc891', sinir: '#6b4a2b', kiyi: '#4a2f18', iz: '#8a2b1a', yer: '#8a2b1a', yazi: '#3a2412', yaziZemin: '#eddcb7', vurgu: '#b9643a', vurgu2: '#7f8c58', vurguAlfa: .62,
    yaziTipi: [500, FR, 4.2], aralik: .04, etiket: 'hale', isaret: 'halka', denizTarama: [{bant: 5.4, ara: .013, aci: 0, alfa: .5, kalin: .1, renk: 'kiyi'}, {bant: 2.4, ara: .0065, aci: 0, alfa: .8, kalin: .1, renk: 'kiyi'}],
    sinirCizgi: [.2, .8, [.01, .6]], kiyiCizgi: [.3, 1], doku: 'eski', cerceve: true, rota: {kalin: .5, kesik: [1.4, 1.1], uc: .9}},
  gece: {aciklama: 'Koyu zemin, ışıyan kıyı ve sınır, parlayan şehir noktaları',
    zemin: '#060a13', kara: '#0f1929', sinir: '#4fc3f7', kiyi: '#7fd8ff', iz: '#ffb648', yer: '#ffd58a', yazi: '#eef4ff', yaziZemin: '#060a13', vurgu: '#1d7fa6', vurgu2: '#a8641c', vurguAlfa: .75,
    yaziTipi: [600, IN, 4], etiket: 'hale', isaret: 'isik', isilti: true, rota: {kalin: .5, isilti: true, uc: .8}},
  plan: {aciklama: 'Mavi kopya: beyaz ince çizgi, enlem-boylam ızgarası, taramalı vurgu, koordinatlı teknik etiket',
    zemin: '#0f3a6e', kara: '#144679', sinir: '#dfeaf7', kiyi: '#ffffff', iz: '#ffffff', yer: '#ffffff', yazi: '#f4f8ff', yaziZemin: '#0f3a6e', vurgu: '#ffd34d', vurgu2: '#7fe3ff',
    yaziTipi: [600, MO, 3.3], buyukHarf: true, aralik: .06, etiket: 'teknik', isaret: 'arti', izgara: true, vurguTarama: {ara: .011, aci: -.785, kalin: .14}, sinirCizgi: [.1, .6, [.9, .6]], kiyiCizgi: [.2, 1], rota: {kalin: .35, kesik: [2, .7, .4, .7], ok: true}},
  'el-cizimi': {aciklama: 'Kalemle çizilmiş: titrek çift geçişli çizgi, taramalı kara, mavi kalemle kıyı',
    zemin: '#faf7ef', kara: '#faf7ef', sinir: '#3a3a44', kiyi: '#26262e', iz: '#d1352b', yer: '#d1352b', yazi: '#1f1f26', yaziZemin: '#faf7ef', vurgu: '#e4572e', vurgu2: '#2f7fd1',
    yaziTipi: [600, FR, 4.2], etiket: 'hale', egik: -.045, altCizgi: true, isaret: 'karalama', titrek: true, karaTarama: {ara: .012, aci: -.95, alfa: .3, kalin: .1, oyna: .45, renk: 'sinir'},
    denizTarama: [{bant: 3.2, ara: .011, aci: .35, alfa: .6, kalin: .14, oyna: .5, renk: '#5d93d8'}], vurguTarama: {ara: .0075, aci: .6, kalin: .2, oyna: .5, capraz: true}, doku: 'gren', rota: {kalin: .6, titrek: true, ok: true}},
  kolaj: {aciklama: 'Kesilmiş kâğıt: düz doygun renk, beyaz kenar payı, düşen gölge, şerit etiket',
    zemin: '#17425a', kara: ['#ef5b3a', '#3fa66b', '#e2497a', '#7a5fd0', '#f08a24', '#2f9bd6'], sinir: '#ffffff', kiyi: '#ffffff', iz: '#1c1c1c', yer: '#e4002b', yazi: '#1c1c1c', yaziZemin: '#ffffff', vurgu: '#ffe03a', vurgu2: '#5ff0d0',
    yaziTipi: [800, AR, 4], etiket: 'serit', isaret: 'kagit', dolgu: 'kagit', doku: 'gren', rota: {kalin: .9, kesik: [2.2, 1.4], dis: ['yaziZemin', .35], uc: 1.1}},
  yalin: {aciklama: 'Tek renk, yalnız kıyı çizgisi, bol boşluk: anlatımın arkasında duran harita',
    zemin: '#f3f1ec', kara: '#f3f1ec', sinir: '#1f2a44', kiyi: '#1f2a44', iz: '#1f2a44', yer: '#1f2a44', yazi: '#1f2a44', yaziZemin: '#f3f1ec', vurgu: '#8f9bb5', vurgu2: '#c9ced9',
    yaziTipi: [500, IN, 3.6], aralik: .06, etiket: 'hale', isaret: 'kucuk', kiyiCizgi: [.18, 1], rota: {kalin: .3, uc: .7}},
  haber: {aciklama: 'Yayın grafiği: gri dünya, doygun vurgu, kalın oklu rota, kutulu büyük harf etiket',
    zemin: '#0d1117', kara: '#3a404b', sinir: '#0d1117', kiyi: '#5b6270', iz: '#ffffff', yer: '#e4002b', yazi: '#0d1117', yaziZemin: '#ffffff', vurgu: '#e4002b', vurgu2: '#ffc400',
    yaziTipi: [800, AR, 3.8], buyukHarf: true, aralik: .02, etiket: 'kutu', sekme: true, isaret: 'pim', sinirCizgi: [.22, 1], vurguKenar: true, rota: {kalin: 1.5, ok: true, dis: ['zemin', .4]}},
  nokta: {aciklama: 'Nokta matris: kara eşit aralıklı noktalardan oluşur, vurgu noktaları büyüyerek renklenir',
    zemin: '#0c0e13', kara: '#4b505c', sinir: '#4b505c', kiyi: '#4b505c', iz: '#f4f6fa', yer: '#3df0a0', yazi: '#f4f6fa', yaziZemin: '#0c0e13', vurgu: '#3df0a0', vurgu2: '#ff5a8a',
    yaziTipi: [600, IN, 3.6], etiket: 'kutu', yuvar: true, kenar: true, isaret: 'pim', dolgu: 'nokta', rota: {kalin: .55, kesik: [.01, 1.5], yuvarlak: true, uc: .9}},
};
const RENK = ['zemin', 'kara', 'sinir', 'kiyi', 'iz', 'yer', 'yazi', 'yaziZemin', 'vurgu', 'vurgu2'], IZGARA = [1, 2, 10, 30], TITREME = 3;
const merk = ([b, e]) => [(b + 180) / 360, (1 - Math.log(Math.tan(Math.PI / 4 + sik(e, -84, 84) * Math.PI / 360)) / Math.PI) / 2];
/** İki tam sayıdan 0–1 arası sabit değer: aynı çift, aynı değer. */
const kar = (a, b) => zar(Math.imul(a, 73856093) ^ Math.imul(b, 19349663))();

/** Ülke halkalarından kıyı ve sınır çizgilerini ayırır (iki ülkenin paylaştığı kenar sınırdır, bir kez çizilir), komşular ayrı renk alsın diye boyama sırası çıkarır. */
export function geometri(U) {
  const N = U.map(u => u.parcalar.map(p => p.map(h => h.map(merk)))), ilk = new Map(), cift = new Set(), komsu = U.map(() => new Set()), kiyi = [], sinir = [], boya = [];
  const ad = (a, c) => a[0] < c[0] || a[0] === c[0] && a[1] < c[1] ? `${a}|${c}` : `${c}|${a}`;
  const kenar = (h, f) => { for (let n = 1; n < h.length; n++) f(h[n - 1], h[n]); const a = h.at(-1), c = h[0]; if (a[0] !== c[0] || a[1] !== c[1]) f(a, c); };
  const gez = f => N.forEach((u, i) => { for (const p of u) for (const h of p) f(h, i); });
  gez((h, i) => kenar(h, (a, c) => { const k = ad(a, c), s = ilk.get(k); if (s === undefined) ilk.set(k, i); else if (s !== i) { cift.add(k); komsu[i].add(s); komsu[s].add(i); } }));
  gez((h, i) => { let tur, hat; kenar(h, (a, c) => { const k = ad(a, c), t = !cift.has(k) ? 0 : ilk.get(k) === i ? 1 : 2; if (t !== tur || hat.at(-1) !== a) { tur = t; hat = [a]; if (t < 2) (t ? sinir : kiyi).push(hat); } hat.push(c); }); });
  // Altı renk: her adımda en az komşusu kalan ülke ayrılır, ters sırayla boyanır; düzlem haritada sırası gelenin en çok beş boyalı komşusu olur.
  const kalan = new Set(U.keys()), sira = []; while (kalan.size) { let en; for (const i of kalan) { const d = [...komsu[i]].filter(j => kalan.has(j)).length; if (!en || d < en[0]) en = [d, i]; } kalan.delete(en[1]); sira.unshift(en[1]); }
  for (const i of sira) { const dolu = new Set([...komsu[i]].map(j => boya[j])); let c = i % 6; for (let k = 0; k < 6 && dolu.has(c); k++) c = (c + 1) % 6; boya[i] = c; }
  const yol = (hatlar, kapat) => { const p = new Path2D(); for (const h of hatlar) { h.forEach((n, i) => i ? p.lineTo(n[0], n[1]) : p.moveTo(n[0], n[1])); if (kapat) p.closePath(); } return p; };
  const P = N.map(u => yol(u.flat(), true)), hepsi = new Path2D(); for (const p of P) hepsi.addPath(p);
  const kutu = N.map(u => { const k = [9, 9, -9, -9]; for (const p of u) for (const [a, c] of p[0]) { k[0] = Math.min(k[0], a); k[1] = Math.min(k[1], c); k[2] = Math.max(k[2], a); k[3] = Math.max(k[3], c); } return k; });
  return {P, hepsi, kutu, boya, komsu, kiyi: yol(kiyi), sinir: yol(sinir), kiyiHat: kiyi, sinirHat: sinir, ad: U.map(u => u.ad)};
}
/** Çizgileri sadeleştirir, her köşeyi tohumlu biraz oynatır, yumuşak eğriyle birleştirir: elle çekilmiş çizgi. tol ve oy harita birimidir. */
function titrek(hatlar, tol, oy, tohum) {
  const p = new Path2D(), r = zar(tohum);
  for (const h of hatlar) {
    const s = [h[0]]; for (const n of h) if (Math.hypot(n[0] - s.at(-1)[0], n[1] - s.at(-1)[1]) >= tol) s.push(n);
    if (s.at(-1) !== h.at(-1)) s.push(h.at(-1)); if (s.length < 3) continue;   // tol'dan küçük adacık elle çizilmez
    const q = s.map(([a, c]) => [a + (r() - .5) * oy, c + (r() - .5) * oy]); p.moveTo(q[0][0], q[0][1]);
    for (let i = 1; i < q.length - 1; i++) p.quadraticCurveTo(q[i][0], q[i][1], (q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2); p.lineTo(q.at(-1)[0], q.at(-1)[1]);
  }
  return p;
}
/** Haritaya çapalı tarama: görünen alanı (gor: [x0, y0, x1, y1], harita birimi) aci yönünde, ara aralıklı çizgilerle kaplar. oyna > 0 çizgiyi tohumlu dalgalandırır. */
function tara(x, gor, {aci, ara, oyna = 0, tohum = 0}) {
  const c = Math.cos(aci), s = Math.sin(aci), K = [[gor[0], gor[1]], [gor[2], gor[1]], [gor[0], gor[3]], [gor[2], gor[3]]], u = K.map(([a, d]) => a * c + d * s), v = K.map(([a, d]) => d * c - a * s);
  const [u0, u1, v0, v1] = [Math.min(...u), Math.max(...u), Math.min(...v), Math.max(...v)]; while ((v1 - v0) / ara > 900) ara *= 2;   // aşırı yakınlaşmada çizgi sayısını sınırla
  const adim = oyna ? ara * 5 : u1 - u0 + ara, j0 = Math.floor(u0 / adim), j1 = Math.ceil(u1 / adim) + 1; x.beginPath();
  for (let k = Math.floor(v0 / ara); k <= Math.ceil(v1 / ara); k++) for (let j = j0; j <= j1; j++) { const w = (k + (oyna ? (kar(k + tohum * 7919, j) - .5) * oyna : 0)) * ara, a = j * adim; x[j === j0 ? 'moveTo' : 'lineTo'](a * c - w * s, a * s + w * c); }
  x.stroke();
}
/** Kâğıt dokusu, bir kez üretilir ve her karede çarpılarak bindirilir: 'gren' ince kum; 'eski' leke, benek, kat izi ve kararan kenar. */
function dokuUret(tur, W, H, b) {
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', {willReadFrequently: true}), r = zar(41); x.fillStyle = '#fff'; x.fillRect(0, 0, W, H);
  if (tur === 'eski') {
    for (let i = 0; i < 18; i++) { const a = r() * W, d = r() * H, R = b * (8 + r() * 28), g = x.createRadialGradient(a, d, 0, a, d, R); g.addColorStop(0, `rgba(120,78,30,${.07 + r() * .11})`); g.addColorStop(.55 + r() * .3, 'rgba(120,78,30,.04)'); g.addColorStop(1, 'rgba(120,78,30,0)'); x.fillStyle = g; x.fillRect(a - R, d - R, R * 2, R * 2); }
    for (const [a, d, e, f] of [[W / 2, 0, b * .9, 0], [0, H / 2, 0, b * .9]]) { const g = x.createLinearGradient(a - e, d - f, a + e, d + f); g.addColorStop(0, 'rgba(95,62,24,0)'); g.addColorStop(.5, 'rgba(95,62,24,.2)'); g.addColorStop(1, 'rgba(95,62,24,0)'); x.fillStyle = g; e ? x.fillRect(a - e, 0, e * 2, H) : x.fillRect(0, d - f, W, f * 2); }
    const g = x.createRadialGradient(W / 2, H / 2, Math.min(W, H) * .32, W / 2, H / 2, Math.hypot(W, H) / 2); g.addColorStop(0, 'rgba(95,60,22,0)'); g.addColorStop(1, 'rgba(95,60,22,.45)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  }
  x.fillStyle = tur === 'eski' ? '#6b4a22' : '#3a3226';
  for (let i = W * H / (tur === 'eski' ? 500 : 110); i > 0; i--) { x.globalAlpha = tur === 'eski' ? .06 + r() * .2 : .03 + r() * .07; const s = b * (.08 + r() * (tur === 'eski' ? .22 : .1)); x.fillRect(r() * W, r() * H, s, s); }
  return c;
}

/** duzHarita'nın stil verilmiş hâli; doğrudan çağrılmaz. ulkeSozu: ülke listesinin sözü; renkOku: '--değişken' ya da rengi çözen işlev. */
export function stilliHarita(tuval, {kamera, renk, yollar, yerler, renkler, stil, titreme}, ulkeSozu, renkOku) {
  const T0 = STILLER[stil]; if (!T0) throw new Error(`harita stili yok: ${stil}. Olanlar: ${Object.keys(STILLER).join(', ')}`);
  let G, S, W, H, b, gO, doku, yedek, hucre, el, V;
  // Stiller çok sayıda yol, tarama ve gölge çizer; ekran kartı çiziminde aynı an kareden kareye birkaç piksel oynuyordu (ilk kare, önbellek durumu).
  // Yazılım tuvali (willReadFrequently) her seferinde aynı pikseli verir; yardımcı tuvaller de öyledir.
  tuval.getContext('2d', {willReadFrequently: true});
  const hazir = Promise.all([ulkeSozu, document.fonts.load(`${T0.yaziTipi[0]} 20px ${T0.yaziTipi[1]}`, 'ğşıİ')]).then(([U]) => {
    S = {...T0, ...renkler}; if (renkler.deniz) S.zemin = renkler.deniz; for (const k of RENK) if (typeof S[k] === 'string') S[k] = renkOku(tuval, S[k]);
    W = tuval.width = tuval.clientWidth * devicePixelRatio; H = tuval.height = tuval.clientHeight * devicePixelRatio; b = Math.min(W, H) / 100; hucre = Math.round(b * 1.5);
    const g = geometri(U); gO = Math.exp(kamera.reduce((t, k) => t + Math.log(k[3]), 0) / kamera.length) / 360;
    // Vurgu rengi 'vurgu' / 'vurgu2' ise stilin kendi rengidir; değilse renk ya da '--değişken'.
    V = Object.entries(renk).map(([ad, l]) => [g.ad.indexOf(ad), l.map(([z, k]) => [z, k === 'vurgu' || k === 'vurgu2' ? S[k] : renkOku(tuval, k)])]);
    if (S.doku) doku = dokuUret(S.doku, W, H, b);
    if (S.denizTarama || S.dolgu === 'nokta') { yedek = document.createElement('canvas'); yedek.width = S.dolgu === 'nokta' ? Math.ceil(W / hucre) : W; yedek.height = S.dolgu === 'nokta' ? Math.ceil(H / hucre) : H; yedek.getContext('2d', {willReadFrequently: true}); }
    if (S.titrek) el = Array.from({length: titreme ? TITREME : 1}, (_, v) => ({kiyi: titrek(g.kiyiHat, gO * .0035, gO * .0045, 11 + v * 3), kiyi2: titrek(g.kiyiHat, gO * .0035, gO * .0045, 12 + v * 3), sinir: titrek(g.sinirHat, gO * .0035, gO * .0045, 13 + v * 3)}));
    G = g;
  });
  const ciz = t => {
    if (!G) return; const x = tuval.getContext('2d'), al = i => anahtar(t, kamera.map(k => [k[0], i < 3 ? k[i] : Math.log(k[3])])), g = Math.exp(al(3)) / 360, [mx, my] = merk([al(2), al(1)]), o = W / g, hx = W / 2 - mx * o, hy = H / 2 - my * o;
    const D = (y = x) => y.setTransform(o, 0, 0, o, hx, hy), E = (y = x) => y.setTransform(1, 0, 0, 1, 0, 0), u = v => v * b / o, nk = n => { const [a, c] = merk(n); return [a * o + hx, c * o + hy]; };
    const pay = 8 * b / o, gor = [-hx / o, -hy / o, (W - hx) / o, (H - hy) / o], acik = G.kutu.map(k => k[2] > gor[0] - pay && k[0] < gor[2] + pay && k[3] > gor[1] - pay && k[1] < gor[3] + pay);
    const v = titreme ? Math.floor(t * titreme + 1e-6) % TITREME : 0, boya = i => typeof S.kara === 'string' ? S.kara : S.kara[G.boya[i] % S.kara.length];
    const canli = V.map(([i, l]) => [i, l.map(([z, k]) => [oran(t, z, z + .6), k]).filter(q => q[0] > 0)]).filter(q => q[1].length && acik[q[0]]);
    const cizgi = (yol, kalin, renk, alfa = 1, kesik = []) => { x.globalAlpha = alfa; x.lineWidth = u(kalin); x.strokeStyle = renk; x.setLineDash(kesik.map(u)); yol ? x.stroke(yol) : x.stroke(); x.setLineDash([]); x.globalAlpha = 1; };
    x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.shadowColor = 'transparent'; x.setLineDash([]); x.letterSpacing = '0px'; x.lineJoin = x.lineCap = 'round'; x.textAlign = 'left'; x.textBaseline = 'middle';
    E(); x.fillStyle = S.zemin; x.fillRect(0, 0, W, H); D();

    // Deniz: ızgara, kıyı halkaları, kıyı taraması.
    const derece = [];
    if (S.izgara) IZGARA.forEach((s, n) => {
      const a = sik((14 - g * 360 / s) / 4), ust = IZGARA[n + 1], kat = k => ust && k * s % ust === 0; if (!a) return; x.beginPath();
      for (let k = Math.ceil((gor[0] * 360 - 180) / s); k * s <= gor[2] * 360 - 180; k++) if (!kat(k)) { const p = (k * s + 180) / 360; x.moveTo(p, gor[1]); x.lineTo(p, gor[3]); derece.push([a, 0, k * s, p * o + hx]); }
      for (let k = Math.ceil(-80 / s); k * s <= 80; k++) if (!kat(k)) { const p = merk([0, k * s])[1]; if (p > gor[1] && p < gor[3]) { x.moveTo(gor[0], p); x.lineTo(gor[2], p); derece.push([a, 1, k * s, p * o + hy]); } }
      cizgi(null, .08, S.sinir, a * .3);
    });
    for (const [w, p] of S.halka ?? []) cizgi(G.kiyi, w * 2, `color-mix(in srgb, #ffffff ${p}%, ${S.zemin})`);
    for (const d of S.denizTarama ?? []) {
      const y = yedek.getContext('2d'); E(y); y.globalCompositeOperation = 'source-over'; y.clearRect(0, 0, W, H); D(y); y.lineJoin = y.lineCap = 'round'; y.strokeStyle = S[d.renk] ?? d.renk; y.lineWidth = u(d.kalin);
      tara(y, gor, {aci: d.aci, ara: gO * d.ara, oyna: d.oyna, tohum: v}); y.globalCompositeOperation = 'destination-in'; y.lineWidth = u(d.bant * 2); y.stroke(el ? el[v].kiyi : G.kiyi); y.globalCompositeOperation = 'destination-out'; y.fill(G.hepsi);
      E(); x.globalAlpha = d.alfa; x.drawImage(yedek, 0, 0); x.globalAlpha = 1; D();
    }

    // Kara: dolgu, vurgulanan ülkeler, tarama.
    const parca = (p, r, a = 1) => {   // kesilmiş kâğıt: gölge, beyaz pay, renk
      x.globalAlpha = a; x.shadowColor = 'rgba(0,0,0,.42)'; x.shadowBlur = b * .9; x.shadowOffsetX = b * .3; x.shadowOffsetY = b * .5; x.fillStyle = S.sinir; x.fill(p, 'evenodd'); x.shadowColor = 'transparent';
      cizgi(p, 1, S.sinir, a); x.globalAlpha = a; x.fillStyle = r; x.fill(p, 'evenodd'); x.globalAlpha = 1; };
    if (S.dolgu === 'nokta') {
      const y = yedek.getContext('2d'), w = yedek.width, h = yedek.height, oku = f => { E(y); y.globalAlpha = 1; y.clearRect(0, 0, w, h); y.setTransform(o / hucre, 0, 0, o / hucre, hx / hucre, hy / hucre); f(); return y.getImageData(0, 0, w, h).data; };
      const kara = oku(() => { y.fillStyle = '#000'; y.fill(G.hepsi); }), vur = canli.length && oku(() => { for (const [i, l] of canli) for (const [a, k] of l) { y.globalAlpha = a; y.fillStyle = k; y.fill(G.P[i], 'evenodd'); } });
      const benek = (d, f) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const n = (j * w + i) * 4, a = Math.min(d[n + 3], kara[n + 3]) / 255; if (a > .08) f((i + .5) * hucre, (j + .5) * hucre, hucre * .36 * Math.sqrt(a), n); } };
      E(); x.fillStyle = boya(0); x.beginPath(); benek(kara, (a, d, r) => { x.moveTo(a + r, d); x.arc(a, d, r, 0, 7); }); x.fill();
      if (vur) benek(vur, (a, d, r, n) => { x.fillStyle = `rgb(${vur[n]},${vur[n + 1]},${vur[n + 2]})`; x.beginPath(); x.arc(a, d, r, 0, 7); x.fill(); }); D();
    } else {
      G.P.forEach((p, i) => { if (!acik[i]) return; if (S.dolgu === 'kagit') parca(p, boya(i)); else { x.fillStyle = boya(i); x.fill(p, 'evenodd'); } });
      if (S.karaTarama) { const k = S.karaTarama; x.save(); x.clip(G.hepsi); x.globalAlpha = k.alfa; x.strokeStyle = S[k.renk] ?? k.renk; x.lineWidth = u(k.kalin); tara(x, gor, {aci: k.aci, ara: gO * k.ara, oyna: k.oyna, tohum: v}); x.restore(); }
      for (const [i, l] of canli) for (const [a, k] of l) {
        const p = G.P[i], T = S.vurguTarama;
        if (S.dolgu === 'kagit') parca(p, k, a);
        else if (T) { x.save(); x.clip(p, 'evenodd'); x.globalAlpha = a * .16; x.fillStyle = k; x.fill(p, 'evenodd'); x.globalAlpha = a; x.strokeStyle = k; x.lineWidth = u(T.kalin);
          for (const aci of T.capraz ? [T.aci, T.aci + 1.2] : [T.aci]) tara(x, gor, {aci, ara: gO * T.ara, oyna: T.oyna, tohum: v + 3}); x.restore(); }
        else { x.globalAlpha = a * (S.vurguAlfa ?? 1); x.fillStyle = k; x.fill(p, 'evenodd'); x.globalAlpha = 1; }
      }
      if (S.icBant) G.P.forEach((p, i) => { if (!acik[i]) return; x.save(); x.clip(p, 'evenodd'); cizgi(p, 2.4, 'rgba(70,45,20,.15)'); x.restore(); });
    }

    // Sınır ve kıyı çizgisi.
    if (el) { const e = el[v]; cizgi(e.sinir, .16, S.sinir, .7); cizgi(e.kiyi, .28, S.kiyi, .95); cizgi(e.kiyi2, .2, S.kiyi, .6); }
    else if (S.isilti) { x.globalCompositeOperation = 'lighter'; cizgi(G.sinir, .5, S.sinir, .1); cizgi(G.sinir, .12, S.sinir, .5); for (const [w, a] of [[2.6, .07], [1.2, .14], [.5, .3]]) cizgi(G.kiyi, w, S.kiyi, a); x.globalCompositeOperation = 'source-over'; cizgi(G.kiyi, .16, S.kiyi); }
    else { if (S.sinirCizgi) cizgi(G.sinir, S.sinirCizgi[0], S.sinir, S.sinirCizgi[1], S.sinirCizgi[2]); if (S.kiyiCizgi) cizgi(G.kiyi, S.kiyiCizgi[0], S.kiyi, S.kiyiCizgi[1]); }
    if (S.vurguKenar) for (const [i, l] of canli) cizgi(G.P[i], .32, S.iz, Math.max(...l.map(q => q[0])));

    // Kâğıt, çerçeve, ızgara dereceleri (ekran birimi).
    E(); if (doku) { x.globalCompositeOperation = 'multiply'; x.drawImage(doku, 0, 0); x.globalCompositeOperation = 'source-over'; }
    if (S.cerceve) { x.lineJoin = 'miter'; x.strokeStyle = S.kiyi; x.lineWidth = b * .45; x.strokeRect(b * 2.2, b * 2.2, W - b * 4.4, H - b * 4.4); x.lineWidth = b * .14; x.strokeRect(b * 3.1, b * 3.1, W - b * 6.2, H - b * 6.2); x.lineJoin = 'round'; }
    if (derece.length) { x.font = `500 ${b * 2}px ${MO}`; x.fillStyle = S.yazi; for (const [a, enlem, d, p] of derece) { const n = enlem ? d : ((d + 540) % 360) - 180, yon = n ? (enlem ? (n > 0 ? 'K' : 'G') : n > 0 ? 'D' : 'B') : ''; x.globalAlpha = a * .7; enlem ? x.fillText(`${Math.abs(n)}°${yon}`, b * 1.2, p - b * 1.4) : x.fillText(`${Math.abs(n)}°${yon}`, p + b * .6, b * 2); } x.globalAlpha = 1; }

    // Rotalar: yay, stilin çizgisi, ucunda ok ya da nokta.
    yollar.forEach(({rota, bas, sure = 1.5}, yn) => {
      const k = egri.yumusak(oran(t, bas, bas + sure)) * (rota.length - 1), R = S.rota, N = []; if (!k) return;
      for (let i = 0; i < k; i++) { const a = nk([rota[i][1], rota[i][0]]), d = nk([rota[i + 1][1], rota[i + 1][0]]), q = Math.min(1, k - i), kx = (a[0] + d[0]) / 2 + (d[1] - a[1]) * .18, ky = (a[1] + d[1]) / 2 - Math.abs(d[0] - a[0]) * .18; if (!i) N.push(a);
        for (let s = 1; s <= 30; s++) { const w = s / 30 * q; N.push([(1 - w) ** 2 * a[0] + 2 * w * (1 - w) * kx + w * w * d[0], (1 - w) ** 2 * a[1] + 2 * w * (1 - w) * ky + w * w * d[1]]); } }
      const oy = (i, s) => { const j = Math.floor(i / 6), f = i / 6 - j, e = s + yn * 31 + v * 7; return (kar(j, e) * (1 - f) + kar(j + 1, e) * f - .5) * b * .9; };
      const hat = (kalin, renk, alfa = 1, kay = 0) => { x.beginPath(); N.forEach(([a, d], i) => { if (kay) { a += oy(i, kay); d += oy(i, kay + 50); } i ? x.lineTo(a, d) : x.moveTo(a, d); }); x.globalAlpha = alfa; x.lineWidth = kalin * b; x.strokeStyle = renk; x.stroke(); x.globalAlpha = 1; };
      const L = Math.max(R.kalin * 3.2, 1.8) * b, uc = N.at(-1); if (R.ok) while (N.length > 2 && Math.hypot(N.at(-1)[0] - uc[0], N.at(-1)[1] - uc[1]) < L * .7 + b * 1.5) N.pop();   // ok, yer işaretinin kenarında biter
      const son = N.at(-1), once = N[Math.max(0, N.length - 5)], aci = Math.atan2(son[1] - once[1], son[0] - once[0]), ok = (ileri, yan) => [son[0] + Math.cos(aci) * ileri * L - Math.sin(aci) * yan * L, son[1] + Math.sin(aci) * ileri * L + Math.cos(aci) * yan * L];
      const ucgen = () => { x.beginPath(); x.moveTo(...ok(.7, 0)); x.lineTo(...ok(-.35, .55)); x.lineTo(...ok(-.35, -.55)); x.closePath(); }, dis = R.dis && S[R.dis[0]];
      if (dis) { hat(R.kalin + R.dis[1] * 2, dis); if (R.ok) { ucgen(); x.lineWidth = R.dis[1] * 2 * b; x.strokeStyle = dis; x.stroke(); } else if (R.uc) { x.beginPath(); x.arc(...son, (R.uc + R.dis[1]) * b, 0, 7); x.fillStyle = dis; x.fill(); } }
      if (R.isilti) { x.globalCompositeOperation = 'lighter'; hat(R.kalin * 6, S.iz, .1); hat(R.kalin * 2.6, S.iz, .28); x.globalCompositeOperation = 'source-over'; }
      if (R.titrek) { hat(R.kalin, S.iz, .95, 1); hat(R.kalin * .7, S.iz, .6, 2); }
      else { if (R.kesik) { x.setLineDash(R.kesik.map(q => q * b)); if (!R.yuvarlak) x.lineCap = 'butt'; } hat(R.kalin, S.iz); x.setLineDash([]); x.lineCap = 'round'; }
      x.fillStyle = x.strokeStyle = S.iz;
      if (R.ok && R.titrek) { x.beginPath(); x.moveTo(...ok(-.5, .5)); x.lineTo(...ok(.15, 0)); x.lineTo(...ok(-.55, -.45)); x.lineWidth = R.kalin * b; x.stroke(); }
      else if (R.ok) { ucgen(); x.fill(); } else if (R.uc) { x.beginPath(); x.arc(...son, R.uc * b, 0, 7); x.fill(); }
    });

    // Yer işaretleri ve etiketler.
    yerler.forEach(([e, l, ad, z = 0], n) => {
      const k = egri.yavasla(oran(t, z, z + .4)); if (!k) return; const [a, d] = nk([l, e]);
      const daire = (r, dolgu, kenar, kalin) => { x.beginPath(); x.arc(a, d, r * b * k, 0, 7); if (dolgu) { x.fillStyle = dolgu; x.fill(); } if (kenar) { x.lineWidth = kalin * b; x.strokeStyle = kenar; x.stroke(); } };
      if (S.isaret === 'nokta') { daire(1.3, S.yer, S.yaziZemin, .45); daire(1.55, null, S.yazi, .12); }
      else if (S.isaret === 'halka') { daire(1.15, S.yaziZemin, S.kiyi, .28); daire(.42, S.kiyi); }
      else if (S.isaret === 'isik') { const r = b * 5 * k, gr = x.createRadialGradient(a, d, 0, a, d, r); gr.addColorStop(0, S.yer); gr.addColorStop(.25, `color-mix(in srgb, ${S.yer} 45%, transparent)`); gr.addColorStop(1, 'transparent'); x.globalCompositeOperation = 'lighter'; x.fillStyle = gr; x.fillRect(a - r, d - r, r * 2, r * 2); x.globalCompositeOperation = 'source-over'; daire(.5, '#ffffff'); }
      else if (S.isaret === 'arti') { daire(1.2, S.zemin, S.yer, .18); x.beginPath(); for (const [p, q] of [[1, 0], [0, 1]]) { x.moveTo(a - p * b * 2.2 * k, d - q * b * 2.2 * k); x.lineTo(a + p * b * 2.2 * k, d + q * b * 2.2 * k); } x.lineWidth = b * .14; x.strokeStyle = S.yer; x.stroke(); }
      else if (S.isaret === 'karalama') { x.strokeStyle = S.yer; x.lineWidth = b * .3; for (const g2 of [0, 1]) { x.beginPath(); for (let s = 0; s <= 26; s++) { const w = s / 24 * 2 * Math.PI + g2 * .5 + n, r = b * k * (1.45 + .22 * Math.sin(w * 2 + n * 1.7 + g2 * 2.1)); x.lineTo(a + r * Math.cos(w), d + r * .88 * Math.sin(w)); } x.globalAlpha = g2 ? .6 : 1; x.stroke(); } x.globalAlpha = 1; }
      else if (S.isaret === 'kagit') { x.shadowColor = 'rgba(0,0,0,.42)'; x.shadowBlur = b * .8; x.shadowOffsetX = b * .25; x.shadowOffsetY = b * .4; daire(1.8, S.yaziZemin); x.shadowColor = 'transparent'; daire(1.05, S.yer); }
      else if (S.isaret === 'pim') daire(1.2, S.yer, S.yaziZemin, .5);
      else daire(.8, S.yer);
      const [ag, aile, boy] = S.yaziTipi, yazi = S.buyukHarf ? ad.toLocaleUpperCase('tr') : ad, px = boy * b; x.font = `${ag} ${px}px ${aile}`; x.letterSpacing = `${(S.aralik ?? 0) * px}px`;
      const gen = x.measureText(yazi).width, dol = S.etiket === 'hale' ? 0 : px * .4, bos = b * 2.6 + dol, sol = a + bos + gen + dol > W - b * 2 && a - bos - gen - dol > b * 2, X = sol ? a - bos - gen : a + bos, yuk = px * 1.5;
      x.save(); x.globalAlpha = k; const don = S.etiket === 'serit' ? (kar(n, 5) - .5) * .1 : S.egik ?? 0; if (don) { x.translate(a, d); x.rotate(don); x.translate(-a, -d); }
      if (S.etiket === 'hale') { x.lineWidth = b * 1.1; x.strokeStyle = S.yaziZemin; x.strokeText(yazi, X, d); }
      else if (S.etiket === 'teknik') {
        x.lineWidth = b * .14; x.strokeStyle = S.yer; x.beginPath(); x.moveTo(a + (sol ? -1 : 1) * b * 1.3, d); x.lineTo(sol ? X + gen + dol : X - dol, d); x.stroke();
        x.fillStyle = S.yaziZemin; x.fillRect(X - dol, d - px * 1.05, gen + dol * 2, px * 2.25); x.strokeRect(X - dol, d - px * 1.05, gen + dol * 2, px * 2.25);
        x.font = `400 ${px * .58}px ${aile}`; x.letterSpacing = '0px'; x.fillStyle = S.yazi; x.globalAlpha = k * .8;
        x.fillText(`${Math.abs(e).toFixed(2).replace('.', ',')}°${e < 0 ? 'G' : 'K'} ${Math.abs(l).toFixed(2).replace('.', ',')}°${l < 0 ? 'B' : 'D'}`, X, d + px * .68); x.globalAlpha = k; x.font = `${ag} ${px}px ${aile}`; x.letterSpacing = `${(S.aralik ?? 0) * px}px`;
      } else {
        if (S.etiket === 'serit') { x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = b * .7; x.shadowOffsetX = b * .2; x.shadowOffsetY = b * .35; }
        x.fillStyle = S.yaziZemin; x.beginPath(); x.roundRect(X - dol, d - yuk / 2, gen + dol * 2, yuk, S.yuvar ? yuk / 2 : 0); x.fill(); x.shadowColor = 'transparent';
        if (S.kenar) { x.lineWidth = b * .14; x.strokeStyle = S.kara; x.stroke(); } if (S.sekme) { x.fillStyle = S.vurgu; x.fillRect(sol ? X + gen + dol : X - dol - b * .7, d - yuk / 2, b * .7, yuk); }
      }
      x.fillStyle = S.yazi; x.fillText(yazi, X, S.etiket === 'teknik' ? d - px * .32 : d + px * .04);
      if (S.altCizgi) { x.beginPath(); for (let s = 0; s <= 12; s++) x.lineTo(X + gen * s / 12, d + px * .68 + Math.sin(s * 1.3 + n) * b * .12); x.lineWidth = b * .24; x.strokeStyle = S.yer; x.stroke(); }
      x.restore();
    });
  };
  return {hazir, ciz};
}
