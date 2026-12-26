# Platform farkları: TikTok, Instagram Reels, YouTube Shorts

Her hücre platformun kendi sayfasından **26.12.2026**'da okundu; köşeli sayı sondaki kaynağı gösterir.
Okunamayan hücrede sayı yoktur. Bu sayılar yılda birkaç kez değişir: bir sınırı kullanıcıya söylemeden ya da
`betik/cta.py`'ye yeni kural eklemeden önce yazılı URL'yi yeniden aç (`kaynaga-dayan`).

| | TikTok | Instagram Reels | YouTube Shorts |
|---|---|---|---|
| **Azami süre** | Uygulamada çekilen video 10 dk, yüklenen video 60 dk [T1] | 20 dk'ya kadar; 3 dk'yı geçen Reel yeni izleyiciye önerilmez [I1] | 3 dk; kare ya da dikey olmalı (15.10.2024'ten sonra yüklenenler) [Y1] |
| **Metin sınırı** | Video açıklaması 2.200 UTF-16 birimi. Fotoğraf gönderisinde başlık 90, açıklama 4.000 birim [T2][T3] | doğrulanmadı (26.12.2026) | Başlık 100, açıklama 5.000 karakter; `<` ve `>` kullanılamaz [Y2] |
| **Görünür kesim** (akışta "devamı"ndan önce görünen) | doğrulanmadı (26.12.2026) | doğrulanmadı (26.12.2026) | doğrulanmadı (26.12.2026) |
| **Etiket (hashtag)** | Sayı sınırı doğrulanmadı. Etiket ve @ anması boşluk ya da satır sonuyla ayrılınca tanınır [T2] | Gönderi başına en çok 5; açıklamaya ya da yoruma yazılır; boşluk ve `$`, `%` gibi özel karakter çalışmaz [I2] | Başlığa ve açıklamaya yazılır; 60'tan çok olursa **hepsi** yok sayılır; en çok üçü başlığın üstünde gösterilir; videoyla ilgisiz etiket kaldırma nedenidir [Y3] |
| **Bağlantı nerede durabilir** | doğrulanmadı (26.12.2026) | doğrulanmadı (26.12.2026) | Shorts açıklamasındaki ve Shorts yorumlarındaki URL tıklanmaz. Tıklanan: Shorts'taki "ilgili video" bağlantısı ve kanal profil bağlantıları (14'e kadar) [Y4]. Kurallara aykırı içeriğe götüren bağlantı her yerde yasak, sabit yorum dahil [Y5] |
| **Yapay zekâ beyanı** | Gerçekçi görüntü, ses ya da video içeren AI içeriği etiketlemek zorunlu; tümü üretilmiş ya da önemli ölçüde düzenlenmiş içerikte isteniyor. İçerik Kimliği (C2PA) taşıyan dosyaya otomatik etiket konur ve kaldırılamaz. Etiketsiz içerik kaldırılabilir, kısıtlanabilir ya da TikTok'ça etiketlenir [T4][T5] | Fotogerçekçi görüntü/video ya da gerçekçi ses AI ile üretildiyse ya da esaslı düzenlendiyse etiket zorunlu (sayfanın örneği: AI ile üretilmiş şarkı). Çizgi film, elle çizim, tablo görünümü ve küçük düzeltme etiket istemez. Etiketsiz içerik önerilere girmez; sürekli etiketlemeyen profil de girmeyebilir [I3][I4] | Gerçek kişiye yapmadığını yaptıran, gerçek olay ya da yerin görüntüsünü değiştiren, yaşanmamış gerçekçi sahne üreten içerikte ve videonun odağı AI müzikse beyan zorunlu. Gerçek dışı içerik, tam animasyon ve küçük düzeltme beyan istemez. Sürekli beyan etmeyene YouTube etiketi kendisi koyabilir; içerik kaldırma ve Ortak Programı'nın askıya alınması cezası var [Y6] |
| **Yeniden yüklenen, filigranlı içerik** | Yaratıcı düzenleme eklenmemiş, yeniden kullanılmış içerik (sayfanın örneği: başkasının filigranı ya da logosu görünen klip) Sizin İçin akışına giremez [T5] | Başka kaynaktan alınıp önemsiz düzenlemeyle paylaşılan, değer katmayan içerik önerilmez. Filigran sözü bu sayfada geçmiyor [I4] | Para kazanma politikası: başka sosyal sitelerden derlenen kısa videolar ve esaslı değişiklik yapılmadan kopyalanan içerik para kazanamaz, özgün sahibi izin verse de. Yorum ve hikâye eklenmiş düzenleme olur [Y7]. Öneriye etkisi doğrulanmadı |

## Bu tablodan çıkan işler

- Aynı dosya üç yere gidecekse **en dar** sınıra göre yaz: 3 dakikanın altı, 5 etiket ya da daha az, açıklama 2.200 birimin altı, bağlantı açıklamada değil.
- Bir platformun uygulamasından indirilen (filigranlı) dosya öbürüne yüklenmez; kurgu çıktısından, temiz dosyadan yüklenir.
  Filigranı silmek çözüm değildir: asıl kural "yeni bir şey katmamış yeniden kullanım"dır ve dosya hâlâ odur.
- Beyan platform platform sorulur ve platformun kendi kutusunda açılır; projenin beyan kuralı bu tablodan önce gelir.
- Yükleme, gizlilik ve onay kapısı `short-video-distribution`'da; bu dosya yalnız sınırları tutar.

## Doğrulanamayanlar (26.12.2026)

- Üç platformda da akışta görünen ilk karakter sayısı. `ig-caption`'ın 125 karakterlik kutusu kaynak deponun yaklaşık değeridir, resmî sayı değildir.
- Instagram açıklamasının üst sınırı (`ig-caption` 2.200 sayar; resmî sayfada okunmadı).
- TikTok uygulamasının kendi açıklama kutusundaki sınır: okunan 2.200, geliştirici API'sinin video gönderisi sınırıdır.
  Dolaşan "4.000" aynı API'nin **fotoğraf** gönderisi açıklamasıdır; uygulamada videoya uygulandığı doğrulanmadı.
- TikTok ve Instagram'da açıklamadaki bağlantının tıklanıp tıklanmadığı; TikTok'ta profil bağlantısının kimlere açık olduğu.
- TikTok'ta etiket sayısı sınırı.
- Üç platformda sabit yorum sayısı ve sabit yorumun sıralamaya etkisi.
- Reels'te başka uygulamanın filigranına özel bir kural (okunan sayfa yalnız "özgün olmayan içerik" diyor).

## Kaynaklar (erişim 26.12.2026)

TikTok
- [T1] Camera tools, "Video length": https://support.tiktok.com/en/using-tiktok/creating-videos/camera-tools
- [T2] Content Posting API, Direct Post (`title`, `is_aigc`): https://developers.tiktok.com/doc/content-posting-api-reference-direct-post
- [T3] Content Posting API, Photo Post (`title`, `description`): https://developers.tiktok.com/doc/content-posting-api-reference-photo-post
- [T4] About AI-generated content: https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content
- [T5] Community Guidelines, Integrity and Authenticity (yayın 25.08.2026, yürürlük 24.09.2026): https://www.tiktok.com/community-guidelines/en/integrity-authenticity
- [T6] Stitch (yeniden kullanım izni, silme): https://support.tiktok.com/en/using-tiktok/creating-videos/stitch

Instagram / Meta
- [I1] Record a reel on Instagram: https://help.instagram.com/270963803047681
- [I2] Use hashtags on Instagram: https://help.instagram.com/351460621611097
- [I3] Label AI content on Instagram: https://help.instagram.com/761121959519495
- [I4] Recommendations on Instagram: https://help.instagram.com/313829416281232
- [I5] Meta Community Standards, Spam: https://transparency.meta.com/policies/community-standards/spam/
- [I6] Send a Private Reply to a Commenter: https://developers.facebook.com/docs/instagram-platform/private-replies
- [I7] Messenger Platform and IG Messaging API policy: https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy

YouTube
- [Y1] Three-minute Shorts: https://support.google.com/youtube/answer/15424877
- [Y2] YouTube Data API, `videos` (`snippet.title`, `snippet.description`): https://developers.google.com/youtube/v3/docs/videos
- [Y3] Use hashtags for YouTube search: https://support.google.com/youtube/answer/6390658
- [Y4] Share links with your audience: https://support.google.com/youtube/answer/13748639
- [Y5] External links policy: https://support.google.com/youtube/answer/9054257
- [Y6] Disclosing use of altered or synthetic content: https://support.google.com/youtube/answer/14328491
- [Y7] YouTube channel monetization policies (reused / inauthentic content): https://support.google.com/youtube/answer/1311392
- [Y8] Spam, deceptive practices and scams policies: https://support.google.com/youtube/answer/2801973
- [Y9] Fake engagement policy: https://support.google.com/youtube/answer/3399767
- [Y10] Contest policies and guidelines: https://support.google.com/youtube/answer/1620498
