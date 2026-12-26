---
name: tek-plan-hareket
description: Kısa hareketli video (10–60 sn tanıtım, açıklayıcı, Short, belgesel açılışı) yönetmenliği - referansı sayıyla ölçme, üç farklı ana fikir, sahneleri birbirine taşıyan geçişler, ölçülü tempo, "operatörlü" kamera, hareket bulanıklığı, tek odalı ses ve aynı kompozisyonla ikinci dil. "slayt gibi duruyor", "PPT gibi", "ritim yok", "geçişler sert", "tek plan", "kesintisiz kamera", "akışkan geçiş", "kısa tanıtım videosu", "motion graphics", "hep aynı kalıp", "ritmi ölç", "referans videoyu ölç", "stil seç", "jüri gibi puanla" dendiğinde kullan. Render aracı değildir; HyperFrames ya da Remotion ile birlikte çalışır.
---

# Tek plan hareket yönetmenliği

Bu skill bir yöntemdir, araç değil. Üretim `hyperframes` (önerilen) ya da Remotion ile yapılır; bu dosya o üretimin
**neye göre** kurulacağını söyler. Fikir kaynağı: feitangyuan/onetake (PolyForm Noncommercial) — oradan **kod, metin ya da
dosya alınmadı**, yalnız genel zanaat ilkeleri bağımsız olarak yazıldı (ajan-kiti/KAYNAKLAR.md). Ölçüm bizim
`betik/ritim_olc.py`'dir; eğri, yay ve el kamerası `film-atolyesi` skill'inin `kit/`'indedir (hazır hareketler, görünümler, müzik haritası da orada).

## 1. Ölç, sonra kur
Kullanıcı bir referans video verdiyse önce sayıya dök: toplam sürenin ne kadarı neredeyse durgun, kaç sert kesme var ve nerede
kümeleniyor, öğeler kadrajın ne kadarını kaplıyor, hareketler ani mi yumuşak mı. Bunları yazmadan kurgu başlamaz; izleyerek
tahmin edilen tempo hep tekdüze çıkar.
Plan süreleri, durgun pay ve kesmede taşınan görüntü: `python3 betik/ritim_olc.py film.mp4 --serit serit.png` (yalnız ffmpeg; yumuşak geçişi kesme saymaz).
Aynı ölçümle kabul edilmiş referansı ve taslağı kıyasla. Ölçüm aracı farklı videolara aynı değeri veriyorsa bilinen duruş ve hareket örneklerine karşı doğrula. Kesme adaylarını ardışık karelerle teyit et. Konu veya stile özel hedefleri kendi kabul edilmiş örneğinden çıkar.

## 2. Üç ana fikir, kullanıcı seçer
Ana fikir, ürün ya da konu hakkında değil **görüntü** hakkında tek cümledir. Birbirinden fikir olarak ayrılan üç tane yaz:
- tek bir öğe bütün filmi dönüştürerek taşır (bir nokta → liste → halka → logo);
- tek bir kamera hareketi ölçekler arasında dalar ve geri çıkar (gazete sayfası → satır → kelime → harita);
- önce/sonra ya da zincirleme sebep–sonuç (her vuruş bir sonrakini başlatır).
Her biri için: ilk kare (kanca), her geçişte ne taşınır, neyi dışarıda bırakır, görünümü (renk, yazı, zemin). Hazır şablon
hikâyesi varsayılan değildir; önceki filmin görünümü sessizce tekrar edilmez.
Görünüş seçerken ve soyut cümleyi görüntüye çevirirken: [`references/stil-kartlari-ve-juri.md`](references/stil-kartlari-ve-juri.md) §1–2 (15 stil kartı, cümle → düzenek).

## 3. Vuruş tablosu: tempo + taşıma
Seçilen fikri satır satır yaz: `zaman · vuruş · ne hareket ediyor · ne duruyor · sonraki vuruşa ne geçiyor`.
- **Tempo:** plan süreleri en az 4 kat farklı olsun (çeyrek saniyelik kelimeler, 2,5 sn'lik duruşlar). En az bir sessiz/durgun
  aralık; sürenin yaklaşık üçte biri durgun olabilir — duruş, patlamaları taşır (belgeselde duruş sınırı `dopamin` §2). Eşit uzunlukta planlar slayt gibi okunur.
- **Taşıma:** her bölüm sınırında ekranda kalıp hareket eden bir şey adlandır: el/imleç, konunun kendisi, bir sonraki sahneye
  dönüşen kap, konudan açılan sahne, karta dalan kamera, sonda logoya toplanan kadro. Hiçbir şey taşınmıyorsa tempo ne olursa
  olsun slayt değişimidir. Sert kesme yalnız kısa vuruş patlamalarında ve kapanış kartında.

## 4. Görünür sebep, büyük zemin
Her tepkinin sebebi görünür: bir el, imleç ya da konunun kendisi tetikler; kendi kendine değişen sayfa ekran koruyucu gibi durur.
Küçük öğeler, geniş boş zemin. Tam sayfayı küçük kart içinde gösterip hareketinin okunmasını bekleme — ya tam kadraj ya da
canlı tek bileşen. Konfeti/parçacık yağmuru yok; vurgu gerekiyorsa yazının kendisi yaylanarak otursun.

## 5. Kamera: anahtarlı ama "operatörlü"
Kamera her vuruşta işin olduğu yere gider; operatör hissi anahtarların yerinden gelir: konuyu ~0,1 sn önden takip et, ani bir
geçişte varış noktasını hareketten önce anahtarla, duruş dışında çok hafif el salınımı, her inişte küçük sarsıntı. Boş zeminde
hareket okunmuyorsa arkaya silik bir ızgara koy. Kadrajdan **asla çıkmaması gereken** öğeleri baştan listele ve her render'da kontrol et.

## 6. Eğri, bulanıklık, belirlenimcilik
- Tek bir yumuşak S-eğrisini her yerde kullanma: ani oturan hareket (expo/back out) ve yay (spring) iniş hissini verir.
- Kare başına ~80 px'ten hızlı hareket bulanıklıksız kopyalara bölünür: gerçek hareket bulanıklığı (bir karede birkaç zaman
  örneğinin ortalaması) kullan; CSS blur çözüm değildir.
- Her şey zamanın saf fonksiyonu: aynı `t` iki kez aynı kareyi verir; rastgelelik sabit tohumlu.
- Taslak 1080p30; yüksek çözünürlük yalnız kurgu onaylandıktan sonra. Uzun render öncesi süre tahminini söyle.

## 7. Ses: tek malzeme, tek oda
Her olaya ayrı bip, sesin slayt gösterisidir. Az sayıda malzeme (hava, ahşap, cam, bas…), hepsi aynı yankı odasında; olay sayısı
vuruş sayısından az. Müzik vuruşların altında kısılır. Proje hedefi −14 LUFS, true peak ≤ −1 dBTP (YouTube) — projenin kuralı
farklıysa o geçerli. Müzik telifsiz ve lisansı kayıtlı (YouTube Audio Library, CC uygun lisans, kendi şarkılarımız).

## 8. İkinci dil = aynı kompozisyon
EN ana ses + TR ses gibi işlerde filmi kopyalama: metinler tek tabloda, dil bir parametre; ikinci dilin anlatımı, aynı anlama
gelen kelimelere konan zaman çapalarıyla ana zaman çizelgesine eşlenir. Kaynak dil, değişiklikten sonra kare kare aynı kalmalı.
Kopyalanmış kompozisyon her düzeltmeyi ikiye katlar.

## 9. Göstermeden önce kendin denetle
- Plan sürelerinin dağılımı (tekdüze mi?), durgun aralık var mı, ses kırpılıyor mu.
- Her geçişte taşınan öğe gerçekten ekranda mı: yalnız aralıklı contact sheet yetmez; geçiş ve karakter hareketlerinde ardışık kare şeridi (`0.08 sn` aralıklı filmstrip) incele. Karakterli işlerde `yonetmen` kapısından geç. Sesli kurgu değiştiyse final anlatımdan kelime zamanlarını yeniden çıkar ve bağlı kamera/efekt/altyazı olaylarını kontrol et. Her düzeltmeye kare aralığı, belirti, değişecek öğe ve korunacak öğeleri yaz.
- Hızlı hareketlerde bulanıklık, kadraj dışına düşen zorunlu öğe.
- Kareler hazırsa taze bir göze puanlat: [`references/stil-kartlari-ve-juri.md`](references/stil-kartlari-ve-juri.md) §4 (yedi eksen, en çok 2 tur).
- HyperFrames'te: `check`, `snapshot --review`; telemetri/CLI notu `hyperframes` skill'inde.

Yayın öncesi projenin kuralları: AI beyanı, kaynak, lisans (`CLAUDE.md`).
