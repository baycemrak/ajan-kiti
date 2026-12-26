---
name: isletme-gorunurlugu
description: İşletmenin ChatGPT, Gemini, Google ve harita uygulamalarında bulunup önerilmesi için site dışı varlığı kurar — tek işletme kimlik kartı, harita/yorum/sektör/topluluk/veri tabanı profilleri, rakip boşluk analizi, yorum yanıt döngüsü ve ölçüm. Site yayına çıktıktan sonra ya da şu denince kullan - "ChatGPT bizi önersin", "AI'da görünmüyoruz", "Google İşletme Profili", "Yandex Haritalar", "nerelere kaydolalım", "dizin/listeleme", "NAP tutarlılığı", "yorumlara cevap". Sitenin kendi SEO denetimi için `kanitli-seo`.
---

# İşletme görünürlüğü (site dışı varlık)

AI asistanları bir işletmeyi çoğunlukla kendi sitesinden değil, zaten güvendikleri üçüncü taraf
kaynaklardaki **tutarlı ve tekrarlanan** bilgiden önerir. İş üç parçalı: tek bir doğru kimlik,
doğru yerlerde eksiksiz profil, o profillerde gerçek etkileşim. Neden böyle olduğu ve "alıntılanmak ≠
önerilmek" ayrımı: `kanitli-seo/references/yapay-zeka-aramasi/citations-vs-recommendations.md`.

Ön koşul: işletme gerçek ve bilgiler sahibince doğrulanabilir. Yalnız online satan işletme için
sahte adresle harita profili açılmaz (bkz. `kanitli-seo/references/denetim/local-seo-profile-and-citations.md`).

## Yetki sınırı

Ajan araştırır, taslak ve tablo hazırlar. **Hesap açma, profil yayınlama, yorum yanıtı gönderme,
topluluğa yazma kullanıcının işidir** ya da her biri için ayrı açık onay ister; doğrulama kodları ve
parolalar kullanıcıda kalır. Platform hesap bilgisi projeye/commit'e yazılmaz.

## Adımlar

1. **Kimlik kartı (tek doğru kaynak).** Projede `docs/isletme-kimligi.md` oluştur ya da güncelle:
   marka adı (tek yazım), resmi unvan, adres (tek biçim), telefon (tek biçim), web adresi, çalışma
   saatleri, birincil + ek kategoriler, hizmet/ürün grupları, tek cümlelik ve tek paragraflık açıklama,
   gerçek fotoğraf klasörü, profil URL tablosu (adım 4'te dolar).
   Bitiş: alanların her biri dolu ya da "yok" yazılı ve sahibi onayladı.
2. **Siteyi karta bağla.** Footer, iletişim sayfası ve Organization/LocalBusiness JSON-LD aynı
   veriden beslenir — kod tabanında tek veri dosyası/sabit varsa onu kullan, yoksa kartla birebir eşle.
   `sameAs` yalnız açılmış ve doğrulanmış profil URL'leri içerir (`schema` skill'i).
   Bitiş: canlı/yerel sayfada görünen ad-adres-telefon = kart = JSON-LD; karşılaştırma çıktısı gösterildi.
3. **Rakip boşluk analizi.** 2–3 gerçek rakibin hangi platformlarda göründüğünü web aramasıyla çıkar;
   AI asistanına kategori sorusu sorulduğunda hangi kaynakların gösterildiğini kaydet.
   Bitiş: platform × (biz / rakip1 / rakip2) tablosu, her hücre kaynak URL'li ya da "bulunamadı".
4. **Profilleri aç ve her alanı doldur.** Platform seçimi: `references/platformlar-tr.md` — beş grup,
   önce Grup 1. Açıklama, kategori, saat, hizmetler ve **gerçek** fotoğraflar karttan birebir.
   Takip tablosu: `local-seo-profile-and-citations.md` içindeki "Citation Cleanup Table" biçimi.
   Bitiş: her açılan profil tabloda URL, durum ve doğrulama tarihiyle.
5. **Yorum döngüsü.** Her yoruma (olumsuzlar önce) yanıt taslağı: teşekkür, somut konu, çözüm, imza.
   Yorum istemek için satış/teslim sonrası tek bir doğal an seç (sipariş e-postası, kasada QR).
   Yorum karşılığı indirim/hediye, sahte ya da toplu yorum yok: platform kurallarına aykırı ve
   tüketici mevzuatı riski taşır (hukuki ayrıntı her seferinde doğrulanmalı).
   Bitiş: yanıtsız yorum sayısı ve yanıt taslakları kullanıcıya teslim edildi.
6. **Topluluk.** Müşterinin gerçekten sorduğu soruları (destek kayıtları, satış soruları) bul; ilgili
   forumda **kendi adınla, bağını açıklayarak** yararlı cevap taslağı yaz. Reklam metni, sahte hesap,
   toplu gönderi yok. Bitiş: soru → kaynak URL → taslak listesi.
7. **Ölç.** Sabit bir soru seti (ör. "<şehir>'de <ürün> nereden alınır?") hazırla, tarih ve
   asistan adıyla gerçek çıktıyı kaydet; 4–8 hafta sonra aynı setle tekrarla. Basamaklar: alındı /
   alıntılandı / adı geçti / önerildi / karşı önerildi. Sitedeki "Bizi nereden duydunuz?" alanına
   "AI asistanı (ChatGPT vb.)" seçeneği ekle. Ayrıntı: `kanitli-seo/references/yapay-zeka-aramasi/prompt-portfolio.md`.
   Bitiş: tarihli ölçüm tablosu; birkaç sorgudan genelleme yapılmadı.

## Teslim

Kimlik kartı · site–kart–JSON-LD eşleşme kanıtı · rakip boşluk tablosu · profil takip tablosu ·
yorum ve topluluk taslakları · tarihli ölçüm. Görünürlük artışı garanti edilmez; yapılan ile
gözlenen ayrı yazılır.

Kaynak: bir Instagram içerik üreticisinin "işletmeni yapay zekâ önersin diye listeleneceğin yerler"
videosundaki (2026-11-29 incelendi) fikirler, Türkiye'ye uyarlanıp kitteki SEO notlarına bağlandı. `KAYNAKLAR.md`.
