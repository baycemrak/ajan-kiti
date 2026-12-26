#!/usr/bin/env node
// Kullanıcı filmi izler, istediği anda durur, kareye tıklayıp not bırakır. Notlar saniyesi ve yeriyle dosyaya yazılır.
// node oynatici.mjs film.html|film.mp4 [--notlar notlar.json] [--three klasör] [--acma evet]
import {readFile, writeFile} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {spawn} from 'node:child_process';
import path from 'node:path';
import {sunucuAc, threeBul} from './tarayici.mjs';
const [film, ...k] = process.argv.slice(2), sec = {}; for (let i = 0; i < k.length; i += 2) sec[k[i].replace(/^--/, '')] = k[i + 1];
if (!film || !existsSync(film)) { console.error('kullanım: oynatici.mjs film.html|film.mp4 [--notlar notlar.json] [--three klasör]'); process.exit(2); }
const kok = path.dirname(path.resolve(film)), ad = path.basename(film), yol = path.resolve(sec.notlar ?? path.join(kok, path.parse(ad).name + '.notlar.json')), html = /\.html?$/.test(ad);
const oku = async () => existsSync(yol) ? JSON.parse(await readFile(yol, 'utf8')) : [];
const SAYFA = `<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${ad.replace(/[<&]/g, '')} · izle ve not al</title><style>
*{box-sizing:border-box}body{margin:0;height:100vh;display:grid;grid-template-columns:1fr minmax(280px,360px);font:16px/1.45 system-ui;background:#17181a;color:#f2f1ee}
#sol{display:grid;grid-template-rows:1fr auto;min-width:0;min-height:0}#p{position:relative;overflow:hidden;cursor:crosshair}#k{position:absolute;transform-origin:0 0;border:0;pointer-events:none;background:#000}
#i{position:absolute;width:22px;height:22px;margin:-11px;border:3px solid #ffc83d;border-radius:50%;box-shadow:0 0 0 2px #000;pointer-events:none}
#a{display:flex;gap:12px;align-items:center;padding:12px 16px}#a input{flex:1;accent-color:#ffc83d}button{font:inherit;font-weight:600;padding:8px 16px;border:0;border-radius:8px;background:#ffc83d;color:#17181a;cursor:pointer}button.s{background:none;color:#c9c6bf;padding:4px 8px;font-weight:400;text-decoration:underline}
:focus-visible{outline:3px solid #7cc4ff;outline-offset:2px}aside{background:#212326;padding:18px;overflow:auto}h1{font-size:18px;margin:0 0 10px}textarea{width:100%;height:84px;font:inherit;padding:10px;border-radius:8px;border:1px solid #55585e;background:#17181a;color:inherit;resize:vertical}
ol{list-style:none;padding:0;margin:18px 0}li{border-top:1px solid #3a3d42;padding:10px 0;overflow-wrap:anywhere}li b{color:#ffc83d;cursor:pointer;font-variant-numeric:tabular-nums}
@media(max-width:760px){body{grid-template-columns:1fr;grid-template-rows:62vh 1fr}}</style>
<div id="sol"><div id="p">${html ? '<iframe id="k" title="film"></iframe>' : '<video id="k" playsinline></video>'}<div id="i" hidden></div></div><div id="a"><button id="o">Oynat</button><input id="c" type="range" min="0" step="0.01" value="0" aria-label="Filmin anı"><span id="z">0,0</span></div></div>
<aside><h1>Not bırak</h1><p>Filmi durdur, kareye tıklayıp yeri işaretle, yaz.</p><textarea id="m" aria-label="Notun"></textarea><button id="e">Notu ekle</button><p id="d" role="status"></p><ol id="l"></ol></aside>
<script type="module">
const $=i=>document.getElementById(i),k=$('k'),HTML=${html};let F,t=0,oy=false,yer=null,son,ctx,kay,buf;
const yaz=()=>{$('c').value=t;$('z').textContent=t.toFixed(1).replace('.',',')+' / '+F.sure.toFixed(1).replace('.',',')+' sn'};
const olc=()=>{const s=Math.min($('p').clientWidth/F.en,$('p').clientHeight/F.boy);k.style.width=F.en+'px';k.style.height=F.boy+'px';k.style.transform='translate('+($('p').clientWidth-F.en*s)/2+'px,'+($('p').clientHeight-F.boy*s)/2+'px) scale('+s+')';F.s=s;isaret()};
const isaret=()=>{const i=$('i');i.hidden=!yer;if(yer){const r=k.getBoundingClientRect(),p=$('p').getBoundingClientRect();i.style.left=r.left-p.left+yer[0]*r.width+'px';i.style.top=r.top-p.top+yer[1]*r.height+'px'}};
const git=async x=>{t=Math.max(0,Math.min(F.sure,x));if(HTML)await k.contentWindow.ciz(Math.min(t,F.sure-.001));else k.currentTime=t;yaz()};
const dur=()=>{oy=false;$('o').textContent='Oynat';if(HTML){kay?.stop();kay=null}else k.pause()};
const oyna=async()=>{if(t>=F.sure-.05)await git(0);yer=null;isaret();oy=true;$('o').textContent='Durdur';if(HTML){if(k.contentWindow.ses){ctx??=new AudioContext();if(!buf){const o=new OfflineAudioContext(2,Math.ceil(F.sure*48000),48000);await k.contentWindow.ses(o);buf=await o.startRendering()}kay=ctx.createBufferSource();kay.buffer=buf;kay.connect(ctx.destination);kay.start(0,t)}}else k.play();son=performance.now();requestAnimationFrame(don)};
const don=async n=>{if(!oy)return;if(HTML)await git(t+(n-son)/1000);else{t=k.currentTime;yaz()}son=n;t>=F.sure-.02?dur():requestAnimationFrame(don)};
const liste=async()=>{const n=await(await fetch('/__notlar')).json();$('l').replaceChildren(...n.map(x=>{const l=document.createElement('li'),b=document.createElement('b'),s=document.createElement('button');b.textContent=x.t.toFixed(1).replace('.',',')+' sn';b.tabIndex=0;b.setAttribute('role','button');const g=()=>{dur();yer=x.yer;git(x.t).then(isaret)};b.onclick=g;b.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();g()}};s.className='s';s.textContent='Sil';s.onclick=()=>yolla({sil:x.no});l.append(b,' '+x.metin+' ',s);return l}))};
const yolla=async v=>{const r=await fetch('/__notlar',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(v)});$('d').textContent=r.ok?(v.sil?'Not silindi.':'Not kaydedildi.'):'Kaydedilemedi: '+await r.text();if(r.ok)await liste();return r.ok};
$('o').onclick=()=>oy?dur():oyna();$('c').oninput=e=>{dur();yer=null;isaret();git(+e.target.value)};$('p').onclick=e=>{dur();const r=k.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;if(x>=0&&x<=1&&y>=0&&y<=1){yer=[+x.toFixed(3),+y.toFixed(3)];isaret();$('m').focus()}};
$('e').onclick=async()=>{const m=$('m').value.trim();if(!m){$('d').textContent='Önce notunu yaz.';return}if(await yolla({t:+t.toFixed(2),yer,metin:m})){$('m').value='';yer=null;isaret()}};
document.onkeydown=e=>{if(['TEXTAREA','BUTTON'].includes(e.target.tagName))return;if(e.key===' '){e.preventDefault();$('o').click()}if(e.target.id!=='c'&&e.key==='ArrowRight'){dur();git(t+1/30)}if(e.target.id!=='c'&&e.key==='ArrowLeft'){dur();git(t-1/30)}};
if(HTML){k.src='/'+encodeURIComponent(${JSON.stringify(ad)});await new Promise(r=>k.onload=r);for(let i=0;!(k.contentWindow.FILM&&k.contentWindow.ciz);i++){if(i>100)throw new Error('film açılmadı');await new Promise(r=>setTimeout(r,100))}await k.contentWindow.hazir;const f=k.contentWindow.FILM;F={en:f.en,boy:f.boy,sure:f.sure}}else{const r=new Promise(r=>k.onloadedmetadata=r);k.src='/__film';await r;F={en:k.videoWidth,boy:k.videoHeight,sure:k.duration}}
$('c').max=F.sure;olc();onresize=olc;await git(0);await liste();
</script></html>`;
let kapi, sira = Promise.resolve();
const s = await sunucuAc(kok, threeBul(sec.three, kok), async (ist, yan, u) => {
  if (ist.headers.host !== kapi) { yan.writeHead(403).end(); return true; }
  if (u.pathname === '/') { yan.writeHead(200, {'content-type': 'text/html; charset=utf-8'}).end(SAYFA); return true; }
  if (u.pathname === '/__film') { const v = await readFile(path.join(kok, ad)), m = /bytes=(\d+)-(\d*)/.exec(ist.headers.range ?? ''); const b = m ? +m[1] : 0, e = m && m[2] ? Math.min(+m[2], v.length - 1) : v.length - 1; yan.writeHead(m ? 206 : 200, {'content-type': 'video/mp4', 'accept-ranges': 'bytes', 'content-length': e - b + 1, ...(m ? {'content-range': `bytes ${b}-${e}/${v.length}`} : {})}).end(v.subarray(b, e + 1)); return true; }
  if (u.pathname !== '/__notlar') return false;
  const cevap = (kod, v) => yan.writeHead(kod, {'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store'}).end(typeof v === 'string' ? v : JSON.stringify(v));
  if (ist.method === 'GET') { cevap(200, await oku()); return true; }
  if (ist.method !== 'POST' || ist.headers['content-type'] !== 'application/json') { cevap(415, 'JSON bekleniyor'); return true; }
  let g = ''; for await (const p of ist) { g += p; if (g.length > 20000) { cevap(413, 'not çok uzun'); return true; } }
  await (sira = sira.then(async () => { try { const v = JSON.parse(g); let l = await oku(); if (v.sil) l = l.filter(x => x.no !== v.sil); else { if (!(v.t >= 0) || typeof v.metin !== 'string' || !v.metin.trim()) return cevap(400, 'eksik not'); l.push({no: Math.max(0, ...l.map(x => x.no)) + 1, t: v.t, yer: Array.isArray(v.yer) ? v.yer.slice(0, 2).map(Number) : null, metin: v.metin.trim()}); l.sort((a, b) => a.t - b.t); } await writeFile(yol, JSON.stringify(l, null, 1)); cevap(200, l); } catch (h) { cevap(400, h.message); } }));
  return true;
});
kapi = new URL(s.adres).host; console.log(`${s.adres}\nnotlar: ${yol}\nkapatmak için Ctrl+C`);
if (!sec.acma && process.platform === 'darwin') spawn('open', [s.adres]);
