// node test_gorunum.mjs — her hazır görünümün yazı karşıtlığı yeterli mi?
import assert from 'node:assert/strict';
import {GORUNUMLER, karsitlik as k} from '../kit/gorunumler.js';
assert.equal(k('#000000', '#ffffff').toFixed(1), '21.0');
const kotu = [];
for (const [ad, g] of Object.entries(GORUNUMLER)) for (const [ne, a, b, en] of [['yazı/zemin', g.yazi, g.zemin, 7], ['yazı/kart', g.yazi, g.kart, 7], ['ana/zemin', g.ana, g.zemin, 3], ['ana/kart', g.ana, g.kart, 3]])
  if (k(a, b) < en) kotu.push(`${ad}: ${ne} ${k(a, b).toFixed(1)} < ${en}`);
assert.deepEqual(kotu, []); console.log(`${Object.keys(GORUNUMLER).length} görünüm geçti`);
