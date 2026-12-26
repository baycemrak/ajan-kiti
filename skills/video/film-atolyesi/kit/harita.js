// Uçuş küresi ve düz harita. Veri yereldir (Natural Earth 1:50m, kamu malı); internet, anahtar ve harita sunucusu istemez.
// Ülke adları İngilizcedir ("Turkey"); ekranda görünecek Türkçe adları sen verirsin.
import {anahtar, oran, egri, sik, zar} from './kit.js';
import {stilliHarita} from './harita-stil.js';
let bellek;
/** Ülkeleri [{ad, no, parcalar: [[halka…]…]}] olarak verir; halka = [[boylam, enlem]…]. */
export const ulkeler = () => bellek ??= fetch('/kit/veri/ulkeler-50m.json').then(r => r.json()).then(d => {
  const {scale: [sx, sy], translate: [tx, ty]} = d.transform, yay = d.arcs.map(a => { let x = 0, y = 0; return a.map(([p, q]) => [(x += p) * sx + tx, (y += q) * sy + ty]); });
  const halka = l => l.flatMap((i, n) => { const a = i < 0 ? yay[~i].toReversed() : yay[i]; return n ? a.slice(1) : a; });
  // 180. boylamı geçen halka kesintisiz açılır, taşan kısmı öbür kenarda yinelenir; kutbu çevreleyen halka kutuptan kapanır.
  const ac = h => { let k = 0; const y = h.map(([x, e], i) => { if (i) { const f = x - h[i - 1][0]; if (f > 180) k -= 360; else if (f < -180) k += 360; } return [x + k, e]; }); if (Math.abs(k) >= 360) { const u = Math.sign(y[0][1]) * 90; y.push([y.at(-1)[0], u], [y[0][0], u]); } return y; };
  return d.objects.countries.geometries.filter(g => g.arcs).map(g => ({ad: g.properties.name, no: g.id, parcalar: (g.type === 'Polygon' ? [g.arcs] : g.arcs).map(p => p.map(h => ac(halka(h)))).flatMap(p => { const b = p[0].map(n => n[0]), kay = k => p.map(h => h.map(([x, y]) => [x + k, y])); return [p, ...(Math.max(...b) > 180 ? [kay(-360)] : []), ...(Math.min(...b) < -180 ? [kay(360)] : [])]; })}));
});
const renkOku = (el, r) => r.startsWith('--') ? getComputedStyle(el).getPropertyValue(r).trim() : r;
function adDenetle(U, vurgu) { for (const a of Object.keys(vurgu)) if (!U.some(u => u.ad === a)) { const y = U.filter(u => u.ad.toLowerCase().startsWith(a.slice(0, 3).toLowerCase())).map(u => u.ad); throw new Error(`haritada ülke yok: ${a}${y.length ? '. Yakın adlar: ' + y.join(', ') : ''}`); } }
/** Ülkeleri verilen izdüşümle bir tuvale boyar. */
function boya(x, U, iz, {kara, sinir, vurgu, kalin}) {
  for (const u of U) { x.beginPath(); for (const p of u.parcalar) for (const h of p) { h.forEach((n, i) => { const [a, b] = iz(n); i ? x.lineTo(a, b) : x.moveTo(a, b); }); x.closePath(); }
    x.fillStyle = vurgu[u.ad] ?? kara; x.fill('evenodd'); x.lineWidth = kalin; x.lineJoin = 'round'; x.strokeStyle = sinir; x.stroke(); }
}
export const kmArasi = ([a, b], [c, d]) => { const r = Math.PI / 180, h = Math.sin((c - a) * r / 2) ** 2 + Math.cos(a * r) * Math.cos(c * r) * Math.sin((d - b) * r / 2) ** 2; return 12742 * Math.asin(Math.sqrt(h)); };

/** Küre üzerinde uçuş. rota: [[enlem, boylam, 'ad'], …]. kamera: [[sn, 'uzay' | 'takip' | 'yan'], …].
 *  Dönen {hazir, ciz(t), km}: f.bekle(h.hazir).ciz(h.ciz). Render'da --three gerekir. */
export function ucus(tuval, {rota, bas = .5, sure = 6, kamera = [[0, 'uzay']], vurgu = {}, yukseklik, renkler = {}, etiket = true}) {
  if (!(rota?.length > 1)) throw new Error('rota en az iki nokta ister: [[enlem, boylam, ad], …]');
  for (const [e, b] of rota) if (!(Math.abs(e) <= 90 && Math.abs(b) <= 180)) throw new Error(`rota noktası [enlem, boylam] olmalı: ${e}, ${b}`);
  let cizer; const km = rota.slice(1).reduce((t, n, i) => t + kmArasi(rota[i], n), 0);
  const hazir = (async () => {
    const T = await import('/three/build/three.module.js').catch(() => { throw new Error('three bulunamadı: render.mjs --three …/node_modules/three'); }), U = await ulkeler(); adDenetle(U, vurgu);
    const kutu = tuval.parentElement, r = {deniz: '--zemin', kara: '--kart', sinir: '--yazi', iz: '--ana', isik: '--vurgu', ...renkler}; for (const k in r) r[k] = renkOku(tuval, r[k]);
    const V = Object.fromEntries(Object.entries(vurgu).map(([k, v]) => [k, renkOku(tuval, v)])), en = tuval.clientWidth, boy = tuval.clientHeight;
    const R = new T.WebGLRenderer({canvas: tuval, antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setPixelRatio(devicePixelRatio); R.setSize(en, boy, false);
    const sahne = new T.Scene(), kam = new T.PerspectiveCamera(38, en / boy, .0005, 60), nokta = (e, b, y = 1) => { const p = e * Math.PI / 180, l = b * Math.PI / 180; return new T.Vector3(Math.cos(p) * Math.cos(l), Math.sin(p), -Math.cos(p) * Math.sin(l)).multiplyScalar(y); };
    sahne.add(new T.HemisphereLight('#ffffff', r.deniz, 2.2)); const gunes = new T.DirectionalLight('#fff4e0', 2.4); sahne.add(gunes);
    // Kürenin genel dokusu ve rotanın çevresi için keskin bir yama.
    const doku = (g, y, b0, b1, e0, e1, kalin) => { const c = document.createElement('canvas'); c.width = g; c.height = y; const x = c.getContext('2d'); x.fillStyle = `color-mix(in srgb, ${r.deniz} 82%, ${r.kara === r.deniz ? r.yazi : r.isik})`; x.fillRect(0, 0, g, y);
      const iz = ([b, e]) => [(b - b0) / (b1 - b0) * g, (e1 - e) / (e1 - e0) * y]; x.strokeStyle = r.sinir; x.globalAlpha = .1; x.lineWidth = kalin; x.beginPath(); for (let k = -180; k <= 180; k += 15) { x.moveTo(...iz([k, -90])); x.lineTo(...iz([k, 90])); } for (let k = -75; k <= 75; k += 15) { x.moveTo(...iz([-180, k])); x.lineTo(...iz([180, k])); } x.stroke(); x.globalAlpha = 1;
      boya(x, U, iz, {kara: r.kara, sinir: `color-mix(in srgb, ${r.sinir} 45%, ${r.kara})`, vurgu: V, kalin}); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 16; return t; };
    const kure = (d, y, ...a) => new T.Mesh(new T.SphereGeometry(y, 256, 160, ...a), new T.MeshStandardMaterial({map: d, roughness: .85})); sahne.add(kure(doku(8192, 4096, -180, 180, -90, 90, 1.6), 1));
    const E = rota.map(n => n[0]), B = rota.map(n => n[1]), pay = 6, e0 = Math.max(-85, Math.min(...E) - pay), e1 = Math.min(85, Math.max(...E) + pay), b0 = Math.max(-180, Math.min(...B) - pay), b1 = Math.min(180, Math.max(...B) + pay), rd = Math.PI / 180;
    if (b1 - b0 < 120) sahne.add(kure(doku(6144, Math.round(Math.min(6144, 6144 * (e1 - e0) / (b1 - b0))), b0, b1, e0, e1, 2.5), 1.00015, (b0 + 180) * rd, (b1 - b0) * rd, (90 - e1) * rd, (e1 - e0) * rd));
    const hale = new T.Mesh(new T.SphereGeometry(1.09, 96, 64), new T.ShaderMaterial({transparent: true, side: T.BackSide, depthWrite: false, blending: T.AdditiveBlending, uniforms: {k: {value: new T.Color(r.isik)}}, vertexShader: 'varying vec3 n;void main(){n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 n;uniform vec3 k;void main(){gl_FragColor=vec4(k,1.)*pow(clamp(-n.z,0.,1.),2.2)*.9;}'})); sahne.add(hale);
    // Yol: büyük çember parçaları, köşeleri yumuşatılmış; uçak o yüzden dönüşte yatar.
    const ham = [], N = 600; for (let i = 1; i < rota.length; i++) { const a = nokta(rota[i - 1][0], rota[i - 1][1]), c = nokta(rota[i][0], rota[i][1]), w = a.angleTo(c), n = Math.max(2, Math.round(N * kmArasi(rota[i - 1], rota[i]) / km)); for (let k = i === 1 ? 0 : 1; k <= n; k++) { const q = k / n; ham.push(a.clone().multiplyScalar(Math.sin((1 - q) * w)).addScaledVector(c, Math.sin(q * w)).normalize()); } }
    const son = ham.length - 1, tepe = yukseklik ?? sik(km / 6371 * .09, .004, .16), yol = ham.map((p, i) => { const g = Math.min(i, son - i, 24), o = new T.Vector3(); for (let k = -g; k <= g; k++) o.addScaledVector(ham[i + k], 1 - Math.abs(k) / (g + 1)); return o.normalize().multiplyScalar(1.0004 + tepe * Math.sin(Math.PI * sik(i / son)) ** .6); });
    const yer = k => { const i = sik(k) * son, a = Math.min(son - 1, Math.floor(i)); return yol[a].clone().lerp(yol[a + 1], i - a); }, yon = (k, g = .012) => yer(k + g).sub(yer(k - g)).normalize();
    const olcek = sik(km / 6371, .02, 2.4), KN = 900, KY = 8, tup = new T.TubeGeometry(new T.CatmullRomCurve3(yol.filter((_, i) => i % 3 === 0 || i === son)), KN, .0001, KY),
      izBoya = new T.MeshBasicMaterial({color: r.iz}), iz = new T.Mesh(tup, izBoya); iz.frustumCulled = false;
    // İz ekranda hep aynı kalınlıkta durur: yarıçap kamera uzaklığıyla büyür.
    izBoya.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = position + normal * (distance((modelMatrix * vec4(position, 1.)).xyz, cameraPosition) * .0028);'); }; sahne.add(iz);
    const pim = rota.map(n => { const m = new T.Mesh(new T.SphereGeometry(1, 24, 16), new T.MeshBasicMaterial({color: r.isik})); m.position.copy(nokta(n[0], n[1], 1.0006)); sahne.add(m); return m; });
    // Uçak: burnu -z, kanadı x.
    const ucak = new T.Group(), govde = new T.MeshStandardMaterial({color: '#fbfaf6', roughness: .45}), renk = new T.MeshStandardMaterial({color: r.iz, roughness: .5}), ekle = (g, m, x = 0, y = 0, z = 0) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); ucak.add(o); return o; }, levha = (l, m) => { const s = new T.Shape(l.map(p => new T.Vector2(...p))); const g = new T.ExtrudeGeometry(s, {depth: .035, bevelEnabled: false}); g.rotateX(Math.PI / 2); return ekle(g, m); };
    const gv = new T.CapsuleGeometry(.115, 1.5, 12, 24); gv.rotateX(Math.PI / 2); ekle(gv, govde); for (const s of [-1, 1]) { levha([[0, -.3], [s * 1, .28], [s * 1, .42], [0, .14]], govde).position.y = -.03; levha([[0, .6], [s * .38, .82], [s * .38, .92], [0, .82]], govde); const mo = new T.CylinderGeometry(.055, .045, .28, 20); mo.rotateX(Math.PI / 2); ekle(mo, renk, s * .36, -.1, -.08); }
    const ku = new T.ExtrudeGeometry(new T.Shape([[.5, 0], [.84, .42], [.95, .42], [.9, 0]].map(p => new T.Vector2(...p))), {depth: .035, bevelEnabled: false}); ku.rotateY(-Math.PI / 2); ekle(ku, renk, .0175, .08, 0); sahne.add(ucak);
    const yz = zar(5), yg = new Float32Array(900 * 3).map(() => 0); for (let i = 0; i < 900; i++) { const v = new T.Vector3(yz() - .5, yz() - .5, yz() - .5).normalize().multiplyScalar(30); yg.set([v.x, v.y, v.z], i * 3); } const yb = new T.BufferGeometry(); yb.setAttribute('position', new T.BufferAttribute(yg, 3)); sahne.add(new T.Points(yb, new T.PointsMaterial({color: r.sinir, size: 1.6, sizeAttenuation: false, transparent: true, opacity: .5})));
    const adlar = etiket ? rota.map(n => { const d = document.createElement('div'); d.textContent = n[2] ?? ''; d.style.cssText = `position:absolute;left:0;top:0;padding:.15em .5em;background:${r.kara};color:${r.sinir};border-radius:.3em;font-weight:700;white-space:nowrap`; if (n[2]) kutu.append(d); return d; }) : [];
    const orta = yol.reduce((t, p) => t.add(p), new T.Vector3()).normalize(), aci = Math.max(...yol.map(p => p.angleTo(orta))), KUZEY = new T.Vector3(0, 1, 0);
    const bakis = (mod, k) => { const p = yer(k), y = p.clone().normalize(), i = yon(k, .03), u = sik(aci * .55, .035, .3); let g, h, ust = y.clone();
      if (mod === 'uzay') { const uz = 1 + Math.max(.35, Math.tan(Math.min(aci, .9)) * 1.15) / Math.tan(kam.fov * rd / 2) / Math.min(1, kam.aspect); g = orta.clone().lerp(y, .25).normalize().multiplyScalar(Math.min(uz, 5.2)); h = new T.Vector3().addScaledVector(orta, .6); ust = KUZEY.clone(); }
      else if (mod === 'takip') { g = p.clone().addScaledVector(i, -u).addScaledVector(y, u * .75); h = p.clone().addScaledVector(i, u * .25); }
      else if (mod === 'yan') { g = p.clone().addScaledVector(i.clone().cross(y), u * 1.1).addScaledVector(y, u * .6); h = p; }
      else throw new Error('kamera: uzay, takip ya da yan');
      return [g, h, ust]; };
    kamera.forEach(([, m]) => bakis(m, 0));
    cizer = t => {
      const k = egri.yumusak(oran(t, bas, bas + sure)); let i = kamera.findLastIndex(([z]) => z <= t); if (i < 0) i = 0; const [g, h, ust] = bakis(kamera[i][1], k), uz = yer(k);
      if (i && t < kamera[i][0] + 1.4) { const w = egri.yumusak((t - kamera[i][0]) / 1.4), [g0, h0, u0] = bakis(kamera[i - 1][1], k), b = 1 / g0.length() * (1 - w) + 1 / g.length() * w; g.copy(g0.clone().normalize().lerp(g.clone().normalize(), w).normalize().multiplyScalar(1 / b)); h.lerp(h0, 1 - w).lerp(uz, Math.sin(Math.PI * w) ** .5); ust.lerp(u0, 1 - w).normalize(); }
      kam.position.copy(g); kam.up.copy(ust); kam.lookAt(h); pim.forEach(m => m.scale.setScalar(m.position.distanceTo(g) * .0085)); kam.near = Math.max(.0005, (g.length() - 1) * .05); kam.updateProjectionMatrix(); kam.updateMatrixWorld(); gunes.position.copy(g).addScaledVector(KUZEY, 1.5).add(new T.Vector3(1, 0, 1).multiplyScalar(.6));
      const p = yer(k), y = p.clone().normalize(), i0 = yon(k), yan = i0.clone().cross(y).normalize(), don = sik(yon(k + .02).sub(yon(k - .02)).dot(yan) * 5, -.75, .75), m = new T.Matrix4().makeBasis(yan, yan.clone().cross(i0), i0.clone().negate()); ucak.quaternion.setFromRotationMatrix(m).multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 0, 1), -don));
      ucak.position.copy(p); ucak.scale.setScalar(p.distanceTo(g) * .055); tup.setDrawRange(0, Math.max(0, Math.floor(k * KN - p.distanceTo(g) * .05 / tup.parameters.path.getLength() * KN)) * KY * 6);
      const gd = kutu.offsetWidth ? tuval.offsetLeft : 0, gu = tuval.offsetTop; adlar.forEach((d, n) => { const v = pim[n].position.clone(), gor = v.clone().normalize().dot(g.clone().sub(v).normalize()) > .03; v.project(kam); const ic = gor && v.z < 1 && Math.abs(v.x) < .98 && Math.abs(v.y) < .98; d.style.visibility = ic ? '' : 'hidden';
        if (ic) { const W = d.offsetWidth, X = sik((v.x + 1) / 2 * en - W / 2, en * .04, en * .96 - W), Y = (1 - v.y) / 2 * boy + d.offsetHeight * .5; d.style.transform = `translate(${gd + X}px,${gu + Y}px)`; } });
      R.render(sahne, kam);
    };
  })();
  return {hazir, km, ciz: t => cizer?.(t)};
}

/** Düz harita (Mercator). kamera: [[sn, enlem, boylam, genişlikDerece], …]; renk: {Turkey: [[sn, 'renk'], …]}; yollar: [{rota, bas, sure}]; yerler: [[enlem, boylam, 'ad', sn]].
 *  stil: harita-stil.js'teki adlardan biri (atlas, antika, gece, plan, el-cizimi, kolaj, yalin, haber, nokta); verilmezse görünümün renkleriyle yalın çizim.
 *  Stilde renk değeri 'vurgu' / 'vurgu2' olabilir (stilin kendi vurgusu), renkler stilin renklerinin üstüne yazar; titreme: el-cizimi çizgisi saniyede kaç kez yeniden çizilsin (0 = sabit). */
export function duzHarita(tuval, {kamera, renk = {}, yollar = [], yerler = [], renkler = {}, stil, titreme = 0}) {
  if (stil !== undefined) return stilliHarita(tuval, {kamera, renk, yollar, yerler, renkler, stil, titreme}, ulkeler().then(u => { adDenetle(u, renk); return u; }), renkOku);
  let U, P; const D = Math.PI / 180, iz = ([b, e]) => [(b + 180) / 360, (1 - Math.log(Math.tan(Math.PI / 4 + sik(e, -84, 84) * D / 2)) / Math.PI) / 2], c = () => tuval.getContext('2d'); let r;
  const hazir = ulkeler().then(u => { adDenetle(u, renk); U = u; P = u.map(k => { const p = new Path2D(); for (const y of k.parcalar) for (const h of y) { h.forEach((n, i) => { const [a, b] = iz(n); i ? p.lineTo(a, b) : p.moveTo(a, b); }); p.closePath(); } return p; });
    r = {deniz: '--zemin', kara: '--kart', sinir: '--yazi', iz: '--ana', yer: '--vurgu', ...renkler}; for (const k in r) r[k] = renkOku(tuval, r[k]); tuval.width = tuval.clientWidth * devicePixelRatio; tuval.height = tuval.clientHeight * devicePixelRatio; });
  const ciz = t => { if (!P) return; const x = c(), {width: W, height: H} = tuval, al = i => anahtar(t, kamera.map(k => [k[0], i < 3 ? k[i] : Math.log(k[3])])), g = Math.exp(al(3)) / 360, [mx, my] = iz([al(2), al(1)]), o = W / g, nk = n => { const [a, b] = iz(n); return [(a - mx) * o + W / 2, (b - my) * o + H / 2]; }, b = Math.min(W, H) / 100;
    x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = r.deniz; x.fillRect(0, 0, W, H); x.setTransform(o, 0, 0, o, W / 2 - mx * o, H / 2 - my * o); x.lineJoin = 'round';
    P.forEach((p, i) => { x.fillStyle = r.kara; x.fill(p, 'evenodd'); for (const [z, k] of renk[U[i].ad] ?? []) { x.globalAlpha = oran(t, z, z + .6); x.fillStyle = renkOku(tuval, k); x.fill(p, 'evenodd'); x.globalAlpha = 1; } x.lineWidth = b * .16 / o; x.strokeStyle = r.sinir; x.globalAlpha = .45; x.stroke(p); x.globalAlpha = 1; });
    x.setTransform(1, 0, 0, 1, 0, 0); x.lineCap = 'round';
    for (const {rota, bas, sure = 1.5} of yollar) { const k = egri.yumusak(oran(t, bas, bas + sure)) * (rota.length - 1); if (!k) continue; x.beginPath(); let u; for (let i = 0; i < k; i++) { const [a, d] = [nk([rota[i][1], rota[i][0]]), nk([rota[i + 1][1], rota[i + 1][0]])], q = Math.min(1, k - i), kx = (a[0] + d[0]) / 2 + (d[1] - a[1]) * .18, ky = (a[1] + d[1]) / 2 - Math.abs(d[0] - a[0]) * .18; if (!i) x.moveTo(...a); for (let s = 1; s <= 30; s++) { const w = s / 30 * q; u = [(1 - w) ** 2 * a[0] + 2 * w * (1 - w) * kx + w * w * d[0], (1 - w) ** 2 * a[1] + 2 * w * (1 - w) * ky + w * w * d[1]]; x.lineTo(...u); } } x.lineWidth = b * .9; x.strokeStyle = r.iz; x.stroke(); x.beginPath(); x.arc(...u, b * 1.1, 0, 7); x.fillStyle = r.iz; x.fill(); }
    for (const [e, l, ad, z = 0] of yerler) { const k = egri.yavasla(oran(t, z, z + .4)); if (!k) continue; const [a, d] = nk([l, e]); x.beginPath(); x.arc(a, d, b * 1.3 * k, 0, 7); x.fillStyle = r.yer; x.fill(); x.lineWidth = b * .3; x.strokeStyle = r.sinir; x.stroke(); x.globalAlpha = k; x.font = `700 ${b * 4.4}px Archivo`; x.textBaseline = 'middle'; x.lineWidth = b * 1.1; x.strokeStyle = r.kara; x.strokeText(ad, a + b * 2.4, d); x.fillStyle = r.sinir; x.fillText(ad, a + b * 2.4, d); x.globalAlpha = 1; } };
  return {hazir, ciz};
}
