# Alarm, SLO ve olay sonrası not

SLO belirlerken, alarm eşiği seçerken ve bir olaydan sonra not yazarken okunur.

## SLO hesabı

1. **Gösterge (SLI):** iyi olay / geçerli olay. İyi olayın tanımı kullanıcının gözünden yazılır:
   "ödeme isteği 2 sn içinde 2xx döndü". Sağlık denetimi ve bot trafiği paydadan çıkarılır.
2. **Hedef ve pencere:** ör. 30 günde %99,5.
3. **Bütçe:** (1 − hedef) × geçerli olay.

| Hedef | 30 günde izin verilen kesinti | 200.000 istekte izin verilen hata |
| --- | --- | --- |
| %99 | 7 sa 12 dk | 2.000 |
| %99,5 | 3 sa 36 dk | 1.000 |
| %99,9 | 43 dk 12 sn | 200 |
| %99,99 | 4 dk 19 sn | 20 |

(30 gün = 43.200 dk; 43.200 × 0,001 = 43,2 dk.) Hedef seçerken soru: bu kesintiyi tek kişilik nöbetle
fark edip düzeltebilir miyiz? %99,99, dört dakikada müdahale demektir; insan nöbetiyle tutulmaz.

Trafik azsa oran yanıltır: günde 40 istek alan akışta tek hata %2,5'tir. Böyle akışta SLO yerine
sentetik kontrol ve "art arda N başarısız" alarmı kullanılır.

## Yanma hızı (burn rate)

Yanma hızı = gözlenen hata oranı / (1 − hedef). 1 ise bütçe tam pencere sonunda biter; 14,4 ise 30
günlük bütçenin %2'si bir saatte gider (0,02 × 720 sa / 1 sa = 14,4).

Google SRE Workbook'un %99,9 hedef ve 30 günlük pencere için önerdiği eşikler:

| Kanal | Uzun pencere | Kısa pencere | Yanma hızı | Harcanan bütçe |
| --- | --- | --- | --- | --- |
| Sayfa | 1 saat | 5 dk | 14,4 | %2 |
| Sayfa | 6 saat | 30 dk | 6 | %5 |
| Bildirim | 3 gün | 6 saat | 1 | %10 |

Alarm, iki pencere de eşiği aşınca çalar: uzun pencere gürültüyü, kısa pencere "sorun hâlâ sürüyor mu"yu
süzer. Küçük ekip için yeterli başlangıç: ilk satır sayfa, son satır bildirim.

Hedef %99,5 ise aynı yanma hızı daha yüksek hata oranına denk gelir: 14,4 × 0,005 = %7,2.

## Alarm kartı

Her alarm için tek satır tutulur; boş hücresi olan alarm açılmaz.

| Alarm | Belirti ve eşik | Kanal | Sahibi | İlk adım | Son tetiklenme → ne yapıldı |
| --- | --- | --- | --- | --- | --- |
| Ödeme hata oranı | 5 dk boyunca > %2 | sayfa | nöbetçi | sağlayıcı durum sayfası; son dağıtımı geri al | |
| Sipariş hacmi | 30 dk boyunca 0 (09–23 arası) | sayfa | nöbetçi | sepet akışını elle dene | |
| Disk | 24 saatte dolacak eğilim | bildirim | altyapı | log döndürmeyi denetle | |

Budama kuralı: "son tetiklenme → ne yapıldı" sütununda iki kez üst üste "hiçbir şey" yazan alarmın
eşiği, süresi ya da kanalı değişir; değişecek bir şey yoksa silinir. Neden sinyali (CPU, bellek, tek bir
bağımlılığın gecikmesi) sayfa kanalına ancak nedeni kesin ve kullanıcı etkisi yakınsa girer ("disk 4 saatte dolacak").

Yaygın bozuk alarmlar:

- Eşiği anlık değere bağlı (süre yok) → her dalgalanmada çalar.
- Oranı düşük trafikte ölçen → gece 3 istekten 1'i hata, %33, sayfa.
- Aynı olay için beş alarm → biri kök, dördü gürültü; gruplanır ya da kök dışındakiler bildirime iner.
- Alarmı yalnız e-postaya giden ve kimsenin okumadığı kutu → nabız `otomasyon`daki gibi ayrı izlenir.

## Sağlık uçları

| Uç | Sorusu | Baktığı | Kalınca |
| --- | --- | --- | --- |
| Canlılık (`/canli`, liveness) | Süreç kilitlendi mi | Yalnız sürecin kendisi | Yeniden başlatılır |
| Hazırlık (`/hazir`, readiness) | Trafik alabilir miyim | Veritabanı bağlantısı, bekleyen göç, ısınma | Trafikten çıkarılır, yeniden başlatılmaz |
| Derin sağlık | Bağımlılıklar tek tek nasıl | Her bağımlılık, süreleriyle | Yalnız bilgi; yetkili erişim |

Sağlık ucu sır, sürüm ayrıntısı ya da iç adres döndürmez; derin olanı dışarıya açılmaz. Her bağımlılık
denetiminin zaman aşımı vardır, yoksa sağlık ucunun kendisi asılı kalır.

## Olay sonrası not (suçlamasız)

Kural: kişi adı yazılmaz, rol yazılır; "X hata yaptı" yerine "sistem bu hatayı neden mümkün kıldı".
Olaydan sonra en geç üç iş günü içinde, olayı yaşayanla birlikte yazılır.

```markdown
# Olay: <ne bozuldu, kullanıcının gözünden> — <tarih>

**Etki:** <kaç kullanıcı / istek / sipariş, ne kadar süre; para etkisi varsa tutar>. Sayı yoksa "ölçülemedi" ve nedeni.
**Süre:** başladı <UTC> · fark edildi <UTC> · hafifletildi <UTC> · çözüldü <UTC>
**Nasıl fark edildi:** <alarm adı | kullanıcı şikâyeti | tesadüf>

## Zaman çizelgesi (UTC)
- 10:02 dağıtım a1b2c3d yayına girdi
- 10:05 ödeme hata oranı %0,3 → %11
- 10:41 ilk kullanıcı şikâyeti (alarm çalmadı: eşik %15'ti)
- 10:48 dağıtım geri alındı; 10:51 hata oranı %0,3

## Kök neden
<Tetikleyen değişiklik ve onu mümkün kılan koşul. "Neden" en az üç kez sorulur.>

## Neden geç fark edildi
<Hangi sinyal yoktu, hangi alarm çalmadı ya da çaldı da neden bakılmadı.>

## Ne iyi gitti
<Geri alma 3 dk sürdü; iz kimliğiyle etkilenen siparişler 10 dk'da listelendi.>

## Tekrarını önleyen tek iş
<İş> · sahibi <rol> · tarih <gün>. Öbür fikirler aşağıda "sonra" listesinde; hepsine söz verilmez.

## Bilinmeyenler
<Doğrulanamayan varsayımlar, eksik log.>
```

Tek iş kuralının nedeni: on maddelik aksiyon listesinin hiçbiri yapılmaz. Seçim ölçütü: aynı tetikleyici
yarın yine olsa etkiyi en çok hangisi küçültür (çoğu zaman "daha erken fark etmek").

## Kaynaklar (erişim 26.12.2026)

- Dört altın sinyal; sayfanın belirtiye bağlanması, nedenin teşhis için tutulması; her sayfanın eyleme
  dönüşmesi: Google SRE Book, "Monitoring Distributed Systems" — https://sre.google/sre-book/monitoring-distributed-systems/
- Hata bütçesinin tanımı (%99,999 hedef → %0,001 bütçe örneği): Google SRE Book, "Embracing Risk" —
  https://sre.google/sre-book/embracing-risk/
- Yanma hızı tanımı ve yukarıdaki eşik tablosu (Tablo 5-8): Google SRE Workbook, "Alerting on SLOs" —
  https://sre.google/workbook/alerting-on-slos/
- RED (istek hızı, hata, süre; servisler için): https://grafana.com/blog/2018/08/02/the-red-method-how-to-instrument-your-services/
- USE (her kaynak için kullanım, doygunluk, hata): https://www.brendangregg.com/usemethod.html
- Canlılık, hazırlık ve başlangıç denetimlerinin kalınca ne yaptığı: Kubernetes belgesi —
  https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/
- Bu kitin kendi seçimi olan, kaynağa dayanmayan eşikler: "iki kez eylemsiz kapanan alarm", "üç iş günü",
  "tek iş", "üç ya da daha çok servis". Kesinti süreleri tablosu elle hesaplandı.
