// three.js için küçük sahne takımı. İçe aktarma yapmaz: her işlev THREE'yi (T) ilk parametre olarak alır.
// Ölçüler sahne birimi, noktalar düz dizi ([x, y] ya da [x, y, z]). Parlama, alan derinliği, mercek efekti yok: ışık tasarımla kurulur.

/** Bütün kenarları yuvarlatılmış kutu; merkezi orijinde. */
export function yuvarlakKutu(T, en, boy, derinlik, yaricap = .1, dilim = 6) {
  const r = Math.min(yaricap, en / 2, boy / 2, derinlik / 2), x = en / 2 - r, y = boy / 2 - r, s = new T.Shape();
  [[x, y], [-x, y], [-x, -y], [x, -y]].forEach(([a, b], i) => s.absarc(a, b, r, i * Math.PI / 2, (i + 1) * Math.PI / 2));
  return new T.ExtrudeGeometry(s, {depth: derinlik - 2 * r, bevelThickness: r, bevelSize: r, bevelOffset: -r, bevelSegments: dilim, curveSegments: dilim}).center();
}
/** Torna: profil = [[yarıçap, yükseklik], …] aşağıdan yukarı; y ekseni çevresinde döndürülür. */
export const torna = (T, profil, dilim = 64) => new T.LatheGeometry(profil.map(p => new T.Vector2(...p)), dilim);
/** Boru: yol = [[x, y, z], …] noktalarından geçen yumuşak eğri boyunca. */
export const boru = (T, yol, yaricap = .05, {dilim = 64, kenar = 12, kapali = false} = {}) =>
  new T.TubeGeometry(new T.CatmullRomCurve3(yol.map(p => new T.Vector3(...p)), kapali), dilim, yaricap, kenar, kapali);
/** Kalın levha: kose = [[x, z], …] çevresi yere yatar, kalınlık yukarı doğrudur (alt yüz y = 0); pah kenarı kırar. */
export function levha(T, kose, kalinlik = .1, pah = 0) {
  const s = new T.Shape(kose.map(([x, z]) => new T.Vector2(x, -z)));
  return new T.ExtrudeGeometry(s, {depth: kalinlik - 2 * pah, bevelEnabled: pah > 0, bevelThickness: pah, bevelSize: pah, bevelOffset: -pah, bevelSegments: 3}).rotateX(-Math.PI / 2).translate(0, pah, 0);
}
/** Gölge alan yuvarlak zemin (y = 0). */
export function zemin(T, {yaricap = 14, renk = '#4a3527', puruz = .55} = {}) {
  const z = new T.Mesh(new T.CircleGeometry(yaricap, 64), new T.MeshStandardMaterial({color: renk, roughness: puruz}));
  z.rotation.x = -Math.PI / 2; z.receiveShadow = true; return z;
}
/** Yumuşak temas gölgesi: ortası koyu, kenarı saydam leke. Nesnenin altına koy; nesne yükseldikçe
 *  golge.scale.setScalar(1 + h) ve golge.material.opacity = 1 / (1 + 3 * h) ile t'den hesapla. */
export function temasGolgesi(T, {yaricap = 1, koyuluk = .5} = {}) {
  const n = 64, v = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) v[(y * n + x) * 4 + 3] = 255 * koyuluk * Math.max(0, 1 - Math.hypot(x + .5 - n / 2, y + .5 - n / 2) / (n / 2)) ** 2;
  const d = new T.DataTexture(v, n, n); d.magFilter = d.minFilter = T.LinearFilter; d.needsUpdate = true;
  const g = new T.Mesh(new T.PlaneGeometry(2 * yaricap, 2 * yaricap), new T.MeshBasicMaterial({map: d, transparent: true, depthWrite: false}));
  g.rotation.x = -Math.PI / 2; g.position.y = .002; return g;
}

// [tür, renk, şiddet, odağa göre yer, gölge verir mi, spot açısı, spot kenar yumuşaklığı]; 'gok'ta dördüncü alan yer rengidir.
export const ISIKLAR = {
  uclu: [['spot', '#ffd9a8', 160, [3, 6, 3], true], ['yon', '#6fa8ff', 1.6, [-4, 2, -4]], ['ortam', '#8090a8', 1.6]],       // sıcak anahtar, soğuk kenar, dolgu
  tepe: [['spot', '#fff1dc', 220, [0, 8, .01], true, .42, .6], ['ortam', '#8090a8', .15]],                                 // tek tepe ışığı
  yan: [['yon', '#ffe2c0', 3.2, [7, 1.2, .5], true], ['ortam', '#8090a8', .12]],                                           // yandan sert
  siluet: [['yon', '#bcd4ff', 4, [0, 2.5, -7], true], ['ortam', '#8090a8', .05]],                                          // arkadan; ön yüz karanlık
  studyo: [['gok', '#ffffff', 1.6, '#b8b0a8'], ['spot', '#ffffff', 90, [2.5, 6, 4], true, .7, 1], ['yon', '#ffffff', .8, [-5, 3, 2]]],  // yumuşak, az karşıtlık
};
/** Işık kurulumu: isikKur(T, sahne, 'uclu', odak) → {grup, odakla(vektör)}. Işıklar odağı izler; odak değişince odakla(v) çağır. */
export function isikKur(T, sahne, ad, odak) {
  if (!ISIKLAR[ad]) throw new Error('ışık kurulumu yok: ' + ad + '. Olanlar: ' + Object.keys(ISIKLAR).join(', '));
  const grup = new T.Group(), kur = {grup, odakla(v) { grup.position.copy(v); return kur; }};
  for (const [tur, renk, guc, yer, golge, aci = .5, kenar = .8] of ISIKLAR[ad]) {
    const i = tur === 'spot' ? new T.SpotLight(renk, guc, 0, aci, kenar) : tur === 'yon' ? new T.DirectionalLight(renk, guc) : tur === 'gok' ? new T.HemisphereLight(renk, yer, guc) : new T.AmbientLight(renk, guc);
    if (i.target) { i.position.set(...yer); grup.add(i.target); if (golge) { i.castShadow = true; i.shadow.mapSize.set(2048, 2048); } }
    grup.add(i);
  }
  sahne.add(grup); return odak ? kur.odakla(odak) : kur;
}
