// node betik/test_scrollshot.mjs — scrollshot.mjs'in argüman denetimi. Tarayıcı ve Playwright istemez: denetim onlardan önce çalışır.
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const BETIK = fileURLToPath(new URL('./scrollshot.mjs', import.meta.url));
const SAYFA = fileURLToPath(new URL('../sablon/index.html', import.meta.url));
const kos = (...a) => spawnSync(process.execPath, [BETIK, SAYFA, ...a], { encoding: 'utf8', timeout: 60000 });

for (const [ad, arg, soz] of [
  ['geçersiz --only', ['--only', 'tablet'], /--only.*tablet/],
  ['sayı olmayan --stops', ['--stops', 'abc'], /--stops.*abc/],
  ['aralık dışı --stops', ['--stops', '150,-3'], /--stops/],
]) {
  test(`${ad}: kullanım yazar, 2 ile çıkar, fotoğraf çekmeye girişmez`, () => {
    const r = kos(...arg);
    assert.equal(r.status, 2, r.stdout + r.stderr);
    assert.match(r.stderr, soz);
    assert.match(r.stdout + r.stderr, /usage: node scrollshot\.mjs/);
    assert.doesNotMatch(r.stdout + r.stderr, /nothing blocking|playwright is not installed/i);
  });
}
