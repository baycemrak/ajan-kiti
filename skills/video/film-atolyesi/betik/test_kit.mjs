// node test_kit.mjs [--three …/node_modules/three] — hamle ve eğriler; --three verilirse 3B sahne takımı da sınanır.
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import {ara, oran, egri, hamle} from '../kit/kit.js';
const yakin = (a, b, pay = 1e-9) => assert.ok(Math.abs(a - b) <= pay, `${a} ≠ ${b}`);

// Eğriler: 0 → 1, uçlar tam.
for (const ad of ['firla', 'dus', 'otur']) { assert.equal(egri[ad](0), 0, ad + '(0)'); assert.equal(egri[ad](1), 1, ad + '(1)'); }
for (const n of [1, 2, 5]) { assert.equal(egri.dus(0, n), 0); assert.equal(egri.dus(1, n), 1); }
// Fırlama: hızlı çıkar, yavaş varır.
assert.ok(egri.firla(.2) > .6 && 1 - egri.firla(.8) < .01);
for (let k = 0; k < 1; k += .01) assert.ok(egri.firla(k + .01) >= egri.firla(k));
// Düşme: ivmelenir (ilk yarıda az yol), sekmesizken hiç geri dönmez.
assert.ok(egri.dus(.5) < .3);
for (let k = 0; k < 1; k += .01) assert.ok(egri.dus(k + .01) >= egri.dus(k));
// Sekme: yere tam n + 1 kez değer, her sekme öncekinden alçaktır, yerin altına inmez.
for (const n of [1, 3]) {
  const d = Array.from({length: 4001}, (_, i) => egri.dus(i / 4000, n)), tepeler = [];
  let degme = 0;
  for (let i = 1; i < d.length; i++) { assert.ok(d[i] <= 1); if (d[i] > 1 - 5e-3 && d[i - 1] <= 1 - 5e-3) degme++; if (i < 4000 && degme && d[i] < d[i - 1] && d[i] <= d[i + 1]) tepeler.push(1 - d[i]); }
  assert.equal(degme, n + 1, `${n} sekmede yere değme`);
  assert.equal(tepeler.length, n); for (let i = 1; i < n; i++) assert.ok(tepeler[i] < tepeler[i - 1]);
}
// Oturma: hedefi aşar, sonra yerine iner.
const tepe = Math.max(...Array.from({length: 101}, (_, i) => egri.otur(i / 100)));
assert.ok(tepe > 1.03 && tepe < 1.25, 'oturma aşması ' + tepe);

// Hamle: hazırlık ve artçı yokken düz geçiş.
for (let t = -1; t <= 4; t += .05) yakin(hamle(t, 2, 10, .5, 2), ara(2, 10, egri.yumusak(oran(t, .5, 2.5))));
yakin(hamle(1, 2, 10, .5, 2, {e: egri.carp}), ara(2, 10, egri.carp(.25)));
// Hazırlık: önce ters yöne (2'nin altına, en çok 0,2 × 8 kadar), sonra hedefe.
const h = t => hamle(t, 2, 10, .5, 2, {hazirlik: .2, artci: .15, artciSure: .8});
assert.equal(h(0), 2); assert.equal(h(.5), 2);
const ilk = Array.from({length: 50}, (_, i) => h(.5 + (i + 1) * .01));
assert.ok(ilk.every(v => v < 2), 'başta ters yöne gitmeli'); yakin(Math.min(...Array.from({length: 201}, (_, i) => h(.5 + i * .01))), 2 - .2 * 8, 1e-6);
yakin(h(2.5), 10);
// Artçı: hedefi aşar, sallanır, süresi bitince tam hedefte durur.
const art = Array.from({length: 80}, (_, i) => h(2.5 + i * .01));
assert.ok(Math.max(...art) > 10.2 && Math.min(...art) < 10, 'artçı iki yana salınmalı');
assert.ok(Math.max(...art.map(v => Math.abs(v - 10))) <= .15 * 8);
assert.equal(h(3.3), 10); assert.equal(h(9), 10);
// Süreklilik: hiçbir yerde sıçrama yok.
for (let t = 0; t < 4; t += .001) assert.ok(Math.abs(h(t + .001) - h(t)) < .05, 'sıçrama ' + t);
// Aynı an, aynı değer; çağrı sırası fark etmez.
const anlar = [3.1, .7, 2.6, .7, 1.9, 3.1], bir = anlar.map(h); assert.deepEqual(anlar.toReversed().map(h).toReversed(), bir);
// Azalan hareket: işaretler döner.
assert.ok(hamle(.1, 5, 1, 0, 1, {hazirlik: .1}) > 5); assert.equal(hamle(2, 5, 1, 0, 1, {hazirlik: .1, artci: .3}), 1);
console.log('kit: hamle ve eğriler geçti');

const i = process.argv.indexOf('--three');
if (i < 0) console.log('sahne3b sınanmadı (--three verilmedi)');
else {
  const T = await import(pathToFileURL(join(process.argv[i + 1], 'build/three.module.js'))), S = await import('../kit/sahne3b.js');
  const kutu = b => { b.computeBoundingBox(); return b.boundingBox; }, olcu = b => kutu(b).getSize(new T.Vector3()).toArray();
  // Yuvarlatılmış kutu: ölçüler tam, merkezde; hiçbir nokta iç kutudan yarıçaptan uzak değil (köşeler küre, kenarlar silindir).
  const k = S.yuvarlakKutu(T, 2, 1, .6, .2); olcu(k).forEach((v, n) => yakin(v, [2, 1, .6][n], 1e-6)); kutu(k).getCenter(new T.Vector3()).toArray().forEach(v => yakin(v, 0, 1e-6));
  for (let n = 0, p = k.getAttribute('position'); n < p.count; n++) assert.ok(Math.hypot(...[.8, .3, .1].map((ic, m) => Math.max(0, Math.abs(p.getComponent(n, m)) - ic))) <= .2 + 1e-6);
  // Torna: en geniş yarıçap ve yükseklik profilden gelir.
  const [tx, ty, tz] = olcu(S.torna(T, [[0, 0], [.8, .5], [0, 1.5]], 96)); yakin(tx, 1.6, 1e-3); yakin(tz, 1.6, 1e-3); yakin(ty, 1.5, 1e-6);
  // Boru: yol boyunca, yarıçap kadar kalın.
  const [bx, by] = olcu(S.boru(T, [[0, 0, 0], [1, 0, 0], [2, 0, 0], [3, 0, 0]], .1)); yakin(bx, 3, 1e-6); yakin(by, .2, 1e-3);
  // Levha: yere yatar, kalınlığı y ekseninde, alt yüzü y = 0'da.
  const l = S.levha(T, [[-1, -.5], [1, -.5], [1, .5], [-1, .5]], .2, .03); olcu(l).forEach((v, n) => yakin(v, [2, .2, 1][n], 1e-6)); yakin(kutu(l).min.y, 0, 1e-6);
  // Zemin gölge alır; temas gölgesi ortada koyu, kenarda yok.
  assert.equal(S.zemin(T).receiveShadow, true);
  const g = S.temasGolgesi(T, {yaricap: 1, koyuluk: .6}), d = g.material.map.image, a = (x, y) => d.data[(y * d.width + x) * 4 + 3];
  assert.ok(a(d.width / 2, d.height / 2) > 140 && a(0, 0) === 0 && a(d.width - 1, d.height / 2) === 0); assert.equal(g.material.transparent, true); assert.equal(g.material.depthWrite, false);
  // Işık kurulumları: beşi de kurulur, odak değişince hepsi birlikte taşınır.
  assert.deepEqual(Object.keys(S.ISIKLAR), ['uclu', 'tepe', 'yan', 'siluet', 'studyo']);
  for (const ad of Object.keys(S.ISIKLAR)) {
    const sahne = new T.Scene(), kur = S.isikKur(T, sahne, ad, new T.Vector3(1, 2, 3)), yonlu = kur.grup.children.filter(c => c.target);
    assert.ok(yonlu.length >= 1 && yonlu.some(c => c.castShadow), ad + ': gölge veren ışık yok');
    const bak = () => { sahne.updateMatrixWorld(true); return yonlu.map(c => [c.getWorldPosition(new T.Vector3()), c.target.getWorldPosition(new T.Vector3())]); };
    const once = bak(); for (const [, hedef] of once) assert.deepEqual(hedef.toArray(), [1, 2, 3]);
    kur.odakla(new T.Vector3(-4, 0, 5));
    bak().forEach(([yer, hedef], n) => { assert.deepEqual(hedef.toArray(), [-4, 0, 5]); yer.sub(once[n][0]).toArray().forEach((v, m) => yakin(v, [-5, -2, 2][m], 1e-9)); });
  }
  assert.throws(() => S.isikKur(T, new T.Scene(), 'yok'), /ışık kurulumu yok/);
  console.log('sahne3b geçti');
}
