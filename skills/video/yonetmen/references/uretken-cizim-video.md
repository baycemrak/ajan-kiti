# Görsel ve video modeline iş yaptırmak (Referans)

> Bir görsel modele (Flow/Nano Banana, Gemini, GPT Image…) karakter, poz, mekân çizdirmeden ya da bir video modeline
> (Omni, Veo, Seedance…) plan yazmadan önce oku. Projenin stil kilidi, lisans, kredi ve onay kuralları önce gelir.
> Kaynak: "AI Animation Studio Pack" (20.12.2026'da okundu; yalnız yöntem) + kitin kendi kayıtları. **[kayıt]** = kit hazırlanırken
> yaşandı. İşaretsiz maddeler paketin iddiasıdır, henüz denenmedi.

## 1. Varlık listesi: çizdirmeden önce (bitiş: plan listesindeki her karakter, hâl, eşya ve mekânın satırı var)

`| Ad ve hâl | Görünüş/açı | Hangi planlarda | Önem (başrol / yardımcı / fon) | Kaynak görsel | Durum |`

- **Her görünür hâl ayrı varlıktır:** temiz, ıslak, kirli, atletli, montlu. Hâl yazılmazsa model karakteri ilk hâline döndürür.
- **Emek öneme göre:** başrol tam set; birkaç saniye görünen figüran tek çizim; kalabalık tek sayfa (farklı boy ve yaş, üst üste duran grup).
- **Ölçek sayfası:** çok büyük ya da çok küçük eşya, karakterle yan yana bir kez çizilir; bütün planlar o orana uyar.
- **Mekân yerleşimi:** karakter mekânın bölümleri arasında geziyorsa önce kaba yerleşim (kroki ya da Blender kutuları), sonra boyama.
- Durum yalnız üçtür: `çizilecek` · `düzelt: <ne>` · `onaylı`. Onaylı olmayan varlık sahneye girmez. Kaynak görselin yanında istemi durur.

## 2. Görsel istemi

- **Düzenlemede tek değişiklik.** Kalıp: "bu görseli düzenle; yalnız <X> değişir" + korunacakların adı adı listesi (konum, ölçek, yüz, çizgi, renk, fon).
  Aynı öğe için hem "aynı kalsın" hem "değişsin" yazılmaz. **[kayıt]** Bir maskotun ağız ve göz seti bu kalıpla çıktı.
- **Zincirleme düzenleme yapma:** her varyant onaylı ana çizimden türetilir, bir önceki varyanttan değil. Her turda küçük kayma birikir (bizim çıkarımımız, ölçülmedi).
- **Her referansa tek görev:** "1. görsel: yüz ve oran · 2. görsel: yalnız çizgi ve boya dili". Görev yazılmazsa model ikisini karıştırır.
  İki referans aynı karakterin iki hâliyse hangisinin şimdi geçerli olduğunu yaz.
- **Birbirine göre anlam kazanan çizimleri tek sayfada iste:** yürüyüş ve koşu fazları, dört görünüş, boy kıyası.
  **[kayıt]** 20.12.2026: koşunun dört fazı ayrı ayrı istendi, dördü de aynı adımı çizdi; dördü tek sayfada istenince döngü çıktı.
  Tek sayfada görünüşler bozulursa tersine sayfayı böl.
- **Yakın ve uzak uzvu ayır:** hangisinin önde olduğunu ve uzaktakinin bir ton koyu olduğunu yaz. **[kayıt]** Aynı tondaki bacaklarda sağ–sol değişimi okunmadı.
- **Model sayfası:** düz nötr gri fon, sahne ışığı yok, gövde baştan ayağa kadrajda; önden 3/4, arkadan, yakın yüz, profil.
- **Sahne isteminin sırası:** kadraj ve kamera yeri → özne (poz, kostüm, yüz, **elleri ne yapıyor**) → ön / orta / arka katman → ışığın kaynağı ve yönü → en çok üç adlı renk → çizgi ve boya dili.
  Ön katman yazılmazsa kare afiş gibi düz çıkar.
- **Dil karışmaz:** düz hücre çizgi filminde "cinematic", "render", "photoreal" yazılmaz; 3B görünüme kaydırır. "8K", "masterpiece" hiçbir işe yaramaz.
- **Filtreye takılırsa** istem hileyle değiştirilmez; poz ya da plan değişir, eksik kayda yazılır.

### Çizimi kabul etme (onaylı çizimle yan yana, 1:1)
1. **Kimlik:** kafa oranı, göz biçimi, çene, imza ayrıntı aynı mı?
2. **Güzelleşme:** karakter daha pürüzsüz, daha sevimli, daha sıradan mı olmuş? Başrolde ret sebebidir; kolay gözden kaçar.
3. **Yan hasar:** istenmeyen bölgede gölge, keskinlik, renk, leke değişti mi? **[kayıt]** Koşu sayfasında dört çizimin ikisinde atlete leke geldi; oynatınca yanıp söndü.
4. **Aynı film:** öbür varlıkların yanında aynı elden çıkmış gibi mi; ekranda duracağı boyda okunuyor mu?

İki düzenleme denemesi kimliği bozduysa üçüncüyü yazma, yöntemi değiştir: parçayı kendi motorunla çiz, hâl değişimini videoda yaptırıp
en iyi karesini al (kredi onayıyla; kamera ve poz sabit, yalnız değişen şey hareket eder) ya da planı o çizimi istemeyecek biçimde kur.

## 3. Hangi plan doğrudan modele, hangisi önce provaya
Biri doğruysa önce prova ([`hareket-provasi`](../../blender-3d/rehberler/hareket-provasi/REHBER.md)), değilse doğrudan üretim:
kamera belli bir yol izliyor · olayların sırası ya da zamanı espriyi taşıyor · kim nerede önemli · biri bir şeyin üstüne iniyor ya da çarpıyor ·
çok büyük ile çok küçük yan yana · anlatmak göstermekten uzun sürüyor. Gerekçe plan listesinin "risk" sütununa yazılır.
Kendi motorunda çizilen filmde bu ayrım yoktur; prova zaten motordur.

## 4. Video istemi

- **Önce saniyeyi böl, sonra yaz.** 15 saniyede 7 değil 4 plan. Planda tek fikir. Yön ya da eşya dönmesi kritikse o an kesilmeden tek planda kalır.
- **Görünüşü anlatma:** kimlik, kostüm ve mekân referans görselde durur; metin yalnız eylem, kamera, zaman ve sestir. İkisi birden yazılınca karakter kayar.
  İstisna: referansı olmayan figüran.
- **Eylemi numaralı sırayla yaz.** Her hareketin **nedeni** olur (ne itiyor, ne çekiyor, ne durduruyor); nedensiz hareket süzülme gibi görünür. Boyut ve mesafe gerçek birimle.
- **Duygu sözcüğü abartılır:** "yorgun" uyur, "utanmış" kıpkırmızı olur. Yerine görünen davranış. Tepkiler küçük: "baş sabit, yalnız gözler kayar".
- **İstemdeki her isim kadraja girer.** **[kayıt]** "tripod" yazıldı, kadraja tripod geldi. İstenmeyeni adıyla yasaklamak yerine olması gerekeni yaz ("eller boş"). Fazla olan şey için "daha az" deme, sözcüğü sil.
- **Kamera sabittir,** hareket istenmedikçe; istenirse plan başına tek, adı ve zamanı belli hareket.
- **Işık yönü ve günün saati** sahnenin her isteminde aynı cümleyle.
- **Tek mekân referansı.** Yeni plan eskisine uyacaksa onaylı çekimden kare ver: biri açı, biri ayrıntı, biri karakterin o anki hâli için.
- **Elle çizilmiş storyboard karesi video modeline verilmez;** eskiz resme sızar. Eskiz insana gider, modele yazı ya da temiz prova karesi.
- **Riskli efekti** (ıslanma, dönüşüm, kıyafet değişimi) önce tek karakterde, boş fonda dene; sonra sahneye koy.
- Onaylı müzik kurguda eklenir; istemde müzik istenmez.

- **Başı ve sonu ver:** hâl değişiminde iki uç kareyi ver, modelden yalnız arayı iste; geçişi yoktan uydurtma.
- **Fiziği adım adım yaz:** "fren: burun çöker, arka hafif kalkar, sürücü öne devam eder". Su altında kontrastın düşmesi, sürüklenme ve kabarcık yazılmazsa mavi filtreli kuru sahne çıkar.
- **Konuşan başrol için video model sayfası:** ≈12 sn, düz fon; önce bir kısa replik ve tek jest, sonra tam boyda kamera bir tur döner. Yüz ve giysi her açıdan aynı kalmalı.
- **Boş kalan kamusal mekân:** beğenilen çekimi bozmadan düzenleme kipinde birkaç yavaş figüran ekle. Erken biten iyi çekimi yeniden üretme, uzat.

### Bozuk çekimin teşhisi (yeniden üretmeden önce nedeni bir cümleyle yaz)

| Görünen | Olası neden | En küçük düzeltme |
|---|---|---|
| Tepki sebepten önce geliyor | Sıra belirsiz | Eylemi numaralı adımlara böl |
| Oyun fazla büyük | Duygu sözcüğü | Görünen davranışla değiştir |
| Kesmeden sonra ters yöne gidiyor | Plan çok | O anı tek planda tut |
| Karakter eski hâline dönüyor | Hâl söylenmemiş | Hâl karesini ekle, görevini yaz |
| Karakter ya da renk kayıyor | Görünüş metinde yeniden anlatılmış | Tarifi sil, referansı bırak |
| Yanlış kişi yapıyor | Grup birbirinin aynı | Provada ayırt edici renk + metinde kim olduğu |
| Süzülüyor, ağırlıksız | Neden yazılmamış | Neyin ittiğini ve durdurduğunu yaz |
| Provanın kamerasına uymuyor | Prova fazla ayrıntılı | Düz renk kutulara indir |
| Kukla gibi oynuyor | "Hareketi aynen kopyala" denmiş **[kayıt]** | `hareket-provasi` → "Gri kutu istemi" |
| Yapay, sıradan görünüyor | Üslup "cinematic" gibi genel | Nasıl yapıldığını tarif et (çizgi, boya, kare hızı) |

## 5. Çekim seçimi ve yeniden isteme
- **Bütün çekimi değil parçasını ara:** açılış birinden, tepki öbüründen gelebilir. Sıra: oyun → eylemin netliği → karakter doğruluğu → süreklilik → pürüzsüzlük.
- **Tek başına yargılama:** plan kurguya konur, öncekiyle ve sonrakiyle birlikte bakılır. Esprinin önündeki sessizlik tempo için kısaltılmaz.
- **Çekim kaydı:** `| Plan | Çekim | tut / kısmen / at | işe yarayan saniyeler | sorun |`.
- **Yeniden isteme notu:** tutulacak · sorun · gereken tek değişiklik · uyması gereken komşu kareler. Bir notta tek düzeltme.
- **Önce ucuz taslak** (düşük çözünürlük), sonra yalnız seçilen çekim. Deneme sınırı SKILL.md'dekidir: üç üretimde tutmadıysa plan değişir.
- **Seri üretimden önce iki deneme planı:** biri kolay, biri en zor; hattın tamamından geçer. Hat onlarda düzeltilir.
