// node sablon/test_esleme.mjs — index.html içindeki "esleme:bas … esleme:son" aralığını (sayfanın çalıştırdığı kodun kendisini) sınar.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync(new URL('./index.html', import.meta.url), 'utf8');
const kod = html.match(/\/\* esleme:bas[\s\S]*?\/\* esleme:son \*\//)?.[0];
assert.ok(kod, 'index.html içinde esleme:bas … esleme:son aralığı yok');
const { eslemeTablosu, esle, odakBul } = new Function(kod + '; return { eslemeTablosu, esle, odakBul }')();

const MERKEZ = [.1, .475, .905]; // şablondaki üç bölümün ortası
const egim = (t, x, h = .005) => (esle(t, x + h) - esle(t, x - h)) / (2 * h);

test('uçlar sabit: 0→0, 1→1; sınır dışı girdi kırpılır', () => {
  for (const d of [0, .3, .6, 1]) {
    const t = eslemeTablosu(MERKEZ, d);
    assert.equal(esle(t, 0), 0); assert.equal(esle(t, 1), 1);
    assert.equal(esle(t, -3), 0); assert.equal(esle(t, 7), 1);
  }
});

test('tekdüze artan (en sert ayarda ve sık merkezlerde de)', () => {
  for (const [m, d] of [[MERKEZ, .6], [MERKEZ, 1], [[.5], .6], [[.02, .03, .97, .5, .5], 1], [[], .6]]) {
    const t = eslemeTablosu(m, d);
    for (let k = 1; k <= 2000; k++) assert.ok(esle(t, k / 2000) > esle(t, (k - 1) / 2000), `azaldı ya da durdu: ${m} d=${d} x=${k / 2000}`);
  }
});

test('bölüm merkezi sabit nokta, orada film ortalamadan yavaş, arada hızlı', () => {
  const t = eslemeTablosu(MERKEZ, .6);
  for (const c of MERKEZ) {
    assert.ok(Math.abs(esle(t, c) - c) < 2e-3, `merkez kaydı: ${c} → ${esle(t, c)}`);
    assert.ok(egim(t, c) < .5, `merkezde eğim ${egim(t, c)}`); // ortalama eğim 1
  }
  assert.ok(egim(t, (MERKEZ[0] + MERKEZ[1]) / 2) > 1.2);
});

test('durak 0, tanımsız ya da merkez yok: doğrusal (eski davranış)', () => {
  for (const t of [eslemeTablosu(MERKEZ, 0), eslemeTablosu(MERKEZ, NaN), eslemeTablosu([], .6), eslemeTablosu([0, 1, 1.2, -1], .6)])
    for (let k = 0; k <= 100; k++) assert.ok(Math.abs(esle(t, k / 100) - k / 100) < 1e-9);
});

test('odak: bölümde kendi değeri, boşlukta yumuşak geçiş, bölüm yoksa orta', () => {
  const b = [{ ac: 0, kapa: .2, ox: .5, oy: .5 }, { ac: .4, kapa: .6, ox: .9, oy: .2 }];
  assert.deepEqual(odakBul([], .3), [.5, .5]);
  assert.deepEqual(odakBul(b, .1), [.5, .5]);
  assert.deepEqual(odakBul(b, .5), [.9, .2]);
  assert.deepEqual(odakBul(b, .95), [.9, .2]);
  const [x, y] = odakBul(b, .3);
  assert.ok(Math.abs(x - .7) < 1e-9 && Math.abs(y - .35) < 1e-9);
  let once = .5; for (let k = 0; k <= 100; k++) { const [v] = odakBul(b, .2 + k * .002); assert.ok(v >= once); once = v; }
});
