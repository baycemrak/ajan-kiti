---
name: otomasyon
description: "Tekrarlayan işi insansız ve güvenilir çalışan otomasyona çevirir: düz betik (cron, launchd, systemd timer, GitHub Actions zamanlaması), başsız yapay zekâ ajanı (claude -p, codex exec, zamanlanmış ajan görevi) ya da n8n/Make/Zapier akışı. Değer mi sınaması, otomasyon kartı, tek örnek, zaman aşımı, nabız, sır, kuru çalıştırma, harcama tavanı; sarmalayıcı ve denetleyici betik. \"Bunu otomatikleştir\", \"her gün kendi çalışsın\", \"cron kur\", \"zamanla\", \"ajan gece çalışsın\", \"n8n mi kod mu\" dendiğinde kullan. Use when turning a recurring task into an unattended scheduled job or headless agent run."
---

# Otomasyon

Hedef: iş ya doğru çalışır ya da yüksek sesle durur; sessizce yanlış çalışmaz. Webhook, kuyruk ve
senkronun veri doğruluğu (idempotency anahtarı, geri okuma, sayfalama) `entegrasyon-guvencesi`ndedir.

## 1. Değer mi

- İş elle **üç kez** yapılmadan otomatikleştirilmez: adımlar ve istisnalar ancak o zaman bilinir.
- Yılda kazanılan = sıklık × süre + hata maliyeti; kurma ve bakım süresinden küçükse elle kalır,
  yerine kontrol listesi yazılır. Hesap tek satırla kullanıcıya gösterilir.
- En küçük sürüm: önce en sıkıcı tek adım, raporlayan ama dışa yazmayan hâliyle. Karar gerektiren
  adım insanda kalır; otomasyon ona hazır taslak getirir.

## 2. Otomasyon kartı (kod yazılmadan önce, işin yanında `OTOMASYON.md`)

Tetik (zaman/olay, saat dilimi) · girdi · çıktı ve nereye yazdığı · sahibi · **durdurma düğmesi**
(tek komut ya da dosya) · başarısızlıkta kime, hangi kanaldan, ne gider · son başarılı çalışmanın
göründüğü yer · harcama tavanı · hangi sırrı nereden okuduğu. Boş kalan alan kapanmadan zamanlayıcı kurulmaz.

## 3. Yol seçimi

| Durum | Yol |
| --- | --- |
| Adımlar belli, karar yok | Düz betik + zamanlayıcı. Yapay zekâ ekleme. |
| Girdi serbest metin, özet/sınıflama/taslak gerek | Betik + başsız ajan; ajan yalnız o adımda, çıktısı şemayla doğrulanır |
| Depoya bağlı, makine kapalıyken de çalışmalı | GitHub Actions `schedule` ya da bulut zamanlanmış ajan görevi |
| Yerel dosya ve araç gerek | launchd (macOS) · systemd timer (Linux) · cron |
| Hazır bağlayıcılarla 3–5 adım, sahibi kod yazmıyor | n8n / Make / Zapier; mantık büyüyünce koda taşınır |

Zamanlayıcı kurarken ya da seçerken `references/zamanlayicilar.md`, ajanlı işte `references/bassiz-ajan.md` okunur.

## 4. Her otomasyonda (durum → ne yap → kanıt)

1. **İkinci kez çalışırsa** → sonuç aynı kalır (işlenenler kaydı, "varsa atla"). Kanıt: ikinci çalıştırma "0 yeni".
2. **Önceki bitmeden yenisi başlarsa** → kilit / tek örnek; ikinci örnek atlar ve loga yazar.
3. **Asılı kalırsa** → her dış çağrıda ve işin bütününde zaman aşımı. Kanıt: uyuyan komutla deneme.
4. **Geçici hata** → sınırlı yeniden deneme, artan bekleme (ör. 3 deneme: 5 sn, 30 sn, 2 dk); kalıcı
   hatada (4xx, doğrulama) yeniden deneme yok. Yazan çağrı yalnız idempotent ise yeniden denenir.
5. **Yarıda kesilirse** → kaldığı yer kayıtlı, yeniden çalıştırma zarar vermez; "10'dan 7'si" başarı sayılmaz.
6. **Kaçan çalışma** (uyku, kapalı makine, gecikmiş kuyruk) → iş "bugün" yerine "son başarılıdan beri"yi
   işler; telafi edilecek mi atlanacak mı kartta yazar.
7. **Saat** → zamanlayıcının saat dilimi yazılı; yaz saati geçişinde yok olan ya da iki kez yaşanan
   saate (çoğu ülkede 01:00–03:00) iş konmaz; kayıtlar UTC.
8. **Sessiz ölüm** → başarı bir nabız bırakır, nabzı **başka** bir şey izler ve gecikince haber verir
   (dead man's switch). Çıkış kodu anlamlı; log satırı yapılandırılmış (`ts= olay= kod= sure=`);
   "yapacak iş yoktu" (`islenen=0`) ile "başarısız" ayrı görünür. Hata yutulmaz (`|| true`, `except: pass`).
9. **Sır** → anahtar repo dışı, 600 izinli dosyadan ya da gizli değişken deposundan okunur; repoda,
   plist'te, crontab'da, komut satırı argümanında, logda durmaz. Otomasyona işin gerektirdiği en dar
   yetkili ayrı anahtar verilir.
10. **Dışa yazan adım** (yayın, mesaj, ödeme, silme, canlı veri) → varsayılan kuru çalıştırma; gerçek
    çalışma ayrı bayrakla. Geri alınamayan adımda insan onayı kapısı: otomasyon hazırlar, insan gönderir.
11. **Ücretli API / kredi** → çalışma başına ve günlük tavan kodda; tavan aşılınca iş durur ve haber
    verir. Aynı girdi ikinci kez üretilmez (girdi özetiyle önbellek). Maliyet her çalışmada loga yazılır.

## 5. İskelet ve denetleyici

- `sablon/calistir.sh` (durdurma dosyası, tek örnek, zaman aşımı, log, nabız, bildirim, varsayılan kuru
  çalıştırma) ve `sablon/*.plist` (launchd örneği): kopyala, yer tutucuları değiştir.
- `python3 betik/otomasyon_denetle.py <klasör|dosya>`: zaman aşımı, kilit, `set -euo pipefail`, yutulan
  hata, gömülü anahtar, göreli yol, nabız, log, kuru çalıştırma. Çıkış 1 = hata. Kalıp eşlemesidir, kanıt değil.

## 6. Bitiş ölçütü ("kuruldu" demeden önce, çıktısı görülerek)

1. Denetleyici 0 hata; kalan uyarıların her biri kartta gerekçeli.
2. Kuru çalıştırma logu okundu; gerçek çalıştırma elle bir kez yapıldı, çıktı yerinde görüldü.
3. Art arda iki çalıştırma: ikincisi zarar vermedi. Bilerek bozulmuş çalıştırma: bildirim gerçek alıcıya ulaştı.
4. Zamanlayıcı işi **kendi** tetikledi (elle tetikleme PATH ve izin farkını göstermez); nabız yenilendi.
5. Durdurma düğmesi denendi. Kart dolu; projenin durum kaydına tek satır düşüldü.

Zamanlayıcıyı kurmak, canlıya yazan adımı açmak ve yeni anahtar oluşturmak kullanıcı onayıyla yapılır.
