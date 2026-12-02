---
name: entegrasyon-guvencesi
description: API bağlayıcısı, ERP/pazaryeri/kargo entegrasyonu, webhook, iş kuyruğu veya veri senkronu tasarlarken ya da doğruluğunu incelerken kullan — tekrar teslim, timeout sonrası belirsiz sonuç, sayfalama, idempotency, geri okuma. Sıradan UI/metin değişikliklerinde kullanma.
---

# Entegrasyon doğruluğu

Önce projenin talimatlarını, güncel durumunu ve ilgili iş kuralını oku. Yeni
inceleme için varsayılan salt okuma; uygulama istenmişse yetkili kapsamda ilerle.
Canlı sistemde veri silinmez; ERP ve kanal yazma istisnaları proje belgelerinden
aynen alınır, genelleştirilmez.

1. **Sözleşme ve sahiplik.** Bir olayın kaynaktan kullanıcı ekranına yolunu çıkar:
   kaynak → ham kayıt → eşleme → domain → kalıcı kayıt → API/ekran/rapor.
   Her alanın yetkili kaynağını, birimini, para/KDV biçimini, saat dilimini,
   kimliğini ve null/unknown anlamını belirt. Yeni alanın sadece tipte bulunması
   yeterli değil; upsert set/koşul, filtre ve rollup yollarını takip et.
2. **Gerçek örnek.** Sanitized kayıt ve tarihli resmi API belgesi kullan. Örnek
   yoksa varsayımsal eşlemeyi doğrulanmış diye sunma. PII ve sırları testlere,
   dış LLM'e veya rapora taşıma. HTTP 200 içinde iş hatası ihtimalini denetle.
3. **Tekrar ve belirsizlik.** Aynı niyet tekrar geldiğinde tek etki olmalı.
   Idempotency anahtarı retry başına değişmez; farklı payload aynı anahtarla
   sessiz birleşmez. Eşzamanlı sahiplenme atomik mi? Timeout sonrası sonuç
   `unknown` olabilir: kör yeniden yazma yerine sağlayıcıdan geri okuma veya
   uzlaştırma yolu ara. “Exactly once” iddiasını sistem sınırında kanıtla.
4. **Eksik/sırasız veri.** Sayfalama, pencere sınırı, saat kayması, geç gelen
   olay, silinmiş/pasif kaynak, kısmi batch ve yeniden oynatma ele alınır.
   Tamamlanmamış sayfalamada watermark ilerlemesin. Retry sınırı, 429 beklemesi
   ve sağlayıcı limitleri resmi sözleşmeye göre olsun.
5. **Kanıt.** Değişen risk için uygun yerel test seç: aynı olay iki kez,
   eşzamanlı iki tüketici, yazıldıktan sonra yanıt kaybı, sayfa 2 hatası,
   unknown tutar, ters sırada güncelleme. Bug düzeltmesinde test önce mevcut
   kodda başarısız görülür. Saf fonksiyon testiyle yetinme; kablolama katmanında
   alanın kullanıcı çıktısına ulaştığını da kanıtla.
6. **İşletim.** correlation/run ID ve çağrıyı başlatan yol; son başarılı çekim,
   en eski kuyruk işi, kısmi sonuç, tekrar/unknown sayısı ve geri okuma sonucu
   görünür olsun. Log alanları allowlist; sınırsız etiketler/PII yok. Alarmın
   gerçek alıcıya ulaştığı ayrıca test edilmediyse bunu belirt.

Çıktı: incelenen akış ve sürüm; kanıtlı bulgular (tetikleyici → yanlış sonuç →
dosya/satır → küçük düzeltme → doğrulama); çalıştırılan kontroller; incelenmeyen
sınırlar. Her yerde mimari/altyapı eklemek yerine mevcut mekanizmayı kullan.

Kaynak: Addy Osmani agent-skills `api-and-interface-design` ve
`observability-and-instrumentation`; yerel canlı veri kurallarıyla daraltılmış uyarlama.
Commit ve lisans: `ajan-kiti/KAYNAKLAR.md`.
