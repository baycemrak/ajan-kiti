# Geri alma planı, DNS/TLS geçişi, yedek provası, maliyet

Kaynaklı satırlar **26.12.2026**'da okundu. Kaynak yazmayan satır yöntemdir (olgu iddiası değil);
sağlayıcıya özgü sayı gereken yerde sağlayıcının belgesi açılır (`kaynaga-dayan`).

## 1. Geri alma planı şablonu (`DAGITIM.md` içine)

```
Sürüm: <kimlik>            Önceki sürüm: <kimlik>   (yapısı saklı mı: evet/hayır, nerede)
Kod geri alma komutu: <tek komut>      Süre: <dk>      Son denendiği tarih: <tarih, ortam>
Bu sürümün şema/veri değişikliği: yok | genişletme (eski kod çalışır) | GERİ ALINAMAZ
Eski kod, yeni sürümün yazdığı veriyi okur mu: evet | hayır → geri alma yok, ileri düzeltme
Tetik: <ölçüm> <eşik> <süre>           Karar veren: <rol>
Geri almadan sonra bakılacak: <sağlık ucu, duman testi, kuyruk derinliği>
```

Somut başarısızlıklar:

- "Önceki sürümü yeniden kurarız": önceki yapı saklanmamış, taban imaj `latest` → yeniden kurulan şey
  önceki sürüm değildir. Yapı bir kez üretilir ve saklanır (yapı, sürüm ve çalıştırma ayrı aşamalardır;
  sürüm değiştirilemez ve benzersiz kimlik taşır: 12factor.net/build-release-run).
- Kod geri alındı, şema alınmadı: yeni sürüm `siparis.durum`'a yeni bir değer yazdı; eski kod bu değeri
  tanımaz, sipariş listesi 500 verir. Genişleyen şema + bilinmeyen değeri taşıyan kod olmadan geri alma yok.
- Geri alma komutu hiç çalıştırılmamış: komut, artık var olmayan bir dala ya da silinmiş imaja işaret eder.
  Plan, hazırlık ortamında bir kez gerçekten uygulanınca plandır.
- Kuyrukta yeni biçimli iletiler birikmiş: kod geri alınınca eski işçi bunları ayrıştıramaz ve döngüye
  girer. İleti biçimi de genişlet → daralt ile değişir (`entegrasyon-guvencesi`).

## 2. Sağlık uçları

| Uç | Sorduğu | Başarısızsa |
| --- | --- | --- |
| Canlılık | Süreç kilitlenmedi mi? | Süreç yeniden başlatılır |
| Hazırlık | Şu an istek alabilir mi (bağımlılıklar erişilebilir)? | Trafik kesilir, süreç yeniden başlatılmaz |
| Başlangıç | Açılış bitti mi? | Bitene kadar öbür ikisi çalışmaz |

Kubernetes'in tanımıyla: canlılık yoklaması aşılırsa kapsayıcı yeniden başlatılır; hazırlık başarısızsa
Pod servis uçlarından çıkarılır; başlangıç yoklaması bitene kadar öbürleri çalışmaz. Belge, yanlış kurulan
canlılık yoklamasının yük altında zincirleme arıza doğurduğunu yazar; uygulama arka uca bağımlıysa canlılık
uygulamanın kendisine, hazırlık ek olarak arka uca bakar.
Kaynak: kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes. Aynı ayrım orkestratör
olmadan da geçerlidir: ters vekil ve yük dengeleyici hazırlığa, süreç yöneticisi canlılığa bakar.

Hazırlık ucu ucuz olmalı (zaman aşımı kısa, sonuç birkaç saniye önbellekte): her yoklamada ağır sorgu
çalıştıran uç, yük altında kendi kendini hazır değil gösterir.

## 3. DNS ve TLS geçişi

Sıra (her adımın kanıtı yanında):

1. **Bugünkü durumu yaz:** bütün kayıtlar (`dig +noall +answer <ad> A AAAA CNAME MX TXT`), TTL'ler, e-posta
   kayıtları. Kanıt: çıktı dosyada. Taşımada en sık unutulan MX ve TXT'dir; site gelir, e-posta gider.
2. **TTL'i düşür** (ör. 300 sn) ve **eski TTL kadar bekle**: eski TTL 86400 ise 24 saat. Beklemeden çevirirsen
   çözücüler eski adresi eski TTL boyunca tutar.
3. **Yeni sunucuyu DNS'ten bağımsız dene:** `curl --resolve <ad>:443:<yeni-ip> https://<ad>/saglik`.
4. **Sertifikayı önceden hazırla.** DNS henüz yeni sunucuyu göstermiyorken HTTP-01 doğrulaması yeni sunucuda
   geçmez (doğrulama, alan adının gösterdiği sunucuya 80 numaralı bağlantı noktasından gelir). İki yol:
   DNS-01 (TXT kaydı `_acme-challenge.<ad>`, web sunucusu yayında olmasa da çalışır, joker sertifika verir)
   ya da eski sunucuda doğrulama yolunu yeni sunucuya vekillemek. HTTP-01 joker sertifika vermez.
   DNS-01'in bedeli: DNS API anahtarı sunucuda durur; yalnız o TXT kaydına yetkili anahtar kullanılır.
   Kaynak: letsencrypt.org/docs/challenge-types.
5. **Çevir.** Kanıt: birkaç genel çözücüden `dig @1.1.1.1 <ad>`, `dig @8.8.8.8 <ad>`; dışarıdan duman testi.
6. **Eski sunucuyu açık tut:** en az eski TTL + bir gün. Eski sunucunun erişim logu sıfıra inince kapat.
   Bu sürede iki sunucu da aynı veritabanına yazıyorsa sorun yok; ayrı veritabanıysa eski sunucu salt okunur
   ya da bakım sayfasına alınır (iki yerde yazılan veri birleştirilemez).
7. **Geri alma:** kaydı eski adrese çevirmek; süresi yeni TTL kadardır. TTL'i geçiş oturduktan sonra yükselt.

Alan adı kayıt kuruluşu ya da ad sunucusu değişimi ayrı iştir: yeni ad sunucusunda bütün kayıtlar
oluşturulup doğrulanmadan ad sunucusu çevrilmez; DNSSEC açıksa imza kayıtlarının geçiş sırası sağlayıcının
belgesinden okunur (**doğrulanmadı**).

## 4. Yedekten geri yükleme provası

1. Yedeğin **kapsamı** yazılır: veritabanı, yüklenen dosyalar, sırlar (ayrı yerde), yapılandırma.
   Veritabanı yedeklenip dosya deposu unutulursa geri yüklenen sistemde bütün görseller kırıktır.
2. Yedek, canlıdan **ayrı** bir ortama yüklenir (canlının üstüne prova yapılmaz).
3. Karşılaştır: ana tabloların satır sayısı, en yeni kaydın zamanı, rastgele beş kaydın içeriği.
4. Ölç: geri yükleme süresi (RTO) ve en yeni kayıt ile arıza anı arasındaki fark (RPO). İkisi karta yazılır.
5. Uygulamayı geri yüklenen veriye bağla, duman testini çalıştır.
6. Sıklık: en az üç ayda bir ve yedekleme yöntemi her değiştiğinde. Yedek, canlıyla aynı hesapta ve aynı
   bölgede tek kopyaysa hesap ya da bölge kaybında o da gider: bir kopya başka hesapta ya da sağlayıcıda.

Somut başarısızlık: gece yedeği "başarılı" bitiyor ama döküm 0 bayt (parola değişmiş, hata yutulmuş).
Yedek işinin nabzı ve boyut denetimi `otomasyon`; geri yükleme provası buradadır.

## 5. Maliyet tuzakları

Sayılar sağlayıcıya ve tarihe göre değişir; aşağıdakiler bakılacak kalemlerdir, fiyat değildir.

| Tuzak | Belirti | Önlem |
| --- | --- | --- |
| Çıkış trafiği | Fatura işlem gücünden değil veri aktarımından geliyor | Büyük dosyayı CDN ya da çıkışı ücretsiz depodan sun; bölgeler arası kopyalamayı ölç |
| Boşta kaynak | Silinen sunucunun diski, ayrılmış IP, eski anlık görüntüler | Ayda bir "bağlı olmayan kaynak" listesi; önizleme ortamlarına ömür |
| Önizleme ortamı | Her PR'a veritabanlı tam ortam, kapanmıyor | PR kapanınca silen iş; en çok N eşzamanlı ortam |
| Log ve ölçüm | Hata ayıklama düzeyi canlıda açık, saklama süresiz | Düzey `info`, saklama süresi yazılı, yüksek kardinaliteli etiket yok |
| Kendiliğinden ölçekleme | Üst sınır yok; saldırı ya da döngü faturaya dönüşür | En çok kopya sayısı ve bütçe uyarısı; uyarı ilk gün kurulur |
| Yönetilen veritabanı | En küçük paketten büyüğüne tek tıkla geçilmiş, geri inilmemiş | Boyutu ölçüme göre seç (CPU, bağlantı sayısı); çeyrekte bir gözden geçir |
| Yapı dakikaları | Her itmede bütün matris, önbellek yok, asılı işler | Yol süzgeci, `concurrency` ile eskisini iptal, `timeout-minutes` |

Kural: bütçe uyarısı (aylık tavanın %50 ve %80'i) ilk kaynak açılmadan kurulur ve gerçek bir alıcıya gider.
