# İstek (CTA), sabit yorum, yem kuralı

Kaynak numaraları `platform-farklari.md`'nin sonundaki listeyi gösterir (erişim 26.12.2026).

## 1. İçerik türüne göre tek istek

Bir videonun bir isteği olur. İkincisi birinciyi sulandırır: izleyici hangisini yapacağını seçmek yerine hiçbirini yapmaz.

| İçerik | İstek | Neden bu | Örnek |
|---|---|---|---|
| Tarif, yöntem, liste, kontrol listesi | Kaydet | İzleyicinin geri döneceği belli bir an var | "Bir dahaki hamurdan önce lazım olur, kaydet." |
| Hikâye, tavsiye, inceleme, "bunu bilmeliydin" | Belirli birine gönder | Öneri kişiden kişiye gider | "Hâlâ ekmeği buzdolabına koyan arkadaşına gönder." |
| Görüş, tartışmalı iddia | İçeriği olan yorum | Gerçek fikir ayrılığı var | "Sen hangisini seçerdin, neden?" |
| Uzun videonun parçası | Devamını izle | Kısa video fragman, uzun video yöntem | "Neden böyle olduğu kanaldaki uzun videoda." |
| Öncesi/sonrası, gösteri | Kaydet ya da gönder | Tarifse kaydet, "şuna bak" ise gönder | |
| Hiçbiri uymuyor | İstek yok | Zorla istek yemdir | Son cümle başa bağlanır (döngü) |

- **Kaydet** isteği geri dönülecek anı adlandırır ("bir dahaki … önce"); "sonra bakarsın" bir an değildir.
- **Gönder** isteği kişiyi durumuyla tarif eder ("hâlâ … yapan arkadaşına"); sayı ("5 kişiye") ve belirsizlik ("herkese") onu yeme çevirir.
- **Yorum** isteği yorumun *içeriğini* ister ("seninki hangisi?"), *eylemini* değil ("yorum yaz").
- **Devamı** isteği kısa videonun kendi ödemesini yapmasından sonra gelir; yalnız merak bırakan parça reklam gibi okunur ve kaydırılır.
- Takip ve beğeni isteği platformlarda yasak değildir (YouTube açıkça serbest der [Y8][Y9]); bu skill onları son saniyeyi harcadığı için önermez.
  Hangi isteğin erişimi ne kadar artırdığına dair sayı bu dosyada yoktur: platformlar yayımlamıyor.

## 2. İsteğin yeri

**Videoda**
- İstek ödemeden sonra gelir; ilk saniyeler kancaya aittir (`ILK_SATIR`).
- Son kare izlenmeden kapanan videoda son saniyedeki istek duyulmaz. Gözlem: iki katmanlı kurulum daha sağlamdır,
  ortadaki doruk anında örtük bir hatırlatma ("bunu kaydedenler için…") ve sonda açık istek.
  Elinde tutma grafiği varsa isteği düşüşün hemen öncesine al (`yt-retention`).
- Döngü kurulan videoda son cümle başa bağlanır; yeniden izleme isteğin kendisidir, ayrıca söz eklenmez.
- "İzlediğiniz için teşekkürler" türü kapanış isteğin yerini yer (`KAPANIS`).

**Açıklamada**
- İlk satır isteğe değil, ikinci kancaya ve izleyicinin arayacağı söze ayrılır; istek son satırdadır, etiketlerden önce.
- Videoda söylenen istekle açıklamadaki aynı türdendir (`ISTEK_UYUMSUZ`).
- Bağlantı: Shorts açıklamasında ve yorumunda tıklanmaz [Y4]; öbür ikisinde doğrulanmadı. Bağlantıyı profile ya da platformun kendi bağlantı aracına koy, açıklamada yerini söyle.

**Sabit yorum: dört kullanım** (biri seçilir; yorum senin hesabından, yayından sonra yazılır)

| Kalıp | Ne yazılır | Ne zaman |
|---|---|---|
| İkinci kanca | Videoda yer bulamayan tek çarpıcı ayrıntı ya da açık bırakılmış soru | Video kısa, konu derin |
| İtiraza yanıt | En sık gelecek "ama…"ya iki cümlelik cevap, varsa kaynağıyla | Tartışmalı iddia, şaşırtan sayı |
| Bağlantı ya da liste | Videoda sayılanların yazılı listesi, kaynak adları, bağlantının nerede durduğu | Tarif, liste, araç önerisi |
| İlgili video | Aynı konunun devamı olan videonun adı ve neyi cevapladığı | Seri, uzun video |

- Sabit yoruma yem yazılmaz ("ilk yorumu beğenin", "katılıyorsan 1 yaz").
- YouTube'da yoruma yazılan URL Shorts'ta tıklanmaz [Y4]; ilgili video için Shorts'un kendi "ilgili video" bağlantısı kullanılır.
- Sabit yorumun sıralamaya etkisi ve üç platformdaki sabit yorum sayısı doğrulanmadı.

## 3. Yem kuralı ve "yoruma yaz, göndereyim"

**Yem**: karşılığında içerik olmayan, yalnız sayıyı büyütmek için istenen etkileşim. Aşağıdaki tablo platformların yazılı kuralıdır;
"zanaat" satırı platform kuralı değil, bu skill'in tercihidir.

| | Instagram (Meta) | TikTok | YouTube |
|---|---|---|---|
| **Yasak** (kaldırma, hesap cezası) | Etkileşim karşılığı para ya da parasal değeri olan şey (çekiliş dahil); vaat edilen içeriği görmek için beğeni, paylaşım, takip ya da "herkese açık başka bir etkileşimi" şart koşmak ya da şartmış gibi göstermek ("kapı"); çok yüksek sıklıkta elle ya da otomatik paylaşım [I5] | Takipçi ya da etkileşim alıp satmak; bot ve betikle beğeni, yorum, paylaşım; otomasyonla tekrarlayan içerik göndermek; sistemleri aşmak için otomasyon aracı [T5] | Ödül, zorlama ya da botla etkileşim şişirmek; "sub4sub"; yalnız etkileşim teşvik etmek için var olan içerik; yüzlerce videoya aynı yorumu yazmak [Y8][Y9] |
| **Dağıtımı düşürür** | Etkileşimi yapay artırmak için kurulmuş yorum ağları ve içerikle ilgisiz uzun açıklamalar önerilmez [I4] | "Beğeniye beğeni" vaadi, takip ya da hediye için sahte teşvik, izlenmeyi artırmak için yanıltıcı iddia: Sizin İçin akışına giremez [T5] | Yazılı bir "düşürme" kuralı okunmadı |
| **Serbest** | Kuralda adı geçmeyen, karşılıksız ve şartsız istek | Yazılı yasak yalnız yukarıdakiler | "Beğen, yorum yap, abone ol" demek açıkça serbest [Y8][Y9] |
| **Zanaat (bu skill)** | Üç platformda da: beğeni isteği, "arkadaşını etiketle", "EVET yaz", "5 kişiyle paylaş" yazılmaz. Yasak oldukları için değil, isteğin tek hakkını harcadıkları için | | |

Doğrulanmadı: Instagram'da "engagement bait" adıyla ayrı bir sıralama cezası (bugün okunan Instagram sayfalarında bu söz geçmiyor); yukarıdaki kuralların ne sıklıkta uygulandığı.

**"Yoruma X yaz, sana göndereyim" (yorumdan özel mesaja)**

| Platform | Hüküm |
|---|---|
| Instagram | **Koşullu serbest.** Meta'nın kendi API'si yoruma özel yanıt göndermeye izin veriyor: yorumu yazana **tek** mesaj, yorumdan sonraki **7 gün** içinde; kişi yanıt verirse 24 saat içinde devam edilir [I6][I7]. Aynı Meta'nın spam kuralı ise vaat edilen içeriğe erişimi herkese açık bir etkileşime bağlamayı yasaklıyor [I5]. İkisini birlikte sağlayan kurulum: içerik yorum yazmadan da açıkta durur (profil bağlantısı, sabit yorum), yorum yalnız **kolay yol** olarak sunulur |
| TikTok | **Riskli, önerilmez.** Yoruma otomatik mesaj gönderen resmî bir araç doğrulanmadı; otomasyon aracı ve tekrarlayan otomatik gönderim yazılı yasak [T5]. Vaat doğruysa çağrının kendisi yasak listesinde değil. Bağlantı profile konur, yorumlar elle yanıtlanır |
| YouTube | **Uygulanamaz.** İzleyiciye özel mesaj yok; Shorts yorumundaki ve açıklamasındaki bağlantı tıklanmaz [Y4]. İçeriğe götüren yol "ilgili video" ya da kanal profil bağlantısıdır |

Her platformda:
1. **Serbest:** içerik açıkta da durur; çağrı bunu söyler ("liste profilde, yoruma KİT yazarsan mesajla da atarım"); mesaj vaat edileni **ilk mesajda** verir; otomasyon yalnız platformun resmî API'siyle ya da elle çalışır.
2. **Riskli:** içeriğe tek yol yorum ("yalnız yorum yazanlara"); ilk mesajda içerik yerine başka bir istek; platformun onay sürecinden geçtiği doğrulanmamış otomasyon aracı; aynı yorum yazarına ikinci mesaj.
3. **Yasak:** yorumun yanına takip, beğeni ya da paylaşım şartı; ödül ya da çekiliş karşılığı yorum; etkileşime girmemiş kişilere toplu mesaj; bot ya da betikle yorum yanıtı (TikTok).

Denetleyici bu çağrıyı `YORUM_KAPISI` diye işaretler. Koşul sağlanıyorsa üstüne gerekçe yazılır:
`# cta-kabul: liste profil bağlantısında da açık; mesaj resmî özel yanıtla, kişiye tek mesaj`.
Otomasyonu kurmak, hesaba üçüncü taraf araç bağlamak ve mesaj göndermek bu skill'in işi değildir; her biri kullanıcının açık onayını ister.

## 4. Yemden temize

| Yem | Yerine |
|---|---|
| "Katılıyorsan beğen" | Sil; istek hakkını kaydet ya da gönder için kullan |
| "Arkadaşını etiketle" | "Hâlâ … yapan arkadaşına gönder" |
| "5 kişiyle paylaş" | Tek kişiyi durumuyla tarif et |
| "Yorumlara EVET yaz" | "Seninki hangisiydi?" (cevabı bir içerik olan soru) |
| "Link için yoruma yaz" (tek yol) | Bağlantıyı profile koy; yorum kolay yol olarak kalsın (§3) |
| "Devamı için takip et" | Devamın ne zaman geleceğini ve neyi cevaplayacağını söyle |
| "Beğen, kaydet, paylaş, takip et" | Birini seç (§1) |
| "İzlediğiniz için teşekkürler" | Başa bağlanan son cümle ya da tek istek |
| `#fyp #viral #keşfet` | Konuyu söyleyen etiket ya da hiç |
