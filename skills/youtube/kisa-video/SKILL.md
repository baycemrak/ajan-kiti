---
name: kisa-video
description: "TikTok, Instagram Reels ve YouTube Shorts için yazılan kısa videonun ortak kuralları - platform fark tablosu (süre, açıklama ve başlık sınırı, etiket, bağlantı, yapay zekâ beyanı, filigranlı içerik; resmî kaynaklı), TikTok iskeleti, döngü, düet ve Stitch, içerik türüne göre tek istek (CTA) ve yeri, sabit yorum, yem (engagement bait) kuralı ve yorumdan özel mesaja çağrının hükmü; açıklamayı denetleyen betik. \"kısa video kuralları\", \"TikTok senaryosu\", \"Reels mi Shorts mu\", \"platform sınırları\", \"CTA ne olsun\", \"sabit yorum\", \"yoruma yaz link göndereyim\", \"yem mi\", \"engagement bait\", \"düet\", \"stitch\", \"döngü kur\" dendiğinde kullan. Uzun videodan parça seçmek yt-shorts, bitmiş dosyanın dağıtımı short-video-distribution, Instagram açıklamasını yazmak ig-caption işidir."
---

# Kısa video (TikTok, Reels, Shorts)

Üç platformun ortak yüzeyi: aynı dikey video üç yere gider ama sınırlar, bağlantının yeri ve "yem" sayılan şey aynı değildir.
Bu skill yazmaz ve yüklemez; kuralı verir ve metni denetler. Projenin kendi kuralı (beyan, telif, dış hesaba yazma onayı,
izleyiciye görünen metin) bu dosyadan önce gelir.

## Hangi iş hangi skill'de

| İş | Skill |
|---|---|
| Platform sınırı, tek istek, sabit yorum, yem, TikTok iskeleti | **bu skill** |
| Uzun videodan kısa parça seçmek, kısa videodan uzuna köprü | `yt-shorts` |
| Kancanın kendisi, ritim, saniye saniye sıkılma taraması | `dopamin` |
| Instagram açıklamasını yazmak ve 125 karakterlik kutuda görmek | `ig-caption` |
| Başlık ve kapak yazısı | `yt-package` · kapak görüntüsü `kapak` |
| Dosya denetimi, gizlilik, onay, yükleme sayfası | `short-video-distribution` |
| Paylaşılanların istatistiğini okumak | `ig-audit` · `yt-retention` |

## 1. Platformu ve sınırı seç

Sınır söylemeden önce `references/platform-farklari.md`'yi aç: her hücrenin resmî kaynağı ve okunma tarihi orada.
Tabloda "doğrulanmadı" yazan hücre için sayı söylenmez; gerekiyorsa platformun sayfası o an açılır (`kaynaga-dayan`).

Ezberde tutulacak kadarı (26.12.2026): Shorts 3 dakika ve açıklamadaki bağlantı tıklanmaz · Reels 3 dakikayı geçince
yeni izleyiciye önerilmez, gönderi başına 5 etiket · TikTok video açıklaması 2.200 UTF-16 birimi · üçü de gerçekçi
yapay zekâ içeriğinde beyan ister · başka uygulamanın filigranını taşıyan dosya TikTok'ta Sizin İçin akışına giremez.

Aynı dosya üç yere gidecekse en dar sınıra göre yazılır; metin yine platform başına ayrı yazılır.

## 2. TikTok'a yazıyorsan

`references/tiktok.md`: uzunluğa göre iskelet ve yeniden kanca yerleri, üç döngü tekniği, düet ve Stitch'in ne zaman
bilgi kattığı, işleyiş kuralları. Orada "gözlem" diye işaretli satır TikTok'un yazılı kuralı değildir; kullanıcıya öyle söylenir.

## 3. Tek istek

1. İçerik türünü söyle (tarif/liste · hikâye/tavsiye · görüş · uzun videonun parçası · gösteri).
2. `references/cta-ve-yem.md` §1'den **bir** istek seç; hiçbiri uymuyorsa istek yok, son cümle başa bağlanır.
3. Yerini yaz: videoda ödemeden sonra, açıklamada son satırda; ilk satır kancaya ve aranan söze ayrılır (§2).
4. Sabit yorum gerekiyorsa dört kalıptan birini seç (ikinci kanca · itiraza yanıt · bağlantı ya da liste · ilgili video).

Bitti ölçütü: istek tek cümle, karşılığında izleyicinin aldığı şey adıyla yazılı, videodaki ve açıklamadaki istek aynı türden.

## 4. Yem ve "yoruma yaz, göndereyim"

Kısa hüküm (ayrıntı ve kaynaklar `references/cta-ve-yem.md` §3):

- **Instagram: koşullu serbest.** Meta yoruma özel yanıt göndermeye izin veriyor (yorumu yazana tek mesaj, 7 gün içinde);
  aynı Meta vaat edilen içeriği herkese açık bir etkileşime **şart koşmayı** yasaklıyor. İçerik yorum yazmadan da açıkta
  durur (profil bağlantısı, sabit yorum); yorum kolay yoldur, tek yol değil. Takip ya da beğeni şartı eklenmez.
- **TikTok: önerilmez.** Resmî otomatik mesaj aracı doğrulanmadı, otomasyon aracı yazılı yasak. Bağlantı profilde, yanıt elle.
- **YouTube: uygulanamaz.** İzleyiciye özel mesaj yok, Shorts yorumundaki bağlantı tıklanmaz; yol "ilgili video" ya da kanal bağlantısı.
- Üçünde de yasak: ödül ya da çekiliş karşılığı etkileşim, etkileşim takası, etkileşime girmemiş kişilere toplu mesaj.

Otomasyon kurmak, hesaba araç bağlamak ve mesaj göndermek kullanıcının açık onayını ister; bu skill kurmaz.

## 5. Denetle

```
python3 betik/cta.py aciklama.txt --platform reels
python3 betik/cta.py aciklama.txt --platform shorts --baslik "…" --senaryo senaryo.txt
```

Çıkış 0 temiz · 1 bulgu · 2 girdi okunamadı ya da 20.000 karakterden uzun. Bulgular: `COK_ISTEK` · `YEM` · `YORUM_KAPISI` · `ILK_SATIR` · `KAPANIS` ·
`GENEL_ETIKET` · `SINIR` (yalnız `--platform` ile, yalnız doğrulanmış sınırlar) · `ISTEK_UYUMSUZ` (`--senaryo` ile).
Her bulgu ya düzeltilir ya üst satıra `# cta-kabul: <neden>` yazılır (ör. yorum çağrısında içeriğin açıkta da durduğu).
Kabul satırı yalnız açıklamada işler; senaryo bulgusu kabul edilmez, senaryo düzeltilir.
Görünür kesim için kural yoktur: resmî sayı doğrulanamadı. Temiz çıkması isteğin iyi olduğunu göstermez.

## Teslim

Platform başına: metin (karakter ve etiket sayısıyla) · seçilen tek istek ve nedeni · sabit yorum (varsa, kalıbıyla) ·
`cta.py` çıktısı · beyan gerekip gerekmediği ve hangi kaynağa göre · doğrulanmamış varsayımlar. Hiçbir şey paylaşılmaz.

## Yapma

- Kaynağı olmayan oran, eşik ya da "algoritma şunu sever" cümlesi; platform yayımlamadıysa "gözlem" denir.
- Filigran silmek, hesap türünü değiştirerek ses kitaplığını genişletmek, kendi videona yorum yarışı kurmak.
- İstek olsun diye istek; iki istek; "izlediğiniz için teşekkürler".
