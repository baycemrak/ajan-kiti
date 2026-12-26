// Ortak: yerel sunucu, başsız Chrome ve CDP bağlantısı. Bağımlılık yok (Node 22+).
import {spawn} from 'node:child_process';
import {createServer} from 'node:http';
import {readFile, mkdtemp, rm} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';

export const KIT = path.resolve(import.meta.dirname, '../kit');
const TUR = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.woff2': 'font/woff2', '.css': 'text/css'};

/** three klasörü: verilen yol, yoksa filmden yukarı doğru node_modules/three. */
export function threeBul(verilen, kok) {
  if (verilen) return path.resolve(verilen);
  if (process.env.THREE_KLASOR) return path.resolve(process.env.THREE_KLASOR);
  for (let d = kok; ; d = path.dirname(d)) { const y = path.join(d, 'node_modules/three'); if (existsSync(y)) return y; if (d === path.dirname(d)) return null; }
}

const THREE_YOK = new Set();  // sayfası /three/ isteyip 404 alan sunucular: filmAc hatasına ipucu ekler

export async function sunucuAc(kok, three, ek) {
  let adres; const s = createServer(async (ist, yan) => {
    const u = new URL(ist.url, 'http://x'), yol = decodeURIComponent(u.pathname);
    if (ek && await ek(ist, yan, u)) return;
    const [ana, alt] = yol.startsWith('/kit/') ? [KIT, yol.slice(5)] : three && yol.startsWith('/three/') ? [three, yol.slice(7)] : [kok, yol.slice(1)];
    const dosya = path.resolve(ana, alt);
    if (!dosya.startsWith(ana + path.sep)) return yan.writeHead(403).end();
    try { const v = await readFile(dosya); yan.writeHead(200, {'content-type': TUR[path.extname(dosya)] ?? 'application/octet-stream', 'cache-control': 'no-store'}).end(v); }
    catch { if (yol.startsWith('/three/')) THREE_YOK.add(adres); yan.writeHead(404).end(); }
  });
  await new Promise(r => s.listen(0, '127.0.0.1', r));
  adres = `http://127.0.0.1:${s.address().port}/`;
  return {adres, kapat: () => { THREE_YOK.delete(adres); s.close(); s.closeAllConnections(); }};
}

/** Kendi geçici profiliyle bir Chrome açar; kullanıcının oturumlarına dokunmaz. */
export async function sekmeAc({en = 1080, boy = 1920, olcek = 1, gpu = false} = {}) {
  const yol = process.env.CHROME ?? process.env.CHROME_PATH ?? ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(existsSync);
  if (!yol) throw new Error('Chrome bulunamadı; CHROME (ya da CHROME_PATH) değişkeniyle yolunu ver');
  const profil = await mkdtemp(path.join(tmpdir(), 'film-atolyesi-'));
  const surec = spawn(yol, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profil}`, '--no-first-run', '--hide-scrollbars', '--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb',
    '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    ...(gpu ? ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=' + (process.platform === 'darwin' ? 'metal' : 'default')] : []), 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
  const kapat = async () => {
    const bitti = new Promise(r => surec.exitCode === null ? surec.once('exit', r) : r());
    surec.kill(); await Promise.race([bitti, new Promise(r => setTimeout(r, 3000))]);
    await rm(profil, {recursive: true, force: true, maxRetries: 5}).catch(() => {});
  };
  try {
    const ws = new WebSocket(await new Promise((r, j) => {
      let y = ''; const z = setTimeout(() => j(new Error('Chrome 30 sn içinde açılmadı')), 30000);
      surec.stderr.on('data', d => { y += d; const m = y.match(/ws:\/\/\S+/); if (m) { clearTimeout(z); r(m[0]); } });
    }));
    await new Promise((r, j) => { ws.onopen = r; ws.onerror = () => j(new Error('Chrome bağlantısı kurulamadı')); });
    let no = 0, oturum; const bekleyen = new Map(), hatalar = [], dinleyen = {};
    ws.onmessage = ({data}) => {
      const m = JSON.parse(data);
      if (m.id) { const b = bekleyen.get(m.id); bekleyen.delete(m.id); m.error ? b.j(new Error(m.error.message)) : b.r(m.result); return; }
      if (m.method === 'Runtime.exceptionThrown') hatalar.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
      dinleyen[m.method]?.(m.params);
    };
    ws.onclose = () => { for (const b of bekleyen.values()) b.j(new Error('Chrome kapandı')); };
    const cdp = (method, params = {}) => new Promise((r0, j0) => {
      const kim = ++no, z = setTimeout(() => { bekleyen.delete(kim); j0(new Error(`Chrome 60 sn yanıt vermedi (${method})`)); }, 60000);
      bekleyen.set(kim, {r: v => { clearTimeout(z); r0(v); }, j: h => { clearTimeout(z); j0(h); }}); ws.send(JSON.stringify({id: kim, method, params, sessionId: oturum}));
    });
    const js = async kod => {
      const {result, exceptionDetails: h} = await cdp('Runtime.evaluate', {expression: kod, awaitPromise: true, returnByValue: true});
      if (h) throw new Error('sayfa: ' + (h.exception?.description ?? h.text));
      return result.value;
    };
    const {targetId} = await cdp('Target.createTarget', {url: 'about:blank'});
    oturum = (await cdp('Target.attachToTarget', {targetId, flatten: true})).sessionId;
    await cdp('Page.enable'); await cdp('Runtime.enable');
    const olcu = (e, b, o) => cdp('Emulation.setDeviceMetricsOverride', {width: e, height: b, deviceScaleFactor: o, mobile: false});
    await olcu(en, boy, olcek);
    return {cdp, js, hatalar, dinle: (ad, f) => { dinleyen[ad] = f; }, olcu, kapat};
  } catch (h) { await kapat(); throw h; }
}

/** Film sayfasını açar, hazır olana kadar bekler, ölçüsünü döndürür. */
export async function filmAc(adres, dosya, {olcek = 1, bicim, dil, gpu} = {}) {
  const s = await sekmeAc({olcek, gpu});
  try {
    const q = new URLSearchParams(); if (bicim) q.set('bicim', bicim); if (dil) q.set('dil', dil);
    await s.cdp('Page.navigate', {url: `${adres}${encodeURIComponent(dosya)}?${q}`});
    for (let i = 0; !(await s.js('!!(window.FILM && window.ciz)')); i++) {
      if (i > 150) throw new Error('window.FILM ve window.ciz 15 sn içinde tanımlanmadı. ' + [...s.hatalar,
        THREE_YOK.has(adres) && 'Sayfa /three/ istedi ama three klasörü bulunamadı: `--three <…/node_modules/three>` ver (ya da THREE_KLASOR).'].filter(Boolean).join(' | '));
      await new Promise(r => setTimeout(r, 100));
    }
    const F = await s.js('({en:FILM.en,boy:FILM.boy,fps:FILM.fps,sure:FILM.sure})');
    for (const a of ['en', 'boy', 'fps', 'sure']) if (!(F[a] > 0)) throw new Error(`FILM.${a} pozitif sayı olmalı`);
    await s.olcu(F.en, F.boy, olcek);
    await s.js('Promise.all([window.hazir, document.fonts.ready]).then(()=>1)');
    F.ses = await s.js('!!window.ses');
    const kare = async (t, tur = 'png') => {
      await s.js(`Promise.resolve(ciz(${t})).then(()=>1)`);
      return Buffer.from((await s.cdp('Page.captureScreenshot', tur === 'png' ? {format: 'png', optimizeForSpeed: true} : {format: 'jpeg', quality: 92})).data, 'base64');
    };
    return {...s, F, kare};
  } catch (h) { await s.kapat(); throw h; }
}
