---
name: kaynaga-dayan
description: Dış bir API, SDK, kütüphane, sürüm ya da platform davranışına dayanan kod yazarken veya bir teknik iddiada bulunurken, kararı hafızaya değil resmî belgeye, kurulu sürüme ve projedeki kayıtlı API notlarına dayandır; kaynağı göster, doğrulanmayanı işaretle. Pazaryeri/ERP/ödeme/kargo/e-fatura/harita entegrasyonu, kütüphane yükseltmesi, yeni bir uç nokta ya da "bu API böyle mi çalışıyor" sorusunda kullan.
---

# Kaynağa Dayan

Model hafızası eski ve genel olabilir; entegrasyon hatalarının çoğu "API'nin böyle çalıştığını
sanmak"tan doğar.

1. **Sürümü kesinleştir:** kurulu sürümü lock dosyasından/`package.json`'dan oku; belgeyi o sürüm için ara.
2. **Kaynak sırası:** (a) projedeki kayıtlı notlar ve gerçek kayıtlar (API notları belgesi,
   `recordings/`, sonda çıktıları), (b) resmî belge/changelog/OpenAPI, (c) kütüphanenin kaynak
   kodu ve tip tanımları (`node_modules/<paket>`), (d) ancak sonra topluluk kaynakları.
3. **Gerçek yanıtı gör:** proje bir sonda/probe aracı sunuyorsa alan eşlemesi yazmadan önce
   salt-okunur gerçek bir yanıt al ve sanitize et (PII ve sırlar çıkarılmış).
4. **Belirsizliği koda taşı:** belge ile gerçek davranış çelişirse gerçek davranışı esas al, çelişkiyi
   API notlarına yaz; bilinmeyen alanı sıfır/boş varsayma, "bilinmiyor" olarak işaretle.
5. **Kaynağı göster:** cevapta ya da kod yorumunda dayanağı kısaca belirt (belge bağlantısı, not
   bölümü, kayıt dosyası). Doğrulayamadıysan "doğrulanmadı" yaz ve nasıl doğrulanacağını söyle.

Yazan çağrılarda (sipariş, stok, fiyat, mesaj, fatura) hız sınırı, idempotency, yeniden deneme ve geri
okuma doğrulamasını belgeden çıkar; canlıda deneme yalnız kullanıcı onayıyla.

<!-- Kaynak: addyosmani/agent-skills (source-driven-development), MIT. Uyarlandı. -->
