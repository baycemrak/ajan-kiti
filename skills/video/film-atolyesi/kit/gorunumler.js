// Hazır görünümler. Her biri renk, yazı, doku, köşe, hareket huyu ve ses malzemesini birlikte taşır.
// Yazı tipleri kit/yazi içindedir (OFL) ve Türkçe karakterleri tamdır.
import {zar} from './kit.js';
const A = "'Archivo'", F = "'Fraunces'", I = "'Inter'", M = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace";
const g = (zemin, yazi, ana, vurgu, kart, baslik, agirlik, govde, kose, doku, hareket, malzeme, ek = {}) => ({zemin, yazi, ana, vurgu, kart, baslik, agirlik, govde, kose, doku, hareket, malzeme, vurguAltinda: karsitlik(yazi, vurgu) >= 4.5, ...ek});
const isik = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((t, v, i) => t + v * [.2126, .7152, .0722][i], 0);
/** İki rengin WCAG karşıtlık oranı. */
export const karsitlik = (a, b) => { const [x, y] = [isik(a), isik(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
export const GORUNUMLER = {
  //              zemin      yazı       ana        vurgu      kart       başlık agr  gövde köşe doku      hareket     ses
  matbaa:       g('#f3ead7', '#1d1a17', '#d8432b', '#1f5fa8', '#fffaf0', A, 800, I, 0, 'nokta', 'sert', 'kagit', {aciklama: 'İki renk baskı, noktalı gölge: afiş, tarih, tartışma'}),
  defter:       g('#fbf8f0', '#22304a', '#2f6fdb', '#ffd84d', '#ffffff', F, 600, I, 14, 'cizgili', 'yumusak', 'kagit', {aciklama: 'Çizgili kâğıt, fosforlu kalem: öğretici, açıklayıcı'}),
  'gece-vapuru': g('#0c1626', '#eef3f8', '#f5b14c', '#58c4dd', '#15243b', F, 500, I, 18, 'gren', 'agir', 'cam', {aciklama: 'Lacivert gece, sıcak lamba: öykü, müzik'}),
  laboratuvar:  g('#eef2f3', '#10201f', '#00806b', '#ff5a36', '#ffffff', I, 700, M, 6, 'izgara', 'sert', 'plastik', {aciklama: 'Ölçülü ızgara, soğuk beyaz: bilim, veri'}),
  bakir:        g('#17110d', '#f6e7d4', '#d9824a', '#7fb8a4', '#251b14', F, 700, I, 4, 'gren', 'agir', 'metal', {aciklama: 'Koyu ahşap, bakır ışıltı: zanaat, tarih'}),
  'neon-tabela': g('#0a0a12', '#f7f4ff', '#ff3d8b', '#3df0c8', '#171728', A, 900, I, 999, 'tarama', 'sert', 'cam', {aciklama: 'Islak sokak, tabela ışığı: gece, müzik, oyun', isilti: true}),
  mermer:       g('#e9e6e1', '#26221f', '#7a2430', '#a88b4c', '#f7f5f2', F, 400, I, 0, 'damar', 'agir', 'tas', {aciklama: 'Damarlı taş, ince serif: sanat, felsefe'}),
  pazar:        g('#ffcf3f', '#1b1b1b', '#e4002b', '#00694e', '#fff6d6', A, 900, A, 0, 'duz', 'yayli', 'ahsap', {aciklama: 'Tezgâh kartonu, bağıran fiyat: komedi, kampanya'}),
  rontgen:      g('#050b0e', '#d8f4f7', '#8fe3ec', '#ffb454', '#0c181d', M, 500, M, 2, 'tarama', 'yumusak', 'plastik', {aciklama: 'Fosforlu film: tıp, gizem, inceleme'}),
  karatahta:    g('#23342d', '#f3f1e4', '#f7d774', '#f08a7b', '#2c4038', F, 500, I, 8, 'tebesir', 'yumusak', 'tas', {aciklama: 'Tebeşir tozu: ders, formül, nasıl çalışır'}),
  camgobegi:    g('#0f4c5c', '#f6f1e7', '#ff7d5a', '#ffe08a', '#0a3a46', A, 700, I, 28, 'gren', 'yayli', 'su', {aciklama: 'Düz canlı renk, yuvarlak kart: uygulama, ürün'}),
  gazete:       g('#dedbd2', '#141414', '#141414', '#b3261e', '#ebe8df', F, 900, F, 0, 'nokta', 'sert', 'daktilo', {aciklama: 'Manşet ve sütun: haber, suç, skandal'}),
};

function dokuUret(ad, yazi) {
  if (ad === 'duz') return 'none';
  const c = document.createElement('canvas'), n = c.width = c.height = 512, x = c.getContext('2d'), r = zar(11);
  x.fillStyle = x.strokeStyle = yazi;
  if (ad === 'nokta') for (let i = 0; i < n; i += 8) for (let j = 0; j < n; j += 8) { x.globalAlpha = .10; x.beginPath(); x.arc(i + (j / 8 % 2) * 4, j, 1.3 + r() * .4, 0, 7); x.fill(); }
  if (ad === 'cizgili') { x.globalAlpha = .13; for (let j = 0; j < n; j += 64) x.fillRect(0, j, n, 2); }
  if (ad === 'izgara') { x.globalAlpha = .09; for (let j = 0; j < n; j += 64) { x.fillRect(0, j, n, 1.5); x.fillRect(j, 0, 1.5, n); } }
  if (ad === 'tarama') { x.globalAlpha = .06; for (let j = 0; j < n; j += 4) x.fillRect(0, j, n, 1.5); }
  if (ad === 'damar') for (let k = 0; k < 14; k++) { x.globalAlpha = .04 + r() * .06; x.lineWidth = 1 + r() * 4; x.beginPath(); let a = r() * n, b = 0; x.moveTo(a, b); while (b < n) { a += (r() - .45) * 70; b += 20 + r() * 40; x.lineTo(a, b); } x.stroke(); }
  if (ad === 'gren' || ad === 'tebesir') for (let k = 0; k < 26000; k++) { x.globalAlpha = r() * (ad === 'gren' ? .07 : .09); const s = ad === 'gren' ? 1.2 : 1 + r() * 2; x.fillRect(r() * n, r() * n, s, s); }
  return `url(${c.toDataURL()})`;
}
/** Görünümü bir öğeye CSS değişkenleri olarak giydirir. */
export function giydir(el, ad) {
  const s = GORUNUMLER[ad]; if (!s) throw new Error(`görünüm yok: ${ad}. Olanlar: ${Object.keys(GORUNUMLER).join(', ')}`);
  for (const k of ['zemin', 'yazi', 'ana', 'vurgu', 'kart']) el.style.setProperty('--' + k, s[k]);
  el.style.setProperty('--baslik-yazi', s.baslik + ', sans-serif'); el.style.setProperty('--govde-yazi', s.govde + ', sans-serif'); el.style.setProperty('--agirlik', s.agirlik);
  el.style.setProperty('--kose', s.kose === 999 ? 'calc(var(--b) * 9)' : s.kose + 'px'); el.style.setProperty('--doku', dokuUret(s.doku, s.yazi));
  el.style.setProperty('--isilti', s.isilti ? '0 0 .35em color-mix(in srgb, var(--ana) 70%, transparent)' : 'none'); el.dataset.gorunum = ad; return s;
}
