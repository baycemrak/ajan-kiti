---
name: kaydirmali-site
description: Bir videoyu (MP4, MOV, WebM), kaydırdıkça kare kare oynayan tek sayfalık web sitesine çevirir; kareleri çıkaran betik ve çalışan sayfa şablonu içerir. "kaydırmalı site", "kaydırdıkça oynayan video", "videodan site yap", "Apple tarzı ürün sayfası", scrollytelling, scroll-driven video, animated website dendiğinde kullan. Film yoksa kaydırma desenleri de burada: katmanlı derinlik, kendini çizen yol, yana kayan şerit. Genel sayfa tasarımı design-taste-frontend'indir.
---

# Kaydırmalı site

Video sayfanın kahramanıdır: kaydırma çubuğu zaman çizgisi olur. Yazı, görüntüde o an olan şeyi söyler ve görüntünün boş yerinde durur.

## 1. Filmi tanı
`ffprobe` ile süre, ölçü ve kare hızına bak; 4×4 kare panosu çıkar. Yaz: olayın başladığı, döndüğü ve durduğu saniyeler · her durakta kadrajın boş yanı · telefonda (dikey, ortadan kırpılmış) özne kalıyor mu.
Kesmesiz, tek yönlü hareket en iyi sonucu verir. Sert kesme varsa yalnız iki kesme arasını al ya da kullanıcıya söyle. Videonun kullanım hakkı belirsizse yayından önce sor.

## 2. Kareleri çıkar
```
python3 betik/kare_cikar.py film.mp4 site/kareler --kare 120
```
`sablon/index.html`'i `site/` içine kopyala. Bütçe: geniş set ≤12 MB, dar set ≤5 MB (başlangıç değeri); betik aşımı söyler. Önce `--bas/--son` ile durgun baş ve sonu at, sonra kare sayısını, en son kaliteyi düşür.

## 3. Bölümleri yerleştir
Üç ile beş an yeter. Her an için `data-ac` / `data-kapa` değerini panodaki saniyeden hesapla: `(sn − bas) / (son − bas)`. İki yazı arasında yalnız görüntünün konuştuğu bir boşluk kalır.
`--uzunluk`: hareketli film için 100 kareye yaklaşık 400–500vh. Kaydırma yorucuysa kısalt.

| Kullanılan süre | `--kare` | `--uzunluk` | Not |
| --- | --- | --- | --- |
| 5 sn | 60 | 250–300vh | Tek olay, iki ya da üç bölüm |
| 10 sn | 120 | 500–600vh | Varsayılan; üç ile beş bölüm |
| 20 sn | 180 | 750–900vh | Kareler seyrekleşir (9/sn); hızlı hareket takılıyorsa süreyi kırp |
| 40 sn | 240 | 1000–1200vh | Sınırda: ağırlık bütçesini büyük olasılıkla aşar; önce filmi kısalt ya da iki sayfaya böl |

Başlangıç değerleridir; betiğin yazdığı ağırlık ve gerçek kaydırma hissi son sözü söyler. Betik, kaynakta olmayan kareyi çoğaltmaz.

Şablonun isteğe bağlı ayarları:
- **Okuma durağı** (`:root`'ta `--durak`, 0–.95, varsayılan .6): film bölüm merkezlerinde yavaşlar, aralarda hızlanır; ziyaretçi yazıyı okurken görüntü kaçmaz. Bölümün ortasında görünen kare değişmez (`data-ac`/`data-kapa` hesabı aynı kalır), yalnız oraya varış hızı değişir. .6'da merkezde hız 0,4 kat, iki bölümün ortasında 1,3 kat. `--durak: 0` doğrusal eşlemedir. Yazının açılıp kapanması ham kaydırma ilerlemesinden okunur.
- **Odak** (bölümde `data-odak-x`, `data-odak-y`, 0–1): kare ekrana sığmayıp kırpılırken o bölüm açıkken kadrajda kalacak nokta. Verilmezse .5/.5 (ortadan kırpma). İki bölüm arasındaki boşlukta odak yumuşakça kayar; bölümler bitişikse sıçrar, araya boşluk bırak.
- **İlerleme rayı** (`<div id="film" data-ray>`): altta ince çizgi ve "kare / toplam · bölüm adı". Ad, bölümün `data-ad`'ı, yoksa başlığıdır. Ekran okuyucudan gizlidir, düz akışta çizilmez.

Renk, yazı ve yerleşim bu filme göre seçilir: önce [references/gorunus.md](references/gorunus.md) (tasarım tezi kartı, imza öge, dört yazı–film yerleşimi, teslim denetimi). Genel sayfa kararları `design-taste-frontend` ile verilir. Fiyat, iletişim ve asıl bilgi filmin altında, düz akıştadır.

## Film yoksa: öbür kaydırma anları
Sayfanın kaydırdıkça olan **tek** bir anı olur; önce onu tek cümleyle yaz. Sonra [references/desenler/INDEX.md](references/desenler/INDEX.md)'den birini seç
ve `engine.md` ile birlikte oku: tek kaydırma döngüsü ve sabitlenen sahne (`engine`), tek görselden kesilmiş katmanlarla derinlik (`layers`), kendini çizen
yol, güzergâh ya da zaman çizgisi (`drawn`), yana kayan şerit (`reel`), büyük yazı (`type`), boş sayfa bırakmayan beliriş (`reveals`), dönen video (`video-hero`).
Kare dizisi için önce yukarıdaki kendi şablonumuz; `film.md` yalnız hız rampası gerekirse.
[references/ev-stili.md](references/ev-stili.md) bir kütüphanenin 317 işinden ölçülmüş sayılarıdır (zemin, yazı boyu, eğri): varsayılan değil, başlangıç
değeri. Proje markası ve `design-taste-frontend` kararı kazanır; her sayfa aynı koyu zemin ve tek italik sözcükle çıkarsa o da kalıptır.
Desenlerde adı geçen SELENE, NAÏADE gibi "library" örnekleri kitte yoktur (lisansı yeniden dağıtıma izin vermiyor).
`engine.md`'deki Lenis satırı kitaplığı unpkg'den bütünlük denetimi olmadan yükler: yayına giden sayfada `lenis.min.js` ve `lenis.css`'i projeye indirip kendi sunucundan ver ya da iki etikete `integrity="sha384-…" crossorigin="anonymous"` ekle.

## 4. Sına
Kaydırma duraklarında, masaüstü ve telefonda fotoğraf + hata raporu: `node betik/scrollshot.mjs <adres | index.html | klasör> <çıktı> --reduced`
(projede Playwright ister; engelleyici hata varsa çıkış 1, geçersiz `--only` ya da `--stops` çıkış 2). Fotoğraflara tek tek bak; ölçütler [references/durak-denetimi.md](references/durak-denetimi.md).

Sayfa dosyadan açılınca çalışmaz; yerel sunucu gerekir (`python3 -m http.server`). Gerçek tarayıcıda:
- Başta, ortada, sonda ve geri kaydırırken kare değişiyor, yazı doğru anda geliyor (`canvas` üstündeki `data-kare` o anki kareyi verir).
- Eşleme ve odak işlevleri değiştiyse: `node sablon/test_esleme.mjs` (kit içinde; siteye kopyalanmaz). `scrollshot.mjs` argüman denetimi: `node betik/test_scrollshot.mjs`.
- 390 px genişlikte dar set iniyor, özne kadrajda, yazı öznenin yüzüne binmiyor.
- Hareketi azalt ayarında (`prefers-reduced-motion`) durağan görsel ve bütün yazılar düz sırada.
- `liste.json` silinince ve JavaScript kapalıyken de sayfa okunuyor.
- Yazının, altındaki en parlak karede kontrastı yeterli.

| Sorun | Çözüm |
| --- | --- |
| Sayfa düz akışta kalıyor, film oynamıyor | Dosyadan açılmıştır ya da `kareler/liste.json` yok: yerel sunucudan aç, klasör adını kontrol et |
| Kaydırırken görüntü takılıyor, kare atlıyor | Kare sayısı süreye az: süreyi kırp ya da `--kare` artır; ağırsa `--kalite` düşür |
| Yazı okunmadan görüntü geçiyor | `--durak` yükselt (en çok .95) ya da `--uzunluk` artır |
| Film bölüm ortasında duruyor gibi | `--durak` düşür; .6 üstü yavaş filmde donuk görünür |
| Telefonda özne kadraj dışında | O bölüme `data-odak-x` / `data-odak-y` ver; yetmezse yerleşim şemasını değiştir |
| Yazı ile film aynı anı göstermiyor | `data-ac`/`data-kapa` saniyeden yeniden hesaplanır; `--bas/--son` değiştiyse hepsi değişir |

Teslimde söyle: kare sayısı, iki setin ağırlığı, `--durak` değeri, hangi ekranlarda denendiği.
