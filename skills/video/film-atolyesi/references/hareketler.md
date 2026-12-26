# Hareketler

`const f = film({sure, fps, bicim, gorunum, metin, dil, adim, yavaslat})`. Bütün çağrılar zincirlenir. Zaman saniye, mesafe `--b` birimidir.
`adim: 12` saniyede 12 çizim yapar (çizgi film, stop-motion); kamera akıcı kalır.

| Çağrı | Ne yapar |
|---|---|
| `giris(s, t, {tur, parca, gecikme, sure, e, ses, guc})` | yuksel, in, sol, sag, buyu, carp, maske, perde, iris, odak, devril, savrul, soluk. `parca: 'kelime'` ya da `'harf'` |
| `cikis(...)` | aynı türlerle geri |
| `git(s, t, {x, y, olcek, don, opak})` | yeni hâle geçer, orada kalır; aynı öğede zaman sırasıyla |
| `tasi(a, b, t)` | a, b'nin yerine ve boyuna dönüşür; iki sahneyi bağlar |
| `kamera([[sn, hedef, yakınlık, dönüş, eğri], …], {el})` | hedef seçici ya da `[0–1, 0–1]`; hedefi kadraja sığdırır. `el`: el titremesinin genliği, `--b` birimi (varsayılan `.25`; `el: 0` sabit ayaklı kamera, yavaş yakınlaşmada titreme istenmiyorsa) |
| `sarsinti(t, güç)` | darbe |
| `imlec([[sn, hedef, 'tik'], …])` · `bas(s, t)` | yay çizen imleç, tıklama halkası, basılan düğme |
| `sayac(s, t, {son, ondalik, on, ek})` | dilin sayı biçimiyle (1.340 / 1,340) |
| `daktilo` · `vurgula` · `cizgi` · `cubuk` | harf harf yazı · altını çizme · SVG yolu · grafik sütunu |
| `karsilastir(ust, t, {kadar})` | önce/sonra perdesi |
| `akis` · `yuz` | sürekli kayma · hafif salınım |
| `kayit(tuval, klasör, t, {hiz, yakin})` | ekran kaydını imleç ve tıklama yakınlaşmasıyla oynatır |
| `altyazi(dizi ya da yol)` | kelime vurgulu; kameradan bağımsız |
| `ciz(t => …)` | kendi canvas/three.js/grafik çizimin; Promise dönebilir |
| `dosyaSes(url, t, {duzey, kis: [[a, b]]})` | müzik ya da anlatım; `kis` aralığında müzik kısılır |
| `ses((oda, ctx) => …)` · `sus(a, b)` · `olay(t, tür)` | elle ses · sessizlik · hareketi olmayan ana ses |
| `bekle(promise)` | dosya yüklenmeden kare alınmaz |

Olay türleri: gel, git, tik, tus, bas, cizgi, gecis, carp. Sesin malzemesi görünümden gelir (kâğıt, ahşap, cam, metal, taş, plastik, su, daktilo).
`render.mjs olaylar film.html` saniye listesini verir; gerçek kayıt koyacaksan (`real-sound`, `earshot`) o listeye göre yerleştir.

## İkinci dil
`metin: {tr: {…}, en: {…}}` ve sayfada `data-m="anahtar"`. Cümle uzuyorsa `yavaslat: {en: [[0, 0], [2.6, 3.2], [9, 10]]}` (ana saniye → yeni saniye); hareketler ve sesler birlikte esner.
Altyazı bitmiş sesin saatini izler, `yavaslat`'tan etkilenmez.

## Işık zeminleri (`/kit/isik.js`)
`f.ciz(isik(tuval, 'ipek'))` — ipek, sivi, huzme, dalga; `'isi'` metin ister: `{metin: 'KOR', renkler: [zemin, orta, parlak]}`. Renk verilmezse görünümden alır. Örnek: `ornek/hareketler.html`.

## Ağırlık: hamle ve eğriler (`/kit/kit.js`)
`ciz(t => …)` içinde ve nesne filminde kullanılır; `e` alan her harekete eğri olarak da verilir (`giris(s, t, {e: egri.otur})`).

| Çağrı | Ne yapar |
|---|---|
| `hamle(t, a, b, bas, sure, {hazirlik, artci, frekans, sonum, artciSure, e})` | a'dan b'ye gider. `hazirlik`: önce ters yöne çekilir (yolun oranı, sürenin ilk çeyreği). `artci`: varınca hedef çevresinde sönerek sallanır (yolun oranı; `frekans` 3 Hz, `sonum` 5, `artciSure` 0,6 sn), sonra tam b'de durur. İkisi 0 iken düz geçiş |
| `egri.firla(k)` | hızlı çıkar, yavaş varır |
| `egri.dus(k, sekme, geri)` | yerçekimiyle hızlanır; `sekme` kez zıplar, her sekmede hızın `geri` (0,5) kadarı kalır |
| `egri.otur(k, asma)` | hedefi biraz aşıp yerine iner (`asma` 1,7 ≈ %10) |

## 3B sahne takımı (`/kit/sahne3b.js`)
İçe aktarma yapmaz; THREE ilk parametredir (`import * as T from 'three'`). Parlama, alan derinliği, mercek efekti yoktur.

| Çağrı | Döndürür |
|---|---|
| `yuvarlakKutu(T, en, boy, derinlik, yaricap, dilim)` | bütün kenarları yuvarlak kutu geometrisi, merkezde |
| `torna(T, [[yarıçap, y], …], dilim)` | profilin y ekseni çevresinde döndürülmüş cismi |
| `boru(T, [[x, y, z], …], yaricap, {dilim, kenar, kapali})` | noktalardan geçen eğri boyunca boru |
| `levha(T, [[x, z], …], kalinlik, pah)` | yere yatan kalın levha, alt yüzü y = 0 |
| `zemin(T, {yaricap, renk, puruz})` | gölge alan zemin (mesh) |
| `temasGolgesi(T, {yaricap, koyuluk})` | nesnenin altına konan yumuşak leke (mesh); yükseklikle `scale` ve `material.opacity` değişir |
| `isikKur(T, sahne, ad, odak)` → `{grup, odakla(v)}` | `uclu`, `tepe`, `yan`, `siluet`, `studyo`; ışıklar odağa göre durur, `odakla` hepsini birlikte taşır |

Sınama: `node betik/test_kit.mjs --three …/node_modules/three`.

## Kendi görünümün
`kit/gorunumler.js`'e bir satır ekle, `node betik/test_gorunum.mjs` ile karşıtlığını sına. Yeni yazı tipinde ğ ş ı İ ve ₺ var mı bak.
