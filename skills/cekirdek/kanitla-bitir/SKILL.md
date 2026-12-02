---
name: kanitla-bitir
description: Tamamlandı iddiasından önce — "bitti", "düzeldi", "testler geçiyor", "hazır mı", "deploy edilebilir mi" demeden, commit/PR/sürüm/deploy öncesinde — iddiayı bu oturumda çalıştırılmış komut ve gözlemle kanıtla; yerel test, arayüz gözlemi, dağıtım ve canlı doğrulamayı ayrı durumlar olarak raporla. Deploy izni vermez.
---

# Kanıtla, Bitir

**Taze kanıt olmadan tamamlandı iddiası yok.** Komutu bu oturumda çalıştırmadıysan geçtiğini bilemezsin.

## Kapı

1. **Belirle:** doğru repo, HEAD ve çalışma ağacı; başlangıçta kirli olan dosyalar ve başka oturumun
   değişiklikleri kapsam dışıdır. Kabul ölçütünü ve etkilenen giriş/çıkışları yaz.
2. **Seç:** komutları gerçek `package.json` script'lerinden / CI tanımından al; yardım metni ya da
   hiçbir paketi seçmeyen filtre "geçti" sayılmaz.
3. **Çalıştır ve oku:** çıktının tamamı, çıkış kodu, başarısız sayısı. Geçen kontrolü sebepsiz tekrarlama.
4. **Karşılaştır:** çıktı iddiayı doğruluyor mu? Hayırsa gerçek durumu kanıtıyla yaz.

| İddia | Gereken kanıt | Yetmez |
| --- | --- | --- |
| Testler geçiyor | Test çıktısı: 0 başarısız | Önceki çalıştırma, "geçmeli" |
| Tip/lint temiz | `typecheck`/`lint` çıktısı | Editörde uyarı olmaması |
| Hata düzeldi | Özgün belirti testi: önce kırmızı, sonra yeşil | Kodun değişmiş olması |
| Sağlayıcıyla çalışıyor | Sanitize gerçek kayıt ya da canlı geri okuma | Yalnız mock testi |
| Arayüz çalışıyor | Tarayıcıda akış: başarılı/boş/hatalı/yükleniyor, yetki, klavye, mobil | Statik ekran görüntüsü, build'in geçmesi |
| Alt ajan işi bitirdi | Diff gerçekten değişikliği gösteriyor | Ajanın "başarılı" raporu |
| Deploy başarılı | Health/smoke çıktısı, çalışan sürüm | Deploy komutunun bitmesi |

## Durum basamakları

Raporu şu basamaklara ayır; her biri kanıt ya da "yapılmadı + neden" taşır:

**uygulandı → yerel test edildi → arayüz gözlendi → dağıtıldı → canlıda geri okumayla doğrulandı**

Ayrıca: **çalıştırılamadı** (araç/ağ/yetki yok) ve **denenmedi** (ör. "canlıda denenmedi", "gerçek
telefonda görsel kontrol yapılmadı"). Tarayıcı yoksa "görsel ve etkileşim doğrulanmadı" yaz.

## Sürüm hazırlığı

- Migration: eski uygulama sürümüyle uyum, tekrar çalıştırılabilirlik, geri dönüş planı. Canlı
  migration ya da yıkıcı prova kendiliğinden çalıştırılmaz.
- Dağıtım: gerçek komut projenin dağıtım belgesinden alınır; doğrulanmış sürüm/artifact, atomik geçiş,
  sağlık kontrolü, geri alma ve veri koruması kontrol edilir. Başarısız build çalışan sürümü bozmamalı.
- Başka oturum HEAD'i değiştirdiyse hangi sürümün test edildiğini yaz; yeni sürüme karşı kontrolleri
  yeniden çalıştırmadan eski kanıtı kullanma.
- Belirsiz sonuçlu dış sistem yazması "başarısız" sayılıp tekrar gönderilmez; önce geri oku.
- Bu skill hazırlığı yetkilendirir, deploy'u değil. Kullanıcının açık deploy yetkisi yoksa hazırlığı
  bitirip gerçek sürümü ve etkisini göstererek sor; yetki varsa gereksiz yeniden onay isteme.

## Dil ve kapsam

Kırmızı bayraklar — dur ve çalıştır: "olmalı", "muhtemelen", "görünüşe göre"; doğrulamadan "Tamam!";
doğrulamadan commit/push/PR/deploy. Kabul ölçütü kanıtlanınca **dur**: cila, temizlik ya da ilgisiz
test ekleme. Sona komutları, sonuçları ve çözülmemiş riski yaz; devir kaydına "nasıl doğrulandı" olarak geç.

<!-- Kaynak: obra/superpowers (verification-before-completion), juliusbrussee/caveman (verify-and-stop), agent-platform release-evidence (yerel). MIT/Apache-2.0. Uyarlandı. -->
