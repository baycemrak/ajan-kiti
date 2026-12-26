# Görünüş: sayfa bu filme ait olsun

Kaydırmalı sitede tasarımın yarısı zaten filmdir. Geri kalanı (yazı, renk, tek bir süs) filmin yanında durur, onunla yarışmaz. Kod yazmadan önce aşağıdaki kartı doldur; dolduramadığın satır, henüz verilmemiş bir karardır.

## Tasarım tezi kartı (beş satır)

```
Özne ve kitle : Filmde ne var, kim bakacak? (ör. el yapımı bıçak · mutfağına para harcayan ev aşçısı)
Sayfanın işi  : Ziyaretçi sonunda ne yapacak? Tek fiil: sipariş, randevu, kayıt, yalnız izlemek.
Palet         : Filmin en koyu ve en açık tonu + filmde zaten bulunan tek vurgu rengi.
Yazı          : Bir başlık, bir gövde yazı tipi; neden bu özneye yakıştığı bir cümleyle.
Tek imza öge  : Sayfada yalnız bu filme ait olan tek şey (aşağıdaki listeden ya da kendi bulduğun).
```

## Filmi, öznenin dünyasından bir nesnenin diliyle göster

Sayfanın çerçevesi, etiketi ve sayacı öznenin kendi dünyasında zaten var olan bir nesneden ödünç alınır. Kahve filmi için kavurma fişi, saat için kadran çizgileri, mimari için pafta künyesi. Nesne tek olur ve sayfa boyunca tutarlı kalır; ikinci bir benzetme birincisini siler.

İmza öge seçenekleri (birini seç):
- **Ölçü rayı.** `data-ray` ile gelen kare sayacını öznenin birimine çevir: derece, metre, dakika, kat numarası.
- **Künye etiketi.** Köşede, öznenin dünyasındaki etiketin biçiminde küçük bir kart: numune fişi, bagaj etiketi, pafta başlığı.
- **Kenar notu.** Bölüm yazısı, ustanın çizimin kenarına düştüğü not gibi durur: ince çizgiyle görüntüdeki noktaya bağlanır.
- **Malzeme şeridi.** Filmde görünen malzemenin (ahşap, çelik, kumaş) rengiyle çekilmiş tek bir ince bant; başlıklar ona yaslanır.
- **Kadraj işareti.** Vizör köşeleri, kesim payı ya da ölçek çubuğu; yalnız film gerçekten bir "bakma" işiyse (fotoğraf, harita, mikroskop).

## Yazı ile filmin dört yerleşimi

```
1. Alt şerit                2. Yan sütun
+----------------------+    +-------+--------------+
|                      |    | Başlık|              |
|        FİLM          |    | metin |    FİLM      |
|                      |    |       |              |
| Başlık  metin        |    |       |              |
+----------------------+    +-------+--------------+

3. Köşe etiket              4. Tam kadraj tek satır
+----------------------+    +----------------------+
|                [ad ] |    |                      |
|        FİLM    [not] |    |   TEK KISA CÜMLE     |
|                      |    |                      |
|                      |    |                      |
+----------------------+    +----------------------+
```

| Şema | Ne zaman uyar | Ne zaman uymaz |
| --- | --- | --- |
| Alt şerit (şablonun varsayılanı) | Özne kadrajın ortasında ve üst yarısında; telefonda da çalışır | Olay kadrajın alt üçte birinde geçiyorsa |
| Yan sütun | Geniş ekran, özne bir yana yaslı, anlatılacak şey iki cümleden uzun | Dar ekran: orada alt şeride döner |
| Köşe etiket | Görüntü kendini anlatıyor; yazı yalnız ad, ölçü, tarih veriyor | Ziyaretçinin okuması gereken bir gerekçe varsa |
| Tam kadraj tek satır | Açılış ve kapanış; arkadaki kare sakin ve koyu | Hareketli ya da parlak karenin üstünde |

Bir sayfada en çok iki şema kullan. Telefonda özne yazının altında kalıyorsa önce `data-odak-x` / `data-odak-y` ile kırpmayı kaydır, yetmezse şemayı değiştir.

## Teslimden önce: bu sayfa başka bir videoyla da aynen çalışır mıydı?

Videoyu kafanda bambaşka bir filmle değiştir ve sor. "Evet" çıkan her soru düzeltilecek bir yerdir.
1. Başlıklar yeni filmde de doğru kalır mıydı? (Kalıyorsa görüntüde olanı söylemiyorlar.)
2. Renkler yeni filme de uyar mıydı? (Uyuyorsa bu filmden alınmamışlar.)
3. Yazı tipi seçiminin gerekçesi özneyi anmadan söylenebiliyor mu?
4. İmza öge başka bir sektörün sayfasında da yadırganmaz mıydı?
5. Bölümlerin açılıp kapandığı yerler filmdeki olaylara mı bağlı, yoksa eşit aralıklı mı?
6. Filmin altındaki bölüm (fiyat, iletişim, bilgi) bu işletmeye mi ait, yoksa yer tutucu mu?

## İddialar

Ürün ya da işletme hakkındaki her iddia (ölçü, malzeme, fiyat, süre, ödül, müşteri sözü) kaynağından doğrulanır: kullanıcının verdiği belge, ürünün kendi sayfası, etiketi. Kaynağı olmayan alıntı, ödül, yıldız ya da rakam yazılmaz; boşluğu doldurmak için de uydurulmaz. Doğrulanamayan bilgi sayfaya girmez, teslim notunda "kullanıcıdan beklenen" diye listelenir.
