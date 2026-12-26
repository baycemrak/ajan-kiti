# 2D Çizgi Film Hareket, İskelet ve Yüz Oyunculuğu Mekaniği (Referans)

Bu rehber klasik çizgi film animasyonu ders kitaplarının yürüyüş döngüsünü ve on iki ilkesini, Spine 2D / Live2D katmanlı mesh deformasyonu ve Türkçe fonem–viseme kurallarını kodla çizgi film üretimi için tek sözleşmede birleştirir.

> **Hangi kural önce gelir:** bu belgedeki mesh yolları (§1'de uzuvları ağla bükme, §3'te çeneyi ağla esnetme) yalnız proje bu yöntemi
> açıkça seçtiyse geçerlidir. Seçmediyse [`denetim.md`](denetim.md) ("kod uzuv, boyun, çene çizmez ya da bükmez") ve
> [`malzeme-hareketi.md`](malzeme-hareketi.md) (dokulu boya mesh ile bükülmez) önce gelir: hareket ayrı çizimle, ağız ayrı çizim setiyle yapılır.

## 1. Yürüyüş ve Koşu Mekaniği (8 Fazlı Döngü)

Durağan bir koşu ya da yürüyüş görselini ekranda yatay kaydırmak ("buz pateni") **kesinlikle yasaktır**. Ayak zemine bastığı anda dünya koordinatında sabit kalmalı (sıfır foot-sliding), gövde o ayağın üzerinden geçmelidir.

### 8 Fazlı Yürüyüş (Walk Cycle)
| Faz | Ad | Sol Bacak | Sağ Bacak | Kalça Yüksekliği (`dy`) | Kol Salınımı (Ters Faz!) |
|---|---|---|---|---|---|
| 1 | **Temas (Contact L)** | Önde topuk yere değer, bacak düz | Arkada parmak ucu kalkmak üzere | Orta-alçak (`0`) | Sağ kol önde, sol kol arkada |
| 2 | **Çöküş (Down L)** | Diz bükülüp ağırlığı emer, taban tam yerde | Yerden kesilir, diz bükülür | **En alçak (`+8..+12px`)** | En geniş açılma (overshoot) |
| 3 | **Geçiş (Passing L)** | Taşıyıcı bacak dikleşir | Taşıyıcı dizin yanından öne geçer | Orta-yüksek (`-4px`) | Kollar gövde hizasından geçer |
| 4 | **Yükseliş (Up L)** | Topuk kalkmaya başlar, ileri iter | Öne doğru açılır | **En yüksek (`-8..-12px`)** | Sol kol öne, sağ kol arkaya |
| 5–8 | **Simetrik Sağ Fazlar** | Faz 1–4'ün tam sol/sağ aynası | Taşıyıcı sağ bacak olur | Aynı sinüzoidal çift tepe | Sol kol önde, sağ kol arkada |

### Koşu Döngüsü Farkı (Run Cycle)
- Yürüyüşten farkı **havada asılı kalma (airborne suspension)** fazıdır (Faz 3–4 ve Faz 7–8'de iki ayak da yerden kesilir).
- Gövde ileri `8°–14°` eğilir; yere basışta (Down) belirgin `squash` (`scaleY: 0.92, scaleX: 1.08`), sıçrayışta `stretch` (`scaleY: 1.06, scaleX: 0.95`) uygulanır.

### İki Geçerli Kod Üretim Yolu
1. **Sanatçı Çizimi Çok-Kare Döngü (Frame-by-Frame Cycle Sheet):** Aynı karakter oranında en az **4 anahtar faz** (Contact-L, Passing-L, Contact-R, Passing-R; tercihen 6–8 faz) ayrı çizim olarak üretilir, 12–24 fps'de ayak temas noktası kilitlenerek oynatılır.
2. **2D Üçgen Mesh / Kemik Deri Kaplama (Linear Blend Skinning / Spine 2D Usulü; yalnız proje seçtiyse, baştaki kayıt):** Sanatçı çizimi dokulu uyluk + baldır + ayak ve kol parçaları eklem merkezlerinden yumuşak ağırlıklı üçgen ağ (affine triangle mesh) ile bükülür. **Asla** boyalı gövdeye düz JS `quadraticCurveTo` boru/çöp kol-bacak takılmaz!

---

## 2. Tek Boyun ve Yaka Anatomisi (Çift Boyun Yasağı)

Cut-out (kesme kukla) sisteminde en sık yapılan amatör hata **çift boyun (double-neck seam)** hatasıdır:
- **Yasak:** Gövde çiziminde tepesi kesik silindir boyun güdüğü (`neck stump`) bırakıp, üstüne kendi boynu da olan kafa PNG'si bindirmek. Kafa eğildiğinde iki boyun üst üste biner veya kesik elips çizgisi sırıtır.
- **Doğru Kural (Tek Boyun İlkesi):**
  1. **Boyun yalnızca gövdeye aittir** (üstteki koyu kesik elips konturu tamamen silinir, açık ten rengi yukarı doğru yumuşakça uzanır) **VEYA** gövde yakada biter, boyun kafayla tek parçadır ve yaka içine girer.
  2. **Çene Maskesi + Dinamik Çene Gölgesi:** Kafa PNG'si tam **çene konturundan (`jawline`)** temizce kesilir (altındaki ikinci boyun tamamen silinir!). Çenenin hemen altına gövde boynunun üstüne düşen yumuşak yarı-saydam bir **çene gölgesi (`rgba(36,20,12,0.28)`)** çizilir; kafa `-15°..+15°` döndüğünde çene tek boyun üzerinde doğal kayar.

---

## 3. Yüz Oyunculuğu, Çene Deformasyonu ve 9 Türkçe Viseme

3 adet sabit sırıtan kafa resmini (`kapali / konus / acik`) tak-çıkar yapmak **çizgi film oyunculuğu değildir** ("takırdayan kukla" etkisi yaratır ve karakter üzgün/meraklıyken bile sırıtır).

### Katmanlı Canlı Yüz Mimarisi (Live2D / Toon Boom Standardı)
1. **Ağızsız & Kaşsız Temiz Sanatçı Baz Kafası:** Karakterin ten dokusu, saçları, burnu ve kulakları korunur; sabit ağız ve kaş kendi ten/sakal dokusuyla pürüzsüz temizlenir.
2. **2D Çene Mesh Esnemesi (Jaw Drop Warp; yalnız proje mesh yolunu seçtiyse, baştaki kayıt):** Ağzın açıklık oranına (`jawOpen: 0..1`) göre yüzün alt yarısı (yanaklar + çene ucu / sakal) üçgen veya şerit mesh ile `0..14 px` aşağı esner, hafifçe daralır (`jawWidth: 1.0 -> 0.95`). Ağız kafatasından kopuk yapıştırma çıkartma gibi durmaz; çene gerçekten açılır!
3. **Canlı Göz Bebeği (Pupil/Iris) + Göz Kapağı + Kaş Çifti:**
   - Göz akı (`sclera`) maskesi içinde **göz bebeği (`iris/pupil`)** konuşulan kişiye odaklanır ve düşünürken/replik öncesi `2–3 kare` önce mikro bakış (`eye-dart`) atar.
   - **Üst ve alt göz kapakları** duyguya göre kısılır (babacan gülümseme, şüphe/inat, şaşkınlıkta tam açılma) ve periyodik olmayan doğal çift-kare göz kırpma yapar.
   - **Kaşlar** repliğin duygusuna göre bükülür ve ağızdan `2–3 kare` önce harekete girer (anticipation).

### 9 Türkçe Viseme Tablosu ve Yumuşak Geçiş
Ses zamanlaması (ses motorunun verdiği harf başlangıç zamanları; alan adı motora göre değişir, ör. `character_start_times_seconds`) okunurken ağız şekli sesten **~40–60 ms (1–2 kare)** önce hedefe yönelir ve `lerp/smooth` ile yumuşatılır (tek karelik sert pop yasak; kısa ünsüz aralarında ağız tam sıfırlanmaz).

Hangi harfin hangi koda gittiği, sessizlik eşiği ve kare kare çizelge tek yerde durur: `dudak-senkronu`
skill'i (`references/turkce-agiz-sekilleri.md`, `betik/dudak.py`). Bu tablo yalnız her kodun nasıl çizildiğini verir:

| Viseme Kodu | Çene Açıklığı (`jaw`) | Dudak Genişliği (`w`) | Görsel Şekil |
|---|---|---|---|
| `IDLE` | `0.00` | Duyguya göre | Duyguya uygun kapalı dudak (meraklı düz/hafif büzülü, kararlı sıkı, neşeli yumuşak tebessüm — **sabit sırıtış yasak!**) |
| `MBP` | `0.02` | `0.92` | Dudaklar birbirine bastırılmış kapalı çizgi |
| `FV` | `0.14` | `0.90` | Alt dudak üst dişlerin altına hafif kıvrık |
| `S` | `0.22` | `0.96` | Dişler yakın/görünür, dudak köşeleri hafif açık |
| `L` | `0.38` | `0.92` | Orta açık ağız, içeride dil ucu üst diş arkasında |
| `E` | `0.48` | `1.12` | Yanlara genişlemiş açık ağız, üst diş sırası net |
| `A` | `0.88` | `1.04` | Tam açık düşmüş çene, üst dişler + koyu ağız içi + pembe dil |
| `O` | `0.68` | `0.68` | Yuvarlak/oval ileri uzanmış dudak halkası |
| `U` | `0.36` | `0.52` | Küçük büzülmüş dar yuvarlak dudak |

### Duygu–Yüz Eşlemesi (Sabit Sırıtma Yasağı!)
- **Heves / Coşku** (*"Ben yaparım!"*): Kaşlar yukarı kalkık ve açık, gözler parlak, dudak köşeleri hafif yukarı (`smile: +0.45`).
- **Merak / Soru** (*"Neden?"*, *"Ne zaman?"*): Baş hafif yana eğik (`+5°..+8°`), bir kaş kalkık öbürü hafif içeride, göz bebekleri yukarı, konuştuğu kişiye odaklı, dudak köşeleri **nötr/hafif aşağı** (`smile: -0.10`, sırıtma SIFIR!).
- **İnat / Kararlılık** (*"Vazgeçmiyorum!"*): Kaşlar burun köküne doğru V şeklinde çatık, alt göz kapağı hafif kısık, çene kararlı (`smile: -0.25`).
- **Babacan Şefkat / Takılma** (yaşlı karakter: *"Acele etme"*): Göz kenarları hafif kısık sıcak bakış, kaşlar yumuşak kavisli, konuşurken bıyık ve sakal varsa çeneyle birlikte oynar!
