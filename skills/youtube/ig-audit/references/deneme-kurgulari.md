# Tek çekim, birkaç kurgu: hangisi tutuyor

Aynı videonun farklı kurgularını önce takip etmeyenlere gösterip (Trial Reels) kazananı ana akışa koyma yöntemi.
Trial Reels'in resmî işleyişi `reels-teshis.md`'de. Yöntemin çıkışı bir üreticinin kendi anlatımıdır (aşağıda); sonucu
**genellenmiş kanıt değildir**.

## Döngü

| # | Adım | Bitti sayılır | Kitte |
| --- | --- | --- | --- |
| 1 | **Tara:** nişteki videoları kendi kanalının medyanına göre sırala | Her satırda kat ve ham izlenme yan yana | `yt-viral` → `swipe.py` |
| 2 | **Konuyu bul:** aykırı videolarda birden çok kanalda yinelenen konu | "15 videonun 4'ü aynı konu" gibi sayım; tek kanalın tekrarı sayılmaz | `yt-viral` |
| 3 | **Sırala, kullanıcı seçer** | En çok üç konu, her birinin nedeni tek satır | `yapimci` alt ajanı |
| 4 | **Üç kanca + iskelet:** kancalar hesabın geçmişte tutan kancalarına dayanır | Her adayın yanında dayandığı gönderi ve medyan katı | `dopamin`, projenin kural defteri |
| 5 | **Kurguları çıkar** | Aşağıdaki "tek değişken" kuralı tutuyor | `video-use`, `hyperframes` |
| 6 | **Dene:** hepsi aynı gün, yakın saatte Trial Reel | Kullanıcı onayı alındı, saatler yazıldı | `short-video-distribution` |
| 7 | **~24 saat sonra karşılaştır** | Aşağıdaki karar tablosu | bu dosya |
| 8 | **Kazananı ana akışa al, sonucu yaz** | 7. gün medyan katı deney defterinde | projenin deney defteri |

8. adım 4. adımı besler; kayıt yazılmazsa döngü değil, tek seferlik deneme olur.

## Tek değişken

- Bir turda **yalnız bir şey** değişir: kanca, görünüş, tempo ya da uzunluk. İkisi birden değişirse kazananın nedeni bilinmez.
- Kurgular gerçekten farklı olmalı. Yalnız renk ya da yazı tipi değişen beş kopya hem bir şey öğretmez hem de Instagram'ın
  "aynı içeriğin birden çok kopyası" kuralına yaklaşır (`reels-teshis.md`, kaynak 3). Deneme Reels'in bu kuraldan ayrı tutulup
  tutulmadığı **doğrulanmadı**. Bu yüzden 2–3 kurguyla başla.
- Kazanmayan denemeler sonradan ana akışa konmaz.

## 24. saatte karar

Aynı saatte bakılan izlenme, 3. saniyede tutma ve erişim başına gönderim yan yana yazılır.

| Görülen | Karar |
| --- | --- |
| Biri öbürlerinin medyanının 2 katından çok **ve** tutma ya da gönderimde de geride değil | Kazanan o; ana akışa öner |
| Fark 2 katın altında | Kazanan yok. Kullanıcının sevdiği çıkar; "bu görünüş daha iyi" diye kural yazılmaz |
| İzlenme yüksek, tutma ve gönderim düşük | Dağıtım şansı olabilir; bir turda daha dene |
| Hepsi hesabın medyanının altında | Sorun kurguda değil, konu ya da kancada: `reels-teshis.md` |

2 kat bizim başlangıç eşiğimizdir, ölçülmüş bir sınır değildir. Tek deneme kalıp kanıtlamaz: aynı değişken **üç ayrı videoda**
aynı yönde kazanmadan kural defterine girmez.

## Sınırlar

- Her yükleme, ana akışa alma ve silme kullanıcı onayıyla; ajan kendiliğinden paylaşmaz.
- "Yoruma şunu yaz, DM'den göndereyim" otomasyonu alınmadı: yem çağrısıdır (`kisa-video` → `references/cta-ve-yem.md`).
- Trial Reels anahtarı hesapta görünmüyorsa yöntem uygulanamaz; aynı videonun kopyalarını ana akışa koyarak taklit etme.

## Nereden

Instagram Reel DhH0MipuqUE (19.12.2026; 26.12.2026'da yerelde yazıya döküldü, kareleri okundu). Videoda gösterilen tek örnek: beş
kurgu 26–27 saatte 1.805 · 2.013 · 16.282 · 1.842 · 1.684 izlenme; kazanan ana akışta 7 günde 50.710, hesabın olağanının 2,55 katı.
Sayılar üreticinin kendi beyanıdır, doğrulanmadı. Eşikler, tek değişken kuralı ve kopya uyarısı bizim eklememizdir.
