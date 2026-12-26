#!/usr/bin/env node
// Film sayfasını denetler, panosunu çıkarır ya da MP4'e çevirir.
// node render.mjs kontrol|pano|video|okunur|olaylar|isik|hareket film.html [--cikti yol] [--fps 30] [--olcek 1] [--ornek 1|oto|oto:8] [--isci 4]
//   [--bicim dikey|yatay|kare] [--dil tr] [--bas sn --son sn] [--an 1.2,3.5] [--kare jpeg] [--three klasör] [--surdur] [--gpu]
// node render.mjs sesle film.mp4 ses.wav --cikti yeni.mp4
import {spawn, spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {inflateSync} from 'node:zlib';
import {writeFile, readFile, rename, mkdir, mkdtemp, rm} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {cpus, tmpdir} from 'node:os';
import path from 'node:path';
import {sunucuAc, filmAc, threeBul} from './tarayici.mjs';

// `hareket` ve `--ornek oto` eşikleri. Benim seçimim: sentetik sayfalarla sınandı, gerçek filmde ayarlanmadı. Uzunluklar kısa kenarın oranıdır.
const ESIK = {
  kipir: .0005,                      // bir karede bundan az yer değiştirme durmak sayılır
  bosluk: 2,                         // bu kadar karelik duraklama parçayı bölmez (ikişerli, üçerli çizim)
  sabitSure: .3, sabitOynama: .1,    // bu saniyeden uzun parçada hız oynaması (ölçün sapma / ortalama) bunun altındaysa sabit hız
  isinKare: 3, isinYol: .15,         // en çok bu kadar karede biten, bundan uzun yer değiştirme ışınlanmadır
  buyukYol: .25, hizli: 1, pay: .02, // hazırlık ve artçı aranan hareket: yolu, tepe hızı (kısa kenar/sn); geri çekilme ve aşmanın yola oranı
  birlikte: 3,                       // aynı karede başlayan öğe sayısı
  olu: 1.5,                          // sn: hiçbir öğenin kıpırdamadığı en uzun süre
  sesKare: 2,                        // ses olayıyla hareket olayı arasındaki en çok kare
  sinir: .2,                         // sn: bölüm sınırının iki yanında bakılan süre
  kucukYol: .005,                    // toplam yolu bundan kısa parça sayılmaz (yay kuyruğu, titreme)
  yayPay: .02,                       // yay: buyukYol'dan uzun yolda merkezin kirişten en büyük sapması yolun bu oranının altındaysa yol dümdüzdür
  ezOran: .05, ezAlan: .15,          // ezme–esneme: bir eksen bu oranda uzarken öbürü bu oranda kısalıyorsa ölçülür; alan (en × boy) bundan çok oynarsa hacim korunmuyordur
  aniHiz: .5, aniPay: .5,            // ani duruş: son karedeki hız (kısa kenar/sn) ve o hızın parçanın tepe hızına oranı bunları geçerse öğe yavaşlamadan durmuştur
  ikiz: 2, ikizKare: 2,              // ikiz hareket: en az bu kadar öğe, başlangıçları ve bitişleri en çok bu kadar kare arayla
  otoEn: 64, otoCok: 48,             // oto: küçültülmüş kare genişliği; en çok değişen hücre (0–255) bu değerde en çok alt kareyi alır
  kesmeOrt: 20, kesmeKat: 3,         // oto: ortalama fark bunu ve iki komşu karenin farkının bu katını geçerse sahne değişimidir
};
const [komut, film, ...kalan] = process.argv.slice(2), sec = {};
const TANINAN = ['cikti', 'fps', 'olcek', 'ornek', 'isci', 'bicim', 'dil', 'bas', 'son', 'an', 'kare', 'three'], BAYRAK = ['surdur', 'gpu'];
for (let i = 0; i < kalan.length; i++) {
  const ad = kalan[i].replace(/^--/, ''); if (BAYRAK.includes(ad)) { sec[ad] = true; continue; }
  if (komut === 'sesle' && ad === kalan[i] && !sec.ses) { sec.ses = ad; continue; }
  if (!TANINAN.includes(ad) || kalan[i + 1] === undefined) { console.error('bilinmeyen ya da değersiz seçenek: ' + kalan[i]); process.exit(2); }
  sec[ad] = kalan[++i];
}
if (!['kontrol', 'pano', 'video', 'okunur', 'olaylar', 'isik', 'hareket', 'sesle'].includes(komut) || !film || !existsSync(film)) { console.error('kullanım: render.mjs kontrol|pano|video|okunur|olaylar|isik|hareket film.html [seçenekler] · render.mjs sesle film.mp4 ses.wav --cikti yeni.mp4'); process.exit(2); }
if (komut === 'sesle') {
  // Görüntü yeniden kodlanmaz; ses olduğu gibi AAC'ye çevrilir (düzey ayarı yok, miks senindir).
  const {ses, cikti} = sec; if (!ses || !existsSync(ses) || !cikti || path.resolve(cikti) === path.resolve(film)) { console.error('kullanım: render.mjs sesle film.mp4 ses.wav --cikti yeni.mp4 (çıktı kaynaktan ayrı dosya olmalı)'); process.exit(2); }
  const kos = (p, a) => { const r = spawnSync(p, ['-v', 'error', ...a], {encoding: 'utf8'}); if (r.status) { console.error('HATA: ' + (r.stderr.trim() || p + ' çalışmadı')); process.exit(1); } return r.stdout.trim(); };
  const akis = d => kos('ffmpeg', ['-i', d, '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-']), sure = d => +kos('ffprobe', ['-show_entries', 'format=duration', '-of', 'csv=p=0', d]);
  const boy = sure(film), fark = sure(ses) - boy;
  kos('ffmpeg', ['-y', '-i', film, '-i', ses, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', `atrim=end=${boy},apad=whole_dur=${boy}`, '-ar', '48000', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', cikti]);
  const [once, sonra] = [akis(film), akis(cikti)];
  if (once !== sonra) { await rm(cikti, {force: true}); console.error(`HATA: video akışı değişti (${once} → ${sonra}); çıktı silindi`); process.exit(1); }
  console.log(`${cikti} · video akışı aynı (${once})` + (fark > .05 ? ` · ses ${fark.toFixed(2)} sn uzun, sonu kesildi` : fark < -.05 ? ` · ses ${(-fark).toFixed(2)} sn kısa, sonu sessiz` : '')); process.exit(0);
}
const sayi = (ad, v) => { const n = Number(sec[ad] ?? v); if (!(n >= 0)) throw new Error(`--${ad} sayı olmalı`); return n; };
const kok = path.dirname(path.resolve(film)), dosya = path.basename(film), acik = [];
const sunucu = await sunucuAc(kok, threeBul(sec.three, kok));
const ac = async () => { const f = await filmAc(sunucu.adres, dosya, {olcek: sayi('olcek', 1), bicim: sec.bicim, dil: sec.dil, gpu: sec.gpu}); acik.push(f); return f; };
const gecici = await mkdtemp(path.join(tmpdir(), 'film-render-'));
const kapat = async kod => { await Promise.all(acik.map(f => f.kapat())); sunucu.kapat(); await rm(gecici, {recursive: true, force: true}); process.exit(kod); };

const ffmpeg = arg => {
  const p = spawn('ffmpeg', ['-v', 'error', '-y', ...arg], {stdio: ['pipe', 'inherit', 'inherit']}); let oldu;
  p.stdin.on('error', () => {});
  const son = new Promise((r, j) => { p.on('error', j); p.on('exit', k => k ? j(oldu = new Error('ffmpeg çıkış kodu ' + k)) : r()); }); son.catch(() => {});
  return {yaz: b => oldu ? Promise.reject(oldu) : new Promise(r => p.stdin.write(b, r)), bitir: () => { p.stdin.end(); return son; }};
};
/** Sesi sayfada çevrimdışı işler, 16 bit stereo WAV döndürür. */
const sesAl = async f => Buffer.from(await f.js(`(async()=>{
  const c=new OfflineAudioContext(2,Math.ceil(FILM.sure*48000),48000); await ses(c);
  const b=await c.startRendering(),L=b.getChannelData(0),R=b.getChannelData(1),v=new DataView(new ArrayBuffer(44+L.length*4));
  const y=(o,s)=>[...s].forEach((k,i)=>v.setUint8(o+i,k.charCodeAt(0)));
  y(0,'RIFF');v.setUint32(4,36+L.length*4,true);y(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,2,true);
  v.setUint32(24,48000,true);v.setUint32(28,192000,true);v.setUint16(32,4,true);v.setUint16(34,16,true);y(36,'data');v.setUint32(40,L.length*4,true);
  let tepe=0; for(let i=0;i<L.length;i++)tepe=Math.max(tepe,Math.abs(L[i]),Math.abs(R[i]));
  const g=tepe>0.98?0.98/tepe:1; for(let i=0;i<L.length;i++){v.setInt16(44+i*4,L[i]*g*32767,true);v.setInt16(46+i*4,R[i]*g*32767,true);}
  let s='';const u=new Uint8Array(v.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)})()`), 'base64');

/** Yazıları filmin her çeyrek saniyesinde okur: boy, karşıtlık, ekranda kalma süresi, güvenli alan.
 *  Boy, yazının göründüğü örneklerin ortancasıdır: giriş, çıkış ve taşıma sırasındaki geçici ölçek sayılmaz, çoğu zaman küçük duran yazı kalır. */
async function okunur(f) {
  const {en, boy, sure} = f.F, kisa = Math.min(en, boy), adim = .25, gor = new Map(), dikey = boy > en;
  for (let t = adim / 2; t < sure; t += adim) {
    const resim = (await f.kare(t)).toString('base64');
    const bulunan = await f.js(`(async()=>{
      const g=await createImageBitmap(await (await fetch('data:image/png;base64,${resim}')).blob()),c=new OffscreenCanvas(g.width,g.height),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(g,0,0);
      const k=g.width/${en},isik=(r,g,b)=>{const f=v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4;return .2126*f(r)+.7152*f(g)+.0722*f(b)},c2=[];
      const gez=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),grup=new Map();
      while(gez.nextNode()){const m=gez.currentNode;if(!m.data.trim()||m.parentElement.closest('script,style,[data-sus],[aria-hidden=true]'))continue;const a=m.parentElement.closest('[data-parca]')?.parentElement.closest('[data-bolundu]')??m.parentElement;if(!grup.has(a))grup.set(a,[]);grup.get(a).push(m)}
      for(const [e,ms] of grup){let o=1,p=e;while(p&&p!==document.documentElement){const s=getComputedStyle(p);o*=+s.opacity;if(s.visibility==='hidden'||s.display==='none')o=0;p=p.parentElement}if(o<.6)continue;
        const r=document.createRange();r.setStartBefore(ms[0]);r.setEndAfter(ms.at(-1));const b=r.getBoundingClientRect();
        const X=Math.max(0,b.left),Y=Math.max(0,b.top),W=Math.min(${en},b.right)-X,H=Math.min(${boy},b.bottom)-Y;if(W<4||H<4||W*H<.5*b.width*b.height)continue;
        const d=x.getImageData(X*k,Y*k,Math.max(1,W*k),Math.max(1,H*k)).data,l=[];for(let i=0;i<d.length;i+=4*Math.max(1,d.length/4/20000|0))l.push(isik(d[i],d[i+1],d[i+2]));l.sort((a,b)=>a-b);
        const alt=l[l.length*.03|0],ust=l[l.length*.97|0],olc=b.width/(e.offsetWidth||b.width)||1;
        c2.push({no:e.__no??=(window.__no=(window.__no??0)+1),m:e.textContent.trim().replace(/\\s+/g,' '),px:parseFloat(getComputedStyle(ms[0].parentElement).fontSize)*(e.offsetWidth?e.getBoundingClientRect().width/e.offsetWidth:1),k:(ust+.05)/(alt+.05),b:[b.left,b.top,b.right,b.bottom]})}
      return c2})()`);
    for (const y of bulunan) { const k = gor.get(y.no) ?? {ilk: t, n: 0, pxler: [], k: 0, kenar: 0}; k.n++; k.m = y.m; k.pxler.push(y.px); k.k = Math.max(k.k, y.k);
      k.kenar += dikey && (y.b[3] > boy * .82 || y.b[1] < boy * .06 || y.b[2] > en * .97 || y.b[0] < en * .03) ? 1 : 0; gor.set(y.no, k); }
  }
  const sorun = [];
  for (const k of gor.values()) {
    const m = k.m, px = k.pxler.sort((a, b) => a - b)[k.pxler.length >> 1], kelime = m.split(' ').length, gerek = .35 + kelime / 3.5, var_ = k.n * adim, ad = `"${m.length > 38 ? m.slice(0, 37) + '…' : m}" (${k.ilk.toFixed(1)} sn)`;
    if (px < kisa * .028) sorun.push(`${ad}: yazı küçük, ${px.toFixed(0)} px; telefonda en az ${(kisa * .028).toFixed(0)} px`);
    if (k.k < 3) sorun.push(`${ad}: karşıtlık ${k.k.toFixed(1)}, en az 3 olmalı`);
    if (var_ + adim < gerek) sorun.push(`${ad}: ekranda ${var_.toFixed(1)} sn, okumak ${gerek.toFixed(1)} sn ister`);
    if (k.kenar > k.n / 2) sorun.push(`${ad}: dikey uygulamalarda düğmelerin altında ya da kenarda kalıyor`);
  }
  console.log(`${gor.size} yazı okundu`); return sorun;
}

/** window.kadrajda = [{sec, bas, son, tam}]: bildirilen öğe her karede kadrajda mı; bulanıklık kapalıyken kareden kareye atlıyor mu. Görünmeyen öğe ölçülmez. */
async function kadraj(f, fps, hiz) {
  const {en, boy, sure} = f.F, B = await f.js('window.kadrajda ?? null'), sorun = [], uyari = []; if (!B) return {sorun, uyari};
  if (!Array.isArray(B) || B.some(b => typeof b?.sec !== 'string')) return {sorun: ['window.kadrajda [{sec, bas, son, tam}] dizisi olmalı'], uyari};
  const n = Math.round(sure * fps), kutu = [], esik = 80 * Math.min(en, boy) / 1080, sn = i => (i / fps).toFixed(2);
  for (let a = 0; a < n; a += 60) kutu.push(...await f.js(`(async()=>{const c=[];for(let i=${a};i<${Math.min(n, a + 60)};i++){await ciz(i/${fps});c.push(window.kadrajda.map(b=>{const e=document.querySelector(b.sec);if(!e)return null;
    let o=1;for(let p=e;p&&p!==document.documentElement;p=p.parentElement){const s=getComputedStyle(p);o*=+s.opacity;if(s.visibility==='hidden'||s.display==='none')o=0}
    const r=e.getBoundingClientRect();return o<.05||!r.width||!r.height?0:[r.left,r.top,r.right,r.bottom]}))}return c})()`));
  B.forEach((b, k) => {
    const bas = b.bas ?? 0, son = b.son ?? sure, dis = [], atla = [];
    for (let i = 0; i < n; i++) {
      const v = kutu[i][k], t = i / fps, o = i && kutu[i - 1][k];
      if (v === null) { if (t >= bas && t <= son) { sorun.push(`${b.sec}: sayfada bulunamadı (${sn(i)} sn)`); return; } continue; }
      if (!v) continue;
      if (t >= bas && t <= son && (b.tam ? v[0] < -.5 || v[1] < -.5 || v[2] > en + .5 || v[3] > boy + .5 : v[2] <= 0 || v[3] <= 0 || v[0] >= en || v[1] >= boy)) dis.push(i);
      if (hiz && o) { const d = Math.hypot((v[0] + v[2] - o[0] - o[2]) / 2, (v[1] + v[3] - o[1] - o[3]) / 2); if (d > esik) atla.push(`${sn(i)} sn'de ${d.toFixed(0)} px`); }
    }
    const aralik = []; for (const i of dis) aralik.at(-1)?.[1] === i - 1 ? aralik.at(-1)[1] = i : aralik.push([i, i]);
    if (dis.length) sorun.push(`${b.sec}: ${aralik.map(([a, c]) => a === c ? sn(a) : `${sn(a)}–${sn(c)}`).join(', ')} sn kadrajın dışında${b.tam ? ' ya da kenardan taşıyor' : ''}`);
    if (atla.length) uyari.push(`${b.sec}: ${atla.slice(0, 5).join(', ')}${atla.length > 5 ? ` ve ${atla.length - 5} an daha` : ''} atlıyor (bir karede en çok ${esik.toFixed(0)} px); bulanıklık yoksa takılma gibi görünür`);
  });
  return {sorun, uyari};
}

/** PNG kareyi (8 bit RGB ya da RGBA, geçmesiz) çözer, alan ortalamasıyla en çok W piksel genişliğinde gri haritaya indirir. Chrome'un hızlı PNG'si yalnız "üst" süzgecini kullanır (1080p: ~20 ms). */
function pngGri(b, W) {
  const en = b.readUInt32BE(16), boy = b.readUInt32BE(20), kanal = {2: 3, 6: 4}[b[25]], veri = []; W = Math.min(W, en);
  if (b[24] !== 8 || !kanal || b[28]) throw new Error(`kare çözülemedi (PNG renk türü ${b[25]}, derinlik ${b[24]})`);
  for (let o = 8; o < b.length; o += 12 + b.readUInt32BE(o)) if (b.toString('latin1', o + 4, o + 8) === 'IDAT') veri.push(b.subarray(o + 8, o + 8 + b.readUInt32BE(o)));
  const d = inflateSync(Buffer.concat(veri)), sat = en * kanal, H = Math.max(1, Math.round(boy * W / en)), top = new Float64Array(W * H), say = new Uint32Array(W * H), sx = Int32Array.from({length: en}, (_, x) => Math.floor(x * W / en)), m = Math.abs;
  for (let y = 0; y < boy; y++) {
    const s = y * (sat + 1) + 1, tur = d[s - 1], r = Math.floor(y * H / boy) * W;
    if (tur === 2) { if (y) for (let i = s; i < s + sat; i++) d[i] += d[i - sat - 1]; }
    else if (tur) for (let x = 0, i = s; x < sat; x++, i++) { const a = x >= kanal ? d[i - kanal] : 0, u = y ? d[i - sat - 1] : 0, c = y && x >= kanal ? d[i - sat - 1 - kanal] : 0, q = a + u - c;
      d[i] += tur === 1 ? a : tur === 3 ? a + u >> 1 : m(q - a) <= m(q - u) && m(q - a) <= m(q - c) ? a : m(q - u) <= m(q - c) ? u : c; }
    for (let x = 0, i = s; x < en; x++, i += kanal) { top[r + sx[x]] += d[i] * 54 + d[i + 1] * 183 + d[i + 2] * 19; say[r + sx[x]]++; }
  }
  return Buffer.from(Array.from(top, (v, i) => v / say[i] >> 8));
}

/** Bildirilen kesmeler: FILM.bolumler = [{ad, bas, son}] sınırları ve FILM.kesmeler = [sn]. */
async function kesmeOku(f) {
  const {bolumler = [], kesmeler = [], olaylar = []} = await f.js('({bolumler:FILM.bolumler,kesmeler:FILM.kesmeler,olaylar:FILM.olaylar})');
  if (!Array.isArray(bolumler) || bolumler.some(b => !(b?.bas >= 0 && b.son > b.bas))) throw new Error('FILM.bolumler [{ad, bas, son}] dizisi olmalı (saniye, son > bas)');
  if (!Array.isArray(kesmeler) || kesmeler.some(s => !(s >= 0))) throw new Error('FILM.kesmeler saniye dizisi olmalı');
  return {bolumler: bolumler.toSorted((a, b) => a.bas - b.bas), olaylar, kes: [...bolumler.flatMap(b => [b.bas, b.son]), ...kesmeler].filter(s => s > 0 && s < f.F.sure)};
}

/** window.izle = ['#logo', {sec: '.kart', tur: 'canli'}] (yoksa kadrajda'nın girdileri): her öğenin her karedeki [merkez x, y, en, boy, opaklık, öz en, öz boy, kendi imzası] değeri; görünmeyen ya da kadraj dışındaki 0.
 *  Kendi imzası öğenin kendi yerleşimi ve dönüşümüdür (atalarınki girmez): parça boyunca değişmiyorsa öğeyi kamera ya da kapsayıcı oynatıyordur.
 *  Öz en ve boy öğenin kendi eksenlerindeki ölçüsüdür (yerleşim ölçüsü × birikmiş `transform` ölçeği): dönünce değişmez. tur: 'canli' (yay aranır) ya da 'mekanik' (yay ve katılık aranmaz). */
async function izleOku(f, fps) {
  const {en, boy, sure} = f.F, n = Math.round(sure * fps);
  const adlar = await f.js(`(async()=>{await ciz(0);const h=window.izle??window.kadrajda,s=Array.isArray(h)&&h.map(x=>typeof x==='string'?{sec:x}:x);if(!s||!s.length||s.some(x=>typeof x?.sec!=='string'))return"window.izle = ['#logo', {sec: '.kart', tur: 'canli'}] dizisi olmalı (yoksa window.kadrajda okunur)";
    if(s.some(x=>![undefined,'canli','mekanik'].includes(x.tur)))return"izle: tur 'canli' ya da 'mekanik' olmalı";
    window.__izle=[];const ad=[];for(const {sec:x,tur} of s){const e=[...document.querySelectorAll(x)];if(!e.length)return'izle: '+x+' sayfada yok';e.forEach((o,i)=>{window.__izle.push(o);ad.push([e.length>1?x+'['+i+']':x,tur])})}return ad})()`); if (typeof adlar === 'string') throw new Error(adlar);
  const iz = adlar.map(() => []);
  for (let a = 0; a < n; a += 60) (await f.js(`(async()=>{const c=[];for(let i=${a};i<${Math.min(n, a + 60)};i++){await ciz(i/${fps});c.push(window.__izle.map(e=>{
    let o=1,m=new DOMMatrix();for(let p=e;p&&p!==document.documentElement;p=p.parentElement){const s=getComputedStyle(p);o*=+s.opacity;if(s.visibility==='hidden'||s.display==='none')o=0;if(s.transform!=='none')m=new DOMMatrix(s.transform).multiply(m)}
    const r=e.getBoundingClientRect();return o<.05||!r.width||!r.height||r.right<=0||r.bottom<=0||r.left>=${en}||r.top>=${boy}?0:[(r.left+r.right)/2,(r.top+r.bottom)/2,r.width,r.height,o,...(e.offsetWidth&&e.offsetHeight?[e.offsetWidth*Math.hypot(m.a,m.b),e.offsetHeight*Math.hypot(m.c,m.d)]:[r.width,r.height]),(z=>[z.transform,z.translate,z.scale,z.rotate,e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight,...(g=>g?[g.x,g.y,g.width,g.height]:[])(e.getBBox?.())].join('|'))(getComputedStyle(e))]}))}return c})()`)).forEach(k => k.forEach((v, e) => iz[e].push(v)));
  return {adlar: adlar.map(a => a[0]), turler: adlar.map(a => a[1]), iz, n};
}

/** Hareket satırı: izlenen öğelerin hareket parçaları (durup yeniden kıpırdadığı aralıklar), bölüm sınırlarında taşıma ve ses eşleşmesi. Hata sayısını döndürür. */
async function hareket(f, fps) {
  const E = ESIK, {en, boy} = f.F, kisa = Math.min(en, boy), {bolumler, olaylar, kes} = await kesmeOku(f), {adlar, turler, iz, n} = await izleOku(f, fps);
  const sn = i => (i / fps).toFixed(2), hata = [], uyari = [], bilgi = [], duz = [], kati = [], uzun = [], olay = [], etkin = [], baslayan = new Map(), hizlar = [], kisalt = (l, k = 6) => l.slice(0, k).join(', ') + (l.length > k ? ` ve ${l.length - k} tane daha` : '');
  let parcaSayisi = 0;
  adlar.forEach((ad, e) => {
    // v[i]: i - 1. kareden i. kareye yer değiştirme (merkez + boyun yarısı); iki karede de görünüyorsa ölçülür.
    const T = iz[e], v = T.map((k, i) => i && k && T[i - 1] ? Math.hypot(k[0] - T[i - 1][0], k[1] - T[i - 1][1], (k[2] - T[i - 1][2]) / 2, (k[3] - T[i - 1][3]) / 2) : 0), parca = [], satir = [];
    hizlar.push(v);
    for (let i = 1; i < n; i++) {
      if (!T[i] !== !T[i - 1]) { etkin[i] = 1; olay.push({i, ad, ne: T[i] ? 'görünüyor' : 'kayboluyor'}); } else if (T[i] && Math.abs(T[i][4] - T[i - 1][4]) > .01) etkin[i] = 1;
      if (v[i] <= E.kipir * kisa) continue; etkin[i] = 1;
      const s = parca.at(-1); s && i - s.b <= E.bosluk + 1 && T.slice(s.b, i).every(Boolean) ? s.b = i : parca.push({a: i - 1, b: i});
    }
    for (const {a, b} of parca) {
      if (b - a <= E.isinKare && kes.some(s => s > a / fps && s <= b / fps + 1e-9)) continue;   // kesmede yer değiştirme hareket değildir
      const hz = v.slice(a + 1, b + 1), yol = hz.reduce((x, y) => x + y, 0); if (yol < E.kucukYol * kisa) continue;
      const ar = `${sn(a)}–${sn(b)} sn`, dx = T[b][0] - T[a][0], dy = T[b][1] - T[a][1], net = Math.hypot(dx, dy);
      satir.push(`${ar} ${yol.toFixed(0)} px`); olay.push({i: a, ad, ne: 'başlıyor'}, {i: b, ad, ne: 'duruyor'}); baslayan.set(a, [...baslayan.get(a) ?? [], ad]);
      if (b - a <= E.isinKare) { if (yol > E.isinYol * kisa) hata.push(`${ad}: ${ar} ${b - a} karede ${yol.toFixed(0)} px yer değiştiriyor (ışınlanma; bilerek kesmeyse FILM.kesmeler'e yaz)`); continue; }
      const ort = yol / hz.length, oyn = Math.sqrt(hz.reduce((x, y) => x + (y - ort) ** 2, 0) / hz.length) / ort, sabit = (b - a) / fps >= E.sabitSure && oyn < E.sabitOynama; uzun.push({e, ad, a, b});
      // Öğenin kendisi kıpırdamıyorsa sabit hız kameranın ya da kapsayıcının işidir (yavaş yakınlaşma, kaydırma): bilinçli olabilir, uyarıya iner.
      if (sabit) T.slice(a, b + 1).some(k => k[7] !== T[a][7]) ? hata.push(`${ad}: ${ar} sabit hızla gidiyor (hız oynaması %${(oyn * 100).toFixed(0)}); ivmesiz hareket robot gibi durur, eğri ver`)
        : uyari.push(`${ad}: ${ar} kamera ya da kapsayıcıyla sabit hızla gidiyor (öğenin kendisi kıpırdamıyor; hız oynaması %${(oyn * 100).toFixed(0)}): bilerek yavaş yakınlaşma ya da kaydırmaysa geç, değilse kameraya eğri ver`);
      // Yay: uzun yolda merkezin kirişten sapması. Canlı diye bildirilen öğede uyarı, işaretsizde bilgi; mekanik öğe düz gider.
      if (net >= E.buyukYol * kisa && turler[e] !== 'mekanik') { const sapma = Math.max(...T.slice(a, b + 1).map(k => Math.abs((k[0] - T[a][0]) * dy - (k[1] - T[a][1]) * dx))) / net;
        if (sapma < E.yayPay * net) turler[e] ? uyari.push(`${ad}: ${ar} dümdüz gidiyor (${net.toFixed(0)} px yolda en çok ${sapma.toFixed(1)} px sapma); canlı şey yay çizer, yola kavis ver`) : duz.push(`${ad} ${ar}`); }
      // Ezme–esneme: öz en ve boyun parça başına oranı. Bir eksen uzarken öbürü kısalıyor ve parça sonunda biçim başa dönüyorsa alan korunmalıdır (kalıcı biçim değişimi dönüşümdür, ölçülmez).
      const bic = T.slice(a, b + 1).map(k => [k[5] / T[a][5] - 1, k[6] / T[a][6] - 1]), alan = bic.filter(([x, y]) => x * y < 0 && Math.min(Math.abs(x), Math.abs(y)) >= E.ezOran).map(([x, y]) => (1 + x) * (1 + y) - 1).reduce((x, y) => Math.abs(y) > Math.abs(x) ? y : x, 0);
      if (Math.abs(alan) > E.ezAlan && bic.at(-1).every(d => Math.abs(d) < E.ezOran)) uyari.push(`${ad}: ${ar} ezilip esnerken hacmi korunmuyor (alan %${(Math.abs(alan) * 100).toFixed(0)} ${alan > 0 ? 'artıyor' : 'azalıyor'}); eni s ile çarpıyorsan boyu 1/s ile çarp`);
      // Ani duruş: son karede hâlâ hızlı. Sabit hız bulgusu bunu zaten söyler; biçimi hiç değişmeyen öğe ayrıca "katı" diye not edilir.
      const sert = b < n - 1 && T[b + 1] && v[b] * fps >= E.aniHiz * kisa && v[b] >= E.aniPay * Math.max(...hz), ani = sert && !sabit;
      if (ani) uyari.push(`${ad}: ${ar} ani duruyor (son karedeki hız tepe hızın %${(v[b] / Math.max(...hz) * 100).toFixed(0)} kadarı); yavaşlayarak dursun (egri.yavasla, egri.firla), çarpmaysa artçı ya da sekme ver`);
      if (sert && turler[e] !== 'mekanik' && bic.every(d => d.every(x => Math.abs(x) < E.ezOran))) kati.push(`${ad} ${sn(b)} sn`);
      if (net < E.buyukYol * kisa || Math.max(...hz) * fps < E.hizli * kisa) continue;
      const yon = T.slice(a, b + 1).map(k => ((k[0] - T[a][0]) * dx + (k[1] - T[a][1]) * dy) / net);   // net yöndeki ilerleme
      if (a > 0 && T[a - 1] && Math.min(...yon) > -E.pay * net) uyari.push(`${ad}: ${ar} hazırlıksız başlıyor (önce ters yöne küçük geri çekilme yok)`);
      if (!ani && b < n - 1 && T[b + 1] && Math.max(...yon) < (1 + E.pay) * net) uyari.push(`${ad}: ${ar} artçısız bitiyor (hedefi aşıp oturmuyor)`);
    }
    parcaSayisi += satir.length; console.log(`${ad}: ${satir.length ? `${satir.length} parça · ${kisalt(satir)}` : 'hareket yok'}`);
  });
  // Görünen her öğe aynı karede kıpırdıyorsa kamera ya da kapsayıcı oynuyor olabilir: uyarı. Yalnız bir bölümü birden başlıyorsa kademesizdir: hata.
  for (const [a, l] of [...baslayan].sort((x, y) => x[0] - y[0])) if (l.length >= E.birlikte) adlar.every((_, e) => !iz[e][a + 1] || hizlar[e][a + 1] > E.kipir * kisa)
    ? uyari.push(`${sn(a)} sn'de görünen bütün öğeler birden kıpırdıyor (${l.length} öğe başlıyor): kamera ya da kapsayıcı hareketiyse geç, değilse kademelendir`)
    : hata.push(`${sn(a)} sn'de ${l.length} öğe aynı karede başlıyor (${kisalt(l)}); kademelendir`);
  // İkiz hareket: birlikte başlayıp birlikte duran öğeler (yukarıda bildirilen başlangıçlar dışında). Kare kare aynı yolu gidenler tek gruptur, sayılmaz.
  for (const p of uzun.sort((x, y) => x.a - y.a)) {
    if (p.ikiz) continue;
    const g = uzun.filter(q => !q.ikiz && Math.abs(q.a - p.a) <= E.ikizKare && Math.abs(q.b - p.b) <= E.ikizKare), adim = (q, i) => [0, 1].map(c => iz[q.e][i][c] - iz[q.e][i - 1][c]); g.forEach(q => q.ikiz = true);
    if (g.length < E.ikiz || g.every(q => baslayan.get(q.a).length >= E.birlikte)) continue;
    const grup = g.every(q => { for (let i = Math.max(p.a, q.a) + 1; i <= Math.min(p.b, q.b); i++) if (Math.hypot(adim(q, i)[0] - adim(p, i)[0], adim(q, i)[1] - adim(p, i)[1]) > E.kipir * kisa) return false; return true; });
    if (!grup) uyari.push(`${sn(p.a)} sn'de ${g.length} öğe birlikte başlayıp birlikte duruyor (${kisalt(g.map(q => q.ad))}; ikiz hareket): birini birkaç kare geciktir ya da erken bitir; kamera ya da kapsayıcı oynuyorsa geç`);
  }
  for (let i = 1, son = 0; i <= n; i++) if (i === n || etkin[i]) { if ((i - 1 - son) / fps > E.olu) uyari.push(`${sn(son)}–${sn(i - 1)} sn: izlenen hiçbir öğe kıpırdamıyor (${((i - 1 - son) / fps).toFixed(1)} sn; kamera ve arka plan ölçülmez)`); son = i; }
  // Taşıma: sınırın iki yanında görünen ve iki yanda da hareket eden öğe sahneyi sahneye bağlar.
  bolumler.slice(1).forEach((b, k) => {
    const kb = Math.ceil(b.bas * fps - 1e-6), w = Math.round(E.sinir * fps), sinif = {taşınan: [], sabit: [], çıplak: []}; if (kb < 1 || kb >= n) return;
    adlar.forEach((ad, e) => {
      const T = iz[e], v = hizlar[e], oynar = (a, c) => v.slice(Math.max(1, a), c + 1).some(x => x > E.kipir * kisa); if (!T[kb - 1] && !T[kb]) return;
      sinif[!T[kb - 1] || !T[kb] || v[kb] > E.isinYol * kisa ? 'çıplak' : oynar(kb - w, kb - 1) && oynar(kb + 1, kb + w) ? 'taşınan' : 'sabit'].push(ad);
    });
    const ad = `${sn(kb)} sn (${bolumler[k].ad ?? k + 1} → ${b.ad ?? k + 2})`;
    console.log(`sınır ${ad}: ` + (Object.entries(sinif).filter(([, l]) => l.length).map(([s, l]) => `${s} ${kisalt(l)}`).join(' · ') || 'izlenen öğe yok'));
    if (!sinif.taşınan.length) uyari.push(`${ad}: çıplak kesme, sınırı taşıyan öğe yok (bilerek sert kesmeyse geç)`);
  });
  if (olaylar.length) {
    const sf = olaylar.map(o => Math.round(o.t * fps)), yakin = (i, l) => l.some(k => Math.abs(k - i) <= E.sesKare);
    const yalniz = olaylar.filter((o, k) => !yakin(sf[k], olay.map(o => o.i))), sessiz = olay.filter(o => !yakin(o.i, sf)).sort((a, b) => a.i - b.i);
    console.log(`ses: ${olaylar.length} ses olayı, ${olay.length} hareket olayı (başlangıç, bitiş, görünme, kaybolma)`);
    if (yalniz.length) uyari.push(`${yalniz.length} ses olayının ±${E.sesKare} kare yakınında hareket yok: ${kisalt(yalniz.map(o => `${o.t.toFixed(2)} sn ${o.tur ?? ''}`.trim()), 8)}`);
    if (sessiz.length) uyari.push(`${sessiz.length} hareket olayının ±${E.sesKare} kare yakınında ses yok: ${kisalt(sessiz.map(o => `${o.ad} ${sn(o.i)} sn ${o.ne}`), 8)}`);
  }
  console.log(hata.length ? 'KALDI\n- ' + hata.join('\n- ') : `GEÇTİ: ${adlar.length} öğe, ${parcaSayisi} parça`); if (uyari.length) console.log('UYARI\n- ' + uyari.join('\n- '));
  if (duz.length) bilgi.push(`dümdüz giden uzun hareketler: ${kisalt(duz)} (canlı öğeyse yola kavis ver ve {sec, tur: 'canli'} diye bildir; makine, kart ya da yazıysa {sec, tur: 'mekanik'})`);
  if (kati.length) bilgi.push(`hızlı duruşta biçimi hiç değişmeyen (katı) öğeler: ${kisalt(kati)}; çarpmaysa ezilme düşün (genişlerken kısalsın, alan aynı kalsın), makineyse {sec, tur: 'mekanik'} diye bildir`);
  if (bilgi.length) console.log('BİLGİ\n- ' + bilgi.join('\n- '));
  return hata.length;
}

try {
  const f = await ac(), {F} = f, fps = sayi('fps', F.fps), oto = /^oto(:\d+)?$/.test(sec.ornek ?? '') && Math.max(1, +sec.ornek.slice(4) || 8), ornek = oto ? 1 : Math.round(sayi('ornek', 1)) || 1;
  if (komut === 'kontrol') {
    // Bayt değil piksel karşılaştırılır: Chrome aynı görüntüyü farklı sıkıştırabilir.
    const ozet = png => { const r = spawnSync('ffmpeg', ['-v', 'error', '-i', '-', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], {input: png, maxBuffer: 1 << 29}); if (r.status) throw new Error('kare çözülemedi'); return r.stdout; };
    const fark = (a, b) => { let enb = 0, n = 0; for (let i = 0; i < a.length; i++) { const f = Math.abs(a[i] - b[i]); if (f > 2) n++; if (f > enb) enb = f; } return {enb, n}; };
    const an = [0, .13, .31, .5, .69, .87].map(k => k * F.sure), ilk = [], ters = [], sorun = [];
    for (const t of an) ilk.push(ozet(await f.kare(t)));
    for (const t of [...an].reverse()) ters.unshift(ozet(await f.kare(t)));
    an.forEach((t, i) => { const f2 = fark(ilk[i], ters[i]); if (f2.n) sorun.push(`t=${t.toFixed(2)}: aynı an iki farklı kare verdi (${f2.n} değer değişti, en çok ${f2.enb}/255; rastgelelik ya da birikimli durum)`); });
    if (ilk.filter((k, i) => !ilk.slice(0, i).some(o => !fark(o, k).n)).length < 3) sorun.push('altı andan en az dördü birbirinin aynısı: film hareket etmiyor');
    if (F.ses) { const w = await sesAl(f); let tepe = 0; for (let i = 44; i < w.length; i += 2) tepe = Math.max(tepe, Math.abs(w.readInt16LE(i))); if (tepe < 300) sorun.push('ses neredeyse sessiz'); }
    const k = await kadraj(f, fps, ornek === 1 && !oto); sorun.push(...k.sorun, ...f.hatalar);
    console.log(sorun.length ? 'KALDI\n- ' + sorun.join('\n- ') : `GEÇTİ: ${F.en}x${F.boy}, ${F.sure} sn, ${F.fps} fps, ses ${F.ses ? 'var' : 'yok'}`);
    if (k.uyari.length) console.log('UYARI\n- ' + k.uyari.join('\n- ')); await kapat(sorun.length ? 1 : 0);
  }
  if (komut === 'okunur') { const s = await okunur(f); console.log(s.length ? 'KALDI\n- ' + s.join('\n- ') : 'GEÇTİ: yazılar okunuyor'); await kapat(s.length ? 1 : 0); }
  if (komut === 'hareket') await kapat(await hareket(f, fps) ? 1 : 0);
  if (komut === 'olaylar') { console.log(JSON.stringify(await f.js('window.FILM.olaylar ?? []'), null, 1)); await kapat(0); }
  const bas = sayi('bas', 0), son = Math.min(sayi('son', F.sure), F.sure); if (bas >= son) throw new Error('--bas, --son değerinden küçük olmalı');
  if (komut === 'pano') {
    const an = sec.an?.split(',').map(a => a.trim() ? Number(a) : NaN); if (an && !an.every(t => t >= 0 && t <= F.sure)) throw new Error(`--an 0 ile ${F.sure} arasında, virgülle ayrılmış saniyeler olmalı`);
    const sutun = an && Math.min(4, an.length), cikti = sec.cikti ?? 'pano.png';
    const p = ffmpeg(['-f', 'image2pipe', '-i', '-', '-vf', an ? `tile=${sutun}x${Math.ceil(an.length / sutun)}:padding=6` : `scale=${F.en > F.boy ? 640 : 360}:-2,tile=4x4:padding=6`, '-frames:v', '1', cikti]);
    for (const t of an ?? Array.from({length: 16}, (_, i) => bas + (i + .5) / 16 * (son - bas))) await p.yaz(await f.kare(t));
    await p.bitir(); console.log(an ? `${cikti} (soldan sağa, tam boy: ${an.join(', ')} sn)` : `${cikti} (soldan sağa, her kare ${((son - bas) / 16).toFixed(2)} sn)`);
  }
  if (komut === 'isik') {
    // 16 kare 96 piksel genişliğe indirilir (alan ortalaması); parlaklık 0–255, Rec.709 ağırlıklı.
    const G = 96, K = 8, sorun = [], gri = sec.cikti && ffmpeg(['-f', 'image2pipe', '-i', '-', '-vf', 'scale=240:-2:flags=area,format=gray,tile=4x4:padding=4', '-frames:v', '1', sec.cikti]); let odakli = 0;
    for (let i = 0; i < 16; i++) {
      const t = bas + (i + .5) / 16 * (son - bas), png = await f.kare(t), r = spawnSync('ffmpeg', ['-v', 'error', '-i', '-', '-vf', `scale=${G}:-2:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], {input: png, maxBuffer: 1 << 26});
      if (r.status) throw new Error('kare çözülemedi'); await gri?.yaz(png);
      const o = await f.js(`(()=>{const o=window.odak?.(${t});if(typeof o!=='string')return o??null;const r=document.querySelector(o)?.getBoundingClientRect();if(!r)throw new Error('odak: '+o+' sayfada yok');return{x:r.left,y:r.top,en:r.width,boy:r.height}})()`);
      const d = r.stdout, H = d.length / 3 / G, k = F.en / G, Y = (x, y) => .2126 * d[(y * G + x) * 3] + .7152 * d[(y * G + x) * 3 + 1] + .0722 * d[(y * G + x) * 3 + 2];
      const x0 = o && Math.max(0, o.x), y0 = o && Math.max(0, o.y), x1 = o && Math.min(F.en, o.x + o.en), y1 = o && Math.min(F.boy, o.y + o.boy);
      if (o && !(x1 > x0 && y1 > y0)) throw new Error(`odak(${t.toFixed(2)}) kadrajın içinde {x, y, en, boy} kutusu ya da seçici döndürmeli`);
      let ic = 0, nic = 0, disi = 0, yanik = 0, kara = 0, tepe = -1, tx = 0, ty = 0;
      for (let y = 0; y < H; y++) for (let x = 0; x < G; x++) { const v = Y(x, y), X = (x + .5) * k, Z = (y + .5) * k; if (v >= 250) yanik++; if (v <= 8) kara++; if (o && X >= x0 && X < x1 && Z >= y0 && Z < y1) { ic += v; nic++; } else disi += v; }
      for (let y = 0; y + K <= H; y += K) for (let x = 0; x + K <= G; x += K) { let s = 0; for (let j = 0; j < K; j++) for (let m = 0; m < K; m++) s += Y(x + m, y + j); if (s > tepe) { tepe = s; tx = (x + K / 2) * k; ty = (y + K / 2) * k; } }
      const n = G * H, neden = [], yuzde = v => '%' + (v * 100).toFixed(0); let satir = `t=${t.toFixed(2)}  yanık ${yuzde(yanik / n)}  karanlık ${yuzde(kara / n)}`;
      if (yanik / n > .05) neden.push('yanık alan %5\'i geçiyor'); if (kara / n > .6) neden.push('karenin %60\'ından çoğu zifiri');
      if (o) {
        odakli++; const oran = nic && n > nic ? ic / nic / Math.max(1, disi / (n - nic)) : 0, alan = (x1 - x0) * (y1 - y0) / F.en / F.boy, uzak = Math.hypot(Math.max(x0 - tx, 0, tx - x1), Math.max(y0 - ty, 0, ty - y1)) / Math.hypot(F.en, F.boy);
        satir += `  oran ${oran.toFixed(2)}  en parlak yer odağa ${uzak.toFixed(2)} köşegen  odak ${yuzde(alan)}`;
        if (oran < 1.25) neden.push('odak çevresinden en az 1,25 kat aydınlık değil'); if (uzak > .25) neden.push('en parlak yer odaktan uzakta, göz oraya gider'); if (alan < .02 || alan > .6) neden.push('odak kadrajın %2–60\'ı arasında olmalı');
      }
      console.log(satir + (neden.length ? '  KALDI: ' + neden.join('; ') : '')); if (neden.length) sorun.push(t.toFixed(2));
    }
    await gri?.bitir(); if (!odakli) console.log('window.odak(t) bildirilmedi: yalnız yanık ve karanlık payı ölçüldü');
    console.log(sorun.length ? `KALDI: ${sorun.length}/16 kare (${sorun.join(', ')} sn)` : odakli ? 'GEÇTİ: ışık odağı gösteriyor' : 'GEÇTİ: yanık ve zifiri alan sınırın altında (odak ölçülmedi)'); await kapat(sorun.length ? 1 : 0);
  }
  if (komut === 'video') {
    const cikti = sec.cikti ?? 'film.mp4', n = Math.round((son - bas) * fps), wav = path.join(gecici, 'ses.wav'), tur = sec.kare ?? 'png';
    if (F.ses) await writeFile(wav, await sesAl(f));
    const isci = Math.max(1, Math.min(Math.round(sayi('isci', Math.min(4, Math.max(1, cpus().length >> 1)))), Math.ceil(n / 10)));
    await Promise.all(Array.from({length: isci - 1}, ac));
    // aac_coder fast: varsayılan kodlayıcı seyrek tıklama seslerinde +5 dB'ye varan patlama üretiyor (ffmpeg, ölçüldü).
    const kat = oto || ornek, p = ffmpeg(['-f', 'image2pipe', '-framerate', String(fps * kat), '-i', '-', ...(F.ses ? ['-ss', String(bas), '-i', wav] : []),
      '-vf', (kat > 1 ? `tmix=frames=${kat},select='eq(mod(n,${kat}),${kat - 1})',setpts=N/${fps}/TB,` : '') + 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-r', String(fps),
      '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
      ...(F.ses ? ['-af', 'loudnorm=I=-14:TP=-2.5:LRA=11,aresample=48000,alimiter=limit=0.75:level=0:latency=1', '-ar', '48000', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k'] : []), '-t', String(n / fps), '-movflags', '+faststart', cikti]);
    // Kareler işçilere sırayla dağılır, ffmpeg'e sırayla yazılır. Örtücü yarım kare açıktır (180°).
    // --surdur: kareler çıktının yanındaki klasörde birikir; yarıda kalan render eksik kareden sürer, iş bitince klasör silinir.
    const depo = sec.surdur && cikti + '.kareler', ayar = JSON.stringify({film: createHash('sha1').update(await readFile(film)).digest('hex'), en: F.en, boy: F.boy, fps, ornek: oto ? 'oto:' + oto : ornek, olcek: sayi('olcek', 1), bicim: sec.bicim, dil: sec.dil, bas, son, tur}); let eski = 0;
    if (depo) { const a = path.join(depo, 'ayar.json'); if (existsSync(a) && await readFile(a, 'utf8') !== ayar) throw new Error(`${depo} başka ayarla ya da filmin eski hâliyle üretilmiş; klasörü sil ya da aynı ayarla çalıştır`); await mkdir(depo, {recursive: true}); await writeFile(a, ayar); }
    const al = async (g, ad, t) => { if (!depo) return g.kare(t, tur); const y = path.join(depo, `${ad}.${tur}`); if (existsSync(y)) { eski++; return readFile(y); } const b = await g.kare(t, tur); await writeFile(y + '.yarim', b); await rename(y + '.yarim', y); return b; };
    const toplam = n * ornek, hazir = new Map(); let sonraki = 0, yazilan = 0, hata, uyan = () => {};
    // Sabit --ornek: örtücüsü (yarım kare) bildirilen bir kesmeyi aşan karede alt kareler karenin kendi anında kalır; kesmenin öbür yanı karışmaz, o kare bulanıksız çıkar.
    const kes = oto || ornek > 1 ? (await kesmeOku(f)).kes : [], zaman = j => { const t = bas + Math.floor(j / ornek) / fps; return kes.some(s => s > t + 1e-9 && s < t + .5 / fps - 1e-9) ? t : t + j % ornek / ornek / 2 / fps; };
    const calis = async g => { while (sonraki < toplam && !hata) { if (sonraki - yazilan > isci * 6) { await new Promise(r => setTimeout(r, 15)); continue; } const j = sonraki++; hazir.set(j, await al(g, j, zaman(j))); uyan(); } };
    // --ornek oto: her karenin ilk alt karesi (t anı) hep çekilir; o kare 64 piksel genişliğe indirilip sonraki kareninkiyle karşılaştırılır.
    // Ölçü budur, çünkü bildirim istemez, canvas ve kamerayı da görür ve ek çekim gerektirmez (izlenen öğelerin yer değiştirmesi yalnız bildirilen DOM öğesini görürdü;
    // Chrome'dan ayrıca küçük kare istemek hem 40 ms tutuyor hem duran yazıyı oynak gösteriyor: ölçüldü). --kare jpeg iken ölçü için kare bir de PNG çekilir.
    // Fark yoksa 1, varsa en çok değişen hücreye göre oto'nun bir böleni kadar alt kare çekilir; her alt kare oto / k kez yazılır, ffmpeg hep oto kareyi ortalar.
    // Kesmede (bildirilen ya da tek karelik fark sıçraması) alt kare alınmaz: örtücü kesmenin öbür yanına geçmez.
    const bolen = Array.from({length: oto}, (_, i) => i + 1).filter(k => oto % k === 0), K = [], kucuk = [], kuyruk = []; let karar = 0, altKare = 0, kesme = 0;
    const fark = i => { const a = kucuk[i], b = kucuk[i + 1]; let enb = 0, top = 0; for (let x = 0; x < a.length; x++) { const d = Math.abs(a[x] - b[x]); top += d; if (d > enb) enb = d; } return {enb, ort: top / a.length}; };
    const kararVer = () => { for (; karar < n && [0, 1, 2].every(x => kucuk[Math.min(karar + x, n - 1)]); karar++) {
      const i = karar, t = bas + i / fps, d = n > 1 ? fark(Math.min(i, n - 2)) : {enb: 0}, komsu = [i - 1, i + 1].filter(x => x >= 0 && x < n - 1).map(x => fark(x).ort);
      const sahne = kes.some(s => s > t + 1e-9 && s < t + .5 / fps - 1e-9) || i < n - 1 && d.ort > ESIK.kesmeOrt && d.ort > ESIK.kesmeKat * Math.max(0, ...komsu);
      K[i] = sahne ? 1 : bolen.find(k => k >= oto * Math.min(1, d.enb / ESIK.otoCok)) ?? 1; altKare += K[i]; if (sahne && d.enb) kesme++;
      for (let j = 1; j < K[i]; j++) kuyruk.push([i, j]);
    } };
    const calisOto = async g => { while (yazilan < n && !hata) {
      const is = kuyruk.shift();
      if (is) { const [i, j] = is, k = K[i]; hazir.set(`${i}_${j}`, await al(g, `${i}_${j}_${k}`, bas + (i + j / k / 2) / fps)); uyan(); continue; }
      if (sonraki >= n || sonraki > yazilan + 2 && hazir.size > isci * 6) { await new Promise(r => setTimeout(r, 15)); continue; }
      const i = sonraki++, t = bas + i / fps, b = await al(g, i, t); hazir.set(`${i}_0`, b); kucuk[i] = pngGri(tur === 'png' ? b : await g.kare(t), ESIK.otoEn); kararVer(); uyan();
    } };
    const isler = acik.map(g => (oto ? calisOto : calis)(g).catch(h => { hata = h; uyan(); }));
    const t0 = Date.now();
    while (yazilan < n && oto) {
      for (let j = 0; j < (K[yazilan] ?? 1); j++) {
        while (!hata && !(K[yazilan] && hazir.has(`${yazilan}_${j}`))) await new Promise(r => { uyan = r; setTimeout(r, 200); });
        if (hata) throw hata; for (let c = 0; c < oto / K[yazilan]; c++) await p.yaz(hazir.get(`${yazilan}_${j}`)); hazir.delete(`${yazilan}_${j}`);
      }
      if (++yazilan % (fps * 2) === 0) process.stderr.write(`\r${yazilan}/${n} kare`);
    }
    while (yazilan < toplam) {
      if (hata) throw hata;
      if (!hazir.has(yazilan)) { await new Promise(r => { uyan = r; setTimeout(r, 200); }); continue; }
      await p.yaz(hazir.get(yazilan)); hazir.delete(yazilan++);
      if (yazilan % (fps * ornek * 2) === 0) process.stderr.write(`\r${Math.floor(yazilan / ornek)}/${n} kare`);
    }
    await Promise.all(isler); await p.bitir(); process.stderr.write('\n');
    const bozuk = acik.flatMap(g => g.hatalar); if (bozuk.length) throw new Error('sayfa hatası: ' + bozuk[0]);
    if (depo) await rm(depo, {recursive: true, force: true});
    console.log(`${cikti} · ${n} kare · ${isci} işçi · ${((Date.now() - t0) / 1000).toFixed(0)} sn` + (oto ? ` · ${altKare} alt kare (sabit ${oto} olsa ${n * oto})` + (kesme ? ` · ${kesme} kesme` : '') : '') + (eski ? ` · ${eski} kare önceki denemeden` : ''));
    spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_frames', '-of', 'csv=p=0', cikti], {stdio: 'inherit'});
  }
  await kapat(0);
} catch (h) { console.error('HATA: ' + h.message); await kapat(1); }
