---
name: uzman-inceleme
description: Projeyi güvenlik, performans, veri doğruluğu, UI/UX, ürün, trafik veya dönüşüm açısından kanıtlı uzman incelemesine almak için kullan. Dokuz uzman rolünü (güvenlik, hız, kör nokta, tasarım, ürün, yaratıcı, trafik, dönüşüm, yönetim kurmayı) Claude ve Codex'te kullanır; otomatik tam panel başlatmaz. "Projeyi gözden geçir", "panel incelemesi", "ajanlarla incele", "ne kadar güvenli/hızlı/şık", "neyi kaçırıyoruz" dendiğinde kullan. Tek bir değişikliğin incelemesi için `inceleme`.
---

# Ortak uzman incelemesi

Uzman rolleri bu skill'in `roller/` dizinindedir (kitin `agents/claude/` klasörü; Claude'da aynı dosyalar alt ajan olarak da kuruludur). Sadece soruya
uyan rol dosyasını oku:

| İhtiyaç | Dosya |
|---|---|
| Güvenlik ve yetki | guvenlik-denetcisi.md |
| Performans ve dayanıklılık | hiz-muhendisi.md |
| Para/veri/kablolama doğruluğu | kor-nokta-avcisi.md |
| UI/UX ve erişilebilirlik | tasarim-direktoru.md |
| Ürün ve iş akışı | urun-stratejisti.md |
| Özgün fırsatlar | yaratici-stratejist.md |
| SEO ve edinim | trafik-uzmani.md |
| Dönüşüm | donusum-uzmani.md |
| Sentez ve öncelik | yonetim-kurmayi.md |

Rol frontmatter'ındaki Claude araç isimleri başka ortamda izin veya araç
sağlamaz. Elindeki eşdeğer araçları ve üst talimatları kullan. Delegasyon
yetkiliyse ilgili rolü bağımsız değerlendiriciye aktar; değilse aynı oturumda
incele. Tek oturum incelemesini bağımsız ikinci görüş diye sunma.

Kapsamı akış, dosya kümesi ve HEAD ile sınırla. Önce mevcut raporları ve
çözülmüş bulguları kontrol et. Kritik bulgular tetikleyici, gözlenen sonuç,
kaynak konumu ve doğrulama önerisi taşır. “Daha iyi” önerisi mevcut çözüme göre
ölçülebilir kazanım, geçiş maliyeti ve başarısızlık koşulu taşımalı.

Tam panel yalnız açık talep varsa; önce kapsam ve tahmini maliyeti açıkla,
eşzamanlı en fazla üç değerlendirici. Sabit token tahminini gerçek tüketim
gibi sunma. Tasarım için mümkünse güvenli yerel mock ve tarayıcı kanıtı kullan.
Canlı sisteme erişim ve değişikliklerde mevcut kullanıcı yetkisi geçerlidir.

Tam panel akışı (kullanıcı ajan adlarını bilmek zorunda değil; soruyu role sen eşle):
1. Her değerlendiriciye ver: proje yolu, 3–5 cümlelik ürün tanımı, projeye özgü 3–5 odak sorusu,
   rapor yolu `<proje>/docs/inceleme-YYYY-AA-GG/<rol>.md`, yasak yollar (`.env`, `*SIRLAR*`, canlı
   sistemler), tasarım için mock çalıştırma komutu, kör nokta için yan etkisiz test izni.
2. Her rol bitince kullanıcıya 3–5 satırlık özet; bağımsız rollerin aynı bulguya varması ayrıca belirtilir.
3. Yarıda kalan rolü baştan başlatma; Claude'da `SendMessage` ile kaldığı yerden devam ettir.
4. Sentez: `yonetim-kurmayi` rolü `docs/inceleme-YYYY-AA-GG/00-oncelik-listesi.md` üretir; kullanıcıya
   yönetici özeti ve "Hemen" listesi gösterilir. Düzeltme yalnız kullanıcı onayıyla, tek tek.

Sonuçta yinelenen bulguları tekilleştir; çelişkileri oyla değil kaynak/testle
çöz. P0/P1 önce, ardından değer/çaba ve bağımlılıklar. Okunmayan alanları ve
çalıştırılmayan kontrolleri açıkça belirt. İnceleme kendiliğinden düzeltme,
commit veya deploy yetkisi vermez.
