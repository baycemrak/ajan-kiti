#!/usr/bin/env node
// Bir web sayfasını adım listesiyle kullanır, karelerini ve olaylarını kaydeder. Kaydı filmde f.kayit() oynatır.
// node ekran_kaydet.mjs adimlar.json cikti-klasoru [--gercek]
// adimlar.json: {"url": "http://localhost:3000", "en": 1280, "boy": 800, "olcek": 2, "adimlar": [
//   {"bekle": 1}, {"tikla": "#ara"}, {"yaz": "çay", "yer": "#ara"}, {"uzerine": ".kart"}, {"kaydir": 600, "sure": 1.2}, {"bas": "Enter"}, {"gorunene": ".sonuc"}]}
// Süre sanaldır: sayfa ne kadar yavaş olursa olsun kareler 30 fps düzgün çıkar. Video ve canlı akış sanal saate uymaz; öyle sayfada --gercek ver.
import {readFile, writeFile, mkdir, readdir} from 'node:fs/promises';
import path from 'node:path';
import {sekmeAc} from './tarayici.mjs';
const [girdi, cikti, bayrak] = process.argv.slice(2);
if (!girdi || !cikti || (bayrak && bayrak !== '--gercek')) { console.error('kullanım: ekran_kaydet.mjs adimlar.json cikti-klasoru [--gercek]'); process.exit(2); }
const P = JSON.parse(await readFile(girdi, 'utf8')), {en = 1280, boy = 800, olcek = 2} = P, FPS = 30, ms = 1000 / FPS, gercek = bayrak === '--gercek';
const TANINAN = ['bekle', 'tikla', 'yaz', 'uzerine', 'kaydir', 'bas', 'gorunene'];
for (const [i, a] of P.adimlar.entries()) if (!TANINAN.some(k => k in a)) { console.error(`adım ${i + 1} tanınmadı: ${JSON.stringify(a)}. Olanlar: ${TANINAN.join(', ')}`); process.exit(2); }
await mkdir(cikti, {recursive: true}); if ((await readdir(cikti)).length) { console.error('çıktı klasörü boş olmalı: ' + cikti); process.exit(1); }
const s = await sekmeAc({en, boy, olcek}), kareler = [], olaylar = []; let t = 0, onceki, kod = 0;
const olay = (tur, ek) => olaylar.push({t: +t.toFixed(3), tur, ...ek});
// Sayfanın saati bizde: Date, performance.now, zamanlayıcılar, rAF ve CSS/WAAPI animasyonları karede bir adım ilerler.
const SAAT = `(()=>{let su=0,no=1e6;const b0=Date.now(),D=Date,z=new Map(),r=new Map(),c=new WeakMap();
  window.Date=class extends D{constructor(...a){a.length?super(...a):super(b0+su)}static now(){return b0+su}};performance.now=()=>su;
  window.setTimeout=(f,g=0,...a)=>{z.set(++no,{f,a,n:su+Math.max(1,+g||0)});return no};window.setInterval=(f,g=0,...a)=>{const h=Math.max(4,+g||0);z.set(++no,{f,a,n:su+h,h});return no};
  window.clearTimeout=window.clearInterval=i=>{z.delete(i)};window.requestAnimationFrame=f=>{r.set(++no,f);return no};window.cancelAnimationFrame=i=>{r.delete(i)};
  const cagir=(f,a)=>{try{typeof f==='function'?f(...a):(0,eval)(f)}catch(h){reportError(h)}};
  window.__ilerlet=async ms=>{const son=su+ms;for(let k=0;k<5000;k++){let e;for(const [i,x] of z)if(x.n<=son&&(!e||x.n<e[1].n))e=[i,x];if(!e)break;const [i,x]=e;su=Math.max(su,x.n);x.h?x.n+=x.h:z.delete(i);cagir(x.f,x.a);await null}
    su=son;const l=[...r.values()];r.clear();for(const f of l)cagir(f,[su]);
    for(const an of document.getAnimations()){if(!c.has(an)){if(an.playState!=='running')continue;c.set(an,0);an.pause()}const e=c.get(an)+ms*an.playbackRate,u=an.effect?.getComputedTiming().endTime??0;c.set(an,e);if(e>=u){c.delete(an);an.finish()}else an.currentTime=e}}})()`;
if (!gercek) await s.cdp('Page.addScriptToEvaluateOnNewDocument', {source: SAAT});
const ilerlet = () => gercek ? new Promise(r => setTimeout(r, ms)) : s.js(`__ilerlet(${ms}).then(()=>1)`);
const basla = Date.now();
const kare = async () => { await ilerlet(); t = gercek ? (Date.now() - basla) / 1000 : t + 1 / FPS; const v = Buffer.from((await s.cdp('Page.captureScreenshot', {format: 'jpeg', quality: 90})).data, 'base64'); if (onceki?.equals(v)) return; onceki = v; const dosya = String(kareler.length).padStart(5, '0') + '.jpg'; await writeFile(path.join(cikti, dosya), v); kareler.push({t: +t.toFixed(3), dosya}); };
const sur = async sn => { for (let i = 0; i < Math.max(1, Math.round(sn * FPS)); i++) await kare(); };
const bul = async sec => { for (let i = 0; i < 300; i++) { const r = await s.js(`(()=>{const e=document.querySelector(${JSON.stringify(sec)});if(!e)return null;const b=e.getBoundingClientRect();return b.width?{x:b.left+b.width/2,y:b.top+b.height/2,ust:b.top,alt:b.bottom}:null})()`); if (r) return r; await kare(); } throw new Error('10 sn içinde görünmedi: ' + sec); };
const kaydir = async (dy, sure = 1) => { olay('kaydir', {dy}); const y0 = await s.js('scrollY'), n = Math.max(1, Math.round(sure * FPS)); for (let i = 1; i <= n; i++) { const k = i / n, e = k * k * (3 - 2 * k); await s.js(`scrollTo({top:${y0 + dy * e},behavior:'instant'})`); await kare(); } };
const git = async sec => { let b = await bul(sec); if (b.ust < 0 || b.alt > boy) { await kaydir((b.ust + b.alt) / 2 - boy / 2, .8); b = await bul(sec); } await sur(.45); olay('git', {x: b.x, y: b.y}); await s.cdp('Input.dispatchMouseEvent', {type: 'mouseMoved', x: b.x, y: b.y}); await sur(.15); return b; };
const tikla = async sec => { const {x, y} = await git(sec); olay('tik', {x, y}); for (const type of ['mousePressed', 'mouseReleased']) await s.cdp('Input.dispatchMouseEvent', {type, x, y, button: 'left', clickCount: 1}); await sur(.35); };
try {
  await s.cdp('Page.navigate', {url: new URL(P.url).href});
  for (let i = 0; !(await s.js("document.readyState==='complete'&&location.href!=='about:blank'")); i++) { if (i > 300) throw new Error('sayfa 30 sn içinde yüklenmedi'); await new Promise(r => setTimeout(r, 100)); }
  await s.js('document.fonts.ready.then(()=>1)'); olay('git', {x: en * .5, y: boy * .6}); await kare();
  for (const a of P.adimlar) {
    if ('bekle' in a) await sur(a.bekle); else if ('tikla' in a) await tikla(a.tikla); else if ('uzerine' in a) { await git(a.uzerine); await sur(.4); } else if ('kaydir' in a) await kaydir(a.kaydir, a.sure);
    else if ('gorunene' in a) await bul(a.gorunene);
    else if ('yaz' in a) { if (a.yer) await tikla(a.yer); for (const {segment} of new Intl.Segmenter('tr').segment(a.yaz)) { olay('tus'); await s.cdp('Input.insertText', {text: segment}); await sur(.07); } await sur(.25); }
    else if ('bas' in a) { olay('tus'); const K = {Enter: 13, Tab: 9, Escape: 27, ArrowDown: 40, ArrowUp: 38}[a.bas]; if (!K) throw new Error('tuş tanınmadı: ' + a.bas); for (const type of ['keyDown', 'keyUp']) await s.cdp('Input.dispatchKeyEvent', {type, key: a.bas, code: a.bas, windowsVirtualKeyCode: K, ...(a.bas === 'Enter' && type === 'keyDown' ? {text: '\r'} : {})}); await sur(.4); }
  }
  await writeFile(path.join(cikti, 'kayit.json'), JSON.stringify({en, boy, olcek, sure: +t.toFixed(3), kareler, olaylar}, null, 1));
  console.log(`${cikti}: ${t.toFixed(1)} sn, ${kareler.length} farklı kare, ${olaylar.filter(o => o.tur === 'tik').length} tıklama`);
  if (s.hatalar.length) console.log('sayfa hatası: ' + s.hatalar[0]);
} catch (h) { console.error('HATA: ' + h.message); kod = 1; }
await s.kapat(); process.exit(kod);
