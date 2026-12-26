---
name: kapak
description: YouTube, Shorts ve Reels kapağını (thumbnail) tasarlar ve yayından önce sınar - tek cümlelik kapak fikri, olay gösteren en az dört farklı aday, telefon boyunda rakip kapakların arasında kör ikili turnuva, en iyi üçünü "Test ve karşılaştır"a hazırlama. "kapak yap", "kapak fikri", "thumbnail", "kapak tutmadı", "tıklanmıyor", "kapakları sına", "hangi kapak" dendiğinde kullan. Başlık ve kapak yazısı yt-package işidir; bu skill görüntüyü kurar ve sınar. Design and test video thumbnails before publishing.
---

# Kapak

Kapak bir fotoğraf değil, **bir olayın tek karesidir**. Projenin kendi kapak kuralı (kanal rengi, yazı tipi, gerçek görüntü şartı, onay sırası) bu dosyadan önce gelir; önce onu oku.
Bu skill yüklemez ve Studio'ya dokunmaz: adayları üretir, sınar, kullanıcıya gösterir.

## Bilinenler ve sınırı

- YouTube "Test ve karşılaştır"da kazananı **izlenme süresi payı** belirler, tıklama oranı değil: tıklatıp izletmeyen kapak kaybeder ([YouTube yardım](https://support.google.com/youtube/answer/16391400): en çok 3 seçenek, 2 haftaya kadar, yalnız masaüstünden kurulur, Shorts'ta yok; 25.12.2026'da okundu).
- Büyük örneklemli incelemelerde tek bir sihirli özellik çıkmıyor; tutarlı olan az yazı, tek odak ve konunun kendisi. Yüzün etkisi nişe göre değişiyor. Bunlar korelasyon; kendi kanalının test sonucu hepsinden değerlidir.
- Ajan kapağın tutup tutmayacağını bilemez. Aşağıdaki sınav zayıf adayı eler, kazananı garanti etmez.

## 1. Fikir (çizmeden önce, `paket.md`'ye)

| Satır | Yaz | Geçme şartı |
|---|---|---|
| Vaat | Video izleyiciye neyi gösterecek | İlk 30 saniyede ödenen cümle ve saniyesi yazılı |
| Kapak cümlesi | Kapak tek cümleyle ne söylüyor | Başlığın söylemediği bir şey; başlığı tekrarlamıyor |
| Olay | Karede ne **oluyor** | Yazıyı kapatınca hâlâ bir olay var |
| Özne | Yüz, nesne ya da belge | Tek; kadrajın en az %40'ı |
| Dürüstlük | Görüntü ve söz filmde var mı | Saniyesi yazılı; yoksa aday elenir |

## 2. En az dört farklı fikir

Aynı fikrin dört rengi değil, dört ayrı olay. Kalıplardan en az ikisini dene:

| Kalıp | Karede olan | Uyduğu konu |
|---|---|---|
| Dönüşüm | bir şeyin yarısı bir hâlde, yarısı öbüründe | önce/sonra, malzeme, bozulma |
| Çarpışma | iki dünya yan yana ya da üst üste | karşıtlık, kıyas, iki taraf |
| Ölçek | küçük insan, arkasında dev tuhaf şey | makine, yapı, doğa, tehlike |
| Göz | izleyene bakan yüz ya da göz, kadrajı doldurur | kişi hikâyesi, hayvan, heykel |
| Kanıt | gerçek belge ya da fotoğraf + tek müdahale (bant, çizik, damga, sayaç) | sır, soruşturma, tarih |
| Yanlış giden an | sonuçtan yarım saniye önce | komedi, kaza, deney |

Her aday için: kalıp · özne · olay · fon rengi · yazı (varsa) · filmdeki saniyesi.

## 3. Kur

- **Ayır.** Özne fondan kesilir, kenarı temizdir; fon öznenin karşıt rengidir (sıcak–soğuk, açık–koyu). Bütün kare tek tonda kalmaz.
- **Işık.** Özne karedeki en aydınlık yerdir; ışık tek yönden gelir. Parlama ve bulanıklık bindirmek ışık değildir.
- **Tek vurgu rengi.** Kanalın rengi neyse o; ikinci vurgu rengi yok.
- **Yazı.** 0–3 kelime, satırda en çok ~12 harf, kalın. Yüzün ve öznenin üstüne binmez. Soru açar, cevabı vermez; tırnak yalnız birebir alıntıda.
- **Boşluk.** Sağ alt köşe süre etiketi için boş. Shorts ve Reels'te üst ve alt şerit arayüzün altında kalır; özne ortadaki bölgede.
- **Kırp.** Her öğe için "çıkarsam ne kaybederim?" Cevap "hiçbir şey" ise çıkar.
- Ölçü: yatay 1280×720 ya da daha büyük 16:9; dikey 1080×1920. Üretim aracı, model ve lisans projenin kaynak kaydına yazılır.

## 4. Sına

1. **Üç saniye, 320×180.** Küçültüp bak: ne gördüm, ne merak ettim, yazı okundu mu, sağ alt boş mu. Dördünden biri "hayır" ise aday geri döner.
2. **Akış panosu.** Konunun en çok izlenen rakip kapaklarını topla (aday başına en az iki; izlenme sayısı ve tarihiyle not al), sonra:
   ```
   python3 betik/akis.py --aday a1.jpg a2.jpg a3.jpg a4.jpg --rakip rakip/*.jpg --cikti akis.png
   ```
   Koyu zeminde karışık sırayla tek pano çıkar; hangisinin aday olduğu yalnız `akis.anahtar.json`'dadır.
3. **Kör izleyici.** Panoyu, anahtarı ve konuyu görmeyen taze bir izleyiciye ver (Claude'da `izleyici` alt ajanı; yoksa yeni oturum). Sor: ilk nereye baktın, hangi üçüne tıklardın, hangisinde ne olduğunu anlamadın. Cevap satır ve sütunla gelir.
4. **İkili turnuva.** İlk üçe giren adayları ikişer ikişer karşılaştır; her ikilide kazanan ve tek cümlelik neden. Mutlak puan verme: ikili seçim daha tutarlıdır.
5. **Ele.** Rakiplerin arasında hiç seçilmeyen aday kullanıcıya gitmez. Üç aday kalmadıysa §2'ye dön; aynı fikri parlatma.

## 5. Teslim

Kullanıcıya tek mesajda: adaylar tam boy ve 320×180 · akış panosu · izleyicinin birebir cevapları · önerilen üçlü ve neden · elenenler ve neden.
Onaydan sonra üç aday "Test ve karşılaştır"a kullanıcı tarafından ya da onun açık onayıyla girer. Test bitince sonucu (kazanan, izlenme süresi payları, tarih) projenin deney defterine yaz; bir sonraki kapağın ilk okuyacağı şey o defterdir.

## Yapma

- Videodan alınmış altyazılı kare, kanal logolu belge karesi, başlığı tekrarlayan uzun yazı.
- Tutan bir kapağın görünüşünü kopyalamak (yapısı alınır), ilgisiz ünlü ya da logo.
- Filmde olmayan görüntü, abartılmış sayı, ölümlü olayda şaka.
- Gerçek kişi, nesne ya da olayın yerine stok fotoğraf ya da üretilmiş görsel.
