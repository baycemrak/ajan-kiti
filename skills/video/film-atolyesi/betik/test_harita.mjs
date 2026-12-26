// node test_harita.mjs — düz haritanın stil ailesi: tablo ve yazı karşıtlığı (tarayıcısız); sonra Chrome'da geriye uyum (stil yokken eski çizimle
// aynı piksel), belirleyicilik (aynı an = aynı piksel), stillerin birbirinden ölçülebilir farkı, stilsiz haritanın video yolunda belirleyiciliği ve örnek sayfaların `kontrol`ü (~1 dk).
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync, writeFileSync, copyFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {karsitlik} from '../kit/gorunumler.js';
import {sunucuAc, filmAc} from './tarayici.mjs';

const B = import.meta.dirname, kalan = [], adim = async (ad, f) => { try { await f(); console.log('geçti: ' + ad); } catch (h) { kalan.push(ad); console.log(`KALDI: ${ad}\n  ${String(h.message).split('\n').slice(0, 12).join('\n  ')}`); } };
// Küçültülmüş karelerin (54×96; 10×10 piksel ortalaması, 0–255) ortalama mutlak farkı en az bu olmalı.
// Ölçülen en yakın çift el-cizimi–yalin 7,7 (ikisi de açık zeminde ince çizgi); sonraki stilsiz–yalin 13,3 (26.12.2026, 10 görünüş, 45 çift, 540×960).
const FARK_ESIK = 5;
const ISTENEN = ['atlas', 'antika', 'gece', 'plan', 'el-cizimi', 'kolaj', 'yalin', 'haber'], RENKLER = ['zemin', 'kara', 'sinir', 'kiyi', 'iz', 'yer', 'yazi', 'yaziZemin', 'vurgu', 'vurgu2'];
const {STILLER = {}} = await import('../kit/harita-stil.js').catch(h => { console.log('kit/harita-stil.js yüklenemedi: ' + h.message); return {}; }), adlar = Object.keys(STILLER);

await adim('stil tablosu: en az 8 stil, her birinde tutarlı alanlar', () => {
  for (const ad of ISTENEN) assert.ok(STILLER[ad], 'stil yok: ' + ad);
  for (const [ad, s] of Object.entries(STILLER)) {
    for (const k of RENKLER) for (const r of [s[k]].flat()) assert.match(String(r), /^#[0-9a-f]{6}$/, `${ad}.${k} altı haneli renk olmalı: ${r}`);
    assert.ok(s.aciklama && s.etiket && s.isaret && s.rota?.kalin > 0 && s.yaziTipi?.length === 3, `${ad}: aciklama, etiket, isaret, rota, yaziTipi eksik`);
  }
});
await adim('okunurluk: etiket yazısı zeminine karşı ≥ 4,5; rota ve haleli yazı karaya ve denize karşı ≥ 3', () => {
  const kotu = [], bak = (ad, ne, a, b, en) => { if (karsitlik(a, b) < en) kotu.push(`${ad}: ${ne} ${karsitlik(a, b).toFixed(1)} < ${en}`); };
  for (const [ad, s] of Object.entries(STILLER)) {
    bak(ad, 'yazı/yazı zemini', s.yazi, s.yaziZemin, 4.5);
    for (const z of [s.zemin, s.kara].flat()) { if (s.etiket === 'hale') bak(ad, 'yazı/' + z, s.yazi, z, 3); s.rota.dis ? bak(ad, 'rota/rota kenarı', s.iz, s[s.rota.dis[0]], 3) : bak(ad, 'rota/' + z, s.iz, z, 3); }
  }
  assert.deepEqual(kotu, []);
});

const G = mkdtempSync(path.join(tmpdir(), 'test-harita-')), ARG = `kamera: [[0, 15, 45, 16], [1.2, 15, 45, 16], [3.6, 28, 37, 36], [6, 30, 36, 38]],
  yollar: [{rota: [[13.32, 43.25], [30.04, 31.24], [41.01, 28.98]], bas: 1.2, sure: 2.4}], yerler: [[13.32, 43.25, 'Moha', .3], [30.04, 31.24, 'Kahire', 2.2], [41.01, 28.98, 'İstanbul', 3.5]]`;
copyFileSync(path.join(B, 'test_harita_eski.js'), path.join(G, 'eski.js'));
// Her görünüş kendi tuvaline çizilir; olc(ad, t) tuvalin bütün piksellerinin özetini ve küçültülmüş kareyi verir.
writeFileSync(path.join(G, 'olc.html'), `<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="/kit/film.css">
<style>html,body{margin:0} canvas{position:absolute;left:0;top:0;width:540px;height:960px} :root{--zemin:#f3ead7;--kart:#fffaf0;--yazi:#1d1a17;--ana:#d8432b;--vurgu:#1f5fa8}</style>
<script type="module">
import {duzHarita} from '/kit/harita.js'; import {eskiDuzHarita} from '/eski.js';
const ESKI = {${ARG}, renk: {Yemen: [[.4, '--vurgu']], Turkey: [[3.4, '--ana']]}}, YENI = {...ESKI, renk: {Yemen: [[.4, 'vurgu']], Turkey: [[3.4, 'vurgu2']]}}, H = new Map();
window.boyama = async () => { const {geometri} = await import('/kit/harita-stil.js'), {ulkeler} = await import('/kit/harita.js'), U = await ulkeler(), g = geometri(U), cakisan = [];
  g.komsu.forEach((k, i) => { for (const j of k) if (j > i && g.boya[i] === g.boya[j]) cakisan.push(U[i].ad + '–' + U[j].ad); }); return {cakisan, kenar: g.komsu.reduce((t, k) => t + k.size, 0) / 2, tr: [...g.komsu[U.findIndex(u => u.ad === 'Turkey')]].map(j => U[j].ad).sort()}; };
window.kur = (ad, ek) => duzHarita(document.createElement('canvas'), {...YENI, stil: ad, ...ek});
window.olc = async (ad, t, ek = {}) => { const no = ad + JSON.stringify(ek); if (!H.has(no)) { 
    const c = document.body.appendChild(document.createElement('canvas')); c.getContext('2d', {willReadFrequently: true});   // okuma tuvali baştan yazılım çizimine alır; yoksa Chrome birkaç okumadan sonra geçer, ilk kareler farklı çıkar
    const h = ad === 'eski' ? eskiDuzHarita(c, ESKI) : ad ? duzHarita(c, {...YENI, stil: ad, ...ek}) : duzHarita(c, ESKI); await h.hazir; H.set(no, {c, h}); }
  const {c, h} = H.get(no); h.ciz(t); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let s = 2166136261; for (let i = 0; i < d.length; i++) s = Math.imul(s ^ d[i], 16777619);
  const K = 10, w = c.width / K, kucuk = new Array(w * (c.height / K) * 3).fill(0); for (let i = 0; i < d.length; i += 4) { const p = i / 4, n = (Math.floor(p / c.width / K) * w + Math.floor(p % c.width / K)) * 3; for (let m = 0; m < 3; m++) kucuk[n + m] += d[i + m] / K / K; }
  return {boyut: [c.width, c.height], ozet: s >>> 0, kucuk}; };
window.hazir = document.fonts.load('700 20px Archivo', 'ğşıİ'); window.FILM = {en: 540, boy: 960, fps: 30, sure: 6}; window.ciz = () => {};
</script>`);
const sunucu = await sunucuAc(G), f = await filmAc(sunucu.adres, 'olc.html').catch(h => { sunucu.kapat(); rmSync(G, {recursive: true, force: true}); throw h; });
const olc = (ad, t, ek) => f.js(`olc(${JSON.stringify(ad)}, ${t}, ${JSON.stringify(ek ?? {})})`);
try {
  await adim('geriye uyum: stil verilmeyince eski çizimle pikseli pikseline aynı', async () => {
    for (const t of [0, .5, 1.5, 2.5, 3.5, 4.5, 5.9]) { const eski = await olc('eski', t), yeni = await olc('', t); assert.deepEqual(yeni.boyut, [540, 960]); assert.equal(yeni.ozet, eski.ozet, `t=${t}: stilsiz çizim eskisinden farklı`); }
    assert.notEqual((await olc('eski', 1.5)).ozet, (await olc('eski', 4.5)).ozet, 'özet zamanı ayırt etmiyor');
  });
  await adim('belirleyicilik: her stilde aynı an iki kez çizilince aynı piksel; an değişince kare değişir', async () => {
    assert.ok(adlar.length >= 8, 'stil yok');
    for (const ad of adlar) { const a = await olc(ad, 2), b = await olc(ad, 4.4), c = await olc(ad, 2); assert.equal(c.ozet, a.ozet, ad + ': aynı an iki farklı kare'); assert.notEqual(b.ozet, a.ozet, ad + ': film hareket etmiyor'); }
  });
  await adim('el-cizimi: titreme kapalıyken çizgi sabit, titreme: 12 iken saniyede 12 kez değişir', async () => {
    // Kamera 1,2 sn'ye kadar durur, Moha'nın ve Yemen'in girişi 1,0'da biter, yol 1,2'de başlar: 1,02–1,18 arasında değişen tek şey titremedir.
    const ek = {titreme: 12}, [d1, d2] = [await olc('el-cizimi', 1.02), await olc('el-cizimi', 1.18)], [a, b, c, a2] = [await olc('el-cizimi', 1.02, ek), await olc('el-cizimi', 1.04, ek), await olc('el-cizimi', 1.02 + 1 / 12, ek), await olc('el-cizimi', 1.02, ek)];
    assert.equal(d1.ozet, d2.ozet, 'titreme kapalıyken duran kamerada çizgi oynuyor'); assert.equal(a.ozet, b.ozet, 'aynı 1/12 sn diliminde çizim değişmemeli');
    assert.notEqual(a.ozet, c.ozet, 'sonraki dilimde çizim değişmeli'); assert.equal(a.ozet, a2.ozet, 'titreme belirleyici olmalı');
  });
  await adim(`ayırt edilebilirlik: her çiftin küçültülmüş kare farkı ≥ ${FARK_ESIK}`, async () => {
    const K = []; for (const ad of ['', ...adlar]) K.push([ad || 'stilsiz', (await olc(ad, 5.9)).kucuk]);
    const cift = []; for (let i = 0; i < K.length; i++) for (let j = i + 1; j < K.length; j++) cift.push([K[i][1].reduce((t, v, n) => t + Math.abs(v - K[j][1][n]), 0) / K[i][1].length, K[i][0], K[j][0]]);
    cift.sort((a, b) => a[0] - b[0]); console.log(`  ${K.length} görünüş, ${cift.length} çift; en yakın üçü: ` + cift.slice(0, 3).map(([v, a, b]) => `${a}–${b} ${v.toFixed(1)}`).join(', '));
    assert.ok(K.length >= 9); assert.deepEqual(cift.filter(c => c[0] < FARK_ESIK).map(([v, a, b]) => `${a}–${b} ${v.toFixed(1)}`), []);
  });
  await adim('kıyı ve sınır ayrımı: komşuluk doğru çıkar, komşu ülkeler aynı rengi almaz (atlas, kolaj)', async () => {
    const r = await f.js('boyama()'); assert.deepEqual(r.tr, ['Armenia', 'Azerbaijan', 'Bulgaria', 'Georgia', 'Greece', 'Iran', 'Iraq', 'Syria']); assert.ok(r.kenar > 250, 'komşuluk sayısı az: ' + r.kenar); assert.deepEqual(r.cakisan, []);
  });
  await adim('renkler stilin üstüne yazar; bilinmeyen stil adları sayarak reddedilir', async () => {
    const a = await olc('yalin', 5.9), b = await olc('yalin', 5.9, {renkler: {deniz: '#103050', kiyi: '#ffffff'}}); assert.notEqual(a.ozet, b.ozet);
        const yakin = (k, r, g, m) => k.some((v, i) => i % 3 === 0 && Math.abs(v - r) < 12 && Math.abs(k[i + 1] - g) < 12 && Math.abs(k[i + 2] - m) < 12);
    assert.ok(yakin((await olc('yalin', 5.9, {renkler: {deniz: '--ana'}})).kucuk, 0xd8, 0x43, 0x2b), "renkler '--değişken' de alır");
    assert.ok(yakin(b.kucuk, 0x10, 0x30, 0x50), 'deniz rengi stilin zeminini değiştirmeli');
    await assert.rejects(f.js('kur("yok").hazir.then(() => 1)'), /harita stili yok: yok[\s\S]*atlas/);
  });
} finally { await f.kapat(); sunucu.kapat(); rmSync(G, {recursive: true, force: true}); }

await adim('ekran görüntüsünde belirleyicilik (video yolu): örnek sayfada her stilin karesi araya başka an girince de aynı', async () => {
  const s = await sunucuAc(path.join(B, '../ornek')), o = await filmAc(s.adres, 'harita-stiller.html');
  try { assert.equal(o.F.sure, adlar.length * 2); for (let i = 0; i < adlar.length; i++) { const a = await o.kare(i * 2 + 1.5), b = await o.kare(i * 2 + .6), c = await o.kare(i * 2 + 1.5); assert.ok(a.equals(c), adlar[i] + ': aynı an iki farklı kare'); assert.ok(!a.equals(b), adlar[i] + ': kare değişmiyor'); } assert.deepEqual(o.hatalar, []); }
  finally { await o.kapat(); s.kapat(); }
});
await adim('stilsiz harita (ekran kartı tuvali), video yolu: aynı an araya başka an girince de, ayrı bir Chrome\'da da aynı kare', async () => {
  // Ölçüldü (26.12.2026, M4 Pro, Metal, --gpu açık ve kapalı): 66 karşılaştırmada fark 0. Fark yalnız tuval getImageData ile okununca çıkıyor: Chrome ikinci okumadan sonra
  // tuvali yazılım çizimine alır (1080×1920'de 140.916 değer, en çok 66/255). Render tuvali okumaz, ekran görüntüsü alır; film sayfası stilsiz haritanın tuvalini kendisi okumamalı.
  const s = await sunucuAc(path.join(B, '../ornek')), o = await filmAc(s.adres, 'harita.html'), p = await filmAc(s.adres, 'harita.html').catch(async h => { await o.kapat(); s.kapat(); throw h; });
  try { for (const t of [.3, 2.5, 4.5, 5.9]) { const a = await o.kare(t), b = await o.kare((t + 1.7) % 6), c = await o.kare(t), d = await p.kare(t);
    assert.ok(a.equals(c), `t=${t}: aynı sekmede aynı an iki farklı kare`); assert.ok(a.equals(d), `t=${t}: iki ayrı Chrome aynı an için farklı kare verdi`); assert.ok(!a.equals(b), `t=${t}: kare değişmiyor`); } }
  finally { await o.kapat(); await p.kapat(); s.kapat(); }
});
await adim('örnek sayfalar `kontrol`den geçer', () => {
  for (const s of ['harita.html', 'harita-stiller.html']) { const r = spawnSync('node', [path.join(B, 'render.mjs'), 'kontrol', path.join(B, '../ornek', s)], {encoding: 'utf8'}); assert.equal(r.status, 0, s + ': ' + r.stdout + r.stderr); }
});
console.log(kalan.length ? `\n${kalan.length} adım kaldı: ${kalan.join(' · ')}` : '\nharita stilleri: hepsi geçti'); process.exit(kalan.length ? 1 : 0);
