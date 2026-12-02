---
name: devir
description: Oturum sonunda devir kaydına kısa giriş ekle, işi başka bir oturuma/araca/hesaba (Claude ↔ Codex, ikinci/üçüncü Claude hesabı, bulut ↔ yerel) devretmek için devir notu yaz ya da şişmiş devir kaydını arşive taşıyarak buda. "devir", "handoff", "kaydı güncelle", "oturumu kapat", "başka oturumda devam", "current-state çok büyüdü" dendiğinde kullan.
---

# Devir

Üç kip var; kullanıcının isteğinden hangisi olduğunu çıkar.

## A. Oturum sonu kaydı (varsayılan)

Projenin devir kaydına (`docs/current-state.md` vb.) **en üste** tarihli bir giriş ekle:

```
## YYYY-AA-GG — <kısa başlık>

- Ne / neden: <1-2 satır; kullanıcı kararıysa "kullanıcı kararı" de>
- Nasıl doğrulandı: <komutlar ve sonuçları; denenmeyeni açıkça yaz>
- Ne kaldı: <açık iş, risk, sıradaki adım>
```

- En fazla ~8 satır. Commit/PR/plan belgesinde zaten olanı tekrar etme; yolunu ya da hash'ini ver.
- Sır, `.env` değeri, token, müşteri PII'si **asla**.
- Paralel oturumlar aynı dosyaya yazıyor olabilir: yazmadan önce dalı güncelle; çakışmada iki girişi
  de koru (tarih sırasıyla), birini silme.

## B. Başka bir oturuma/araca devir notu

Yeni ve bağlamsız bir ajanın işi sürdürebileceği bir belge yaz:
- **Hedef** ve kabul ölçütü; **şu anki durum** (dal, son commit, ne çalışıyor, ne kırık).
- **Alınan kararlar** ve gerekçeleri; **denenip işe yaramayanlar** (tekrar denenmesin).
- **Sıradaki 3 adım**; açık sorular; dikkat edilecek proje kuralları.
- **Önerilen skill'ler** (ör. `hata-ayiklama`, `inceleme`).
- Var olan belgeleri kopyalama, yolunu/URL'sini ver. Sırları ve PII'yi çıkar.

Nereye: alıcı aynı makinedeyse geçici dizine (`$TMPDIR` ya da `/tmp`; Windows'ta `%TEMP%`),
dosya adı `devir-YYYYAAGG-<konu>.md`. Alıcı başka makinede/bulutta ise dalda `docs/devir/` altına
commit et ve alıcı oturum içeriği devir kaydına işledikten sonra o dosyayı silsin. Kullanıcıya dosya
yolunu ve alıcı oturuma yapıştırılacak tek satırlık başlatma cümlesini ver.

## C. Devir kaydını buda

Devir kaydı ~300 satırı ya da ~40 KB'ı aştıysa her oturum gereksiz yere on binlerce token okur.
- Yalnız kullanıcı onayıyla ve tercihen ana dalda, ayrı bir commit olarak yap (açık dallarla çakışmayı
  en aza indirmek için).
- Tarihsiz **kalıcı bölümleri** (yürürlükteki kullanıcı kararları, güvenlik uyarıları, erişim
  haritası, mimari özet) ayrı bir kalıcı dosyaya taşı (ör. `docs/kalici-durum.md`) ve proje talimatına
  "her oturumda oku" diye ekle; kayıtlar en üste eklendikçe bu bölümler dibe gömülmesin.
- Son ~14 günün girişlerini yerinde tut; daha eskileri aylık arşive taşı (ör.
  `docs/history/current-state-YYYY-AA.md`), metni değiştirmeden. Projenin kendi arşiv geleneği
  varsa (ör. `docs/gecmis.md`) onu kullan.
- Arşive giden girişlerde başlığı hâlâ açık iş söyleyenleri (deploy yok, bağlanmadı, prova yapılmadı)
  sonraki kayıtlarla karşılaştır; hâlâ açıksa kalıcı dosyaya tek satır + arşiv yolu olarak yaz.
- Hiçbir satırın kaybolmadığını betikle doğrula: özgün dosyadaki boş olmayan her satır, yeni
  dosyaların toplamında aynı sayıda bulunmalı.

<!-- Kaynak: mattpocock/skills (handoff), MIT. Uyarlandı; budama kipi bu kite özgü. -->
