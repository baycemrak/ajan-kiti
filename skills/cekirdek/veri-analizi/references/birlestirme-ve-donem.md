# Birleştirme, oran ve dönem tuzakları (sayılı örnekler)

Birleştirme yazarken, bir oranı kırılımlara ayırırken ya da iki dönemi karşılaştırırken okunur. Bütün
sayılar uydurma örnektir.

## Satır çoğalması (fan-out)

`siparisler` (sipariş başına bir satır) ile `kalemler` (kalem başına bir satır):

| | Satır | `SUM(siparis_tutari)` |
| --- | --- | --- |
| `siparisler` tek başına | 1.000 | 500.000 TL |
| `siparisler JOIN kalemler` | 2.300 | yaklaşık 1.150.000 TL (yanlış: her sipariş kalem sayısı kadar sayıldı) |

Denetim sorguları:

```sql
-- 1. Anahtar gerçekten tekil mi? İki sayı eşit olmalı.
SELECT count(*), count(DISTINCT siparis_id) FROM siparisler;

-- 2. Birleştirme satır çoğaltıyor mu? 1'den büyük çıkan anahtarlar çoğalır.
SELECT siparis_id, count(*) FROM kalemler GROUP BY siparis_id HAVING count(*) > 1 LIMIT 5;

-- 3. Eşleşmeyen kaç satır var? İç birleştirme bunları sessizce düşürür.
SELECT count(*) FROM siparisler s LEFT JOIN musteriler m ON m.musteri_id = s.musteri_id
WHERE m.musteri_id IS NULL;

-- 4. Doğru yol: önce tanede topla, sonra birleştir.
WITH kalem_ozet AS (SELECT siparis_id, count(*) AS kalem_sayisi FROM kalemler GROUP BY siparis_id)
SELECT sum(s.siparis_tutari), sum(k.kalem_sayisi)
FROM siparisler s LEFT JOIN kalem_ozet k USING (siparis_id);
```

Dosyayla çalışırken aynı denetim: `python3 betik/veri_tani.py tani kalemler.csv --anahtar siparis_id`
ANAHTAR uyarısı veriyorsa o dosya `siparis_id` üzerinden birleştirildiğinde satır çoğaltır.

Anahtar eşleşmesini bozan sessiz farklar: baş/son boşluk (`"A100 "`), büyük-küçük harf, baştaki sıfırın
Excel'de düşmesi (`00123` → `123`), sayının bilimsel yazıma dönmesi (`1,23E+11`), metin ve sayı tipi
karışması. Betiğin BOSLUK ve KATEGORI uyarıları ilk ikisini yakalar; kalanı için anahtar sütunu **metin**
olarak içe aktarılır ve iki dosyadaki uzunluk dağılımı karşılaştırılır.

## Simpson paradoksu

| | Mobil | Masaüstü | Toplam |
| --- | --- | --- | --- |
| Kampanya A | 80/100 = %80 | 120/400 = %30 | 200/500 = **%40** |
| Kampanya B | 300/400 = %75 | 20/100 = %20 | 320/500 = **%64** |

Toplamda B açık ara iyi; her cihazda A iyi. Fark kampanyadan değil karışımdan geliyor: B'nin trafiğinin
%80'i dönüşümü zaten yüksek olan mobilden. Karar ("bütçeyi B'ye kaydır") yanlış olur. Savunma: sonucu
etkileyebilecek ve gruplar arasında dağılımı farklı olan bir değişken varsa kırılımla birlikte raporla;
kırılım ve toplam çelişiyorsa ikisini de yaz, nedenini (karışım) söyle.

## Oranların ortalaması

| Mağaza | Dönüşüm |
| --- | --- |
| X | 1/10 = %10 |
| Y | 90/100 = %90 |

"Ortalama dönüşüm" (%10 + %90)/2 = %50 değildir; 91/110 = %82,7'dir. Aynı tuzak günlük oranların aylık
ortalamasında, ürün başına marjın ortalamasında ve "ortalama indirim yüzdesi"nde çıkar. Pay ve payda ayrı
toplanır, oran en sonda alınır.

## Hayatta kalan yanlılığı ve seçilim

- "Aktif müşteriler" dışa aktarımından ortalama müşteri ömrü hesaplanırsa ayrılanlar yoktur; ömür uzun çıkar.
- Yalnız tamamlanan siparişlerden "ödeme adımında sorun yok" sonucu çıkmaz; sorun yaşayan tamamlayamadı.
- Yorum yazan, anketi dolduran, destek hattını arayan müşteri bütün müşterileri temsil etmez.
- Bugün katalogda duran ürünlerin geçmiş satışı, kaldırılan ürünleri içermez.

Sorulacak: bu dosyaya girmek için bir satırın hangi koşulu sağlaması gerekti; o koşul ölçtüğüm şeyle ilişkili mi?

## Dönem karşılaştırması

| Tuzak | Örnek | Ne yapılır |
| --- | --- | --- |
| Gün sayısı | Şubat 28, Mart 31 gün: 31/28 = 1,107 → satış hiç değişmese Mart %10,7 fazla | Günlük ortalama ya da eşit pencere |
| Hafta günü karışımı | Bir ay beş cumartesi, öbürü dört | Tam haftalarla (pazartesi–pazar) karşılaştır |
| Yarım son gün | Dışa aktarım 14:00'te alındı; son gün öbürlerinin üçte biri | Son günü çıkar (SON-GUN uyarısı) |
| Mevsimsellik | Aralık > Kasım her yıl | Geçen yılın aynı dönemiyle karşılaştır; ikisini de yaz |
| Kayan tatil | Bayram bir yıl nisanda, ertesi yıl martta | Tatil haftalarını işaretle, ayrı tut |
| Saat dilimi | UTC dışa aktarımda TR 00:00–03:00 arası önceki güne yazılır | Dönüştür ya da iki dönemi de aynı dilimde bırak, rapora yaz |
| Ölçüm değişikliği | İzleme kodu ayın 12'sinde değişti | Değişiklik tarihinin iki yanını ayrı raporla |
| Geç gelen veri | İadeler 14 güne kadar düşer; son iki hafta olduğundan iyi görünür | Olgunlaşmamış dönemi dışarıda tut ya da işaretle |

Büyüme yüzdesi küçük tabanda anlamsızlaşır: 2 → 6 sipariş "%200 artış"tır. Taban her zaman yanına yazılır.

## Ortalama, medyan, çeyrekler

Sağa çarpık ölçüler (sipariş tutarı, yanıt süresi, oturum süresi, gelir) için medyan ve çeyrekler; toplamı
gereken yerde (ciro, maliyet) ortalama. Betiğin CARPIK uyarısı tek ölçüttür: ortalama, çeyrekler arası
aralığın dışına düşmüş, yani satırların en az dörtte üçü ortalamanın aynı yanında. Bu kitin seçtiği pratik
bir kuraldır, standart bir test değildir; ortalama aralığın içinde kalıp medyandan yine de uzak olabilir,
bu yüzden ikisi her zaman yan yana yazılır. Kimlik sütununda (adının son sözcüğü `id`, `no`, `kod`, `kodu`,
`code`, `sku`, `barkod`, `barcode`, bütün değerleri tam sayı ve en az yarısı tekil) betik CARPIK ve AYKIRI
aramaz: numaranın ortalaması anlam taşımaz. Yarısından azı tekilse (`taksit_no` 1–12, çok yinelenen `musteri_id`)
sütun sıra/sayı gibi okunur, uyarılar aranır. Adı böyle bitmeyen sıra numarası (`satir_sirasi`) ölçü gibi okunur; uyarısı yok sayılır.
