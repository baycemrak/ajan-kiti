# Short'tan uzun videoya köprü

Short, aynı konudaki uzun videoya izleyici taşıyacaksa oku. Bütün kaynaklar YouTube Yardım
sayfalarıdır; erişim tarihi 26.12.2026. Sayfası açılıp okunamayan her şey "doğrulanmadı" diye durur.

## Kural

- **Short özet değildir.** Uzun videonun açtığı sorunun ilk yarısını verir: soruyu kurar, bir kanıt ya da
  tek bir çarpıcı an gösterir, cevabın geri kalanını uzun videoya bırakır. Cevabı bitiren Short'tan sonra
  izlenecek bir şey kalmaz.
- **Aynı konu.** Köprü yalnız Short'un sorusunu gerçekten yanıtlayan uzun videoya kurulur. Öyle bir video
  yoksa köprü kurma; kullanıcıya "bu Short'un uzun videosu yok" de ve hangi uzun videonun eksik olduğunu
  bir cümleyle yaz.
- **Uzun videoda Short'ta olmayan ne var?** Bunu tek somut şeyle söyle (deneyin sonucu, ikinci olay,
  belge). "Devamı kanalda" bir neden değildir.
- Short kendi başına ayakta kalmalı (`SKILL.md` → Picking). Köprü, yarım bırakılmış cümle değildir.

## Yüzeyler

| Yüzey | Var mı, nasıl ayarlanır | Tıklanır mı | Kaynak |
| --- | --- | --- | --- |
| **İlgili video** | Var. Yüklemeden sonra: Studio → İçerik → Short → "İlgili video" → kaydet. Gelişmiş özellik erişimi ister. Hedef kendi kanalından video, Short ya da canlı yayın; herkese açık ya da liste dışı olmalı. | Evet. İzleyici bağlantıyı Shorts oynatıcısında kanal adının altında görür. | [1] |
| Studio'nun klip aracıyla kesilen Short | Kaynak video kendiliğinden ilgili video olur; Short gizli, liste dışı ya da çocuklara özel ise olmaz. | Evet | [2] |
| **Açıklama** | Yazılır, ama Shorts açıklamasındaki URL tıklanmaz. Bahsetme (@kanal) ve konu etiketi tıklanır. | URL hayır | [3] |
| **Sabit yorum** | Yorum sabitleme var ve gelişmiş özellik erişimi ister (⋮ → Sabitle). Shorts yorumundaki URL de tıklanmaz. Sabitleme sayfası Shorts'u ayrıca anmıyor: Shorts'ta nasıl göründüğü **doğrulanmadı**. | URL hayır | [3] [4] |
| **Bitiş cümlesi** | Platform özelliği değil, metnin son cümlesi ve ekran yazısı. | — | — |
| Kanal profil bağlantıları | Kanal sayfasında en çok 14 bağlantı gösterilebilir; Short'tan bir tık uzakta. | Evet | [3] |

Doğrulanmadı, bu yüzden plana yazılmaz: Shorts'ta bitiş ekranı ya da kart; ilgili videonun mobil
uygulamadan ayarlanması (sayfa yalnız Studio adımlarını veriyor); köprüden gelen tıklamanın Analytics'te
hangi adla göründüğü.

Sonuç: tıklanan tek köprü **ilgili video**dur. Açıklama ve sabit yorum bağlantı taşımaz; uzun videonun
**başlığını sözle** taşır ki izleyici arayıp bulabilsin.

## Her Short için yazılanlar

1. **İlgili video:** uzun videonun başlığı ve adresi. Kullanıcıya "yüklemeden sonra Studio'dan ekle" diye
   ayrı satırda hatırlat; yükleme sırasında unutulur.
2. **Bitiş cümlesi:** sorunun kalan yarısını adıyla söyler ve döngü noktasından **önce** gelir. Ekrandaki
   yazı aynı şeyi başka sözcüklerle verir. "Abone ol", "devamı için takip et" yazılmaz.
3. **Açıklamanın ilk satırı:** uzun videonun tam başlığı, tırnak içinde; URL yok.
4. **Sabit yorum:** uzun videoda olup Short'ta olmayan tek şey + başlık; URL yok.

Çıktı bloğu:

```
KÖPRÜ
  uzun video    : <başlık> · <adres>
  ilgili video  : yüklemeden sonra Studio → İçerik → Short → İlgili video
  bitiş cümlesi : <söz> / ekranda: <yazı>
  açıklama      : <ilk satır>
  sabit yorum   : <metin>
  uzun videoda fazladan ne var: <tek şey>
```

## Ölçerken ve planlarken bilinmesi gerekenler

- **İzlenme sayımı.** İzlenme, Shorts dahil her biçimde video oynamaya başladığı anda sayılır. Ayrı
  bir ölçü var: "Engaged views" = izleyicinin ilk saniyelerden sonra da kaldığı izlenmeler, döngüler
  sayılmaz. Oranı Analytics → İçerik → Shorts sekmesinde "How viewers engaged" kartındaki **"Stayed to
  watch"** yüzdesidir. Kanca bu yüzdeyle değerlendirilir, ham izlenmeyle değil. Para ve uygunluk
  hesabı da ham izlenmeye değil "engaged / qualified Shorts views"a bakar. [5] [6]
  Eski kaynaklarda geçen "Viewed (vs. swiped away)" adı bugünkü yardım sayfasında yok: aynı ölçü olduğu
  **doğrulanmadı**. Hiçbir "şu yüzdenin altı tutmaz" eşiği resmî değildir; kanalın kendi medyanıyla
  karşılaştır.
- **Müzik ve gelir.** Müziksiz Short'un geliri bütünüyle üretici havuzuna gider. Bir müzik parçası
  kullanılırsa o Short'un izlenmelerine bağlı gelirin yarısı, iki parçada üçte biri havuza gider; kalanı
  müzik lisansına ayrılır. Üretici kendi payının %45'ini alır; bu oran müzik kullanınca değişmez. [6]
- **Havuzdan pay alma koşulu.** 1 Şubat 2027'den başlayarak aylık pay için son 90 günde en az 10 milyon
  "qualified Shorts views" gerekir. [6]
- **Short sayılma koşulu.** Kare ya da dikey en-boy oranı ve en çok üç dakika (15.10.2024 ve sonrasında
  yüklenenler). 16:9 gibi geniş oran uzun video sayılır; yatay kareyi dikey tuvale kırpmadan Short
  olmaz. [7]
- **Bir dakikadan uzun Short.** Üzerinde etkin telif talebi (Content ID) varsa dünya genelinde
  engellenir: oynatılmaz, önerilmez, para kazanmaz. Müzikli Short'u bir dakikanın altında tut ya da
  müziğin hakkından emin ol. [7]

## Kaynaklar (erişim 26.12.2026)

1. Add a related video to your YouTube Shorts — https://support.google.com/youtube/answer/14075157?hl=en
2. Video clips and Shorts in YouTube Studio — https://support.google.com/youtube/answer/15824265?hl=en
3. Sharing links with your audiences — https://support.google.com/youtube/answer/13748639?hl=en
4. Post and interact with comments — https://support.google.com/youtube/answer/6000964?hl=en
5. Understand your content reach and engagement — https://support.google.com/youtube/answer/12220281?hl=en
6. YouTube Shorts monetization policies — https://support.google.com/youtube/answer/12504220?hl=en
7. Understand three-minute YouTube Shorts — https://support.google.com/youtube/answer/15424877?hl=en

Yardım sayfaları sık değişir. Sayı ya da menü adı işin sonucunu değiştiriyorsa sayfayı yeniden aç.
