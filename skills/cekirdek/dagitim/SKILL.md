---
name: dagitim
description: "Bir uygulamayı ya da servisi yayına alırken, altyapısını kurarken ya da dağıtım hattını incelerken kullan — ortam ve yapılandırma sözleşmesi, sır yönetimi, yapı → sürüm → dağıtım ayrımı, yazılı geri alma planı, sağlık ve hazırlık uçları, kanarya ve özellik bayrağı, kesintisiz sıra, Dockerfile / GitHub Actions / compose kokuları, küçük ekip için en yalın barındırma seçimi, DNS ve TLS geçişi, yedekten geri yükleme provası, maliyet tuzağı; denetleyici betik. \"deploy et\", \"yayına al\", \"canlıya çıkalım\", \"sunucu kur\", \"Dockerfile yaz\", \"CI/CD kur\", \"rollback planı\", \"alan adı taşıma\", \"Kubernetes lazım mı\" dendiğinde kullan. Tablo ve kolon işi için migration-guvenligi, zamanlanmış iş için otomasyon, tamamlandı kanıtı için kanitla-bitir, mağaza gönderimi için mobil. Use for deployment and infrastructure: environments, secrets, rollback plan, health checks, canary, Docker and CI smells, DNS/TLS cutover, restore drills."
---

# Dağıtım

Bu skill dağıtım izni vermez; canlıya çıkmak, DNS'i çevirmek ve canlı sırrı değiştirmek ayrı, açık onaydır.
Hedef: her dağıtım **geri alınabilir**, **gözlenebilir** ve **bir öncekiyle aynı yoldan** yapılır.

## 1. Yol seçimi (ilk yeten basamakta dur)

| Basamak | Ne zaman | Bir üst basamağa geçme gerekçesi |
| --- | --- | --- |
| 1. Platformun kendi dağıtımı (git push ile yapı, yönetilen veritabanı) | Tek servis, standart çalışma zamanı | Platformun çalıştıramadığı süreç (özel ikili, uzun iş, GPU) ya da ölçülmüş maliyet farkı |
| 2. Tek sunucu + süreç yöneticisi (systemd) + ters vekil | Birkaç süreç, kalıcı disk, sabit yük | Aynı makinede sürüm çakışması, ikinci makine gereği |
| 3. Tek sunucuda konteyner (compose) | Çok dilli ya da bağımlılığı ağır servisler | Birden çok makinede kendiliğinden yerleştirme ve ölçekleme gereği |
| 4. Orkestratör (Kubernetes vb.) | Yalnız yazılı gerekçeyle | — |

Kubernetes gerekçesi şu üçünü sayıyla yazar: kaç makine, kaç servis, kümeyi kim işletecek (nöbet dahil).
"İleride büyürüz" gerekçe değildir; basamak 3'ten 4'e taşımak, bugün kümeyi işletmekten ucuzdur.

## 2. Dağıtım kartı (ilk dağıtımdan önce, depoda `DAGITIM.md`)

Ortamlar ve adresleri · yapılandırma sözleşmesi (§4) · dağıtım komutu · **geri alma komutu ve en son
denendiği tarih** · sağlık ucu · kim dağıtabilir · logun ve ölçümün göründüğü yer · yedek: ne, nereye,
son geri yükleme provası · aylık maliyet tavanı ve uyarı eşiği. Geri alma satırı boşken dağıtım yapılmaz.

Geri alma planı üç soruyu yanıtlar (şablon `references/gecis-ve-geri-alma.md`):
1. **Kod:** bir önceki sürüme hangi tek komutla dönülür, kaç dakikada? (Önceki yapı saklanıyor mu?)
2. **Veri:** bu sürümün yazdığı veri eski kodla okunur mu? Okunmuyorsa geri alma yoktur, ileri düzeltme vardır; bunu yaz.
3. **Tetik:** hangi ölçüm, hangi eşikte, kimin kararıyla geri alınır? (ör. 5 dk boyunca 5xx > %2)

## 3. Yapı → sürüm → dağıtım

- **Yapı** bir commit'ten bir kez üretilir (imaj özeti ya da paket sağlaması kaydedilir); ortam başına
  yeniden yapılmaz. Hazırlıkta denenen ikili ile canlıya giden aynı ikilidir.
- **Sürüm** = yapı + o ortamın yapılandırması; değişmez, kimliği vardır (commit SHA ya da artan sayı).
- **Dağıtım** bir sürümü çalıştırır. Sunucuda elle düzenleme yok: düzeltme yeni sürümdür.
- Kanıt: çalışan servis kendi sürüm kimliğini döner (`/surum` ya da sağlık yanıtında); dağıtımdan sonra okunur.

## 4. Yapılandırma ve sır

- **Sözleşme:** depoda `.env.example` (ad, örnek değer, zorunlu mu). Uygulama açılışta zorunlu değişkeni
  doğrular, eksikse **açılmaz** ve adını yazar. `PAYMENT_URL` boşken açılan servis ilk ödemede 500 verir.
- Sır, platformun sır deposunda ya da sunucuda 600 izinli dosyada durur; depoda, imaj katmanında, CI
  logunda, yapı argümanında durmaz. Ortam başına ayrı anahtar, en dar yetki; sızan anahtar silinmez, **yenilenir**.
- Ortamlar arasında yalnız yapılandırma farklıdır; `if ortam == "prod"` dalı kodda kokudur.

## 5. Sağlık ve kademeli açma

- İki ayrı uç: **canlılık** (süreç yanıt veriyor; bağımlılığa bakmaz) ve **hazırlık** (istek alabilir:
  veritabanı, kuyruk erişilebilir). Canlılık ucu veritabanına bakarsa, veritabanı yavaşladığında bütün
  kopyalar yeniden başlatılır ve arıza büyür. Trafik, hazırlık ucu geçmeden yeni kopyaya verilmez.
- Kapanış: `SIGTERM` gelince yeni istek alınmaz, süren istek biter, sonra çıkılır; yoksa her dağıtım 502 üretir.
- Kademeli açma, küçükten büyüğe: özellik bayrağı (kod dağıtılır, davranış kapalı) → kanarya (trafiğin
  küçük dilimi, ölçüm §2 tetiğiyle karşılaştırılır) → tümü. Bayrağın sahibi ve kaldırılma tarihi yazılır.
- Dağıtım sonrası duman testi: dışarıdan, gerçek alan adına, en değerli tek akış. Kanıt `kanitla-bitir`'e girer.

## 6. Kesintisiz sıra

Eski ve yeni kod dağıtım boyunca birlikte çalışır. Sıra: **şemayı genişlet → kodu dağıt → şemayı daralt**;
ayrıntı, kilitler ve doldurma `migration-guvenligi`'nde. Migration, uygulama açılışında değil ayrı adımda
çalışır (iki kopya aynı anda açılırsa iki kez koşar). Kuyruk iletisi ve webhook biçimi de aynı kurala
uyar (`entegrasyon-guvencesi`); zamanlanmış işlerin kendisi `otomasyon`'dadır.

## 7. Geçiş, yedek, maliyet (`references/gecis-ve-geri-alma.md`)

- **DNS/TLS:** geçişten önce TTL düşürülür ve eski TTL süresi beklenir; yeni sunucunun sertifikası DNS
  çevrilmeden hazırdır; eski sunucu, eski TTL dolana kadar açık kalır.
- **Yedek:** geri yüklenmemiş yedek yoktur. Provada yedek ayrı bir ortama yüklenir, satır sayısı ve en
  yeni kayıt tarihi karşılaştırılır, süre ölçülür; tarih karta yazılır.
- **Maliyet:** bütçe uyarısı ilk gün kurulur; çıkış trafiği, boşta duran disk/IP/önizleme ortamı, log saklama.

## 8. Denetleyici ve bitiş ölçütü

`python3 betik/dagitim_denetle.py <klasör|dosya>` → Dockerfile, Actions iş akışı, compose ve git'te izlenen
`.env`. Çıkış 1 = bulgu; her biri ya düzeltilir ya `# dagitim-kabul: <neden>` ile gerekçelenir. Kuralların
gerekçesi ve kaynakları `references/kokular.md`. Kalıp eşlemesidir, kanıt değil.

"Yayında" demeden önce, çıktısı görülerek: (1) denetleyici 0 bulgu ya da hepsi gerekçeli · (2) kart dolu ·
(3) geri alma hazırlık ortamında **bir kez gerçekten yapıldı** · (4) çalışan sürüm kimliği beklenenle aynı ·
(5) duman testi dışarıdan geçti · (6) dağıtımdan sonraki 15 dk hata oranı ve gecikme, öncekiyle karşılaştırıldı.
