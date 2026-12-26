---
name: remotion-rehberi
description: Remotion (React ile kodla video) projesinde güvenilir kompozisyon, zamanlama, video/ses, altyazı, harita ve render için kısa kural kitabı; resmî belgelerden derlendi. "Remotion", "React ile video", "remotion render", "TikTok altyazısı", "animasyonlu harita", "rota animasyonu", TransitionSeries dendiğinde ya da projede remotion paketi varsa kullan. Yeni işte varsayılan motor hyperframes'tir; hareket kararları tek-plan-hareket'te.
---

# Remotion rehberi

Kaynak: remotion.dev/docs; okundu: 26.12.2026, sürüm 4.0.551 (ilk okuma 25.12). Buradaki kod parçaları çalıştırılmadı; ilk işte tek kareyle sına. Remotion hızlı değişir: burada olmayan ya da hata veren API için belge sayfasının sonuna `.md` ekleyip oku (`https://www.remotion.dev/docs/timing.md`), projede kurulu sürümle karşılaştır.

**Lisans:** kişi ve en çok 3 kişilik şirket için ücretsiz, ticari kullanım dahil; daha büyüğü ücretli lisans ister (`/docs/license/pricing`).

## Temel kural: kare, karenin numarasından çıkar
Render birçok sekmede aynı anda, sırasız yürür. Bu yüzden:
- Hareket `useCurrentFrame()` ile hesaplanır. CSS `transition`/`animation`, `setTimeout`, `requestAnimationFrame` render'da kayar.
- `Math.random()` yerine `random('tohum')`.
- `interpolate` aralık dışında sürer; tutması için iki uca `'clamp'` ver.
- `spring` 0. karede başlar; gecikme için `frame - 20` geçir, `fps`'i `useVideoConfig()`'ten al. Sekmesin istiyorsan `damping`'i yükselt (varsayılan 10).
- Süreleri saniyeyle düşün, `sn * fps` yaz.

## Zamanlama
Öğeler zaman özelliklerini doğrudan alır: `from`, `durationInFrames`, `trimBefore`, `playbackRate`, `loop` (`Interactive.Div`, `AbsoluteFill`, `Img`, `Video`, `Audio`…). `<Sequence>`'i doğrudan kullanmak artık önerilmiyor; eski kodda görünce bozma.
İçerideki `useCurrentFrame()` öğenin kendi başlangıcından sayar.
Sahne geçişi: `@remotion/transitions` → `TransitionSeries`. `Transition` iki sahneyi bindirdiği için toplam süreyi **kısaltır**; `Overlay` kısaltmaz. Kompozisyon süresini buna göre hesapla.

## Varlıklar ve veri
- Dosyalar `public/`'te, `staticFile('ad.png')` ile. Adı kendin kodlama, `staticFile` kodlar.
- Video ve ses için `@remotion/media`'nın `<Video>` ve `<Audio>`'su. ProRes, H.265 gibi desteklenmeyen kaynakta `<OffthreadVideo>` (`remotion`).
- Süre veriden geliyorsa (ses uzunluğu, liste) `calculateMetadata`; render'dan önce bir kez çalışır.
- Bileşen içinde beklenen iş: `useDelayRender()`. Tutamacı `useState(() => delayRender('ne bekleniyor'))` ile **bir kez** aç, başarıda `continueRender`, hatada `cancelRender`. 30 saniyede kapanmazsa render düşer.

## Altyazı
`@remotion/captions`: `{text, startMs, endMs, timestampMs, confidence}` dizisi → `createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds: 1200})` → `pages`. Kelimeler arası boşluk sonraki kelimenin **başına** yazılır (`' dünya'`), kapsayıcıda `whiteSpace: 'pre'`. Konuşulan kelimeyi sayfadaki `tokens[].fromMs/toMs` ile vurgula. Zamanlar bitmiş ses dosyasından alınır.

- **SRT'den:** `parseSrt({input})` aynı diziyi verir; satır zamanlıdır, kelime vurgusu yoktur.
- **Sesten:** `@remotion/install-whisper-cpp` → `transcribe({inputPath, whisperPath, whisperCppVersion, model, tokenLevelTimestamps: true})`; girdi 16 bit 16 kHz WAV olmalı. Türkçe için `.en` ile bitmeyen model seç.

## Görüntü ve ses işleri
| İş | Araç |
|---|---|
| Yazıyı kutuya sığdır · ölç | `@remotion/layout-utils`: `fitText({text, withinWidth, fontFamily, fontWeight})` · `measureText`. Yazı tipi yüklendikten sonra çağır; ölçü önbelleğe alınır |
| Yazı tipi | `@remotion/google-fonts/<Ad>` → `loadFont('normal', {weights: ['700'], subsets: ['latin', 'latin-ext']})`; ğ ş ı için `latin-ext` gerekir |
| Yerel yazı tipi dosyası | `@remotion/fonts` (4.0.164+): dosya `public/`'te, modül düzeyinde `loadFont({family: 'Ad', url: staticFile('ad.woff2'), weight: '700'})`. Render'ı kendisi bekletir, dosya yüklenemezse render düşer. Adres prop'tan geliyorsa `useEffect` içinde çağır ve `delayRender` tutamacıyla beklet |
| El çizimi vurgu | `@remotion/rough-notation` (4.0.490+): `<Highlight>`, `<Underline>`, `<Circle>`, `<Box>`, `<Bracket>`, `<StrikeThrough>`, `<CrossedOff>` yazıyı sarar; `progress` 0–1'i kareden ver, biçim `seed` ile sabitlenir |
| DOM ölçümü | Önizleme tuvali CSS ölçeğiyle küçültülür, `getBoundingClientRect()` ölçekli değer döner: sonucu `useCurrentScale()`'e böl (4.0.111+; render'da 1 döner) |
| Çizginin çizilmesi | `@remotion/paths`: `evolvePath(k, d)`; `k`'yı 0–1'de tut |
| Müziğe tepki | `useAudioData` ya da uzun dosyada `useWindowedAudioData` → `visualizeAudio({fps, frame, audioData, numberOfSamples})`. Sol uç bas; dB'ye çevirip düzle. Ses kaydırıldıysa `frame`'i de kaydır |
| Ses/video süresi ve ölçüsü | Mediabunny: `new Input({formats: ALL_FORMATS, source: new UrlSource(src)})` → `computeDuration()`, `getPrimaryVideoTrack()` → `getDisplayWidth()` / `getDisplayHeight()`; tarayıcıda ve Node'da çalışır, `calculateMetadata` içinde çağır. Dosya CORS'a takılıyorsa `@remotion/media-utils` `getVideoMetadata()`. `@remotion/media-parser` bırakılıyor |
| Sessizlik kesme | `@remotion/renderer`: `getSilentParts({src, noiseThresholdInDecibels, minDurationInSeconds})`; mutlak yol ister, Node'da çalışır |
| Kırpma | `<Video cropLeft cropRight cropTop cropBottom>`, 0–1 oran (4.0.500+) |
| Renk ve efekt | `@remotion/effects`, `effects` özelliğiyle `<Video>`, `<Img>`, `<Solid>`, `<Gif>` üstünde (4.0.464+); renk düzeltme, LUT: [`references/kurgu-isleri.md`](references/kurgu-isleri.md). `@remotion/light-leaks` kaldırılıyor, yerine `lightLeak()` efekti |
| Bulanıklık | `<CameraMotionBlur shutterAngle samples>` renkleri bozar, `samples`'ı düşük tut · iz için `<Trail layers lagInFrames trailOpacity>`. İçerik `AbsoluteFill` olmalı |
| Saydam video | `<Video>` alfa kanalını okur (WebGL ister); siyah zeminli kaynakta `mixBlendMode: 'screen'`. Saydam **çıkış** (ProRes 4444, alfalı WebM) ve özneyi ayırıp yazıyı arkasına koymak: [`references/kurgu-isleri.md`](references/kurgu-isleri.md) |
| Lottie · GIF | `<Lottie animationData>` (nesneyi sabit tut, yoksa baştan başlar) · `@remotion/gif` `<Gif>` |
| Değiştirilebilir video | `defaultProps` satır içi yazılır; sınır ve seçenek gerekiyorsa Zod şeması; süre ve ölçü `calculateMetadata`'dan. Render'da `--props` bunları ezer |

## Harita
[`references/harita.md`](references/harita.md): MapLibre, sabit harita levhası mı her kare `jumpTo` mu, rota çizimi, kameranın rotayı izlemesi, karo kullanım koşulları.

## 3B
[`references/3b.md`](references/3b.md): `@remotion/three`. `<ThreeCanvas>` `width` ve `height` ister; hareket `useCurrentFrame()`'den türer, `useFrame()` ile kendi kendine dönen animasyon render'da tutmaz.

## Render
```
npx remotion still <id> kare.png --frame=60
npx remotion render <id> taslak.mp4 --frames=0-90 --scale=0.5
npx remotion render <id> film.mp4 --scale=2 --crf=16
npx remotion render <id> film.mp4 --props=./props.json
npx remotion compositions
npx remotion upgrade
```
- `--props`: JSON metni (`--props='{"baslik": "Merhaba"}'`) ya da JSON dosyasının yolu; değer JSON'a çevrilebilir bir nesne olmalı. Windows kabuğunda satır içi JSON bozulur, dosya ver.
- `compositions` kompozisyon kimliklerini listeler; kimlik verilmeden çağrılan `render`, etkileşimsiz ortamda hata verip listeyi basar.
- `upgrade` bütün Remotion paketlerini (ve `zod`, `mediabunny` gibi yardımcıları) birlikte yükseltir; belirli sürüm için `--version`. `npm update` kullanma: ilgisiz bağımlılıkları da yükseltir.

Önce her sahneden bir `still`, sonra kısa aralık, en son bütün film. WebGL kullanan sahnede `--gl=angle` dene; ekran kartı bellek hatasında `--concurrency` düşür.
Titreme (kareler arası sıçrama) neredeyse her zaman temel kuralın ihlalidir: CSS animasyonu, tohumsuz rastgele ya da yüklenmesi beklenmeyen varlık ara.
