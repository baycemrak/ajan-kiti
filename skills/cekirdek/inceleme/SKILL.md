---
name: inceleme
description: Bir değişikliği (commit edilmemiş iş, commit, dal, PR, dosya) arızada çağrılacak kıdemli geliştirici gözüyle incele — doğruluk, güvenlik, yük altında davranış, test, hız, gereksiz kod ve projenin değişmez kurallarına uyum. "incele", "review", "kontrol et", "PR'a bak", "doğru mu yapılmış", "daha iyi olabilir miydi" dendiğinde kullan. Rapor verir, kod değiştirmez.
---

# İnceleme

Önem sırası: **doğru → güvenli → yükü taşır → test edilmiş → hızlı → yalın**.
Kullanıcı bu raporu istedi; eksiksiz ver.

## 1. Kapsam

- Kullanıcının adını verdiği şeyi incele. Hiçbir şey denmediyse: commit edilmemiş değişiklikler; o da
  yoksa son commit.
- Değişiklik büyükse (≳400 satır) ve Claude'daysan `inceleyici` alt ajanında taze bağlamla çalıştır;
  yazarın gerekçesi incelemeyi yanlı kılar.

## 2. Projenin kurallarını kontrol listesine çevir

Projenin `CLAUDE.md` / `AGENTS.md` dosyasındaki **değişmez / mutlak kurallar** bölümünü oku ve her
kuralı bir kontrol maddesine çevir (ör. "her sorgu tenant filtresi taşıyor mu", "para hesabında `?? 0`
var mı", "statü geçişi state-machine'den mi geçiyor", "mutasyon audit üretiyor mu"). Bu maddeler
diğer bütün bulgulardan önce kontrol edilir.

## 3. Önce anla

- Diff'i oku, sonra dokunduğu kodu: değişen her fonksiyonun çağıranları, çağırdıkları, testleri.
- Verinin gerçek yolunu izle: nereden girer, nerede saklanır, nereye çıkar.
- İmza, dönüş değeri ya da davranış değiştiyse **tüm çağıranları** `grep` ile bul.
- Beklenen yükü repodan çıkar (tek kullanıcı betiği mi, çok kiracılı servis mi, zamanlanmış iş mi);
  ölçeği ona göre yargıla ve hangi yükü varsaydığını yaz.

## 4. Ara

1. **Kural ihlali:** 2. adımdaki maddeler.
2. **Hata:** yanlış sonuç, çökme; kenar durumlar (boş, sıfır, son eleman, yuvarlama, saat dilimi,
   Türkçe büyük/küçük harf); değişiklikle kırılan çağıran; düzeltmenin tek çağırana yapılıp ortak
   fonksiyonun kırık kalması.
3. **Risk:** enjeksiyon, eksik yetki kontrolü, kiracılar/taşıyıcılar arası veri sızıntısı (IDOR),
   sırlar, doğrulanmamış girdi, yutulan hata, yanlış sırada yazma, transaction eksikliği.
4. **Ölçek:** kontrol-et-sonra-yaz yarışı, öğe başına sorgu (N+1), hep büyüyen liste/bellek, her
   süreçte tekrarlanan iş, dış API kotası/hız sınırı.
5. **Eksik test:** riskli yeni mantık (dal, ayrıştırıcı, para, güvenlik, veri yazma, hata düzeltmesi)
   bozulunca kırmızıya dönen bir test olmadan. Kapsama oranı değil, tek iyi test.
6. **Hız:** büyük yavaşlamalar sorundur; küçük kazanımlar öneridir.
7. **Yalınlık:** silinebilecek kod, zaten var olan yardımcı (yolunu ver), platformun yaptığı iş, tek
   uygulaması olan soyutlama, birlikte değişmesi gereken kopyalar, birbirine ilgisiz iş yapan fonksiyon.

## 5. Raporlamadan önce doğrula

- Her bulgunun somut bir vakası olmalı: "şu girdi/durum → şu yanlış sonuç". Vaka yoksa bulgu yok.
- Satırları yeniden oku: çağıran gerçekten var mı, değer gerçekten boş olabilir mi, kod gerçekten
  kullanılmıyor mu (testler, config, dinamik referanslar dahil `grep`).
- `shortcut:` yorumuyla sınırı yazılmış kısa yol bir karardır, bulgu değildir — beklenen yük o sınırı
  zaten aşmıyorsa.
- En küçük işe yarar düzeltmeyi öner; kod silen düzeltmeyi tercih et. Üslup zevki, "belki şöyle"
  yok.

## 6. Çıktı

Sade Türkçe, kısa cümleler; teknik terimi ilk geçtiği yerde bir cümleyle aç.

`Bu değişiklik ne yapıyor:` iki-üç cümle. Sonra boş grupları atlayarak:

- **Mutlaka düzelt:** kural ihlali, hata, güvenlik, veri kaybı, beklenen yükte kırılma.
- **Düzeltilmeli:** testsiz riskli kod, gerçek yavaşlık, kopya, gereksiz kod.
- **İyi olur:** küçük hızlanma, kısa form.

Bulguları gruplar boyunca numarala ("1 ve 4'ü düzelt" denebilsin). Her bulgu dört parça:

```
2. **Sipariş yanlış güne yazılıyor** (`billing/close-day.ts:40-52`)
   - Nedir: Gece yarısı günü kapatıp o günün siparişlerini faturalar.
   - Sorun: "Bugün"ü UTC sunucu saatinden alıyor; 00:30'daki Türkiye siparişi önceki güne düşer.
   - Düzeltme: Günü bir kez Europe/Istanbul diliminde hesapla. Tek satır.
   - Atlarsak: Gece siparişleri yanlış tarihte görünür, muhasebe elle düzeltir.
```

Kapanış:
- `Karar: Yayınlanabilir.` ya da `Karar: önce 1 ve 3.`
- `Daha iyi yol:` yalnız belirgin biçimde daha basit/güvenli bir yaklaşım varsa, bir-iki cümle.
- `Yalınlık: -<N> satır mümkün.` yalınlık bulgusu varsa.
- `Kontrol edilmedi:` önemli olup bakamadığın şey varsa, tek satır.

Bulgu yoksa: `Bu değişiklik ne yapıyor:`, ardından `Sorun yok. Yayınlanabilir.` ve neyi kontrol
ettiğini söyleyen tek satır.

<!-- Kaynak: dietrichgebert/ponytail (ponytail-review), addyosmani/agent-skills (code-reviewer), MIT. Uyarlandı. -->
