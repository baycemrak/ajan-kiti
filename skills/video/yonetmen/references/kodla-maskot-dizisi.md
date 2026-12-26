# Kodla çizilen maskotla dizi üretmek (Referans)

> Aynı kodla çizilmiş maskot birçok bölümde oynayacaksa oku. Kanıt: kodla çizilmiş bir kedi maskotun pilot bölümü (18.12.2026).
> Projenin kendi çizim motoru varsa kullanım kılavuzu onun README'sidir; burada yalnız yöntem var. Kitin motoru `cizgi-film-motoru` skill'idir; proje kendi motorunu kullanıyorsa o geçerlidir.

## Sıra (her adım ölçütüyle biter)
1. **Kütüphane önce:** hareket, dekor ve eşya ortak klasörde durur; film yalnız zamanlar ve çağırır. Yeni hareket önce
   kütüphaneye yazılır. Ölçüt: film dosyasında başka bölümde de kullanılacak çizim kodu yok.
2. **Olay kareleri tek dosyada:** görüntü ve ses aynı sayıları okur. Ölçüt: bir vuruşu kaydırmak tek satır.
3. **Kilit poz panosu** (12 karede bir) → kurgu ve okunurluk. **Hareket şeridi** (1–2 karede bir) → dönme, savurma, el
   değiştirme. İkisi farklı kusuru gösterir; yalnız kilit kareye bakmak yetmez.
4. **Ölçüm:** el–eşya teması, basan ayak, donuk ve siyah kare her karede ölçülür. Temiz ölçüm çizimi onaylamaz.
5. **Taze göz** panoyu ve öyküyü bilmeden okur; en çok 2 tur.

## Bu işte gerçekten çıkan kusurlar
| Görünen | Neden | Çözüm |
|---|---|---|
| Hareket yarıda kalıyor, avurt şişmiyor | Sonraki anahtar kare geçişi kesiyor | Geçiş süresi ≤ iki anahtar arası |
| El eşyadan bir kare kopuyor | El ve eşya ayrı eğriyle gidiyor | İkisi tek çapadan sürülür |
| Eşya dönerken eller yer değiştiriyor | Tutuş 90°'de bir karede takas oluyor | Tutuş noktası açıya göre kayarak geçer |
| Kol kesik boru gibi | Keskin dirsek, öne uzanan kol tam boy | Dirseğe yuvarlak kapak; el yaklaştıkça kemikler kısalır (en az 0,72) |
| Koşuda arka bacak lastik gibi uzuyor | Ayak gövdenin gerisine basıyor | Basma noktası gövdenin yarım adım önü |
| Yüze kalkan el kayboluyor | El başın arkasındaki katmanda | El ve gerekirse kol öne alınır |
| Espri nesnesi başka şeye benziyor (büyüteç → tava) | Gerçekçi ama kötü açı | Nesne en tanınan siluetiyle çizilir: cam yuvarlak ve dik, içinde büyümüş hâl |
| Büyüyen kırıntı peynir oldu | Süs dokusu başka nesneyi çağırıyor | Büyütülen şey aslıyla aynı siluet ve renk; doku yalnız o maddeninki |

## Baş çevirme
Katı resim döndürülmez; yüz parçaları ayrı ayrı kayar ve daralır. Live2D'de baş açısı X, Y, Z için standart aralık
−30…30'dur; X ve Y'de üçer anahtar şekil kurulur, dört köşe ikisinden üretilip elle düzeltilir
([parametreler](https://docs.live2d.com/en/cubism-editor-manual/standard-parameter-list/),
[XY eğitimi](https://docs.live2d.com/en/cubism-editor-tutorials/xy/), 18.12.2026'da okundu). Kodda karşılığı: iki sayı
(sağ-sol, yukarı-aşağı) ve yakın/uzak göz, burun, ağız için ayrı kayma payı. Önce göz, iki kare sonra baş döner.

## Bölümden Shorts çıkarmak
- Sahne tek kurulur, dikey ve yatay iki kamerayla çıkar; eylem orta şeritte kalır. Yatay ayrıca kare kare bakılır.
- Shorts'a çıkacak sahne kendi başlangıcı ve kendi sonuyla yazılır; bölümün finali bölümde kalır.
- Aynı karakter dizi olur, aynı durum + aynı sonuç şablon olur ([YouTube tekrarlı içerik kuralı](https://support.google.com/youtube/answer/1311392), 18.12.2026).
