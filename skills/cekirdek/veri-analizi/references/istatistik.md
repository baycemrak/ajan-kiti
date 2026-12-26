# Betiğin kullandığı formüller ve kaynakları

Bir aralığı açıklarken, sonucu elle doğrularken ya da betiğin kapsamadığı bir ölçü gerektiğinde okunur.
Erişim tarihi: 26.12.2026.

## Tek oran: Wilson skor aralığı

p = x/n, z = güven düzeyinin normal dağılım değeri (%95 için 1,959964):

```
merkez        = (p + z²/2n) / (1 + z²/n)
yarı genişlik = z · √( p(1−p)/n + z²/4n² ) / (1 + z²/n)
```

Elle örnek, 20/100: merkez (0,2 + 0,0192073)/1,0384146 = 0,2111; yarı genişlik 0,0777 → %13,3 – %28,9.
0/10 için alt uç 0, üst uç z²/(n + z²) = %27,8: "hiç iade yok" on siparişte "%28'e kadar olabilir" demektir.

Neden p ± z·√(p(1−p)/n) değil: o aralık küçük n'de ve 0 ya da 1'e yakın oranlarda 0'ın altına iner ya da
sıfır genişlikte çıkar (0/10 → "%0 ± 0").

Kaynak: https://en.wikipedia.org/wiki/Binomial_proportion_confidence_interval ("Wilson score interval";
formül sayfadan okundu, yukarıdaki biçimle eşleşti).

## İki oranın farkı: Newcombe aralığı

İki grubun Wilson aralıkları (l₁, u₁) ve (l₂, u₂), fark d = p₂ − p₁:

```
alt = d − √( (p₂ − l₂)² + (u₁ − p₁)² )
üst = d + √( (u₂ − p₂)² + (p₁ − l₁)² )
```

Aralık 0'ı içeriyorsa betik "fark gürültüden ayırt edilemiyor" der.

Kaynak: R. G. Newcombe, "Interval estimation for the difference between independent proportions:
comparison of eleven methods", Statistics in Medicine 17 (1998), 873–890, yöntem 10.
**Doğrulanmadı:** makale açılamadı (özet sayfası otomatik erişime kapalı); formül ve makaledeki
56/70 − 48/80 → +0,0524 … +0,3339 örneği hafızadan yazıldı. Betik bu örnekte aynı dört haneyi veriyor
(`test_makaledeki_ornek`), bu bir tutarlılık işaretidir, kaynak doğrulaması değildir. 20/100 − 30/100 ve
200/1000 − 300/1000 sonuçları ayrıca elle hesaplandı.

Sınırlar: iki grup bağımsız olmalı (aynı kişi iki grupta sayılmamalı; önce/sonra ölçümü bağımsız değildir).
Aralık örnekleme gürültüsünü ölçer; seçilim, ölçüm hatası ve karıştırıcı değişkeni ölçmez.

## Çeyrekler ve aykırı değer

Çeyrekler `statistics.quantiles(veri, n=4, method="inclusive")` ile: en küçük değer %0, en büyük %100
sayılır, arası doğrusal ara değerle bulunur. Python'un varsayılanı `exclusive`'tir ve küçük örneklemde
farklı sonuç verir; elektronik tabloların `ÇEYREK.DAHİL` işleviyle karşılaştırırken yöntem farkı akılda
tutulur (elektronik tablo eşleşmesi **doğrulanmadı**).

Aykırı değer çiti: Q1 − 1,5·ÇAA altı ve Q3 + 1,5·ÇAA üstü (ÇAA = Q3 − Q1). Aynı kaynak 3·ÇAA dışını "aşırı"
sayar; betik yalnız 1,5 çitini kullanır. ÇAA sıfırsa (değerlerin yarısından çoğu aynı) betik aykırı değer
saymaz. Beşten az değerde çeyrek hesaplanmaz.

Elle örnek, 1…9 ve 30: Q1 sıra 1 + 9·0,25 = 3,25 → 3,25; Q3 sıra 7,75 → 7,75; ÇAA 4,5; üst çit 14,5 → 30 dışarıda.

Kaynaklar: çitler — NIST/SEMATECH e-Handbook, "What are outliers in the data?"
https://www.itl.nist.gov/div898/handbook/prc/section1/prc16.htm ; çeyrek yöntemi ve `NormalDist.inv_cdf` —
https://docs.python.org/3/library/statistics.html

## Betiğin yapmadıkları

- **Ortalama farkı** (iki grubun sepet tutarı gibi): güven aralığı hesaplanmaz. Çarpık veride basit
  yol medyanları ve çeyrekleri yan yana yazmak, farkın tek satırdan gelip gelmediğine bakmaktır.
- **Örneklem büyüklüğü planı:** kaba fikir için aynı komut varsayılan sayılarla çalıştırılır
  (`oran 50 1000 60 1000`): aralık 0'ı içeriyorsa o büyüklükte deney o farkı gösteremez.
- **Çoklu karşılaştırma düzeltmesi:** yok. k kırılıma bakıldıysa %95 aralıkların yaklaşık k/20'si
  yalnız şansla 0'ı dışarıda bırakır; kırılım sayısı rapora yazılır.
- **Zaman serisi:** eğilim, mevsimsellik ayrıştırması ve tahmin yok.
- **Excel dosyası:** `.xlsx` okunmaz; CSV olarak dışa aktarılır. Excel'in dışa aktarımda 15 haneden uzun
  sayıları yuvarlaması ve baştaki sıfırı düşürmesi dosyadan anlaşılamaz (Excel davranışı hafızadan; doğrulanmadı).
