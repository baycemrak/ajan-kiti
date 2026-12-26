---
name: veri-analizi
description: "CSV, Excel dökümü, SQL sonucu ya da analitik dışa aktarımından karar çıkarırken yanlış sonuca varmamak için kullan: önce soru ve karar, veriyi tanıma (satır neyi sayar, tekil anahtar, tarih aralığı ve saat dilimi, eksik ve yinelenen satır), birleştirmede satır çoğalması, ortalama mı medyan mı, küçük payda ve Simpson paradoksu, dönem karşılaştırması, küçük örneklemde güven aralığı, nedensellik dili, para ve birim, yeniden üretilebilir rapor. Betik CSV'yi tanır (Türkçe ondalık virgül, noktalı virgül ayraç, windows-1254) ve iki oranı karşılaştırır. \"Bu CSV'yi analiz et\", \"bu veriden ne çıkar\", \"Excel dökümüne bak\", \"hangisi daha iyi satıyor\", \"dönüşüm arttı mı\", \"fark anlamlı mı\", \"ortalama mı medyan mı\", \"sayılar tutmuyor\", \"geçen ayla karşılaştır\", \"A/B testi sonucu\" dendiğinde kullan. Hedefe göre haftalık iş raporu için is-paneli; YouTube ve Instagram istatistiği için yt-retention ve ig-audit. Use when drawing conclusions from tabular data exports."
---

# Veri analizi

Hedef: rapordaki her sayı, başka biri aynı dosyadan aynı komutla yeniden üretebilsin ve taşıdığı karar
için yeterince sağlam olsun. Sınır: işletmenin hedefe göre haftalık hunisi `is-paneli`; video tutma
grafiği `yt-retention`, Instagram gönderi istatistiği `ig-audit`; sayıyı üreten kod bozuksa `hata-ayiklama`.

## 1. Önce karar

Veriye bakmadan yaz: soru · hangi sonuç hangi kararı doğurur ("iade oranı %5'i geçiyorsa tedarikçiyi
değiştiririz") · ölçünün tanımı (pay, payda, dönem, filtre). İki sonuç da aynı karara çıkıyorsa analiz
yapılmaz. Tanım veriye bakıldıktan sonra değişirse rapora yazılır.

## 2. Veriyi tanı (hesaptan önce)

`python3 betik/veri_tani.py tani <dosya.csv> --anahtar <sütun,sütun>` → satır ve sütun sayısı, tip,
eksik oranı, tekil sayısı, anahtar yinelenmesi, aykırı değer, tarih aralığı ve boş günler, karışık
ondalık yazımı, ayrı görünen kategoriler. Her uyarı ya giderilir ya raporda "sınırlar"a yazılır.
`--anahtar` çıktısı yinelenen anahtar değerini (kimlik no olabilir) basar; çıktıyı yapıştırmadan önce temizle. Sonra:

- **Satır neyi sayar?** Sipariş mi, sipariş kalemi mi, ödeme denemesi mi. Yanlış cevap her toplamı bozar.
- **Dönem ve saat dilimi.** Dışa aktarım UTC ise TR saatiyle 1 Aralık 01:30'daki sipariş 30 Kasım'a düşer;
  gün ve ay toplamları kayar. Kaynağın saat dilimi rapora yazılır.
- **Eksik değer** sıfır değildir: boş `tutar` ortalamadan çıkar, toplamı düşürür. Boşlar bir döneme ya da gruba mı ait?
- **Mutabakat:** kendi hesapladığın bir toplam (satır sayısı, ciro) kaynağın panelindeki toplamla
  karşılaştırılır. Tutmuyorsa analiz durur, fark açıklanır.

## 3. Birleştirme (join)

Birleştirmeden önce ve sonra satır sayısı ve toplanan sütunun toplamı yazılır. 300 TL'lik sipariş üç
kalemle birleşince üç satır olur; `SUM(siparis_tutari)` 900 der. Kural: sütun hangi tablonun tanesindeyse
o tanede toplanır, sonra birleştirilir. İç birleştirme eşleşmeyen satırı sessizce düşürür; eşleşmeyen
sayısı ayrıca sayılır. Sorgular: `references/birlestirme-ve-donem.md`.

## 4. Ortalama mı medyan mı

Dokuz sipariş 100 TL, biri 10.000 TL: ortalama 1.090, medyan 100. "Ortalama sepet 1.090 TL" doğru hesap,
yanlış resimdir. Betik CARPIK ya da AYKIRI diyorsa medyan ve dağılım (çeyrekler) yazılır; toplam gerekiyorsa
(ciro) ortalama kullanılır ama tek satırın payı da söylenir. Aykırı değer nedeni yazılmadan silinmez.

## 5. Oran ve pay tuzakları

- **Küçük payda:** 2/3 = %67, 180/400 = %45'ten "iyi" değildir. Payda her yüzdenin yanında durur;
  payda 30'un altındaysa yüzde yerine sayı yazılır (bu kitin eşiği).
- **Yüzde ve yüzde puan:** %20 → %30, 10 puan artıştır, %50 artış değil; hangisi olduğu yazılır.
- **Oranların ortalaması:** 1/10 (%10) ve 90/100 (%90) → ortalaması %50, gerçek oran 91/110 = %82,7.
  Paylar ve paydalar ayrı toplanır.
- **Simpson paradoksu:** toplamda B iyi görünür, her alt grupta A iyidir; nedeni grupların karışım
  oranıdır. Bir karşılaştırma en az bir anlamlı kırılımla (cihaz, kanal, yeni/eski müşteri) yinelenir.
- **Hayatta kalan ve seçilim:** dosyada yalnız aktif müşteri, yalnız tamamlanan sipariş ya da yalnız anketi
  dolduranlar varsa sonuç kalanları anlatır. "Bu dosyaya kim giremedi?" sorusunun cevabı rapora yazılır.
  Bu maddelerin sayılı örnekleri: `references/birlestirme-ve-donem.md`.

## 6. Dönem karşılaştırması

Eşit uzunluk ve aynı hafta günleri (28 gün ile 28 gün; Şubat ile Mart karşılaştırması tek başına %10,7
gün farkı taşır) · son gün yarımsa dışarıda (betik: SON-GUN) · mevsimsellik için geçen yılın aynı dönemi ·
kampanya, tatil, fiyat ve ölçüm değişikliği tarihleri yan yana yazılır.

## 7. "Fark var" demeden önce

`python3 betik/veri_tani.py oran 20 100 30 100` → fark +10 puan, %95 aralık −2,0 … +21,7: gürültüden
ayırt edilemiyor. Aynı oranlar 200/1000 ve 300/1000 ile: +6,2 … +13,7, fark var. Aralık rapora yazılır.
Formül, kaynak ve betiğin yapmadıkları: `references/istatistik.md`.

- Yirmi kırılıma bakılırsa biri şans eseri "anlamlı" çıkar; bakılan kırılım sayısı yazılır.
- Önce/sonra karşılaştırması neden göstermez: aynı anda başka ne değişti; en kötü haftadan sonraki hafta
  kendiliğinden iyileşir (ortalamaya dönüş). Rastgele atamalı deney yoksa "X'ten sonra Y arttı" yazılır,
  "X, Y'yi artırdı" yazılmaz.

## 8. Para ve birim

Tutar kuruş olarak tam sayı ya da ondalık tipte tutulur, kayan noktada değil. KDV dahil ve hariç satırlar
aynı sütunda toplanmaz (%20 KDV'de 120 dahil = 100 hariç). Her tutarın para birimi ve çevrimde kullanılan
kurun tarihi yazılır. İade ve iptalin eksi satır mı ayrı durum mu olduğu kaynaktan öğrenilir. Betik: BIRIM, ONDALIK.

## Rapor (bir ekran)

Soru ve karar · Veri (kaynak, çekim zamanı, dönem, saat dilimi, satır sayısı, filtre) · Bulgu (sayı, payda,
aralık) · **Ne ölçüldü / ne ölçülmedi** ve sınırlar · Yeniden üret (çalıştırılan sorgu ve komutlar) · Öneri.
Grafik: zaman → çizgi; kategori → büyükten küçüğe çubuk, ekseni sıfırdan; dağılım → histogram. Ayrıntı,
kurulu bir görselleştirme skill'i varsa ondadır.

Bitiş ölçütü: `veri_tani.py` uyarılarının her biri kapandı ya da sınırlara yazıldı · mutabakat tuttu ·
her yüzdenin paydası, her farkın aralığı var · komutlar rapordan kopyalanıp çalıştırıldığında aynı sayı çıkıyor.
Kişisel veri içeren satır rapora ve başka bir modele giden isteme konmaz; örnek gerekirse kimlik maskelenir.
