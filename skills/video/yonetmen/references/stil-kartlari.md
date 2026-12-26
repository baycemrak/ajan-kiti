# Çizim stil kartları (Referans)

> Çizgi film ya da animasyonun **çizim dilini** seçerken, stil kilidini yazarken ve yeni bir kareyi onaylı kareyle
> karşılaştırırken oku. Projenin kendi stil kilidi bu kartlardan önce gelir; kart yalnız başlangıç noktasıdır.
> Kartlar bu kitin kendi yazımıdır; belli bir yapımın görünüşünü tarif etmez, sayılar başlangıç değeridir.
> Komşu belgeler: hareketli grafik görünüşleri `tek-plan-hareket` → `references/stil-kartlari-ve-juri.md` · malzemeye göre
> zamanlama ve kesme kukla [`malzeme-hareketi.md`](malzeme-hareketi.md) · ilham için üslup tarifleri [`uslup-sozlugu.md`](uslup-sozlugu.md).

## Nasıl kullanılır
1. Aşağıdaki tablodan filme uyan **bir** kart seç (bir film, bir kart). "En kötü" satırı filmin türünü söylüyorsa o kartı alma.
2. Kartın JSON'unu ([`stil-kartlari/<ad>.json`](stil-kartlari/)) video klasörüne kopyala. Palet örnektir: kullanıcı referans kareyi
   onaylayınca hex'leri o kareden al, sahnede başka ana renk varsa `palet.ek` listesine yaz.
3. `python3 stil_karti.py dogrula kart.json` → kart eksiksiz, özne fondan ayrışıyor, istem ekinde özel ad yok.
4. İsteme kartın **istem eki** aynen girer; üstüne projenin kimlik ve ışık sabitleri. Sanatçı, stüdyo, dizi, film ve karakter adı
   yazılmaz: model adı görünce o yapımın karakterini kopyalar, ek ise yalnız özelliği tarif eder.
5. Her yeni karede: `python3 stil_karti.py olc kare.png kart.json` ve onaylı kareyle `karsilastir onayli.png yeni.png`.
   Bulgu çıkarsa kareye **bozulma işaretleri** listesiyle 1:1 bak; kararı göz verir.

## Betik neyi ölçer, neyi ölçmez
`stil_karti.py` kaba renk ve çizgi istatistiği çıkarır: baskın renklerin kart paletine uzaklığı, ayrık renk sayısı (düz boya mı
fırça işi mi), çizgi rengindeki ince yapının payı, kenardaki fonla ortadaki kütlenin ayrışması. **Temiz çıktı "stil tuttu"
kanıtı değildir:** biçim dilini, yüzü, anatomiyi, çizginin incelmesini, hareketi ve karenin iyi olup olmadığını ölçmez.
Bulgu, bakılacak yeri gösterir; onay yine onaylı kareyle yan yana, 1:1 bakılarak verilir (`denetim.md`).

- Eşikler ve tek satırlık gerekçeleri betiğin başındaki `ESIK` tablosundadır. Sentetik karelerle sınandı, gerçek filmlerle
  ayarlanmadı. Onaylı karenin `olc` çıktısına bak, aralık tutmuyorsa karta `"olcu": {"ayrik_renk": [alt, üst], "cizgi_orani": [alt, üst]}` yaz.
- Özne–fon ölçüsü özneyi ortada, fonu kenarda varsayar; özne kenardaysa `--ozne sol,üst,sağ,alt` ver. Geniş planda güvenilmez.
- Ağır piksel gürültüsü (gren, kaba fırça dokusu) çizgi rengine yakınsa çizgi sayılabilir. Şeffaf PNG fonuyla birleştirilip ölçülür.
- `karsilastir` aynı mekân ve aynı ışıktaki iki kare içindir; mekân değişince palet farkı doğaldır.
- İstem ekindeki özel ad sezgisi yalnız ardışık iki büyük harfli sözcüğü, iyelik ekli adı ve "style of / inspired by" kalıbını yakalar;
  tek sözcüklü adı kaçırır. Eki küçük harfle yaz, adı sen ayıkla.

## Kart alanları
Çizgi (kalınlık kare yüksekliğine oranla, incelme) · biçim dili · palet (rol → hex, en çok kaç renk) · gölgeleme modeli (düz / tek
gölge / kademeli / boyalı) · doku · fon · göz ve yüz · hareket (birler / ikiler / üçler, tutma, smear, ikincil hareket, malzeme) ·
en iyi ve en kötü kullanım · istem eki · bozulma işaretleri. Yeni kart aynı alanlarla yazılır ve `dogrula`dan geçer.
"Birler" her karede, "ikiler" iki karede bir, "üçler" üç karede bir yeni çizim demektir (24 kare/sn'de 24, 12, 8 çizim).

## Hızlı seçim

| Kart | Çizgi | Gölgeleme | Hareket | En iyi |
|---|---|---|---|---|
| `cagdas-tv-cizgisi` | kalın | tek gölge | ikiler | diyaloglu komedi, karakter dizisi, hızlı üretim |
| `lastik-hortum` | kalın | düz | birler | müzikli kısa film, sözsüz fiziksel komedi, absürt dönüşüm |
| `retro-duz` | ince | düz | ikiler | anlatıcılı açıklayıcı, hiciv, düşük bütçeli dizi |
| `boyali-guaj` | yok | boyalı | ikiler | atmosferik öykü, masal, müzik klibi, duygusal sahne |
| `suluboya` | ince | kademeli | ikiler | çocuk öyküsü, şiir, anı, sakin belgesel ara planı |
| `kesme-kagit` | yok | düz | üçler | masal, belgesel ara planı, kesme kuklayla ucuz üretim |
| `tebesir-karatahta` | kalın | düz | üçler | açıklayıcı, okul ve bilim konusu, sayı ve şema |
| `murekkep-firca` | kalın | kademeli | karışık | dövüş, doğa, şiir, tek figürlü dramatik an |
| `vektor-duz` | yok | tek gölge | birler | açıklayıcı, ürün ve veri anlatımı, simge karakter |
| `piksel` | ince | tek gölge | üçler | oyun konusu, nostalji, simgesel kısa şaka |
| `kil-stop-motion` | yok | kademeli | ikiler | sıcak çocuk içeriği, dokunsal komedi, nesne dönüşümü |
| `yarim-ton` | kalın | tek gölge | karışık | aksiyon, parodi, vurgulu açılış, ses efekti yazılı an |
| `tek-cizgi` | ince | düz | birler | müzik klibi, zarif açıklayıcı, geçiş ve açılış |
| `gravur-tarama` | tarama | kademeli | üçler | tarih, belgesel ara planı, hiciv kolajı, eski kitap havası |

## Kartlar

### 1. Çağdaş TV çizgisi (`cagdas-tv-cizgisi`)
- **Çizgi (kalın):** dış kontur kare yüksekliğinin %0,6–0,9'u, iç çizgi bunun yarısı. İncelme: uçlarda sivrilir, kıvrımın dışında kalınlaşır; kesişimde küçük mürekkep dolgusu.
- **Biçim dili:** basit, okunur kütleler: gövde tek biçim (fasulye, armut, kutu); baş gövdenin 1/3–1/2'si; asimetri bilerek.
- **Palet** (en çok 12 renk; karakter başına 5–6 düz renk): özne `#E8A15A` · gölge `#B8703A` · fon `#2F4A6B` · vurgu `#E0432F` · çizgi `#1B1620`
- **Gölgeleme (tek gölge):** tek ton, sert kenarlı; ışık yönü sahne boyunca sabit; geçiş yok.
- **Doku:** yok; dolgu dümdüz, fon hafif fırça dokulu olabilir.
- **Fon:** boyalı ama sade: karakterden düşük doygunluk ve kontrast, kontur yok ya da ince renkli kontur.
- **Göz ve yüz:** iri beyaz göz, nokta ya da küçük disk bebek; oyunu kaş ve göz kapağı taşır; ağız yüzün yanına kayabilir; burun tek çizgi.
- **Hareket (ikiler; hızlı aksiyonda birler):** tutma: kilit poz 6–16 kare; tutuşta yalnız göz kırpma ve ağız · smear: hızlı geçişte 1–2 kare uzamış ara çizim · ikincil: saç, kulak, giysi ucu 2–4 kare gecikir, bir kez aşar, oturur · malzeme: mürekkep ve hücre boyası: gövde esner, hacim korunur.
- **En iyi:** diyaloglu komedi, karakter dizisi, hızlı üretim. **En kötü:** atmosfer ağırlıklı dram, gerçekçi ışık isteyen sahne.
- **İstem eki:** `thick black ink outline with tapered ends, heavier on the outer contour than on interior lines, flat color fills, one hard-edged shadow tone, no gradients, simple readable shapes, large white eyes with small dot pupils, muted painted background without outlines`
- **Bozulma işaretleri:** (1) Çizgi her yerde aynı kalınlıkta (vektör kontur görünümü) · (2) Dolguda geçiş, parlama ya da yumuşak gölge var · (3) Fon karakterle aynı kontur ve doygunlukta; özne kayboluyor · (4) Gölge yönü plandan plana değişiyor

### 2. Lastik hortum dönemi (`lastik-hortum`)
- **Çizgi (kalın):** sabit kalınlıkta, yuvarlak uçlu; kare yüksekliğinin %0,7–1'i. İncelme: yok; çizgi baştan sona aynı.
- **Biçim dili:** her şey daire ve armut; uzuvlar eklemsiz hortum, dirsek ve diz yok; eller dört parmaklı eldiven; eşyalar da canlı gibi esner.
- **Palet** (en çok 5 renk; siyah, beyaz, 2–3 gri; renkli sürümde en çok 2 soluk renk): özne `#1C1A18` · gölge `#8C8676` · fon `#D9D0BC` · vurgu `#F4EEDF` · çizgi `#1C1A18`
- **Gölgeleme (düz):** gölge yok; yalnız yere düşen oval temas gölgesi.
- **Doku:** film greni, hafif titreme, kenar kararması; mürekkep düz.
- **Fon:** gri yıkamalı, yumuşak; karakterden açık ton.
- **Göz ve yüz:** dilim kesilmiş pasta biçiminde siyah göz ya da iri oval; ağız bütün yüzü açar; kaş yok ya da tek yay.
- **Hareket (birler; her kare yeni çizim):** tutma: neredeyse yok: karakter beklerken de ritme yaylanır (iki vuruşta bir çök-kalk) · smear: yok; hız, uzuvların uzamasıyla gösterilir · ikincil: her uzuv gövdeyi dalga gibi izler; kuyruk ve kulak sürekli salınır · malzeme: lastik: kırılmaz, kıvrılır; uzarken incelir.
- **En iyi:** müzikli kısa film, sözsüz fiziksel komedi, absürt dönüşüm. **En kötü:** ince duygulu yakın plan, uzun diyalog, gerçekçi mekân.
- **İstem eki:** `1930s black and white rubber hose cartoon look, uniform round-tipped black outline, boneless noodle limbs without elbows or knees, pie-cut black eyes, white four-finger gloves, flat black and white fills, soft grey wash background, film grain`
- **Bozulma işaretleri:** (1) Uzuvda dirsek ya da diz açısı görünüyor · (2) Karakter tam hareketsiz duruyor (yaylanma yok) · (3) Çizgi sivriliyor ya da kalınlığı değişiyor · (4) Gri tonlar yerine doygun renk ya da geçişli gölge var

### 3. Retro düz (sınırlı animasyon) (`retro-duz`)
- **Çizgi (ince):** kısmi ve ince: yalnız gereken yerde, kare yüksekliğinin %0,2–0,4'ü; kontur dolgudan bilerek kayık. İncelme: az; kuru kalem ucu gibi kesik.
- **Biçim dili:** geometrik ve köşeli: üçgen gövde, dikdörtgen baş, çubuk bacak; perspektif düzleştirilmiş; oran abartılı.
- **Palet** (en çok 6 renk; sahne başına 4–5 renk; ten rengi de paletten): özne `#C4472D` · gölge `#94321F` · fon `#E9D9A6` · vurgu `#2F7F86` · çizgi `#2B2622`
- **Gölgeleme (düz):** gölge yok; derinlik renk bloklarının üst üste binmesiyle.
- **Doku:** kuru fırça ve sünger baskısı; dolgu kenarları tam kapanmaz.
- **Fon:** tek renk zemin üstünde birkaç eşya işareti; oda çizilmez, ima edilir (bir pencere, bir lamba).
- **Göz ve yüz:** nokta ya da kısa çizgi göz; ifade kaş açısı ve baş eğimiyle; ağız tek çizgi.
- **Hareket (ikiler; çoğu poz üçlerde):** tutma: uzun: 12–30 kare, yalnız konuşan parça oynar · smear: 1 kare, biçimi geometrik (uzamış üçgen) · ikincil: neredeyse yok; yerine poz değişiminde 2 karelik yerleşme · malzeme: kesilmiş karton gibi düz; esneme az, poz değişimi sert.
- **En iyi:** anlatıcılı açıklayıcı, hiciv, düşük bütçeli dizi. **En kötü:** ağırlık ve hacim isteyen aksiyon, duygusal yakın plan.
- **İstem eki:** `mid-century limited animation look, flat geometric shapes, angular stylized figures, thin partial outline deliberately offset from the color fill, dry brush and sponge texture, limited palette of five colors, minimal suggested background on a single color field, no shading`
- **Bozulma işaretleri:** (1) Kontur dolguyla kusursuz çakışıyor ve her yeri kapatıyor · (2) Fon ayrıntılı, perspektifli oda olmuş · (3) Geçişli gölge ya da hacim veren ışık eklenmiş · (4) Karakter tutuşta sürekli kıpırdıyor

### 4. Boyalı film (guaj) (`boyali-guaj`)
- **Çizgi (yok):** kontur yok; kenar, iki boya kütlesinin buluştuğu yer. İncelme: yalnız göz kapağı, ağız gibi küçük yerde koyu fırça vuruşu.
- **Biçim dili:** kütle ve ışıkla kurulan yumuşak hacim; önce siluet, sonra ayrıntı; fırça darbesi biçimin yönünü izler.
- **Palet** (en çok 24 renk; sahne başına 3 ana renk + 1 vurgu, tonlarıyla): özne `#D9A066` · gölge `#6B4A3A` · fon `#2F4A52` · vurgu `#F2D27A` · çizgi `#2A1E1C`
- **Gölgeleme (boyalı):** ton geçişi fırçayla; gölge renkli (ışığın karşıt sıcaklığında), kenarı yer yer yumuşak yer yer sert.
- **Doku:** görünür fırça izi ve kâğıt dişi; opak boya, üst üste katman.
- **Fon:** karakterle aynı boya; derinlik hava perspektifiyle (uzak olan soluk ve soğuk); ışık kaynağı sahnede görünür.
- **Göz ve yüz:** göz birkaç fırça darbesi: koyu kütle + tek ışık noktası; ifade kaş ve göz kapağı kütlesinden; ağız çizgisi yumuşak.
- **Hareket (ikiler; ağır, yavaş sahnede üçler):** tutma: biçim sabit; doku her 2–3 karede hafifçe yeniden örneklenir (boya kaynaması) · smear: yok; hız için 1–2 kare kuru fırça izi · ikincil: saç ve kumaş 3–6 kare gecikir, ağır ve yumuşak · malzeme: opak boya: yavaş hızlanır, yavaş durur; sert sıçrama bu dokuda sırıtır.
- **En iyi:** atmosferik öykü, masal, müzik klibi, duygusal sahne. **En kötü:** hızlı şakalı komedi, çok pozlu diyalog (her poz yeni tablo ister).
- **İstem eki:** `gouache painted animation still, no outlines, forms built from opaque brush strokes, visible bristle texture and paper tooth, warm key light with cool colored shadows, soft atmospheric depth, painterly edges that vary between soft and hard`
- **Bozulma işaretleri:** (1) Karakterin çevresinde siyah kontur belirmiş · (2) Yüzey pürüzsüz; plastik ya da 3B render gibi, fırça izi yok · (3) Gölge gri ya da siyah, renkli değil · (4) Karakter fondan başka dille boyanmış, yapıştırma gibi duruyor

### 5. Suluboya (`suluboya`)
- **Çizgi (ince):** ince kurşun kalem ya da sepya mürekkep, kare yüksekliğinin %0,15–0,3'ü; boya çizgiden taşar. İncelme: kalem basıncıyla hafif; yer yer kopar.
- **Biçim dili:** kenarı eriyen yumuşak leke; ayrıntı az; beyaz kâğıt ışık olarak bırakılır.
- **Palet** (en çok 20 renk; şeffaf 4–5 pigment ve karışımları; siyah boya yok): özne `#D98C6A` · gölge `#8E6F8F` · fon `#F4EEDF` · vurgu `#3F7C85` · çizgi `#5A4A42`
- **Gölgeleme (kademeli):** ıslak üstüne ıslak geçiş; gölge ikinci şeffaf kat; en açık ton kâğıdın kendisi.
- **Doku:** kâğıt greni, pigment çökmesi, kuruyan kenarda koyu hale, sıçrama.
- **Fon:** çoğu boş kâğıt; mekân birkaç leke ve kenarı açık bırakılmış çerçeveyle.
- **Göz ve yüz:** küçük nokta göz, yanakta ıslak pembe leke; ifade yalın, çizgiyle.
- **Hareket (ikiler; sakin sahnede üçler):** tutma: çizgi sabit; leke kenarı her 3–4 karede kıpırdar · smear: yok; hızlı harekette leke arkada iz bırakır · ikincil: boya çizgiyi 1–2 kare geriden izler (kayık dolgu) · malzeme: su: akar, yayılır, yavaşça oturur; sert duruş yok.
- **En iyi:** çocuk öyküsü, şiir, anı, sakin belgesel ara planı. **En kötü:** gece ve karanlık sahne, sert aksiyon, küçük ekranda kalabalık kadraj.
- **İstem eki:** `watercolor illustration on cold-press paper, thin pencil line, transparent washes that bleed past the line, wet-on-wet blooms, darker dried edges, white paper left as the lightest tone, sparse background with open vignette`
- **Bozulma işaretleri:** (1) En açık ton beyaz boya, kâğıt değil (opak görünüm) · (2) Leke kenarları keskin ve eşit, vektör gibi · (3) Kare tümüyle boyanmış, boş kâğıt kalmamış · (4) Doku her karede bütünüyle değişiyor (kaynama değil kar)

### 6. Kesme kâğıt / kolaj (`kesme-kagit`)
- **Çizgi (yok):** kontur yok; kenar, kâğıdın kesik kenarı ve altındaki ince düşen gölge. İncelme yok.
- **Biçim dili:** makasla kesilmiş basit biçim, hafif düzensiz kenar; parçalar üst üste biner; her ayrıntı ayrı kâğıt parçası.
- **Palet** (en çok 8 renk; her kâğıt tek renk; 5–7 kâğıt): özne `#F0C23A` · gölge `#16293A` · fon `#23415A` · vurgu `#D9512C` · çizgi `#2A2320`
- **Gölgeleme (düz):** boyada gölge yok; yalnız parçanın altına düşen 2–4 px sert gölge, yönü sabit.
- **Doku:** kâğıt lifi, hafif renk dalgası; her parçanın dokusu kendi içinde sabit.
- **Fon:** büyük kâğıt tabakaları, katman katman; derinlik katman kaydırmayla.
- **Göz ve yüz:** göz yapıştırılmış daire + nokta; ağız değişen 3–5 kâğıt parçası; yüz parçaları hafif yamuk.
- **Hareket (üçler; saniyede 8 çizim):** tutma: tam durgunluk; oynamayan parça kıpırdamaz · smear: yok; yerine parça değiştirilir (yeni kesim) · ikincil: yok; parça eklemden katı döner, katmanlar kayar · malzeme: kâğıt: esnemez, döner ve kayar; kesme kukla ölçütleri `malzeme-hareketi.md`.
- **En iyi:** masal, belgesel ara planı, kesme kuklayla ucuz üretim. **En kötü:** akışkan oyunculuk, yüz yakın planında ince ifade.
- **İstem eki:** `cut paper collage animation still, shapes cut with scissors with slightly uneven edges, layered sheets with a thin hard drop shadow under each piece, visible paper fiber texture, no outlines, flat matte colors, soft even light from above`
- **Bozulma işaretleri:** (1) Parça bükülüyor ya da esniyor (kâğıt lastik olmuş) · (2) Düşen gölge yok ya da yönü parçadan parçaya değişiyor · (3) Kenarlar kusursuz pürüzsüz (vektör) · (4) Parçanın içinde geçişli gölge ya da parlama var

### 7. Tebeşir / kara tahta (`tebesir-karatahta`)
- **Çizgi (kalın):** tebeşir çizgisi, kare yüksekliğinin %0,5–0,9'u; kenarı kırıklı. İncelme: basınçla: başta dolgun, sonda soluk; yer yer kopar.
- **Biçim dili:** çubuk ve kontur figür; dolgu yok ya da tarama; şema, ok ve yazıyla yan yana.
- **Palet** (en çok 5 renk; beyaz + en çok 3 renkli tebeşir): özne `#F1EEE4` · gölge `#9FB0A8` · fon `#24332E` · vurgu `#F2C14E` · çizgi `#F1EEE4`
- **Gölgeleme (düz):** gölge yok; hacim gerekirse seyrek tebeşir taraması.
- **Doku:** tebeşir tozu, silinmiş izin hayaleti, tahta greni.
- **Fon:** koyu yeşil ya da kara tahta, silgi izleri; mekân çizilmez.
- **Göz ve yüz:** iki nokta göz, tek yay ağız; ifade kaş çizgisiyle; yüz ayrıntısı en az.
- **Hareket (üçler; saniyede 8 çizim):** tutma: çizgi her 3 karede yeniden çizilmiş gibi titrer (kontur kaynaması) · smear: yok; silinip yeniden çizilir, arkada soluk iz kalır · ikincil: tebeşir tozu düşer; silinen çizginin hayaleti 6–12 kare kalır · malzeme: tebeşir: çizilir ve silinir; nesne kaymaz, yeniden çizilir.
- **En iyi:** açıklayıcı, okul ve bilim konusu, sayı ve şema. **En kötü:** duygu ağırlıklı öykü, renkli dünya, uzun süre (göz yorar).
- **İstem eki:** `white chalk drawing on a dark green chalkboard, rough broken chalk line with dusty edges, outline figures without fill, sparse chalk hatching, faint erased smudges, at most three colored chalks, no lighting effects`
- **Bozulma işaretleri:** (1) Çizgi pürüzsüz ve tam opak (neon ya da vektör çizgi) · (2) Dolgu düz renkle kapatılmış · (3) Tahtada silgi izi ve toz yok; zemin temiz düz renk · (4) Çizgi kareler arasında hiç titremiyor

### 8. Mürekkep fırça (`murekkep-firca`)
- **Çizgi (kalın):** fırça vuruşu: kıl ucunda kare yüksekliğinin %0,2'si, gövdede %2'ye kadar; tek vuruşta biter. İncelme: çok güçlü: giriş ince, gövde dolgun, çıkışta kuru fırça saçağı.
- **Biçim dili:** birkaç vuruşla ima; boşluk biçimin parçası; ayrıntı yerine jest.
- **Palet** (en çok 4 renk; siyah, 2 gri yıkama, tek kırmızı vurgu): özne `#1B1B1F` · gölge `#8B8780` · fon `#EFE8D8` · vurgu `#B5382A` · çizgi `#1B1B1F`
- **Gölgeleme (kademeli):** sulandırılmış mürekkep yıkaması, 2–3 gri kat; kenarı kâğıtta yayılır.
- **Doku:** emici kâğıt, kuru fırça çizikleri, mürekkep yayılması.
- **Fon:** boş kâğıt; uzak dağ ve sis tek soluk yıkama.
- **Göz ve yüz:** göz tek nokta ya da kısa vuruş; yüz 3–4 vuruş; ifade duruştan.
- **Hareket (karışık; tutuş uzun, hamle birlerde):** tutma: uzun sessiz tutuş (12–36 kare), sonra tek hamle · smear: vuruşun kendisi: hareket yönünde 1–2 kare kuru fırça izi · ikincil: mürekkep damlası ve sıçrama; yıkama kenarı yavaşça yayılır · malzeme: mürekkep: hızlı, kararlı, geri alınmaz; titrek düzeltme yok.
- **En iyi:** dövüş, doğa, şiir, tek figürlü dramatik an. **En kötü:** kalabalık diyalog, ayrıntılı mekân, sevimli komedi.
- **İstem eki:** `black ink brush painting on absorbent paper, calligraphic strokes that start thin, swell and end in dry-brush streaks, diluted grey ink washes, large empty paper areas, one small red accent, no color fills, no outlines around washes`
- **Bozulma işaretleri:** (1) Çizgi kalınlığı eşit (keçeli kalem görünümü) · (2) Boşluk doldurulmuş, kâğıt görünmüyor · (3) Birden çok renk ya da doygun dolgu var · (4) Vuruşlar üst üste düzeltilmiş, tüylü kontur

### 9. Vektör düz (`vektor-duz`)
- **Çizgi (yok):** kontur yok; gerekirse sabit kalınlıkta tek renk iç çizgi (kare yüksekliğinin %0,3'ü). İncelme yok.
- **Biçim dili:** daire, kapsül, yuvarlatılmış dikdörtgen; köşe yarıçapı tek değer; simetri ve ızgara.
- **Palet** (en çok 6 renk; 4–5 renk + zemin): özne `#FF6B4A` · gölge `#D94E33` · fon `#1F2A44` · vurgu `#FFD166` · çizgi `#0F1629`
- **Gölgeleme (tek gölge):** en çok tek ton: biçimin yarısını kesen düz koyu alan ya da uzun düz gölge.
- **Doku:** yok; isteğe bağlı çok hafif gren (bantlanmaya karşı).
- **Fon:** tek renk ya da iki renk blok; mekân 3–5 simgeyle.
- **Göz ve yüz:** nokta göz ya da yüz yok; ifade beden duruşu ve simgeyle; ağız basit yay.
- **Hareket (birler; ara kareler eğriyle doldurulur):** tutma: kısa (4–10 kare); her şey eğriyle hızlanır ve yavaşlar · smear: yok; yerine biçim hareket yönünde %10–20 uzar · ikincil: bir kez aşma ve geri oturma; parçalar 2–4 kare arayla gelir · malzeme: ağırlıksız grafik: yumuşak hızlanma, zıplayan yerleşme; sayılar `tek-plan-hareket` düz vektör kartında.
- **En iyi:** açıklayıcı, ürün ve veri anlatımı, simge karakter. **En kötü:** kişilikli karakter oyunculuğu, sıcak el işi hissi isteyen öykü.
- **İstem eki:** `flat vector illustration, geometric shapes with one consistent corner radius, no outlines, solid color fills, at most one flat shadow tone, limited palette of five colors, simple dot eyes, plain single-color background`
- **Bozulma işaretleri:** (1) Biçimlerde el titremesi ya da değişken kontur var · (2) Geçiş, parlama ya da cam efekti eklenmiş · (3) Köşe yarıçapları ve çizgi kalınlıkları birbirini tutmuyor · (4) Renk sayısı paleti aşmış; her nesne ayrı renk

### 10. Piksel (`piksel`)
- **Çizgi (ince):** karakter ölçeğinde 1 piksel; çoğu zaman dolgunun koyu tonu, saf siyah değil. İncelme: yok; basamak düzeni temiz (1-1-2 gibi düzenli merdiven).
- **Biçim dili:** ızgaraya oturan küçük figür (16–64 piksel yüksek); siluet 3–4 piksellik ayrıntıyla okunur.
- **Palet** (en çok 16 renk; sabit 8–16 renk; her rengin bir koyu tonu): özne `#F2C14E` · gölge `#B5732A` · fon `#26233A` · vurgu `#5FD0C5` · çizgi `#17141F`
- **Gölgeleme (tek gölge):** her renge bir koyu ton (isteğe bağlı bir açık ton); ara ton seyrek dama deseniyle, bulanıklıkla değil.
- **Doku:** yok; piksel ızgarası dokunun kendisi; kenar yumuşatma yok.
- **Fon:** karo tabanlı, katman kaydırmalı; karakterden düşük kontrast.
- **Göz ve yüz:** göz 1–2 piksel; ifade bütün bedenin pozuyla; ağız çoğu zaman yok.
- **Hareket (üçler; saniyede 8–12 çizim):** tutma: 2–4 karelik bekleme döngüsü (nefes: 1 piksel in-çık) · smear: 1 karelik birkaç piksellik iz ya da tekrar eden siluet · ikincil: saç ve pelerin 1–2 piksel, 1 kare gecikmeli · malzeme: ızgara: konum tam piksel atlar, ara değer yok; büyütme en yakın komşuyla.
- **En iyi:** oyun konusu, nostalji, simgesel kısa şaka. **En kötü:** ince yüz oyunculuğu, akıcı kamera (dönme ve ölçekleme ızgarayı bozar).
- **İstem eki:** `pixel art character on a low-resolution grid, crisp square pixels, no anti-aliasing, no blur, limited 16-color palette, one darker shade per color, one-pixel dark outline, tile-based background with lower contrast`
- **Bozulma işaretleri:** (1) Kenarlarda yumuşatma ya da bulanıklık var (pikseller kare değil) · (2) Aynı karede farklı boyda pikseller (karışık çözünürlük) · (3) Hareket yarım piksel kayıyor ya da figür döndürülmüş · (4) Renk sayısı paleti aşmış; geçişli dolgu var

### 11. Kil / stop-motion görünümü (`kil-stop-motion`)
- **Çizgi (yok):** kontur yok; kenarı ışık ve gölge çizer. İncelme yok.
- **Biçim dili:** elle yoğrulmuş tombul hacim; yüzeyde parmak izi; uzuvlar kalın, eklemler yumuşak.
- **Palet** (en çok 20 renk; karakter başına 3–4 kil rengi; set ayrı): özne `#D9773D` · gölge `#7A3F22` · fon `#2E3B4A` · vurgu `#E9D8A6` · çizgi `#2B1D16`
- **Gölgeleme (kademeli):** gerçek ışık: yumuşak hacim gölgesi + yere düşen gölge; parlama mat ve küçük.
- **Doku:** parmak izi, alet izi, hafif toz; malzeme mat.
- **Fon:** minyatür set: karton, kumaş, ahşap; sığ alan derinliği, tek ana ışık.
- **Göz ve yüz:** göz boncuk ya da değişen kil disk; ağız değiştirilen parça seti (6–8 biçim); kaş ayrı kil şerit.
- **Hareket (ikiler; saniyede 12 poz):** tutma: hiç tam durmaz: yüzey her 2 karede hafifçe kaynar · smear: yok; hız için biçim gerçekten uzatılır ya da çoğaltılır (1 kare) · ikincil: az; kil ağırdır, salınım kısa sürer · malzeme: kil: hacim korunur, ezilir ve geri toplanır; zamanlama `malzeme-hareketi.md` kil kartında.
- **En iyi:** sıcak çocuk içeriği, dokunsal komedi, nesne dönüşümü. **En kötü:** hızlı kesmeli aksiyon, ince çizgi isteyen mizah.
- **İstem eki:** `clay stop-motion look, hand-sculpted plasticine characters with visible fingerprints and tool marks, matte surface, real miniature set, single soft key light with cast shadows, shallow depth of field, no outlines`
- **Bozulma işaretleri:** (1) Yüzey pürüzsüz ve parlak (plastik 3B render) · (2) Hareket birlerde, ipek gibi akıcı · (3) Parmak izi dokusu karakterle birlikte kaymıyor, ekrana yapışık · (4) Kontur çizgisi ya da düz boya alanı var

### 12. Çizgi roman yarım ton (`yarim-ton`)
- **Çizgi (kalın):** kalın siyah mürekkep, kare yüksekliğinin %0,6–1'i; gölge tarafında dolu siyah lekeye dönüşür. İncelme: belirgin: fırça ucu, kıvrımda şişer.
- **Biçim dili:** köşeli, dinamik anatomi; kısaltım abartılı; büyük siyah gölge kütleleri.
- **Palet** (en çok 6 renk; 4 baskı rengi + kâğıt + siyah): özne `#E8452C` · gölge `#8F2A1B` · fon `#F3E9C8` · vurgu `#2D6CB5` · çizgi `#15130F`
- **Gölgeleme (tek gölge):** gölge ya dolu siyah ya da nokta tramı; ara ton tramın sıklığıyla, geçişle değil.
- **Doku:** nokta tramı, hafif baskı kayması, sararmış kâğıt.
- **Fon:** düz renk ya da tram; hız çizgileri ve patlama biçimleri; panel çerçevesi olabilir.
- **Göz ve yüz:** göz, siyah gölge içinde beyaz biçim olabilir; kaş kalın; ağız ve diş çizgiyle; ifade abartılı.
- **Hareket (karışık; kilit poz uzun tutulur, vuruş anı birlerde):** tutma: 8–20 kare; tutuşta kamera itişi ya da kayan hız çizgisi · smear: çizilmiş hız çizgisi ve çoklu görüntü, 1–2 kare · ikincil: pelerin ve saç keskin biçimlerle 2–3 kare gecikir · malzeme: mürekkep ve baskı: poz keskin; çarpma anında 1–2 kare tek renk patlama karesi.
- **En iyi:** aksiyon, parodi, vurgulu açılış, ses efekti yazılı an. **En kötü:** sessiz, yumuşak, uzun planlı duygu sahnesi.
- **İstem eki:** `vintage comic book print look, bold black brush inking with heavy solid shadow shapes, halftone dot shading, four flat print colors on yellowed paper, slight color misregistration, dynamic foreshortened pose, speed lines`
- **Bozulma işaretleri:** (1) Gölgede yumuşak geçiş var (tram yok) · (2) Tram noktaları kareler arasında yüzüyor ya da boyu değişiyor · (3) Siyah lekeler yok, yalnız ince kontur · (4) Renkler parlak ve temiz; kâğıt tonu yok

### 13. Tek çizgi / minimal (`tek-cizgi`)
- **Çizgi (ince):** tek, sabit kalınlıkta çizgi, kare yüksekliğinin %0,25–0,45'i; mümkünse kalem kalkmadan. İncelme yok.
- **Biçim dili:** sürekli kontur; iç ayrıntı en az; biçim boşlukla tamamlanır.
- **Palet** (en çok 3 renk; zemin, çizgi, tek vurgu): özne `#F5F1E8` · gölge `#F5F1E8` · fon `#F5F1E8` · vurgu `#D9482B` · çizgi `#141414`
- **Gölgeleme (düz):** gölge ve dolgu yok; en çok tek vurgu lekesi.
- **Doku:** yok ya da çok hafif kâğıt greni.
- **Fon:** boş; mekân aynı çizginin devamı (ufuk, masa kenarı).
- **Göz ve yüz:** göz nokta ya da çizginin küçük ilmeği; yüz 3–5 işaret; çoğu zaman profil.
- **Hareket (birler; çizgi birlerde kendini çizer; figürün pozu ikilerde):** tutma: çizim bitince 8–16 kare durur · smear: yok; hareketi çizginin ucu taşır · ikincil: çizgi ucunda hafif gecikme, köşede yavaşlama · malzeme: tel ya da ip: kopmaz; bir biçimin sonu ötekinin başı olur.
- **En iyi:** müzik klibi, zarif açıklayıcı, geçiş ve açılış. **En kötü:** kalabalık sahne, hızlı kesme, küçük ekranda ince ayrıntı.
- **İstem eki:** `minimal continuous single-line drawing, one unbroken line of uniform weight, no fill, no shading, large empty background, a single small accent color spot`
- **Bozulma işaretleri:** (1) Çizgi kalınlığı değişiyor ya da çizgi kopuk kopuk · (2) Dolgu ya da gölge eklenmiş · (3) Birden çok çizgi rengi var · (4) Kadraj dolu, boşluk kalmamış

### 14. Gravür / tarama (`gravur-tarama`)
- **Çizgi (tarama):** ince siyah çizgi, kare yüksekliğinin %0,1–0,25'i; ton, çizgi sıklığı ve çapraz taramayla. İncelme: her çizgi iğne gibi başlar, ortada kalınlaşır, incelerek biter.
- **Biçim dili:** gerçekçiye yakın oran; hacim taramanın yönüyle; biçim boyunca kıvrılan paralel çizgiler.
- **Palet** (en çok 5 renk; kâğıt, siyah, tek soluk vurgu; gölge rengi sık taramanın uzaktan okunan tonu): özne `#F1E7D2` · gölge `#5A5148` · fon `#E6D9BE` · vurgu `#8E2F23` · çizgi `#1F1A17`
- **Gölgeleme (kademeli):** ton çizgi sıklığıyla: tek yön → çapraz → dolu siyah; gri dolgu yok.
- **Doku:** eski kâğıt, mürekkep baskı izi, hafif leke.
- **Fon:** aynı tarama; gökyüzü yatay paralel çizgi; uzak plan daha seyrek ve ince.
- **Göz ve yüz:** gerçekçi oran; göz kapağı ve gölge taramayla; ifade ölçülü, abartı az.
- **Hareket (üçler; üçler ya da dörtler; çoğu plan kesme kukla):** tutma: uzun tutuş; tarama kaynamaz (baskı sabittir), yalnız parça döner · smear: yok · ikincil: yok ya da tek parçanın (bayrak, duman) döngüsü · malzeme: baskı kâğıdı: katı parçalar eklemden döner, kamera yavaşça kayar; kesme kukla ölçütleri `malzeme-hareketi.md`.
- **En iyi:** tarih, belgesel ara planı, hiciv kolajı, eski kitap havası. **En kötü:** hızlı komedi, sevimli karakter, akıcı oyunculuk.
- **İstem eki:** `antique engraving illustration, fine black hatching and cross-hatching that follows the form, tone built only from line density, no grey fills, aged cream paper, single muted spot color, etched ink texture`
- **Bozulma işaretleri:** (1) Ton gri dolgu ya da geçişle verilmiş, çizgiyle değil · (2) Tarama biçimi izlemiyor; düz filtre gibi her yerde aynı açıda · (3) Çizgiler kareler arasında titriyor (kaynama) · (4) Kâğıt bembeyaz ve temiz
