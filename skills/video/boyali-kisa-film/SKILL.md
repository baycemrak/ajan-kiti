---
name: boyali-kisa-film
description: Tek cümlelik fikirden 10–30 saniyelik boyalı (guaj, yağlı boya, fırça izli) animasyon filminin öyküsünü, referans görsel istemlerini ve zaman kodlu tek video istemini yazar; bozuk çekimin istemini onarır. "boyalı kısa film", "tablo gibi animasyon", "tek cümleden film", "video istemi yaz", "karakter tutmuyor, istemi düzelt", painterly short film, image-to-video prompt dendiğinde kullan. Yalnız istem yazar; üretim başlatmaz, kredi harcamaz. Kodla çizilen film için el-cizimi-animasyon ya da lemo-opuscar.
---

# Boyalı kısa film

Görünüşü referans görseller taşır, istem yalnız **ne olduğunu** anlatır. İstemler İngilizce yazılır, yanına Türkçe tek satır amaç konur.
Hangi modelin kullanılacağı, kredi ve lisans projenin kuralındadır; kredi harcanmadan önce kullanıcıya tahmini söylenir.

## 1. Öykü
Fikri şu zincire çevir: **biri bir şey ister → bir şey engeller → bir hamle yapar → hamle beklenmedik bir şeyi değiştirir → son görüntü ilk görüntüye cevap verir.**
Her halka öncekinin sonucudur; "sonra" ile bağlanan halka yerine "bu yüzden" ile bağlananı bul. Söz olmadan anlaşılmayan öykü elenir.

| Süre | Plan | Olay |
|---|---|---|
| 10 sn | 2–3 | tek sebep, tek sonuç |
| 15 sn | 3–4 ya da kesintisiz tek kamera | istek, engel, dönüş |
| 30 sn | 6–8 | tam zincir ve son görüntü |

Boş sayfada takılırsan üç sürenin hazır vuruş iskeleti: [`references/iskeletler.md`](references/iskeletler.md).

## 2. Görünüşü kilitle
Kullanıcı görsel verdiyse ondan, vermediyse tek deneme karesinden yaz; kullanıcı onaylayınca bu paragraf **her isteme aynen** girer:
boya cinsi ve fırça izinin boyu · kenarlar (sert, eriyen, çizgisiz) · üç ana renk ve bir vurgu · ışığın yönü ve sıcaklığı · yüzlerin ne kadar ayrıntılı olduğu · zeminin dokusu.
Elde görsel ya da video varsa paragrafı yazmadan önce envanter çıkar: fırça (boy, yön, kalınlık) · kenar · gölgenin kaç düzlem olduğu · palet (üç renk + vurgu) · siluet · karede kaç eşya var.
Onaylanan kare başka bir modelde yeniden boyatılmaz, kırpılmaz, kenarına bant eklenmez; oran uymuyorsa aynı modelde yeni kare üretilir. Stil en çok burada kaybolur.
Malzeme ve ışık sözcükleriyle anlat. Yaşayan sanatçı, stüdyo, film ve marka adı kullanma; gerçek kişiye benzetme.

## 3. Referans görseller
Kimlik ile mekân ayrı görsellerdedir; ikisi tek karede birleşince model birini öbürüyle birlikte değiştirir.

| Görsel | İstemde bulunur |
|---|---|
| Karakter | düz açık zemin, tam boy, önden + üç çeyrek + yandan, aynı giysi; siluetten tanıtan **iki** işaret (kırmızı atkı, tek kısa kol) |
| Mekân | insansız, geniş; giriş–çıkış yönleri ve üç derinlik katmanı belli |
| Eşya | yalnız öyküyü değiştiren eşya; elde tutuluşu ve boyu |
| İlk kare | karakter mekânda, hareket başlamadan yarım saniye önce |

**Referans dökümü** (istemden önce yazılır; yükleme sırası istemdeki numara sırasıdır):

| No | Dosya | Görevi | Hangi vuruşta |
|---|---|---|---|
| 1 | tilki-model.png | kimlik | hepsi |
| 2 | orman.png | mekân ve ışık | 0–10 sn |

Sağ ve sol, resme bakılarak yazılır (karakterin sağı ile ekranın sağı karışır).
**Eşya kilidi**, eşya başına tek cümle: kaç tane · nereye bağlı ya da nerede duruyor · hangi elde · durumu (kapalı, yarı dolu, kırık). KEEP satırına girer; çift eşya ve el değiştiren eşya buradan önlenir.

Kalıp: `[görünüş paragrafı]. [özne ve iki işareti]. [duruş ya da görünüm sırası]. [zemin]. No text, no logo, no extra characters.`
Kabul: iki işaret bütün görünümlerde aynı yerde, el ve ayaklar tam, fırça izi öbür görsellerle aynı boyda.

## 4. Video istemi
```
REFERENCES: image 1 = [karakter] (identity only). image 2 = [mekân] (place and light only). image 3 = [eşya].
LOOK: [görünüş paragrafı]
STORY: [bir cümle]
0.0–2.5s  [çekim ölçeği, kamera hareketi]. [özne] [tek fiil], because [sebep]. Ends on: [son duruş].
2.5–5.0s  …
SOUND: [saniye: ses ve malzemesi]
KEEP: [iki işaret], [giysi], [ışık yönü], brush texture fixed to the surfaces, one [karakter].
```
- Önce karar: **tek kesintisiz plan** mı, **kesmeli kurgu** mu. Tek planda kamera hiç kesmez; kesmeli kurguda ekran yönü (özne hep aynı yana gider) ve ışığın yönü planlar arasında korunur.
- Her satırda **bir kamera, bir özne eylemi**. "Ends on" sonraki satırın başlangıcıdır; hız ve yön taşınır.
- Fiziği yaz: ağırlık nereye biner, ne esner, ne geç kalır. "Dinamik", "epik" gibi sözler yerine ölçülebilir hareket.
- Olmasını istediğini söyle; yasak listesi en çok bir satır.
- Kredi harcamadan önce `python3 betik/istem_denetle.py istem.txt --sure 10` geçer: süre boşluğu, iki kamera, iki eylem, ölçülemeyen söz, eksik bölüm, REFERENCES'ta olmayan görsel numarası, tek plan derken kesme.
- Her istemin altına ayar tablosu: model · tür (görsel / görselden video / referanslı video) · oran · süre · yüklenecek referanslar (sırayla).
- Sıra: önce referans istemleri → görseller üretilir ve onaylanır → ana video istemi yazılır. Toplu üretimden önce tek deneme; krediyi tek deneme harcar.
- Süre modelin sınırını aşıyorsa filmi "Ends on" duruşlarından böl; son kare sonraki parçanın ilk karesidir.

## 5. Ses
Model sesi güvenilmezse sessiz üret, sonra ekle: bitmiş görüntüyü izle, temasların saniyesini çıkar, `earshot` ya da `real-sound` ile malzemesine göre ses koy. Müzik en güçlü olaydan hemen önce susar.

## 6. Onar
Önce tek kusuru adlandır, istemde yalnız onun satırını değiştir, gerisini aynen koru.

| Görülen | Sebep | Değişecek |
|---|---|---|
| Yüz ya da giysi değişiyor | referansın görevi belirsiz | REFERENCES'ta "identity only"; o planda daha yakın karakter görseli |
| Boya titriyor, kaynıyor | doku kameraya yapışık | "brush texture fixed to the surfaces"; daha yavaş kamera |
| Plastik 3B görünüyor | ışık sözleri parlak | parlaklık sözlerini çıkar, kenar ve boya kalınlığını yaz |
| Karakter kayıyor, ağırlıksız | temas yazılmamış | hangi ayak, nereye, ne zaman basar |
| İki olay birbirine karışıyor | satırda iki eylem | satırı ikiye böl |
| Fazladan kişi ya da uzuv | kalabalık kadraj | özne sayısını yaz, ölçeği yaklaştır |

Aynı kusur iki denemede geçmezse istem değil plan değişir: başka açı, daha yakın ölçek ya da olayın sonucunu gösteren plan.

## 7. Teslim
Tek dosya: öykü zinciri · görünüş paragrafı · referans istemleri · video istemi · ses listesi · onay bekleyen karar ve tahmini kredi.
