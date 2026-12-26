---
name: gozlemlenebilirlik
description: "Canlıdaki bir uygulamada ne olduğunu görmek ve bozulunca kullanıcıdan önce haber almak için loglamayı, sinyalleri ve alarmları kurar ya da denetler: yapılandırılmış JSON log sözleşmesi (zaman, düzey, olay, iz kimliği, süre, sonuç; sır ve kişisel veri yok), dört altın sinyal, belirtiye bağlı alarm, SLO ve hata bütçesi, canlılık/hazırlık uçları, sessiz hatalar, olay sonrası not. Betik kaynak kodda yutulan hatayı ve loga giden sırrı, log dosyasında eksik alanı ve tekrar eden hatayı bulur. \"Loglama ekle\", \"loglar okunmuyor\", \"alarm kur\", \"çok alarm geliyor\", \"canlıda ne oluyor göremiyoruz\", \"bozulunca haberimiz olsun\", \"izleme kur\", \"SLO belirle\", \"hata bütçesi\", \"healthcheck\", \"olay sonrası rapor\", \"postmortem yaz\" dendiğinde kullan. Şimdi kırık olanı onarmak hata-ayiklama, zamanlanmış işin nabzı otomasyon skill'indedir. Use for structured logging, alerting, SLOs, health checks and incident write-ups."
---

# Gözlemlenebilirlik

Hedef: bozulmayı kullanıcıdan önce biz görürüz ve gören kişi ne yapacağını bilir. Sınır: şu an bozuk
olanın kök nedeni `hata-ayiklama`; zamanlanmış işin kilidi ve nabzı `otomasyon`; webhook ve kuyruğun
veri doğruluğu `entegrasyon-guvencesi`; iş hedefi ve huni `is-paneli`; hız ölçümü `hiz-muhendisi` alt ajanı.

## 1. Üç soru (cevapsızken araç kurulmaz)

Kullanıcı neyi "bozuk" sayar (akış ve eşik: "ödeme 5 sn'de bitmiyor") · bunu kim, kaç dakikada öğrenir ·
öğrenen ilk beş dakikada ne yapar. Üçüncünün cevabı yoksa önce o yazılır, alarm sonra kurulur.

## 2. En yalın araç (işe yarayan ilk basamakta dur)

Platformun kendi logu ve metrikleri → hata izleme (yığın izi, gruplanmış istisna) → uygulama metriği →
dağıtık iz. Yeni araç önerisinin gerekçesi tek cümledir: "bugün şu soruya cevap veremiyoruz". İz aracı
ancak istek üç ya da daha çok servisten ya da bir kuyruktan geçiyor ve "yavaş, ama nerede" sorusu iz
kimlikli loglardan cevaplanamıyorsa gerekir; tek süreç + tek veritabanında log yeter.

## 3. Log sözleşmesi

Her satır tek JSON nesnesi: `zaman` (UTC, `Z`'li ISO 8601) · `düzey` · `olay` (sabit ad, `siparis_olusturuldu`)
· `iz_id` · işi bitiren satırda `sure_ms` ve `sonuc`. Değişken kısım iletiye gömülmez, alan olur:
`"kullanıcı 4812 bulunamadı"` → sayıp gruplayamazsın; `olay=kullanici_bulunamadi, kullanici_id=4812` → sayarsın.

- Düzey bir karardır: `error` = biri bakmalı · `warn` = kendiliğinden toparlandı, sayısı izlenir ·
  `info` = iş olayı · `debug` canlıda kapalı. Her şey `error` ise hiçbiri değildir.
- İstek başına bir "bitti" satırı (yol, durum, süre); hata **bir kez**, ele alındığı katmanda loglanır.
- İz kimliği girişte üretilir ya da gelen `traceparent` başlığından alınır; her satıra ve dış çağrıya taşınır.
- Loga girmez: parola, anahtar, `Authorization`, çerez, kart, TCKN, IBAN, e-posta, telefon, istek gövdesinin
  tamamı. Gerekirse iç kimlik (`kullanici_id`) ya da maskeli son dört hane yazılır.

Alan tablosu, örnek satırlar, Python ve Node iskeleti: `references/log-sozlesmesi.md` (log eklerken oku).

## 4. Neyi ölç

Dört altın sinyal: gecikme, trafik, hata, doygunluk. Küçük ekip özeti: kullanıcıya dokunan her akış
için istek sayısı, hata oranı, süre (RED); her kaynak için kullanım, doygunluk, hata (USE): disk, bellek,
bağlantı havuzu, kuyruk derinliği. Süre ortalamayla izlenmez: 99 istek 100 ms, 1 istek 30 sn → ortalama
399 ms "iyi" görünür, yüz kullanıcıdan biri yarım dakika bekler. p95 ve p99 yazılır.

## 5. Alarm

- **Belirtiye** bağla (hata oranı, süre, biten iş sayısı), nedene değil. "CPU %90" kimseyi uyandırmaz;
  neden sinyalleri panoda durur, teşhiste bakılır.
- Her alarmın yanında: eşik + süre ("5 dk boyunca hata > %2"), sahibi, ilk adım (tek satır ya da bağlantı).
- İki kanal: **sayfa** (şimdi müdahale) ve **bildirim** (mesai içinde). Kullanıcı etkilenmiyorsa sayfa değildir.
- Art arda iki kez eylemsiz kapanan alarmın ya eşiği değişir ya kendisi silinir. Haftalık alarm sayısı
  ve eylemsiz kapanan oranı izlenir; susturulan kanal, olmayan alarmdan kötüdür.
- "Hiç veri gelmiyor" ayrı alarmdır: trafik 0 iken hata oranı da 0'dır. Alarm, bilerek bozarak denenir.

## 6. SLO ve hata bütçesi

SLO = ölçülen iyi olay / geçerli olay, bir pencerede. 30 günde 200.000 istek, hedef %99,5 → bütçe 1.000
hatalı istek; 400'ü harcandıysa %40'ı gitti. Bütçe varken yayına devam, bitince önce güvenilirlik işi.
%100 hedef konmaz. Kritik akış başına bir SLO yeter. Süre karşılığı ve yanma hızı alarmı:
`references/alarm-slo-olay.md` (SLO belirlerken oku).

## 7. Sağlık uçları

Canlılık ("süreç kilitlendi mi") bağımlılığa bakmaz: veritabanına bakarsa kısa bir veritabanı kesintisinde
bütün örnekler yeniden başlatılır, kesinti büyür. Hazırlık ("trafik alabilir miyim") veritabanı, göç ve
önbelleğe bakar; kalınca yalnız trafik kesilir. 200 dönen sağlık ucu işin yapıldığını göstermez: kritik
akışı dışarıdan deneyen bir sentetik kontrol eklenir.

## 8. Sessiz hatalar

Yutulan istisna (`except: pass`, boş `catch {}`) · boş başarı (0 kayıt işlendi, çıkış 0; durum 200,
gövdede `"error"`) · hatada varsayılana düşme (`except: return []` → "sonuç yok" ile "soramadım" aynı
görünür) · beklenmeyen arka plan işi. Karşılığı: `islenen=0` ayrı olaydır; dün 500, bugün 0 ise hacim
alarmı çalar; kısmi başarı sayısıyla yazılır ("10'dan 7'si").

## Bitiş ölçütü

1. `python3 betik/log_denetle.py kod <klasör>` (YUT, SIR, DUZ, PRINT) ve `… log <dosya.jsonl> --alanlar
   sure_ms,sonuc` (BICIM, EKSIK, ZAMAN, DUZEY, IZSIZ, TEKRAR, SIR, PII) 0 bulgu, çıkış 0. Bilinçli satır
   `# log-denetle: yoksay <neden>` (JS: `// log-denetle: yoksay <neden>`) taşır. Kod kipi 10'dan çok
   tekrarlayan kuralı özetler (ilk 3 satır + "ve K yerde daha": çoğu zaman tek karar, ör. yalnız metin alan
   logger → logger'ı düzelt, satırları değil); SIR hiç özetlenmez, `--hepsi` tam listeyi basar. BILGI
   (tek deyimlik `JSON.parse` / dosya silme denemesi) bulgu değildir, çıkışı etkilemez. Sayısal düzeyi Python
   `logging` yazıyorsa `--duzey-olcegi python`; boş log çıkış 2'dir, temiz sayılmaz. Betik kalıp eşlemesidir;
   temiz çıkması kanıt değildir. Log kipinin ileti özetleri kişisel veri içerebilir; çıktıyı rapora ya da
   başka modele taşımadan önce temizle.
2. Canlıdan (ya da ona en yakın ortamdan) bir isteğin `iz_id`'siyle bütün satırları çekildi, okundu.
3. Bir alarm bilerek tetiklendi, gerçek alıcıya ulaştı, ilk adımı uygulanabildi.
4. Üç sorunun cevabı ve alarm listesi projenin belgesinde. Olaydan sonra: `references/alarm-slo-olay.md`
   şablonuyla suçlamasız not; tekrarını önleyen **tek** iş, sahibi ve tarihiyle.

Alarm kanalına gerçek kişiyi eklemek, ücretli araç açmak ve canlı yapılandırmayı değiştirmek kullanıcı onayıyladır.
