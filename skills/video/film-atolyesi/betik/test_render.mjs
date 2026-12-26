// node test_render.mjs — render.mjs'in pano --an, kadraj/hız, isik, --surdur, sesle, --gpu, hareket (taşıma ve animasyon ilkeleri dahil) ve --ornek yeteneklerini sentetik sayfalarla sınar (~3 dk).
import assert from 'node:assert/strict';
import {spawn, spawnSync} from 'node:child_process';
import {mkdtempSync, writeFileSync, readdirSync, existsSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {sekmeAc} from './tarayici.mjs';

const R = path.join(import.meta.dirname, 'render.mjs'), G = mkdtempSync(path.join(tmpdir(), 'test-render-')), y = ad => path.join(G, ad);
const ortam = {...process.env, TMPDIR: G};   // yarıda kesilen render'ın artıkları da bu klasörle silinsin
const kos = (...a) => { const r = spawnSync('node', [R, ...a], {encoding: 'utf8', env: ortam}); return {kod: r.status, c: r.stdout + r.stderr}; };
const ff = (...a) => { const r = spawnSync('ffmpeg', ['-v', 'error', '-y', ...a], {maxBuffer: 1 << 28}); assert.equal(r.status, 0, String(r.stderr)); return r.stdout; };
const akis = d => ff('-i', d, '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-').toString().trim();
const sayfa = (ad, govde, kod, sure = 4) => { writeFileSync(y(ad), `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;overflow:hidden;width:100%;height:100%}</style>${govde}
<script>window.FILM={en:320,boy:180,fps:30,sure:${sure}};${kod}</script>`); return y(ad); };
const kalan = [], adim = async (ad, f) => { try { await f(); console.log('geçti: ' + ad); } catch (h) { kalan.push(ad); console.log(`KALDI: ${ad}\n  ${String(h.message).split('\n')[0]}`); } };

try {
  // Kırmızı kanal saniyeyi taşır: karenin hangi ana ait olduğu pikselden okunur.
  const renk = sayfa('renk.html', '', 'window.ciz=t=>{document.body.style.background=`rgb(${Math.round(t*50)},40,90)`}');
  await adim('pano --an', () => {
    const r = kos('pano', renk, '--an', '0.4,2,3.6', '--cikti', y('an.png')); assert.equal(r.kod, 0, r.c);
    const p = ff('-i', y('an.png'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'), en = 3 * 320 + 2 * 6;
    assert.equal(p.length, en * 180 * 3, 'üç tam boy kare yan yana olmalı');
    [20, 100, 180].forEach((k, i) => assert.ok(Math.abs(p[(90 * en + i * 326 + 160) * 3] - k) <= 2, `${i}. kare yanlış an: ${p[(90 * en + i * 326 + 160) * 3]}`));
    assert.equal(kos('pano', renk, '--an', '1,9', '--cikti', y('x.png')).kod, 1, 'film dışındaki an reddedilmeli');
    const e = kos('pano', renk, '--cikti', y('e.png')); assert.equal(e.kod, 0, e.c); assert.match(e.c, /her kare 0\.25 sn/);
  });

  const kutu = 'background:#234"><div id="k" style="position:absolute;width:40px;height:40px;top:70px;background:#fc3"></div><i style="';
  await adim('kadraj ve hız', () => {
    const iyi = sayfa('iyi.html', `<body style="${kutu}">`, 'window.kadrajda=[{sec:"#k",bas:0,son:4,tam:true}];window.ciz=t=>{k.style.left=20+t*50+"px"}');
    const r = kos('kontrol', iyi); assert.equal(r.kod, 0, r.c); assert.doesNotMatch(r.c, /UYARI/);
    // 2–3 sn arası sağdan taşar; 1. saniyede tek karede 60 px atlar (320x180'de eşik 13 px).
    const kotu = sayfa('kotu.html', `<body style="${kutu}">`, 'window.kadrajda=[{sec:"#k",bas:0,son:4,tam:true},{sec:"#yok"}];window.ciz=t=>{k.style.left=(t>=2&&t<3?300:20+(t>=1?60:0)+t*5)+"px"}');
    const k = kos('kontrol', kotu); assert.equal(k.kod, 1, k.c);
    assert.match(k.c, /#k: 2\.00–2\.97 sn kadrajın dışında/); assert.match(k.c, /#yok.*bulunamadı/); assert.match(k.c, /UYARI[\s\S]*#k: 1\.00 sn.*60 px/);
    assert.doesNotMatch(kos('kontrol', kotu, '--ornek', '4').c, /UYARI/, 'hareket bulanıklığı açıkken hız uyarısı verilmez');
    // tam değilse kısmen görünmek yeter; görünmeyen öğe ölçülmez.
    const kismi = sayfa('kismi.html', `<body style="${kutu}">`, 'window.kadrajda=[{sec:"#k"}];window.ciz=t=>{k.style.left=300+t+"px";k.style.opacity=t>3?0:1}');
    const s = kos('kontrol', kismi); assert.equal(s.kod, 0, s.c);
  });

  await adim('isik', () => {
    const odak = 'window.odak=t=>({x:110,y:20,en:100,boy:90});window.ciz=t=>{}';
    const duz = kos('isik', sayfa('duz.html', '<body style="background:#888">', odak)); assert.equal(duz.kod, 1, duz.c); assert.match(duz.c, /KALDI/); assert.match(duz.c, /oran 1\.00/);
    const nokta = sayfa('nokta.html', '<body style="background:radial-gradient(circle at 160px 65px,#f4e4c4 0,#6a5a48 45px,#201c18 150px)"><b id="o" style="position:absolute;left:110px;top:20px;width:100px;height:90px"></b>', odak);
    const n = kos('isik', nokta, '--cikti', y('isik.png')); assert.equal(n.kod, 0, n.c); assert.match(n.c, /GEÇTİ/); assert.ok(existsSync(y('isik.png')));
    const secici = kos('isik', sayfa('secici.html', '<body style="background:radial-gradient(circle at 160px 65px,#f4e4c4 0,#6a5a48 45px,#201c18 150px)"><b id="o" style="position:absolute;left:110px;top:20px;width:100px;height:90px"></b>', 'window.odak=t=>"#o";window.ciz=t=>{}'));
    assert.equal(secici.kod, 0, secici.c);
    const yanik = kos('isik', sayfa('yanik.html', '<body style="background:#fff">', 'window.ciz=t=>{}')); assert.equal(yanik.kod, 1, yanik.c); assert.match(yanik.c, /yanık %100/);
  });

  await adim('three klasörü yokken ipucu, CHROME_PATH', () => {
    const {THREE_KLASOR, CHROME, ...yalin} = ortam;
    const uc = y('uc.html'); writeFileSync(uc, `<!doctype html><meta charset="utf-8"><script type="module">import * as T from '/three/build/three.module.js';window.FILM={en:320,boy:180,fps:30,sure:1};window.ciz=t=>{}</script>`);
    const r = spawnSync('node', [R, 'pano', uc, '--cikti', y('uc.png')], {encoding: 'utf8', env: yalin}); assert.notEqual(r.status, 0);
    assert.match(r.stdout + r.stderr, /three klasörü bulunamadı.*--three/);
    assert.doesNotMatch(kos('pano', sayfa('bos.html', '', ''), '--cikti', y('bos.png')).c, /three klasörü/, 'three istemeyen sayfada ipucu çıkmaz');
    if (process.platform === 'win32') return;
    const sahte = y('sahte-chrome.sh'); writeFileSync(sahte, '#!/bin/sh\ntouch "$ISARET"\necho "ws://127.0.0.1:9/x" >&2\nsleep 5\n', {mode: 0o755});
    spawnSync('node', [R, 'pano', renk, '--cikti', y('cp.png')], {encoding: 'utf8', env: {...yalin, CHROME_PATH: sahte, ISARET: y('isaret')}});
    assert.ok(existsSync(y('isaret')), 'CHROME yokken CHROME_PATH okunmalı');
  });

  await adim('video --surdur', async () => {
    const film = sayfa('hareket.html', '<body style="background:#123"><div id="k" style="position:absolute;width:60px;height:60px;top:60px;background:#e84"></div>', 'window.ciz=t=>{k.style.left=t*60+"px";k.style.transform=`rotate(${t*90}deg)`}');
    const tam = kos('video', film, '--cikti', y('tam.mp4'), '--isci', '2'); assert.equal(tam.kod, 0, tam.c);
    const depo = y('yarim.mp4.kareler'), p = spawn('node', [R, 'video', film, '--cikti', y('yarim.mp4'), '--isci', '2', '--surdur'], {detached: true, stdio: 'ignore', env: ortam});
    const bitti = new Promise(r => p.on('exit', r));
    const say = () => existsSync(depo) ? readdirSync(depo).filter(d => d.endsWith('.png')).length : 0;
    for (let i = 0; say() < 25 && p.exitCode === null && i < 600; i++) await new Promise(r => setTimeout(r, 20));
    const vardi = say(); assert.ok(vardi >= 25 && vardi < 120 && p.exitCode === null, `render yarıda kesilemedi (${vardi} kare)`);
    process.kill(-p.pid, 'SIGKILL'); await bitti; assert.ok(!existsSync(y('yarim.mp4')) || akis(y('tam.mp4')) !== akis(y('yarim.mp4')));
    const baska = kos('video', film, '--cikti', y('yarim.mp4'), '--surdur', '--fps', '15'); assert.equal(baska.kod, 1, baska.c); assert.match(baska.c, /başka ayar/);
    const s = kos('video', film, '--cikti', y('yarim.mp4'), '--isci', '2', '--surdur'); assert.equal(s.kod, 0, s.c);
    const atlanan = +s.c.match(/(\d+) kare önceki denemeden/)?.[1]; assert.ok(atlanan >= 25, s.c);
    assert.equal(akis(y('yarim.mp4')), akis(y('tam.mp4')), 'sürdürülen render baştan render ile aynı olmalı'); assert.ok(!existsSync(depo), 'kare klasörü iş bitince silinmeli');
  });

  await adim('sesle', () => {
    ff('-f', 'lavfi', '-i', 'sine=660:d=2.5:r=44100', y('kisa.wav'));
    const r = kos('sesle', y('tam.mp4'), y('kisa.wav'), '--cikti', y('sesli.mp4')); assert.equal(r.kod, 0, r.c); assert.match(r.c, /video akışı aynı/); assert.match(r.c, /kısa/);
    assert.equal(akis(y('sesli.mp4')), akis(y('tam.mp4')));
    const b = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,sample_rate:format=duration', '-of', 'csv=p=0', y('sesli.mp4')], {encoding: 'utf8'}).stdout;
    assert.match(b, /h264/); assert.match(b, /aac,48000/); assert.ok(Math.abs(+b.trim().split('\n').at(-1) - 4) < .1, b);
    assert.equal(kos('sesle', y('tam.mp4'), y('kisa.wav'), '--cikti', y('tam.mp4')).kod, 2, 'kaynağın üstüne yazmamalı');
    assert.equal(kos('sesle', y('tam.mp4'), '--cikti', y('z.mp4')).kod, 2);
  });

  await adim('--gpu', async () => {
    const sor = async gpu => { const s = await sekmeAc({en: 64, boy: 64, gpu}); try { return await s.js(`(()=>{const g=document.createElement('canvas').getContext('webgl');return g?g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL):'yok'})()`); } finally { await s.kapat(); } };
    const [duz, hizli] = [await sor(false), await sor(true)]; console.log(`  varsayılan: ${duz}\n  --gpu: ${hizli}`);
    if (process.platform === 'darwin') { assert.match(hizli, /Metal/); assert.doesNotMatch(hizli, /SwiftShader/); } else console.log('  macOS değil: donanım doğrulanmadı');
    const r = kos('kontrol', sayfa('gl.html', '<canvas id="c" width="320" height="180"></canvas>', 'const g=c.getContext("webgl");window.ciz=t=>{g.clearColor(t/4,.2,.5,1);g.clear(g.COLOR_BUFFER_BIT)}'), '--gpu'); assert.equal(r.kod, 0, r.c);
  });
  // hareket: kutular 30 px, film 320x180 (kısa kenar 180: büyük hareket ≥ 45 px, hızlı ≥ 180 px/sn).
  const kutular = n => '<body style="background:#234">' + Array.from({length: n}, (_, i) => `<div class="k" id="k${i}" style="position:absolute;width:30px;height:30px;top:${10 + i * 50}px;left:20px;background:#fc3"></div>`).join('');
  const modul = kod => `<script type="module">import {hamle} from '/kit/kit.js';${kod}</script>`;
  await adim('hareket: sabit hız, ışınlanma, hazırlık/artçı', () => {
    const duz = kos('hareket', sayfa('h-duz.html', kutular(1), 'window.izle=["#k0"];window.ciz=t=>{k0.style.left=20+Math.min(1,Math.max(0,t-1))*200+"px"}', 3));
    assert.equal(duz.kod, 1, duz.c); assert.match(duz.c, /KALDI[\s\S]*#k0: 1\.00–2\.00 sn sabit hızla/);
    const iyi = kos('hareket', sayfa('h-hamle.html', kutular(1) + modul('window.ciz=t=>{k0.style.left=hamle(t,20,220,1,.8,{hazirlik:.08,artci:.06})+"px"}'), 'window.izle=["#k0"]', 3));
    assert.equal(iyi.kod, 0, iyi.c); assert.match(iyi.c, /GEÇTİ: 1 öğe, 1 parça/); assert.doesNotMatch(iyi.c, /UYARI/);
    const yalin = kos('hareket', sayfa('h-yalin.html', kutular(1) + modul('window.ciz=t=>{k0.style.left=hamle(t,20,220,1,.8)+"px"}'), 'window.kadrajda=[{sec:"#k0"}]', 3));
    assert.equal(yalin.kod, 0, yalin.c); assert.match(yalin.c, /UYARI[\s\S]*hazırlıksız başlıyor[\s\S]*artçısız bitiyor/);
    const isin = 'window.izle=["#k0"];window.ciz=t=>{k0.style.left=(t<1?20:250)+"px"}';
    const sicra = kos('hareket', sayfa('h-isin.html', kutular(1), isin, 2)); assert.equal(sicra.kod, 1, sicra.c); assert.match(sicra.c, /#k0: 0\.97–1\.00 sn 1 karede 230 px.*ışınlanma/);
    const kesme = kos('hareket', sayfa('h-kesme.html', kutular(1), 'window.FILM.kesmeler=[1];' + isin, 2)); assert.equal(kesme.kod, 0, kesme.c);
    const yok = kos('hareket', sayfa('h-yok.html', kutular(1), 'window.izle=["#yok"];window.ciz=t=>{}')); assert.equal(yok.kod, 1, yok.c); assert.match(yok.c, /#yok sayfada yok/);
    assert.doesNotMatch(duz.c, /ani duruyor/, 'sabit hız bulgusu varken ani duruş ayrıca yazılmaz');
  });
  await adim('hareket: kamera ya da kapsayıcının sabit hızı öğeye hata yazılmaz', () => {
    const kam = kos('hareket', sayfa('h-kam.html', '<body style="background:#234"><div id="sahne" style="position:absolute;inset:0;transform-origin:0 0"><div id="k0" style="position:absolute;width:30px;height:30px;top:60px;left:150px;background:#fc3"></div></div>',
      'window.izle=["#k0"];window.ciz=t=>{sahne.style.transform=`scale(${1+t*.1})`}', 3));
    assert.equal(kam.kod, 0, kam.c); assert.doesNotMatch(kam.c, /KALDI/); assert.match(kam.c, /UYARI[\s\S]*#k0: 0\.00–2\.97 sn kamera ya da kapsayıcıyla sabit hızla/);
  });
  // okunur: film 320x180, en küçük yazı 180 × 0,028 = 5 px.
  await adim('okunur: giriş sırasındaki küçülmüş boy sayılmaz, çoğu zaman küçük duran yazı kalır', () => {
    const yazi = (ad, px, kod) => sayfa(ad, `<body style="background:#123"><div id="yz" style="position:absolute;left:40px;top:60px;font:${px}px sans-serif;color:#fff;transform-origin:0 0">Okunan yazı</div>`, kod);
    const buyur = kos('okunur', yazi('o-buyu.html', 12, 'window.ciz=t=>{yz.style.transform=`scale(${.2+.8*Math.min(1,t/.8)})`}')); assert.equal(buyur.kod, 0, buyur.c);
    const kucuk = kos('okunur', yazi('o-kucuk.html', 4, 'window.ciz=t=>{}')); assert.equal(kucuk.kod, 1, kucuk.c); assert.match(kucuk.c, /yazı küçük, 4 px/);
    const cogu = kos('okunur', yazi('o-cogu.html', 12, 'window.ciz=t=>{yz.style.transform=`scale(${t<3?.3:1})`}')); assert.equal(cogu.kod, 1, cogu.c); assert.match(cogu.c, /yazı küçük, 4 px/);
  });
  await adim('hareket: kademe, ölü aralık, ses eşleşmesi', () => {
    // İlk üç kutu oynar; dördüncüsü varsa durur.
    const uc = (g, n) => sayfa(`h-uc${g}${n}.html`, kutular(n) + modul(`window.ciz=t=>{document.querySelectorAll('.k').forEach((e,i)=>{if(i<3)e.style.left=hamle(t,20,220,1+i*${g},.8,{hazirlik:.08,artci:.06})+"px"})}`), 'window.izle=[".k"]', 3);
    const birden = kos('hareket', uc(0, 4)); assert.equal(birden.kod, 1, birden.c); assert.match(birden.c, /1\.00 sn'de 3 öğe aynı karede başlıyor \(\.k\[0\], \.k\[1\], \.k\[2\]\)/);
    const sirali = kos('hareket', uc(.1, 4)); assert.equal(sirali.kod, 0, sirali.c); assert.match(sirali.c, /GEÇTİ: 4 öğe, 3 parça/);
    const hepsi = kos('hareket', uc(0, 3)); assert.equal(hepsi.kod, 0, hepsi.c); assert.match(hepsi.c, /UYARI[\s\S]*1\.00 sn'de görünen bütün öğeler birden kıpırdıyor/);
    const r = kos('hareket', sayfa('h-ses.html', kutular(1) + modul('window.ciz=t=>{k0.style.left=hamle(t,20,220,1,.8,{hazirlik:.08,artci:.06})+"px"}'), 'window.izle=["#k0"];window.FILM.olaylar=[{t:1.03,tur:"tik",guc:1},{t:3.5,tur:"tik",guc:1}]', 5));
    assert.equal(r.kod, 0, r.c); assert.match(r.c, /2\.\d\d–4\.97 sn: izlenen hiçbir öğe kıpırdamıyor/);
    assert.match(r.c, /1 ses olayının ±2 kare yakınında hareket yok: 3\.50 sn tik/); assert.match(r.c, /1 hareket olayının ±2 kare yakınında ses yok: #k0 2\.\d\d sn duruyor/);
  });
  await adim('hareket: taşıma ölçeri', () => {
    const govde = '<body style="background:#234">' + ['tas', 'sbt', 'cip'].map((ad, i) => `<div id="${ad}" style="position:absolute;width:30px;height:30px;top:${10 + i * 50}px;left:20px;background:#fc3"></div>`).join('');
    const kod = iz => `window.izle=${iz};window.FILM.bolumler=[{ad:"giris",bas:0,son:2},{ad:"urun",bas:2,son:4}];window.ciz=t=>{const k=t/4;tas.style.left=20+200*k*k*(3-2*k)+"px";cip.style.opacity=t<2?1:0}`;
    const r = kos('hareket', sayfa('h-tasi.html', govde, kod('["#tas","#sbt","#cip"]'))); assert.equal(r.kod, 0, r.c);
    assert.match(r.c, /sınır 2\.00 sn \(giris → urun\): taşınan #tas · sabit #sbt · çıplak #cip/); assert.doesNotMatch(r.c, /çıplak kesme/);
    const c = kos('hareket', sayfa('h-ciplak.html', govde, kod('["#sbt","#cip"]'))); assert.equal(c.kod, 0, c.c); assert.match(c.c, /UYARI[\s\S]*2\.00 sn \(giris → urun\): çıplak kesme/);
  });
  // Animasyon ilkeleri: yay, ezme–esneme hacmi, ikiz hareket, ani duruş. Öğe {sec, tur: 'canli' | 'mekanik'} diye de bildirilir.
  const kit = kod => `<script type="module">import {hamle, egri, sik} from '/kit/kit.js';${kod}</script>`;
  await adim('hareket: yay (canlı öğe düz çizgide gitmez)', () => {
    const duz = 'window.ciz=t=>{k0.style.left=hamle(t,20,220,1,.8,{hazirlik:.08,artci:.06})+"px"}', h = (ad, kod, izle) => kos('hareket', sayfa(`h-yay-${ad}.html`, kutular(1) + kit(kod), `window.izle=[${izle}]`, 3));
    const canli = h('canli', duz, '{sec:"#k0",tur:"canli"}'); assert.equal(canli.kod, 0, canli.c); assert.match(canli.c, /UYARI[\s\S]*#k0: 1\.00–\d\.\d\d sn dümdüz gidiyor/);
    const duzce = h('isaretsiz', duz, '"#k0"'); assert.equal(duzce.kod, 0, duzce.c); assert.doesNotMatch(duzce.c, /UYARI/); assert.match(duzce.c, /BİLGİ[\s\S]*dümdüz[\s\S]*#k0 1\.00–/);
    const mekanik = h('mekanik', duz, '{sec:"#k0",tur:"mekanik"}'); assert.equal(mekanik.kod, 0, mekanik.c); assert.doesNotMatch(mekanik.c, /dümdüz/);
    const yayli = h('yayli', duz.replace(/}$/, ';k0.style.top=100-40*Math.sin(Math.PI*sik((t-1)/.8,0,1))+"px"}'), '{sec:"#k0",tur:"canli"}'); assert.equal(yayli.kod, 0, yayli.c); assert.doesNotMatch(yayli.c, /dümdüz/);
    const bozuk = h('bozuk', duz, '{sec:"#k0",tur:"kanli"}'); assert.equal(bozuk.kod, 1, bozuk.c); assert.match(bozuk.c, /tur 'canli' ya da 'mekanik'/);
  });
  await adim('hareket: ezme–esneme hacmi', () => {
    const h = (ad, kod) => kos('hareket', sayfa(`h-ez-${ad}.html`, '<body style="background:#234"><div id="k0" style="position:absolute;width:60px;height:20px;top:80px;left:130px;background:#fc3"></div>'
      + kit(`window.ciz=t=>{const k=egri.yumusak(sik((t-1)/.8,0,1)),p=Math.sin(Math.PI*k);${kod}}`), 'window.izle=["#k0"]', 3));
    const sisen = h('sisen', 'k0.style.transform=`scale(${1+.5*p},${1-.2*p})`'); assert.equal(sisen.kod, 0, sisen.c); assert.match(sisen.c, /UYARI[\s\S]*#k0: 1\.\d\d–1\.\d\d sn ezilip esnerken hacmi korunmuyor \(alan %20 artıyor\)/);
    for (const [ad, kod] of [['korur', 'k0.style.transform=`scale(${1+.5*p},${1/(1+.5*p)})`'], ['doner', 'k0.style.transform=`rotate(${360*k}deg)`'], ['cubuk', 'k0.style.height=20+60*k+"px"'], ['donusum', 'k0.style.transform=`scale(${1+.5*k},${1-.3*k})`']])
      assert.doesNotMatch(h(ad, kod).c, /hacmi|sayfa:|HATA/, ad + ': hacim uyarısı beklenmez');
  });
  await adim('hareket: ani duruş ve katı notu', () => {
    const h = (ad, kod, izle = '"#k0"') => kos('hareket', sayfa(`h-ani-${ad}.html`, kutular(1) + kit(`window.ciz=t=>{${kod}}`), `window.izle=[${izle}]`, 3)), hizlanan = 'k0.style.left=20+200*sik((t-1)/.8,0,1)**3+"px"';
    const ani = h('ani', hizlanan); assert.equal(ani.kod, 0, ani.c); assert.match(ani.c, /UYARI[\s\S]*#k0: 1\.\d\d–1\.80 sn ani duruyor/); assert.doesNotMatch(ani.c, /artçısız/, 'aynı duruş iki kez yazılmaz'); assert.match(ani.c, /BİLGİ[\s\S]*katı[\s\S]*#k0 1\.80 sn/);
    const mekanik = h('mekanik', hizlanan, '{sec:"#k0",tur:"mekanik"}'); assert.match(mekanik.c, /ani duruyor/); assert.doesNotMatch(mekanik.c, /katı/);
    const yavas = h('yavas', 'k0.style.left=hamle(t,20,220,1,.8,{e:egri.yavasla})+"px"'); assert.equal(yavas.kod, 0, yavas.c); assert.doesNotMatch(yavas.c, /ani duruyor|katı/);
    // Çarpınca ezilen öğe katı değildir: duruştan sonra tabana doğru genişleyip kısalır, hacmi korur.
    const ezilen = h('ezilen', hizlanan + ';const s=1+.3*Math.sin(Math.PI*sik((t-1.8)/.3,0,1));k0.style.transformOrigin="100% 50%";k0.style.transform=`scale(${1/s},${s})`'); assert.equal(ezilen.kod, 0, ezilen.c); assert.doesNotMatch(ezilen.c, /katı|hacmi/);
  });
  await adim('hareket: ikiz hareket', () => {
    const h = (ad, gecikme, hedef) => kos('hareket', sayfa(`h-ikiz-${ad}.html`, kutular(3) + kit(`window.ciz=t=>{k0.style.left=hamle(t,20,220,1,.8)+"px";k1.style.left=hamle(t,20,${hedef},${1 + gecikme},.8)+"px"}`), 'window.izle=[".k"]', 3));
    const ikiz = h('ikiz', 0, 140); assert.equal(ikiz.kod, 0, ikiz.c); assert.match(ikiz.c, /UYARI[\s\S]*1\.00 sn'de 2 öğe birlikte başlayıp birlikte duruyor \(\.k\[0\], \.k\[1\]; ikiz hareket\)/);
    assert.doesNotMatch(h('kademeli', .1, 140).c, /ikiz/, 'üç kare kademe yeter');
    assert.doesNotMatch(h('grup', 0, 220).c, /ikiz/, 'aynı yolu birlikte giden öğeler tek gruptur');
  });

  // --ornek oto: n. karenin (x, y) pikseli; 320x180.
  const piksel = (d, n, x, y) => { const p = ff('-i', d, '-vf', `select=eq(n\\,${n})`, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'); return [...p.subarray((y * 320 + x) * 3, (y * 320 + x) * 3 + 3)]; };
  const sureyle = (...a) => { const t = Date.now(), r = kos(...a); return {...r, sn: (Date.now() - t) / 1000}; };
  const kosu = sayfa('o-kosu.html', '<body style="background:#123"><div id="k" style="position:absolute;width:60px;height:60px;top:60px;background:#e84"></div>', 'window.ciz=t=>{k.style.left=20+Math.min(1,Math.max(0,t-1))*240+"px"}');
  await adim('--ornek oto: duran film, süre, bulanıklık', () => {
    const dur = sayfa('o-dur.html', '<body style="background:linear-gradient(90deg,#246,#fc3)">', 'window.ciz=t=>{}', 1);
    const [bir, oto] = [kos('video', dur, '--cikti', y('d1.mp4')), kos('video', dur, '--cikti', y('do.mp4'), '--ornek', 'oto')]; assert.equal(bir.kod, 0, bir.c); assert.equal(oto.kod, 0, oto.c);
    assert.equal(akis(y('do.mp4')), akis(y('d1.mp4')), 'duran filmde oto, --ornek 1 ile aynı akışı vermeli'); assert.match(oto.c, /30 alt kare/);
    const jpeg = kos('video', dur, '--cikti', y('dj.mp4'), '--ornek', 'oto', '--kare', 'jpeg'); assert.equal(jpeg.kod, 0, jpeg.c); assert.match(jpeg.c, /30 alt kare/);
    const sekiz = sureyle('video', kosu, '--cikti', y('k8.mp4'), '--isci', '2', '--ornek', '8'), o = sureyle('video', kosu, '--cikti', y('ko.mp4'), '--isci', '2', '--ornek', 'oto');
    assert.equal(sekiz.kod, 0, sekiz.c); assert.equal(o.kod, 0, o.c); console.log(`  sabit 8: ${sekiz.sn.toFixed(1)} sn · oto: ${o.sn.toFixed(1)} sn · ${o.c.match(/\d+ alt kare[^·\n]*/)?.[0]}`);
    const alt = +o.c.match(/(\d+) alt kare/)?.[1]; assert.ok(alt >= 300 && alt <= 360, `120 karenin 30'u hareketli: ~330 alt kare beklenir, ${alt} çıktı`);
    assert.ok(o.sn < sekiz.sn * .7, `oto ${o.sn} sn, sabit 8 ${sekiz.sn} sn: belirgin kısa değil`);
    // Hareketli karede oto, sabit 8 ile aynı bulanıklığı verir: kutunun izinin ortası, kenarı ve fon.
    for (const x of [100, 141, 143, 145, 205, 260]) { const [a, b] = [piksel(y('ko.mp4'), 45, x, 90), piksel(y('k8.mp4'), 45, x, 90)]; assert.ok(a.every((v, i) => Math.abs(v - b[i]) <= 3), `x=${x}: oto ${a}, sabit 8 ${b}`); }
    assert.equal(kos('video', kosu, '--cikti', y('x.mp4'), '--ornek', 'otomatik').kod, 1);
  });
  await adim('--ornek oto: kesmede sahneler karışmaz', () => {
    // Kesme 1.01 sn'de, kare ızgarasının dışında: 30. karenin (1.00 sn) örtücüsü kesmeyi aşar.
    const buyuk = sayfa('o-kes.html', '', 'window.ciz=t=>{document.body.style.background=t<1.01?"rgb(200,0,0)":"rgb(0,0,200)"}', 2);
    const s8 = kos('video', buyuk, '--cikti', y('c8.mp4'), '--ornek', '8'); assert.equal(s8.kod, 0, s8.c);
    const karisik = piksel(y('c8.mp4'), 30, 160, 90); assert.ok(karisik[0] > 60 && karisik[2] > 60, `sınama sayfası sabit 8'de karışmalıydı: ${karisik}`);
    const o = kos('video', buyuk, '--cikti', y('co.mp4'), '--ornek', 'oto'); assert.equal(o.kod, 0, o.c); assert.match(o.c, /1 kesme/);
    const [once, sonra] = [piksel(y('co.mp4'), 30, 160, 90), piksel(y('co.mp4'), 31, 160, 90)];
    assert.ok(once[0] > 180 && once[2] < 25, `30. kare yalnız ilk sahne olmalı: ${once}`); assert.ok(sonra[0] < 25 && sonra[2] > 180, `31. kare yalnız ikinci sahne olmalı: ${sonra}`);
    // Küçük değişiklikli kesme (fon aynı, kutu yer değiştirir) pikselden anlaşılmaz: bildirilirse karışmaz.
    const kucuk = bildirim => sayfa(`o-kucuk${bildirim.length}.html`, '<body style="background:#123"><div id="k" style="position:absolute;width:60px;height:60px;top:60px;background:#e84"></div>', bildirim + 'window.ciz=t=>{k.style.left=(t<1.01?20:220)+"px"}', 2);
    const b = kos('video', kucuk('window.FILM.kesmeler=[1.01];'), '--cikti', y('cb.mp4'), '--ornek', 'oto'); assert.equal(b.kod, 0, b.c);
    const [eski, yeni] = [piksel(y('cb.mp4'), 30, 50, 90), piksel(y('cb.mp4'), 30, 250, 90)];
    assert.ok(eski[0] > 215 && yeni[0] < 30, `bildirilen kesmede 30. karede kutu yalnız eski yerinde olmalı: ${eski} / ${yeni}`);
    const bol = kos('video', kucuk('window.FILM.bolumler=[{ad:"a",bas:0,son:1.01},{ad:"b",bas:1.01,son:2}];'), '--cikti', y('cs.mp4'), '--ornek', 'oto'); assert.equal(bol.kod, 0, bol.c);
    assert.ok(piksel(y('cs.mp4'), 30, 250, 90)[0] < 30, 'bölüm sınırı da kesme sayılmalı');
  });
  await adim('sabit --ornek: bildirilen kesmede sahneler karışmaz', () => {
    // Aynı sayfa, kesme bildirilmiş: sabit 8'de de 30. karenin örtücüsü 1.01 sn'deki kesmeyi aşmamalı; kesmesiz karelerin bulanıklığı değişmez.
    const kesik = (ad, bildirim) => { const d = y(`s-${ad}.mp4`), r = kos('video', sayfa(`s-${ad}.html`, '', bildirim + 'window.ciz=t=>{document.body.style.background=t<1.01?"rgb(200,0,0)":"rgb(0,0,200)"}', 2), '--cikti', d, '--ornek', '8'); assert.equal(r.kod, 0, r.c); return [piksel(d, 30, 160, 90), piksel(d, 31, 160, 90)]; };
    for (const [ad, bildirim] of [['kesme', 'window.FILM.kesmeler=[1.01];'], ['bolum', 'window.FILM.bolumler=[{ad:"a",bas:0,son:1.01},{ad:"b",bas:1.01,son:2}];']]) { const [once, sonra] = kesik(ad, bildirim);
      assert.ok(once[0] > 180 && once[2] < 25, `${ad}: 30. kare yalnız ilk sahne olmalı: ${once}`); assert.ok(sonra[0] < 25 && sonra[2] > 180, `${ad}: 31. kare yalnız ikinci sahne olmalı: ${sonra}`); }
    const kayan = d => kos('video', sayfa('s-kayan.html', '<body style="background:#123"><div id="k" style="position:absolute;width:60px;height:60px;top:60px;background:#e84"></div>', 'window.FILM.kesmeler=[.5];window.ciz=t=>{k.style.left=20+Math.min(1,Math.max(0,t-1))*240+"px"}'), '--cikti', d, '--isci', '2', '--ornek', '8');
    assert.equal(kayan(y('s-kayan.mp4')).kod, 0); for (const x of [100, 141, 143, 145, 205, 260]) assert.deepEqual(piksel(y('s-kayan.mp4'), 45, x, 90), piksel(y('k8.mp4'), 45, x, 90), `x=${x}: kesmeden uzak karede bulanıklık değişti`);
  });
  await adim('--ornek oto --surdur', async () => {
    const depo = y('oy.mp4.kareler'), p = spawn('node', [R, 'video', kosu, '--cikti', y('oy.mp4'), '--isci', '2', '--surdur', '--ornek', 'oto'], {detached: true, stdio: 'ignore', env: ortam});
    const bitti = new Promise(r => p.on('exit', r)), say = () => existsSync(depo) ? readdirSync(depo).filter(d => d.endsWith('.png')).length : 0;
    for (let i = 0; say() < 60 && p.exitCode === null && i < 600; i++) await new Promise(r => setTimeout(r, 20));
    const vardi = say(); assert.ok(vardi >= 60 && vardi < 330 && p.exitCode === null, `render yarıda kesilemedi (${vardi} kare)`); process.kill(-p.pid, 'SIGKILL'); await bitti;
    const s = kos('video', kosu, '--cikti', y('oy.mp4'), '--isci', '2', '--surdur', '--ornek', 'oto'); assert.equal(s.kod, 0, s.c);
    assert.ok(+s.c.match(/(\d+) kare önceki denemeden/)?.[1] >= 60, s.c); assert.equal(akis(y('oy.mp4')), akis(y('ko.mp4')), 'sürdürülen oto render baştan render ile aynı olmalı'); assert.ok(!existsSync(depo));
    assert.equal(kos('video', kosu, '--cikti', y('oy.mp4'), '--surdur', '--ornek', 'oto:4').kod, 0);
  });
  if (kalan.length) { console.log('kalan: ' + kalan.join(', ')); process.exitCode = 1; } else console.log('hepsi geçti');
} finally { rmSync(G, {recursive: true, force: true}); }
