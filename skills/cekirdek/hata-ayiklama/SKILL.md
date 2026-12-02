---
name: hata-ayiklama
description: Hata, kırık test, build hatası, yavaşlama, aralıklı arıza ya da beklenmeyen davranışta düzeltme önermeden önce kök nedeni kanıtla bul. "hata", "bozuldu", "çalışmıyor", "debug", "neden böyle", "yavaşladı", "test kırmızı" dendiğinde kullan.
---

# Hata Ayıklama

**Demir kural: kök neden bulunmadan düzeltme yok.** Belirtiyi yamamak başarısızlıktır.

## 0. Redakte et
Komut, log ve yakalanan çıktıyı gösterirken her sırrı `<REDACTED>` yap. Kimlik bilgisini ortam
değişkeninde tut; yalnız sinyal taşıyan satırları alıntıla. Canlı sisteme veri yazan deneme yapma.

## 1. Geri besleme döngüsü kur (işin kendisi bu)
**Bu hatada kırmızıya dönebilen tek bir komut** bul ya da kur: başarısız test → curl/HTTP betiği →
fikstürlü CLI çağrısı → başsız tarayıcı betiği → kaydedilmiş isteği/olayı yeniden oynatma → küçük
harness → rastgele girdi döngüsü → `git bisect run` → eski/yeni sürüm farkı.

Döngüyü sıkılaştır: hızlı (saniyeler), deterministik (zamanı/rastgeleliği sabitle), belirtiye özgü
(çökmedi değil, kullanıcının gördüğü belirti). Aralıklı hatada amaç temiz tekrar değil, tekrar
oranını yükseltmek.

**Bitti ölçütü:** en az bir kez çalıştırdığın, çıktısını gösterdiğin, bu hatayı yakalayabilen,
deterministik ve hızlı bir komut. Döngü kuramıyorsan dur, ne denediğini yaz, kullanıcıdan erişim,
redakte edilmiş kayıt ya da geçici ölçüm izni iste. Döngü olmadan teori kurmaya geçme.

## 2. Tekrarla ve küçült
Döngüyü çalıştır, kullanıcının anlattığı belirtiyi gördüğünü doğrula (yakındaki başka bir hata
değil). Sonra senaryodan girdi/adım/config'i **teker teker** çıkar; geriye yalnız hatayı taşıyan
parçalar kalsın.

## 3. Hipotez
Test etmeden önce **3-5 sıralı, yanlışlanabilir hipotez** yaz: "Sebep X ise, Y'yi değiştirmek hatayı
yok eder." Son değişikliklere bak (`git log`, bağımlılık/config farkı, ortam farkı). Listeyi
kullanıcıya göster; alan bilgisi sıralamayı anında değiştirebilir. Cevap gelmezse kendi sıranla devam.

## 4. Ölç
Her sonda bir tahmine bağlı; her seferinde tek değişken. Hata ayıklayıcı > hedefli log. Her geçici
logu benzersiz önekle etiketle (`[DEBUG-a4f2]`); temizlik tek `grep` olsun. Performansta önce ölçüm
tabanı, sonra bisect; tahminle optimize etme.

## 5. Düzelt
- Doğru katmanda bir regresyon testi yaz, **kırmızı gör**, sonra düzelt, **yeşil gör**, sonra
  1. adımdaki özgün senaryoyu tekrar çalıştır.
- Düzeltmeyi kök nedende, ortak kodda bir kez yap; değiştirdiğin fonksiyonun tüm çağıranlarını
  `grep` ile kontrol et.
- Doğru katmanda test yazılamıyorsa bunu bulgu olarak yaz: mimari hatayı kilitlemeyi engelliyor.
- **Üç düzeltme denemesi başarısızsa dur:** sorun büyük olasılıkla tasarımda; kullanıcıyla mimariyi
  konuş, dördüncü yamayı yapma.

## 6. Temizlik (bitti demeden önce)
- [ ] Özgün senaryo artık tekrarlanmıyor (döngü yeniden çalıştırıldı)
- [ ] Regresyon testi geçiyor (ya da neden yazılamadığı yazıldı)
- [ ] `[DEBUG-` etiketli tüm loglar silindi
- [ ] Geçici harness/prototip silindi
- [ ] Doğru çıkan hipotez commit mesajında/devir kaydında yazılı

<!-- Kaynak: mattpocock/skills (diagnosing-bugs), obra/superpowers (systematic-debugging), juliusbrussee/caveman (investigate-first). MIT/Apache-2.0. Uyarlandı. -->
