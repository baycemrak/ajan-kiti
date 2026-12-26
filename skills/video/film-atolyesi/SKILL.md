---
name: film-atolyesi
description: Kodla tanıtım, açıklayıcı, ürün demosu, müzikli kısa film ve uçuş/harita planı üreten kendi motorumuz - 12 hazır görünüm, hareket kütüphanesi, ekran kaydı, 3B küre uçuşu ve düz harita, ışık zeminleri, hareketten doğan ses, kelime altyazısı, tek kompozisyondan dikey/yatay/kare ve ikinci dil, okunurluk ve teslim denetimi, kareye not bırakılan oynatıcı. "tanıtım videosu", "ürün demosu", "ekran kaydından video", "uçuş haritası", "rota animasyonu", "harita animasyonu", "hazır görünüm", "arayüz animasyonu", "motion graphics", "videoya not bırakayım", "teslimden önce denetle", "şarkının bpm'i", promo, screen recording, flight map dendiğinde kullan. Öykülü film ve çizgi film yonetmen'den başlar; kurgu fikri ve tempo tek-plan-hareket'te.
---

# Film atölyesi

Film bir HTML sayfasıdır; aynı an her zaman aynı kareyi verir. Paket kurulmaz: Node 22+, Chrome, ffmpeg ve Python 3 yeter.
3B küre için bir `three` klasörü gerekir (`--three …/node_modules/three`; projede kuruluysa yeniden indirme).

## Akış

1. **Tek cümle ve ilk kare.** İzleyici ne görüp ne anlayacak? Fikir zayıfsa `tek-plan-hareket` ile üç aday çıkar. *Bitti:* cümle ve ilk kare yazılı.
2. **Görünüm.** `ornek/galeri.html`'i render edip konuya uyanı seç: matbaa, defter, gece-vapuru, laboratuvar, bakir, neon-tabela, mermer, pazar, rontgen, karatahta, camgobegi, gazete. Projenin kilitli stili varsa o kazanır. *Bitti:* tek kare kullanıcıya gösterildi.
3. **Kur.** `ornek/tanitim.html`'i yapı örneği olarak oku, konusunu alma. Hareketler: [`references/hareketler.md`](references/hareketler.md). İşe özgü yol (ekran kaydı, harita, müzik, anlatım, 3B): [`references/is-akislari.md`](references/is-akislari.md).
   On iki animasyon ilkesinin bu motordaki kod deseni, hangisini `hareket`'in saydığı, hangisine gözle bakıldığı: [`references/animasyon-ilkeleri.md`](references/animasyon-ilkeleri.md).
   Düz haritanın görünüşü `duzHarita(…, {stil})` ile seçilir: atlas, antika, gece, plan, el-cizimi, kolaj, yalin, haber, nokta. Hangisi ne zaman: [`references/harita-stilleri.md`](references/harita-stilleri.md); hepsini görmek için `ornek/harita-stiller.html`.
4. **Denetle ve bak.** `kontrol` ve `okunur` geçer, sonra `pano`'yu **açıp bak**. Komutun geçmesi güzel olduğunu göstermez. *Bitti:* panoda her karenin ne anlattığını söyleyebiliyorsun.
5. **Kullanıcı izler.** `oynatici.mjs` ile aç; notlar saniyesi ve yeriyle `*.notlar.json`'a düşer. Her notu tek tek kapat.
6. **Render, teslim.** `video`, sonra `teslim.py`. Revizyonda `karsilastir.py --koru` ile beğenilen bölümlerin aynı kaldığını kanıtla.

## Komutlar

```
node betik/render.mjs kontrol film.html          # aynı an = aynı kare mi, film hareket ediyor mu, ses var mı; bildirilen öğe kadrajda mı, atlıyor mu
node betik/render.mjs okunur film.html           # yazı boyu, karşıtlık, ekranda kalma süresi, güvenli alan
node betik/render.mjs pano film.html --cikti pano.png [--bas 3 --son 4] [--an 1.2,3.5,7]   # --an: o saniyelerin tam boy kareleri
node betik/render.mjs isik film.html [--cikti isik.png]   # 16 karede ışık odağı gösteriyor mu, yanık ve zifiri alan
node betik/render.mjs hareket film.html          # izlenen öğelerin hareket satırı: sabit hız, ışınlanma, kademesiz başlangıç (hata); hazırlık/artçı, yay, hacim, ani duruş, ikiz hareket, ölü aralık, ses eşleşmesi, çıplak kesme (uyarı)
node betik/render.mjs video film.html --cikti film.mp4 [--bicim yatay] [--dil en] [--olcek 2] [--ornek 4|oto] [--isci 4] [--surdur] [--gpu]
node betik/render.mjs sesle film.mp4 ses.wav --cikti yeni.mp4   # görüntüyü yeniden kodlamadan sesi değiştirir
node betik/oynatici.mjs film.html                # ya da film.mp4: izle, kareye tıkla, not bırak
node betik/ekran_kaydet.mjs adimlar.json kayit/  # web sayfasını kullanıp kaydeder
python3 betik/muzik_harita.py sarki.wav --cikti harita.json
python3 betik/altyazi.py anlatim.srt --cikti altyazi.json
python3 betik/karsilastir.py eski.mp4 yeni.mp4 --koru 0-3.5,8-12 --serit fark.png
python3 betik/teslim.py film.mp4
```

`--olcek 2` 1080p sayfayı 4K verir. `--ornek 4` hareket bulanıklığıdır, süreyi o kadar katlar; çizgi filmde 1 kalır. Bildirilen kesmenin (`FILM.kesmeler`, bölüm sınırı) öbür yanına geçmez: o kare bulanıksız çıkar; bildirilmeyen kesmeyi yalnız `oto` tanır. `--ornek oto` (üst sınır 8; `oto:4` ile değişir) duran karede 1, hareketlide harekete göre 2–8 alt kare çeker, kesmenin öbür yanına geçmez; duran film `--ornek 1` ile aynı çıkar. Render 4 sekmede paralel yürür (1080×1920, 9 sn: 11 sn sürdü).

Sayfanın isteğe bağlı bildirimleri:
- `window.kadrajda = [{sec: '#logo', bas: 0, son: 4, tam: true}]` → `kontrol`, öğe o aralıkta kadrajdan çıkarsa (`tam`: kenardan taşarsa) kalır. Bulanıklık kapalıyken (`--ornek 1`) bildirilen öğe bir karede kısa kenarın 80/1080'inden çok atlarsa uyarır.
- `window.odak = t => '#urun'` ya da `t => ({x, y, en, boy})` (film pikseli; odak yoksa `null`) → `isik` her karede odağın çevresinden en az 1,25 kat aydınlık olmasını, en parlak yerin odağa köşegenin çeyreğinden yakın durmasını, odağın kadrajın %2–60'ını kaplamasını ister. Yanık (≥250) %5'i, zifiri (≤8) %60'ı geçerse de kalır.
- `window.izle = ['#logo', '.kart']` (yoksa `kadrajda`'nın seçicileri) → `hareket` her öğenin kutusunu her karede ölçer, durup yeniden kıpırdadığı parçaları yazar. Kalır: ≥ 0,3 sn sabit hızlı parça, ≤ 3 karede kısa kenarın %15'inden çok yer değiştirme, görünenlerin bir bölümü olan 3+ öğenin aynı karede başlaması. Uyarır: büyük ve hızlı harekette geri çekilme ya da aşma yoksa (`hamle`'nin `hazirlik`/`artci`'sı), 1,5 sn hiçbir öğe kıpırdamıyorsa, `FILM.olaylar`'daki ses ile hareket başlangıç/bitişi ±2 kare içinde eşleşmiyorsa.
  Girdi `{sec: '#kedi', tur: 'canli'}` ya da `{sec: '#piston', tur: 'mekanik'}` de olabilir. Ek uyarılar: `canli` öğe uzun yolda dümdüz gidiyorsa (yay), ezilip esnerken alanı %15'ten çok oynuyorsa (hacim), son karede hâlâ hızlıysa (ani duruş), 2+ öğe birlikte başlayıp birlikte duruyorsa (ikiz hareket). İşaretsiz öğede düz yol ve hızlı duruşta değişmeyen biçim ("katı") yalnız BİLGİ satırıdır; `mekanik` öğede aranmaz.
- `window.FILM.bolumler = [{ad, bas, son}]` → `hareket` her bölüm sınırında öğeleri **taşınan** (iki yanda görünür, sınırın 0,2 sn öncesinde ve sonrasında hareketli), **sabit**, **çıplak** (bir yanda var ya da sınırda sıçrıyor) diye yazar; taşınanı olmayan sınır "çıplak kesme" uyarısıdır. `window.FILM.kesmeler = [1.5, 4]` bilerek yapılan sert kesmelerdir: orada ışınlanma aranmaz. İkisi de `--ornek oto`'ya kesme yerini söyler.
- `--surdur` kareleri `film.mp4.kareler/` klasörüne yazar; kesilen render aynı komutla eksik kareden sürer, sonuç baştan render'la aynıdır, iş bitince klasör silinir. 1080p PNG kare 1–3 MB tutar; disk darsa `--kare jpeg`.

## Kurallar

- `Math.random`, `Date`, CSS `transition`/`animation` ve kareden kareye biriken değer yok; `kontrol` yakalar. Rastgele için `zar(tohum)`.
- Ölçüler `calc(var(--b) * n)` ile yazılır (`--b` kısa kenarın %1'i); film üç biçimde de okunur.
- Sesler hareketlerden kendiliğinden çıkar. İstemediğin aralığı `f.sus(a, b)` ile kapat; en güçlü andan hemen önce sus.
- Bir anda bir şey hareket eder; göz onu izlerken ikincisi beklemede kalır.
- Ajan duymaz. Ses ölçüyle geçer, güzelliğine kullanıcı karar verir.

## Sınırlar

- `okunur` DOM yazılarını okur; canvas'a çizilen yazıyı (düz haritadaki şehir adları) sen panoda kontrol et. Yazı boyu, yazının göründüğü çeyrek saniyelik örneklerin ortancasıdır: `buyu` girişi ya da `tasi` sırasındaki geçici küçülme sayılmaz; ekranda kaldığı sürenin yarısından çoğunda küçük duran yazı kalır.
- `kontrol` görünmeyen (opaklığı 0, gizli) öğenin kadrajını ölçmez; hız uyarısı aynı öğe kesmede yer değiştirirse de çıkar.
- `hareket` ve `--ornek oto` eşikleri (`render.mjs` başındaki `ESIK`) benim seçimim: sentetik sayfalarla sınandı, gerçek filmde ayarlanmadı. `hareket` yalnız bildirilen DOM öğesinin kutusunu görür: canvas içini, kamerayı ve arka planı bilemez (ölü aralık uyarısı bu yüzden yanılabilir), kamera oynayınca bütün öğeler hareketli sayılır. Öğenin kendi yerleşimi ve dönüşümü değişmeden sabit hızla gidiyorsa (kamera ya da kapsayıcı oynatıyor: yavaş yakınlaşma, kaydırma) bulgu hata değil uyarıdır, çünkü bilinçli olabilir ve kamera `izle`'den çıkarılamaz; öğeler ilk karede sayfada olmalı. Bilerek sabit hızlı öğeyi (kayan bant, saat kolu) `izle`'ye koyma; ikişerli çizilen sabit hız yakalanmaz. Biçim ölçüsü (hacim, katı) yerleşim ölçüsü ile `transform` ölçeğinden çıkar: canvas, SVG içi, CSS `scale` özelliği ve tek eksenli ezme görülmez. Geçmesi hareketin güzel olduğunu göstermez.
- `--ornek oto` küçültülmüş karede en çok değişen hücreye bakar, yolun uzunluğuna değil: hızlı kararma da alt kare alır, düşük karşıtlıklı hızlı hareket az alır. Bildirilmeyen kesmeyi yalnız fark tek karede sıçrarsa (ortalama 20/255 ve komşuların 3 katı) tanır; küçük değişiklikli ya da hareket ortasındaki kesmeyi `FILM.kesmeler`'e yaz. Kesme karesi bulanıksız kalır. Sürekli hareketli filmde kazanç azdır (örnek tanıtım: 2160 yerine 1412 alt kare). `--kare jpeg` ile ölçü için her kare bir de PNG çekilir.
- `isik` küçültülmüş haritada ölçer, ince parlak çizgiyi kaçırır; siluet planı (koyu özne, aydınlık fon) kalır, bilerek yapıldıysa geç. Geçmesi ışığın güzel olduğunu göstermez.
- `--surdur` film dosyası ya da ayar değiştiyse eski kareleri reddeder; yalnız yan dosya (resim, js, ses) değiştiyse `*.kareler/` klasörünü sen sil.
- `sesle` sesin düzeyine dokunmaz (`video`daki −14 LUFS ayarı yok); uzun sesi film boyunda keser, kısayı sessizlikle tamamlar. Sonra `teslim.py`.
- `--gpu` WebGL'i ekran kartına zorlar (macOS: ANGLE/Metal). Denendiği Mac'te başsız Chrome bayraksız da Metal kullanıyordu, yani bayrak her makinede fark yaratmaz; kareler makineden makineye birkaç değer oynayabilir, `--surdur` ile başlanan iş aynı makinede bitirilir.
- `ekran_kaydet` sayfadaki `<video>` ve canlı akışı düzgün ilerletmez; öyle sayfada `--gercek` ver. Gerçek parola yazdırma, deneme hesabı kullan.
- Harita verisi 1:50m'dir: ülke ve kıyı için yeterli, sokak ve arazi için değil (`remotion-rehberi` → harita).
- Harita stilleri yazılım tuvaliyle çizilir (ekran kartında aynı an birkaç piksel oynuyordu): 1080×1920'de bölge görüşü kare başına 10–100 ms, 200° dünya görüşünde atlas, antika ve el-cizimi 0,4–0,5 sn. Tarama aralığı kameranın ortalama genişliğine göre kurulur; filmin içinde 4 kattan çok yakınlaşma taramayı seyreltir.
- `muzik_harita` sentetik davulla (84, 93, 128 bpm) ve bir gerçek şarkıda librosa'ya karşı sınandı (vuruşların %95'i ortak). Güven 0,25'in altındaysa darbelere göre kes.
