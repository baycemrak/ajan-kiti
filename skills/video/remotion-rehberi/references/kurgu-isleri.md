# Kurgu işleri: saydam çıkış, renk, özne ayırma

> Okundu: 26.12.2026, Remotion 4.0.551 (`/docs/transparent-videos`, `/docs/prores`, `/docs/color-correction`, `/docs/effects`, `/docs/video-matting`, `/docs/video-matting-guide`, `/docs/video-matting/separate-video-layers`, `/docs/video-matting/node`, `/docs/video-matting/get-available-models`). Buradaki komut ve kodlar **çalıştırılmadı**; ilk işte 1 saniyelik parçayla sına.

## Saydam video çıkışı
Önce kompozisyonda dolu zemin olmamalı: Studio'da dama tahtası düğmesiyle bak. Kareler PNG alınır; JPEG'de alfa yoktur.

| Hedef | Komut eki | Not |
|---|---|---|
| Kurgu programı (Resolve, Premiere, Final Cut) | `--codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le`, çıktı `.mov` | Alfa yalnız `4444` ve `4444-xq` profilinde. Dosya büyüktür (4444 ≈ 330 Mb/sn); ProRes `--crf` almaz |
| Tarayıcı, web | `--codec=vp8` (ya da `vp9`) `--image-format=png --pixel-format=yuva420p`, çıktı `.webm` | Belge alfalı WebM desteğini Chrome ve Firefox için sayar; öbürleri için saydam olmayan ikinci sürüm çıkar |

- Kalıcı yapmak için `remotion.config.ts`: `Config.setCodec`, `setProResProfile`, `setVideoImageFormat('png')`, `setPixelFormat`. Kompozisyona özel varsayılan: `calculateMetadata` → `defaultCodec`, `defaultProResProfile`, `defaultVideoImageFormat`, `defaultPixelFormat`.
- İki sürüm tek bileşenden çıkar: `transparent` diye bir prop tanımla, zemini ona bağla, saydam olmayanı `--props='{"transparent": false}'` ile al.
- Lambda'da alfalı WebM parça sınırlarında kırpışabilir (parçalar ayrı kodlanır). Orada ProRes kullan ya da WebM'i yerelde tek geçişte al.
- Geri okurken: `@remotion/media` `<Video>` alfayı kendisi tanır. `<OffthreadVideo>`'da `transparent` özelliği açılmazsa alfa çıkışa geçmez; açmak render'ı biraz yavaşlatır.

## Renk düzeltme ve efekt
Renk işi `@remotion/effects` ile yapılır (4.0.464+, `npx remotion add @remotion/effects`, lisansı Remotion'ınkiyle aynı). Efekt bir işlevdir, `effects` dizisine konur; sıra dizideki sıradır.

```tsx
import {colorCorrection} from '@remotion/effects/color-correction';
import {lut} from '@remotion/effects/lut';
<Video src={staticFile('a.mp4')} effects={[
  colorCorrection({exposure: 0.25, contrast: 1.1, temperature: 0.1, vibrance: 0.2}),
  lut({content: kupMetni}),
]} />
```

| İş | Efekt |
|---|---|
| Temel ayar (pozlama, kontrast, sıcaklık, canlılık) tek yerde | `colorCorrection()`; tek tek: `brightness`, `contrast`, `saturation`, `exposure`, `whiteBalance`, `vibrance`, `hue`, `tint` |
| Soluk görüntünün ton aralığını açmak | `levels({blackPoint, whitePoint, gamma})` |
| Gölge, orta ton, parlak bölgeyi ayrı eğmek | `curves({points, channel, amount})` (4.0.537+); `points` 0–1 arası `[giriş, çıkış]` çiftleri, `channel: 'blue'` ile tek kanal |
| Hazır görünüm (`.cube` dosyası) | `lut({content})`: dosyanın metni ya da `@remotion/luts/<ad>` hazır tablosu |
| Yeşil perde | `colorKey({similarity})`; WebGL2 ister |
| Doku, bulanıklık, ışık | `noise`, `halftone`, `paper`, `vignette`, `blur`, `lensBlur`, `glow`, `dropShadow`, `chromaticAberration`, `lightLeak`… tam liste `remotion.dev/effects.md` |

- **Sıra:** önce düzeltme (`colorCorrection`, `levels`), en sonda görünüm (`lut`). Tersinde LUT yanlış girdiyle çalışır.
- **Nereye takılır:** `<Video>`, `<Img>`, `<Solid>`, `<Gif>`, `<AnimatedImage>`, `<CanvasImage>`, `@remotion/shapes` biçimleri (4.0.474+). Sıradan HTML öğesi efekt almaz; `<HtmlInCanvas>` içine sarılır.
- **Çözünürlük:** efekt zincirinin piksel ölçüsü `effectsOutputSize` ile verilir (4.0.536+); ayrıntı `/docs/effects/output-size`, burada okunmadı.
- Değeri kareden hesapla (`interpolate(frame, …)`), bütün film boyunca sabit kalan ayarı her plana kopyalama: ortak bir sabit diziye yaz.
- Belgenin renk yolu budur; CSS `filter` ile renk düzeltme belgede önerilmiyor, burada da kural olarak yazılmadı.

## Özneyi ayırma, yazıyı öznenin arkasına koyma
`@remotion/video-matting` (4.0.523+) bir videoyu iki WebM'e böler: **taban** (saydam değil, özne dahil özgün görüntü) ve **ön katman** (yalnız özne, alfalı VP9). Araya ne konursa öznenin arkasında kalır.

```
npm i --save-exact @remotion/video-matting@<remotion sürümün> @huggingface/transformers
```
```ts
const destek = await canUseVideoMatting({model: 'modnet'});
if (!destek.supported) throw new Error(destek.detailedReason);
const {base, foreground} = await separateVideoLayers({src, model: 'modnet', audio: 'base'});
const onKatman = await foreground.getBlob();   // diske yaz, sonra base.dispose(), foreground.dispose()
```
Dizilim üç katmandır, hepsi `position: absolute; inset: 0`:
1. `<Video src={staticFile('ozgun.mp4')} />` (ya da ayrılan taban)
2. yazı, grafik
3. `<Video src={staticFile('on-katman.webm')} muted />`

| Karar | Kural |
|---|---|
| Model | `modnet`: insan, 25,9 MB, Apache-2.0, varsayılan. `ben2-base`: genel özne, 219,1 MB, MIT, deneysel; çok daha fazla bellek ve `shader-f16` destekli WebGPU ister |
| Ses | `audio`: `base` (varsayılan), `foreground`, `both`, `none`. İki katman da sesliyse ses çiftlenir; ön katmanı `muted` tut |
| Kenar kalitesi | `videoBitrate` varsayılanı `very-high`; düşürmek saç ve kenar ayrıntısını bozar |
| Donanım | Ekran kartı şart; önce `canUseVideoMatting()`. Tarayıcı girdiyi çözebilmeli ve WebCodecs ile alfalı VP9 kodlayabilmeli |
| Node'da | ek olarak `mediabunny` ve `@mediabunny/server`, başta `registerMediabunnyServer()`. Linux arm64 desteklenmiyor; sunucusuz ortamda ekran kartı olmaz |
| Elle | Studio'da videoyu seç → **Remove background**; kaynağı saydam WebM ile değiştirir, özgünü korumak için önce katmanı çoğalt |

- **Arka planı bulandırma:** tabana `blur({radius})`, üstüne keskin ön katman. Taban özneyi de içerdiği için güçlü bulanıklık kenarda hale bırakır; yarıçapı düşür.
- **Arka planı değiştirme:** tabanı koyma, ön katmanı yeni zeminin üstüne koy. Ses tabanda kaldıysa ayrıca `<Audio>` ekle.
- **Yalnız özneye efekt:** efekti ön katmana ver (`glow`, `dropShadow`, renk düzeltme).
- Model dosyaları indirilir ve önbellekte kalır (Node'da yeri `env.cacheDir`); disk darsa işten sonra `removeVideoMattingModel()`. Kullanılan modelin adı ve lisansı projenin kaynak dosyasına yazılır.
- Ayırma render'dan **önce**, bir kez yapılır; çıkan WebM `public/`'e konur. Her render'da yeniden ayırma.
