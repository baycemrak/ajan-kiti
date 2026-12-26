# Blender hareket provası

Karmaşık kamera, temas, ekran yönü veya nesne sayısı olan çekimlerde kullan. Yerel son render, katmanlı kompozit ve video modeliyle görünüm dönüşümü aynı provadan başlayabilir.

1. **Bir zor çekim seç.** Zaman/kare · seyircinin gördüğü eylem · kamera/ekran yönü · olayın sonucu · korunacak kişi/nesne adedi, temas ve konum. Konuşma varsa onaylı kayıttaki kelime veya replik zamanını bağla. Geçici zamanlar açıkça işaretli olsun. Önce el–obje, ayak–zemin, geçiş ve ana nesne için gereken pozları say.
2. **Yerel prova al.** Mevcut proje motorunu veya Blender CLI + bpy’yi kullan. Basit geometriler için ayırt edilebilir renkler seç, ölçek ve zemin doğru olsun. Set dışından hareket yollarına, aktif kameradan kadraj ve açığa çıkma anına bak. Teslim oranında, düşük çözünürlükte ve hedef FPS’te önizleme al. Açılış, hareket, temas ve sonuç karelerini incele. İki planı bağlarken birinin sonu ve diğerinin başı aynı yön/konum/nesne durumunu göstermeli.
3. **Son görünümün yöntemini seç.** Mekân, nesne, ışık, kamera ve fizik çözülmüşse yerel render ile bitir. Yerel CPU/GPU süre hesabını temsilî kareler üzerinden ölç. Dönüşüm gerekiyorsa ve model girdi tipini destekliyorsa prova videosuna kamerayı, kadrajı, kesmeleri, konumu ve büyük olayların zamanını taşıma rolü ver (canlıların hareketini değil, aşağıdaki "Gri kutu istemi"). Görseller ayrı ayrı oyuncuyu, kostümü, mekânı ve görünümü tanımlar. Stem veya kilitli anlatım kullanılacaksa üretken sesi kapatma/ayırma seçeneğine bak. Maket objenin neye dönüşeceğini ve korunacak öğe adedini yaz. Sağlayıcının süre, oran, referans ve fiyatını güncel resmî kaynaktan doğrula. Ücretli üretimde projenin onay kuralları geçerli.
4. **Aynı anları karşılaştır.** Prova ve sonuç ilk kare, en zor hareket/temas, geçiş ve son karede yan yana. Hızlı harekette ardışık kare şeridi kullan. Sayıya bağlanabilenleri say, yüzü ve ana objeyi telefon boyutunda arayüz bindirmesiyle kontrol et. Ayrıca sessiz izlendiğinde eylem anlaşılmalı. İstem bir garanti değildir. Dönüşüm kritik topu/el temasını/yönü bozduysa yalnız ilgili aralığı düzelt, kritik öğeyi izlenen ayrı katmanda birleştir veya çekimi yerel bitir. Yapay oyunculuk kamerayı değiştirerek çözülmez. Önce poz, zamanlama veya hareket kaynağını düzelt.
5. **Planı yeniden üretilebilir bırak.** Kilitli dosya/sürüm, model ve giriş rolleri, başarılı/başarısız kare aralığı, ölçüt sonucu, kullanılan süre/kredi ve projenin sonraki adımı. Aynı çekimin ardışık sürümlerini eş koşulda, aynı FPS ve aynı örnek karelerde kıyasla. Projenin pilot onayı ve deneme sınırı geçerli.

## Gri kutu istemi: model neyi kopyalar, neyi kendisi oynar

Provadaki kukla hareketi modele "aynen kopyala" diye verilirse sonuç da kukla gibi oynar (bir belgesel denemesi, 13.12.2026: Seedance'a
"copy its motion exactly" yazıldı, görünüm gerçek oldu ama kullanıcı hareketi reddetti; referans tümden kaldırılınca bu kez toplar çoğaldı).
Aradaki yol, kaynağı chase.h.ai / [cpp-motion-guide](https://github.com/cth9191/cpp-motion-guide) (MIT, 59217c6); **bizde henüz denenmedi**:

- **Her girdiye tek görev.** Prova videosu: kesme, kadraj, mercek, ölçek, ekran yönü, olay zamanı. Görseller: kişi, nesne, boş mekân (her biri ayrı).
  Metin: canlı oyunculuk, ağırlık, ses.
- **Ana cümle:** "Treat the figures as marks for position, size and intent. Give them a fresh performance between those marks. The grey
  materials, simple shapes, flat light and stiff motion of the rehearsal stay out of the picture."
- **Renk anahtarı yaz:** provadaki her biçimin neye dönüşeceğini söyle ("the red disc shows where it looks"). Korunacak adedi ayrı satırda ver.
- **Referans görseli gri kutudan üretme;** gri kutuyu görsel istemine koyarsan yer tutucu küre görselde de küre kalır.
- **Sıra:** kare sayısıyla tam tutan plan tablosu → gri kutu → sessiz izle → görseller → bütün film en düşük çözünürlükte tek taslak → yalnız bozuk
  planı onar → onaylanan kurguyu büyüt (yüksek çözünürlükte yeniden üretmek oyunu değiştirir).
- **Tek plan onarımı:** bozuk anın boş ilk karesi + doğru son karesi → 3 sn'lik ara klip → kurguya ekle. Bütün filmi yeniden üretme.
