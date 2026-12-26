# Blender Grease Pencil cut-out rig ve kodla çizim kalitesi (Referans)

> Kodla çizilen bir çizgi film karakteri birden çok sahnede oynayacaksa, hareketin `.blend`'de elle düzeltilebilmesi
> isteniyorsa ya da "Toon Boom / Moho gibi rig" denirse oku. Kanıt: bir güve maskotun beşinci sürümü (Blender 5.2, 17.12.2026). Projenin
> kendi kemik rigi aracı varsa onu kullan; kit bir rig motoru içermez, burada yalnız yöntem var.
> Boyalı 2K illüstrasyon parçalarıyla (insan karakter, öykü) mesh rig bu belgenin konusu değil.

## Ne zaman rig, ne zaman her karede çizim
- **Her karede kodla çizim:** tek seferlik kısa, stil henüz kilitli değil, karakter tek sahnede. Hızlı dener.
- **Rig:** stil kilitli (kullanıcı tek referans kareyi onayladı), karakter yeni sahnelerde dönecek, ya da hareket elle
  düzeltilecek. Önce stil karesi her karede çizimle onaylanır, sonra rig aynı çizim fonksiyonlarıyla kurulur.

## Kurulum sırası (her adım ölçütüyle biter)
1. **Parçalar:** karakter, her biri ayrı katman olacak parçalara bölünür; katmanlar arkadan öne oluşturulur
   (arka kanat → bacak → arka kol → gövde → anten → kafa → göz → ağız → ön kol). Ölçüt: dinlenme pozu karesi, eski
   her-karede-çizim karesiyle yan yana aynı.
2. **İskelet:** kontrol kemikleri yukarı bakar (konum anahtarı = dünya dx, dz); bütün kemiklerde yerel Z ekrana dik.
   Kök (ayak ortası) → sarsıntı (ofset) → gövde → kafa → yüz → göz/bebek/kaş/ağız.
3. **Ağırlıklar:** katı parça bir kemiğe; anten/kuyruk/bacak eklem boyunca yumuşak geçişli ağırlık.
4. **Uzuvlar:** lastik hortum kol = **tek B-bone (16 parça) + Stretch To** ele; sarkma B-bone eğriliği
   (`curveinx = curveoutx`, orta .75 kayar). Bacak = 2 kemik IK, ayak yerde. Çok kemikli IK zincirini kol için kullanma
   (el omuza yaklaşınca ilmek yapar).
5. **Uzay değiştirme:** tutulan nesneye kilitli el hedefi, gövdedeki serbest hedefe Copy Transforms ile bağlanır;
   etki = 1 − tutuş. Ölçüt: el, temasın başında, ortasında ve sonunda nesnenin üstünde.
6. **Pozlama çizelgesi:** göz, kapak, kaş, ağız, el çizimleri aynı katmanda kare numaralarına dizilir; Time modifier
   (FIX, katman filtresi) hangi çizimin görüneceğini seçer, anahtar yalnız değiştiği karede ve sabit.
7. **Renk geçişi (kızarma, solma):** aynı şeklin renkli kopyası üst katmanda, opaklığı anahtarlı. Katman tint'i
   (GP v3) ölçülenden çok daha az boyar.
8. **Anahtar kareler:** poz tablosundaki her geçişin başı ve sonu anahtar; geçiş eğrisi Blender'da: aşma → BACK
   (back 1.9), çıkış → CUBIC EASE_OUT, giriş → CUBIC EASE_IN, yumuşak → BEZIER. Kare kare olan yalnız ikincil hareket
   (titreme, anten/kuyruk gecikmesi, kanat çırpması) ve sahne nesnesinin (tutulan nesne) yolu.
9. **Sahne anahtarları:** çizgi kalınlığı kameraya göre (Thickness modifier, kare kare), görünmez kareler
   (`hide_render`), önündeki/arkasındaki nesneye göre derinlik (nesne y'si, sabit). Bunlar sahneye özgüdür: rig'e değil
   film betiğine parametre olarak yazılır.

## Doğrulama kapıları
- **A/B panosu:** rig çıktısı ile bir önceki sürümün aynı kareleri iki sıra halinde (yarım çözünürlük yeter).
  Poz, göz/ağız değişimi, renk birebir; fark varsa nedeni yazılır.
- **Geçiş şeridi:** derinlik değişimi, gizlenme ve yeniden görünme karelerinin her birinin −2…+3 karesi.
- **Temas şeridi:** el–nesne teması başta, ortada, sonda; kopma, üçüncü kol, kıvrımda çıkıntı yok.
- **Yeniden düzenleme sonrası:** aynı kareler 25 % çözünürlükte önce/sonra çizilir; piksel farkı 0 olmalı.
- `.blend`'de anahtar sayısı ölçülür: ana kemiklerde anahtar sayısı kare sayısının çok altında olmalı (örnek: 50 karede 15).

## Tuzaklar
- Fonksiyon içindeki döngü değişkeni (ör. `y`) parametreyi ezerse rig yanlış derinliğe düşer: rig'in önünde durması gereken
  bir eşyanın arkasında kalması ilk belirtidir.
- Stretch To'nun `rest_length`'i 0 bırakılırsa ilk karedeki uzaklık dinlenme boyu sayılır: kol esnemez.
- Çizim kütüphanesinin "kareye bas" işlevi bütün katmanlara boş kare yazıyorsa çizimler silinir; çizim değişimi için yalnız tek katmana yazılmalı.
- Blender 5'te `action.fcurves` yok: katman → şerit → channelbag üzerinden okunur.
- macOS `seq -s,` sona virgül koyar; kare listesi için `seq a b | paste -sd, -`.

## Çizim kalitesi kontrol listesi (stil karesinden önce ve her yeni karakterde)
- **Şekli onaylı çizimden al:** kullanıcının beğendiği çizimin (PNG parça) konturunu çıkarıp koda koy; kafa silüeti,
  anten, kulak gibi imza şekilleri elle tahmin edilmez.
- **Mürekkep:** saf siyah değil koyu mor; kalınlık ışık yönüne göre değişir (ışığa bakan kenar ince); titreme kapalı
  (sevimli yumuşak stil). Çizgi kalınlığı kamera uzaklığıyla ölçeklenir.
- **Gölge:** ışık yönü bütün filmde tek (ör. sol üst); cel gölge ince ve renkli (gövde renginin koyusu, gri değil).
- **Yüz cazibesi:** iri göz, iki parıltı (büyük üst-dış, küçük alt-iç), hep görünen kaş, yanak pembesi; uzak göz
  biraz küçük ve yüz bakış yönüne kayar. Göz bebeği bakışı anlatır: her planda nereye baktığı yazılır.
- **Ezilme/esneme:** hacim korunur (en × boy ≈ sabit); aşma pozlarında BACK eğrisi.
- **Silüet:** her ana poz küçük panoda bile okunmalı; kollar gövdenin önüne kapanıyorsa poz değişir.
- **Fon:** boyalı fon plakası (yerleşim plakasıyla aynı dünya ölçeği) + çizgili karakter; fonda çizgi yok. Derinliği
  bu ayrım verir; karakterin yere düşen yumuşak gölgesi şart.
