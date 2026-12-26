# İşe göre yol

## Ürün demosu ve ekran kaydı
1. Uygulama açıkken adım listesi yaz (biçimi `ekran_kaydet.mjs` başında). Önce boş ekran, sonra tek iş: baştan sona bir kullanıcının yaptığı iş.
2. `ekran_kaydet` sayfanın saatini kendisi yürütür: yavaş makinede de animasyonlar düzgün çıkar. Kayıtta gerçek müşteri verisi varsa kaydetme, örnek veri kur.
3. `f.kayit()` ile oynat. Bekleme anlarını `bas`/`hiz` ile geç; tıklamadan önce izleyici düğmeyi görmüş olmalı.
4. Kayıt küçük kalıyorsa arayüzü yeniden kur: tek kartı HTML olarak yaz, `imlec` ve `git` ile oynat. Telefonda okunan budur.

## Uçuş ve harita
- `ucus(tuval, {rota: [[enlem, boylam, 'ad'], …], bas, sure, kamera: [[0, 'uzay'], [1.6, 'takip'], [6, 'uzay']], vurgu: {Turkey: '--ana'}})`, sonra `f.bekle(h.hazir).ciz(h.ciz)`; `h.km` gerçek büyük çember uzunluğudur. Ara nokta eklenince uçak dönüşte yatar.
- Kamera: `uzay` bütün rota, `takip` arkadan, `yan` yandan. İki geçiş arası en az 1,5 sn.
- `duzHarita(tuval, {kamera: [[sn, enlem, boylam, genişlikDerece]], renk, yollar, yerler, stil})`: ülke boyama ve yay çizgi. `stil` dokuz hazır görünüşten birini seçer: [`harita-stilleri.md`](harita-stilleri.md).
- Sınırlar Natural Earth'ündür; tartışmalı bölgede hangi sınırı gösterdiğini kontrol et. Tarihsel harita değildir: eski olayda bugünkü sınırı göstermek yanlış bilgi olabilir.
- Arazi, sokak ya da şehir binası gerekiyorsa bu motor yetmez; karo sağlayıcısı, anahtar ve kullanım izni ister. Kullanıcıya sor.

## Müziğe göre kurgu
`muzik_harita` → `olcuBaslari` sahne geçişleri, `vuruslar` küçük hareketler, `bolumler` renk ya da kamera değişimi. Her vuruşa kesme; ölçü başlarından seç, düşüşten (düzeyin arttığı sınır) hemen önce hareketi durdur.
Çalgı ayrımı gerekiyorsa önce stem çıkar, aracı her stem'de ayrı çalıştır.

## Anlatımlı film
Onaylı metin → ses → altyazı (`altyazi.py`; Whisper JSON'u, SRT, VTT) → hareketleri kelime saniyelerine yerleştir. Müzikte `kis` aralıkları altyazının dolu yerleridir.
21 harf/sn'den hızlı satırı araç söyler; metni kısalt, yazıyı küçültme.

## 3B
Tek nesnenin filmi `nesne-filmi`'dir. Bu motorda `f.ciz` içinde three.js çalıştır, `preserveDrawingBuffer: true` ver.
- **Kalabalık:** aynı şeyin yüzlercesi için `InstancedMesh`; her örneğin yeri ve gecikmesi `zar(i)` ve sıra numarasından çıkar.
- **Zincirleme olay (domino, düşen taşlar):** fizik motoru çalıştırma. `i`. parça `t_i = t_0 + i·gecikme` anında başlar, açısı `f(t − t_i)`'dir; gerekirse hareketi baştan küçük adımlarla hesaplayıp tabloya yaz, kareyi tablodan oku.
- **Blender modeli:** GLB verip `GLTFLoader` ile yükle, `f.bekle` ile beklet; canlandırmayı `mixer.setTime(t)` ile zamana bağla.
  Yükleyici kendi içinde çıplak `three` adını ister; sayfanın başına, modül betiğinden önce eşleme koy, yoksa `Failed to resolve module specifier "three"` alırsın:
  `<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>`
  Sonra `import * as THREE from 'three'` ve `import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'`. Eşlemeli sayfada three'yi hep `'three'` adıyla al; `/three/build/three.module.js` yoluyla ikinci kez alma.

## Denetim kalırsa
| Söylenen | Bak |
|---|---|
| aynı an iki farklı kare | tohumsuz rastgele, `+=` ile biriken değer, paylaşılan ve yerinde değişen vektör, beklenmeyen dosya |
| film hareket etmiyor | hareketler tek ana yığılmış ya da kamera tek başına |
| yazı küçük / kısa süre | kelime azalt; sığmıyorsa iki sahneye böl |
| görüntü donuyor | bilinçli duruşsa `--donuk 4`, değilse duruşa küçük bir olay ver |
| ses düzeyi düşük | seyrek, tek tük ses; müzik ya da ortam sesi ekle, yalnız sesi yükseltme |
| siyah ekran | karanlık açılış bilinçliyse not et (`kibrit-2b` öyle); akışta izleyici siyah kareyi geçer, ilk karede bir ışık bırak |
| sessizlik | bilinçliyse not et; `dosyaSes` ile müzik ya da ortam sesi yoksa film yarım durur |
| korunan bölüm değişti | ortak değişkeni (görünüm, süre, kamera) değiştirmişsindir; yalnız yeni bölüme taşı |
