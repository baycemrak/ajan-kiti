# Remotion'da harita

> Harita ayarları MapLibre GL JS 6.23.1 kaynağından okundu (25.12.2026). Sabit levha bölümü 26.12.2026'da eklendi: MapLibre `MapOptions` ve Remotion 4.0.551 `/docs/maps` okundu. Buradaki kod birlikte **çalıştırılmadı**; ilk işte tek kareyle sına.

## Hangisi
- **Ülkeler arası uçuş, küre:** `film-atolyesi` → `ucus` ve `duzHarita`; anahtar ve internet istemez, çalıştırılıp sınandı. Çıkan MP4'ü Remotion'a `<Video>` olarak koyabilirsin.
- **Mapbox, MapTiler, Google:** hepsi anahtar ve hesap ister; ücret, atıf ve video izni sağlayıcının güncel koşulundan okunur. MapTiler stili MapLibre ile açılır, aşağıdaki kod aynıdır.
- **Gerçek arazi ya da 3B şehir üstünde uçuş:** CesiumJS ve bir arazi/3B karo kaynağı. Karolar yüklenmeden kare alma, kamerayı `flyTo` ile değil her karede elle kur. Burada denenmedi.
- **Ülke/bölge sınırı, ok, vurgu:** harita kütüphanesi kullanma. GeoJSON → `d3-geo` → SVG `<path>`; keskin, hızlı, belirlenimci.
- **Sokak, arazi, yakınlaşan kamera:** MapLibre GL JS (BSD-3) ve kullanım hakkı belli bir karo kaynağı.
- **Tek duran harita üstünde rota:** haritayı bir kez görsel olarak al, üstüne SVG çiz.

## MapLibre'yi kareye bağlamak
Harita kendi zamanıyla yaşar; video için kendi canlandırması kapatılır, her kare elle konur.

```tsx
const [harita, setHarita] = useState<maplibregl.Map | null>(null);
const {delayRender, continueRender} = useDelayRender();
const [ilk] = useState(() => delayRender('harita yükleniyor'));
useEffect(() => {
  const m = new maplibregl.Map({container: kutu.current!, style: STIL, center: rota[0], zoom: 5,
    interactive: false, fadeDuration: 0, canvasContextAttributes: {preserveDrawingBuffer: true}});
  m.once('idle', () => { setHarita(m); continueRender(ilk); });
}, []);
useEffect(() => {
  if (!harita) return;
  const k = delayRender('harita karesi');
  harita.once('idle', () => continueRender(k));
  harita.jumpTo(kameraYeri(frame));
  harita.triggerRepaint();
}, [frame, harita]);
```
- `flyTo` ve `easeTo` değil `jumpTo`: yer, `frame`'den `interpolate` ile hesaplanır.
- Kutunun eni ve boyu piksel olarak verilir ve `position: absolute` olur; sıfır boylu kutu boş kare üretir.
- `fadeDuration: 0`, yazıların kareler arasında sönüp yanmasını önler.

## Sabit harita levhası (2B kaydırma ve yakınlaşma)
Kamera yalnız kayıyor ve yakınlaşıyorsa haritayı her karede yeniden çizdirme: en geniş kadrajı kaplayan büyük bir levhayı **bir kez** çizdir, sonra levhayı CSS dönüşümüyle oynat. Bu, belgede hazır tarif değildir; MapLibre seçeneklerinden kuruldu.

```tsx
<div style={{width, height, overflow: 'hidden', position: 'absolute'}}>
  <div style={{position: 'absolute', width: LEVHA_EN, height: LEVHA_BOY, transformOrigin: '0 0',
    transform: `translate(${-x * s + width / 2}px, ${-y * s + height / 2}px) scale(${s})`}}>
    <div ref={kutu} style={{position: 'absolute', width: LEVHA_EN, height: LEVHA_BOY}} />
    <svg width={LEVHA_EN} height={LEVHA_BOY} style={{position: 'absolute'}}>{/* rota, işaret */}</svg>
  </div>
</div>
```
- Harita bir kez kurulur (`jumpTo` yok, kare başına `delayRender` yok); `idle` gelince tutamaç bırakılır. `x`, `y`, `s` `frame`'den `interpolate` ile gelir.
- **Neden titremez:** levhada harita tek resimdir, kareler arasında değişebilecek bir şey kalmaz; render da hızlanır (her karede `idle` beklenmez). Her kare `jumpTo`'da ise harita her karede yeniden hesaplanır: yazı yerleşimi ve karo düzeyi kareden kareye değişebilir (akıl yürütme; belgede ölçülmüş bir karşılaştırma yok, bizde de sınanmadı).
- **Rota ve işaretler levhanın ölçüsünde çizilir:** harita hazır olunca her nokta `harita.project([boylam, enlem])` ile levha pikseline çevrilir, bir kez; SVG levhayla birlikte döner. Çizgi kalınlığı sabit kalsın istiyorsan `strokeWidth`'i `s`'e böl.
- **Levha ölçüsü:** tuval, kutunun ölçüsü × `pixelRatio` kadardır ve varsayılan üst sınır 4096×4096'dır (`maxCanvasSize`); aşılırsa MapLibre hata vermez, piksel oranını sessizce düşürür ve görüntü yumuşar. `pixelRatio: 1` ver, levhayı en çok 4096 yap; sınırı yükselteceksen ekran kartının doku sınırını geçme.
- **`s` 1'i geçmesin.** Levha resimdir: büyütülünce bulanır. En yakın kadraj `s = 1`, en geniş kadraj `s = çıktı eni / levha eni`. 1080p çıktıda 4096'lık levha ≈ 2,1 kat yakınlaşma verir; 4K çıktıda pay kalmaz.

| Hareket | Yöntem |
|---|---|
| Kaydırma, 2 kata kadar yakınlaşma, 1080p | Sabit levha |
| Tek duran harita üstünde rota | Sabit levha (dönüşümsüz) |
| 2 katı aşan yakınlaşma (ülke → sokak), 4K çıktı | Her kare `jumpTo`; yeni ayrıntı ancak böyle yüklenir |
| Eğim (`pitch`), yön değişimi (`bearing`), arazi, küre | Her kare `jumpTo` (3B kamera); levha döndürülürse yazılar da döner ve yan yatar |
| Yakınlaşırken yazı boyu sabit kalmalı | Her kare `jumpTo`; levhada yazı haritayla birlikte büyür |

Her kare `jumpTo` yolunda: `fadeDuration: 0`, `interactive: false`, render `--gl=angle --concurrency=1` ile; bileşene `map.remove()` temizliği yazma, render döngüsünü bozabilir (`/docs/maps`).

## Rota
- Çizgiyi eşit aralıklı noktalara böl; ilerleme `k` (0–1) için ilk `k` kadarını GeoJSON kaynağına `setData` ile ver. Uçta kalan parçayı iki nokta arasında orantıla, yoksa çizgi zıplar.
- Uzun mesafede düz çizgi yanlış okunur: büyük çember yayı (`d3-geo` `geoInterpolate`).
- Kamera ucun 10–15 kare gerisinden gelir; yön, tek noktadan değil önündeki birkaç noktanın ortalamasından alınır.

## Haklar
- OpenStreetMap verisi görünür kaynak yazısı ister. OSM'nin kendi karo sunucusu toplu indirmeyi ve önden çekmeyi yasaklar; video render'ı için kullanma, kendi karo dosyanı ya da sözleşmesi uygun bir sağlayıcıyı seç.
- Sağlayıcının anahtarı ortam değişkeninde durur; video kullanım izni sağlayıcının koşullarından okunur ve projenin kaynak dosyasına yazılır.
