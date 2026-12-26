# Malzemeye göre hareket + kesme kukla (Referans)

> Stil kilidinde (aşama 2) **hareket kartı** seçerken ve kesme kukla (cut-out) yöntemiyle sahne kurarken oku.
> Fikir kaynağı: bir AI animasyon gönderisi (Instagram, 13.11.2026; 8 stil, ücretli video modeli). Model alınmadı, yalnız ilke alındı.

## İlke: stil yalnız doku değil, hareket dilidir
- Karakter, yapıldığı malzemenin fiziğiyle hareket eder. Kâğıt kesme sallanmaz, döner; seramik esnemez; kil hiç durmaz.
- **Yöntemin sınırı malzemenin doğasıyla örtüşürse kusur üsluba döner.** "Karton kukla" hissi boyalı filmde hata,
  kâğıt kolajda üslup. Kodla ucuz yapılan yöntemi seçerken onu taşıyan malzemeyi de seç.
- Stil kilidinde referans karenin yanına **bir hareket kartı** yazılır (aşağıdaki tablodan ya da yeni). Kart, kodun zamanlama
  ayarlarıdır; sahneler arasında değişmez.

## Hareket kartları

| Malzeme / dil | Nasıl hareket eder | Zamanlama (kodun işi) | Üretim yolu |
|---|---|---|---|
| 50'ler TV çizgi filmi (düz renk) | Dur → fırla: uzun tutuş, birden yeni poz | Tutuş 8–24 kare; geçiş 1 hazırlık + 1–2 smear karesi + yerleşme; ikili kare (12 çizim/sn); tutuşta yalnız göz kırpma/ağız | Poz kütüphanesi |
| Kâğıt kesme / kolaj | Katı parçalar eklemden döner, katmanlar kayar, gölge kâğıt kalınlığı kadar | Üçlü kare (8 çizim/sn); dönüş poz-pozdan, ara 1–2 kare; tutuşta tam durgunluk | Kesme kukla |
| Kumaş / aplike | Düz katmanlar yavaş kayar, kenar ipliği titrer | Doku "boil": her 2–3 karede ±1 px kayık doku örneği; hareket yavaş, ağır | Kesme kukla + doku |
| Teneke oyuncak | Kurmalı: mekanik, aynı adım tekrar eder, kurgusu biterken yavaşlar | Sabit ritimli döngü (ör. 6 karelik adım); son 2–3 döngü tempo düşer, durur; menteşe dönüşleri | Kesme kukla |
| Seramik / porselen | Yalnız eklemden, kısa, ağır; gövde hiç esnemez | Kısa hareket + uzun tutuş; squash yok | Kesme kukla |
| Kil (stop-motion) | Hiç tam durmaz; hacim korunur | Bütün yüzeye boil (her 2 kare doku ya da kontur yeniden örneklenir); ikili kare | Poz kütüphanesi + boil |
| Kazıma / tabela boyası | Çizgi her karede yeniden kazınmış gibi | Kontur boil her 2–3 kare; kâğıt/ahşap greni sabit kalır | Poz kütüphanesi + boil |
| Ahşap baskı (ukiyo-e esinli) | Tiyatro vuruşları: poz → dur → vurgu | Hareket vuruşlarla (ses vuruşuna kilitli), vurguda 2–3 karelik kamera itişi; arada tam durgunluk | Poz kütüphanesi ya da kesme kukla |

**Kodun yapabildiği:** zamanlama (tutuş, fırlama, ikili/üçlü kare), boil, kâğıt/kumaş greni, katı parça dönüşü,
saç/kuyruk ikincil salınımı, ışık ve kamera. **Kodun yapamadığı:** yeni bir poz icat etmek. Yeni poz = yeni çizim
(ya da kesme kuklada yeni parça).
Formülle sürekli tam vücut hareketi (sinüs yürüyüş, her karede kıpırdayan gövde) robot gibi okunur; hareket poz-pozdan ve tutuşlu olur.

## Kesme kukla doğru yapılırsa (ikinci yöntem)
Kesme kukla yasak değildir; önceki denemeler aşağıdaki nedenlerle bozuldu. Her biri bir kontrol maddesine döner.

| Görülen kusur | Neden | Önlem |
|---|---|---|
| Eklemde dikiş, "yanak dişi" | Parça kenarı açıkta; çizim sırası yanlış | Her eklemde yuvarlak bindirme payı (dönüş merkezinde daire); eklemi örten parça üstte (yaka, kol ağzı) |
| Üçüncü kol, hayalet uzuv | Tek resimden kesilen kolun eski hâli gövdede kaldı | Gövde katmanında kolun arkası boşaltılıp yeniden çizilir/doldurulur; tercihen her parça baştan **ayrı şeffaf çizim** üretilir |
| Kesik ip, kopuk nesne | Nesne iki parçaya bağlandı | Nesne tek parça ve tek ebeveyne bağlı ya da ayrı katman |
| Titreyen karakter/hayvan | Her karede sürekli gürültü/sinüs | Tutuş; hareket yalnız poz geçişinde, ikincil salınım yalnız saç/kuyruk/kumaşta |
| Boru kol, uzayan doku | Dokulu boya mesh ile büküldü | Parçalar katı döner; dirsek bükümü gerekiyorsa 2–3 ayrı çizilmiş dirsek parçası değiştirilir |

**Kabul ölçütü (sahneye geçmeden, karakter başına bir kez):**
1. Parçalar sıfır açıda birleşince ana pozla fark, hareket bölgesi dışında ≤ %2 (hizalama ölçümü).
2. Her eklem kendi sınırına (ör. ±40°) döndürülünce eklem çevresinde boşluk/arka plan pikseli 0 (otomatik tarama).
3. 5 sn hareket testi: tutuş + bir poz geçişi; hareket şeridinde madde 2 (boyun), 5 (eklem), 8 (temas) geçer.
4. Kullanıcı 15 sn pilotu izleyip "devam" der; o olmadan sahneye geçilmez.

**Nerede doğal:** kâğıt, kumaş, teneke, seramik, ahşap gibi katı malzeme kartlarında. Akıcı çizgi film ya da boyalı filmde
yakın plan yüz ve el için poz çizimine geçilir; kesme kukla geniş planda kalır.

## Kodla "elle çizim"
Kod karakteri fırça/vektörle çizebilir (p5.brush → `el-cizimi-animasyon`; Path2D vektör). Şart: pozlar formülle değil,
**anahtar poz tablosu** olarak verilir (eklem açıları + ifade, poz başına), aralar sınırlı; aynı tutuş/fırlama kartı uygulanır.
Kodla çizilen stil karesi de aşama 2'deki stil kilidinden geçer.
