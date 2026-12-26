# Harita stilleri

`duzHarita(tuval, {kamera, renk, yollar, yerler, stil: 'antika'})`. Çağrı aynı kalır, yalnız `stil` değişir; her stil zemini, kara dolgusunu, sınırı, kıyı efektini, rotayı, yer işaretini ve etiketi birlikte değiştirir. `stil` verilmezse eski yalın çizim (görünümün renkleri) aynen çıkar.
Dokuzunu yan yana görmek için: `node betik/render.mjs pano ornek/harita-stiller.html --an 1.9,3.9,5.9,7.9,9.9,11.9,13.9,15.9,17.9 --cikti pano.png`.

| Stil | Çizim dili | Ne zaman | Yakışan görünüm |
|---|---|---|---|
| `atlas` | komşusundan ayrı pastel ülkeler, kenar içi koyu bant, kıyıdan açılan üç mavi halka, kesik kırmızı rota | coğrafya dersi, çocuk, genel belgesel, "nerede bu ülke" | defter, mermer |
| `antika` | sepya mürekkep, kıyıda iki kademeli gravür taraması, noktalı sınır, lekeli ve katlanmış kâğıt, çift çerçeve | tarih, keşif, eski ticaret yolu, masal | bakir, mermer, matbaa |
| `gece` | koyu zemin, ışıyan kıyı ve sınır, parlayan yer noktası ve rota | uçuş, ağ, enerji, gece geçen öykü, müzik | gece-vapuru, neon-tabela, rontgen |
| `plan` | mavi kopya: beyaz ince çizgi, yakınlığa göre sıklaşan enlem-boylam ızgarası, taramalı vurgu, koordinatlı kutu etiket, kesik-noktalı oklu rota | mühendislik, altyapı, operasyon planı, "nasıl yapıldı" | laboratuvar, rontgen, karatahta |
| `el-cizimi` | titrek çift geçişli kalem, taramalı kara, mavi kalemle kıyı, karalama işaret, altı çizili yazı | gezi, kişisel öykü, çocuk, sıcak açıklayıcı | defter, matbaa |
| `kolaj` | kesilmiş kâğıt: düz doygun renk, beyaz pay, düşen gölge, eğik şerit etiket | çocuk, eğlence, komedi, kampanya | pazar, camgobegi |
| `yalin` | tek renk, yalnız kıyı çizgisi, sınır yok, ince rota | anlatımın ya da grafiğin arkasında duran harita | hepsi (aşağıda: görünüme bağlamak) |
| `haber` | gri dünya, doygun vurgu ve beyaz kenarı, kalın oklu rota, kutulu büyük harf etiket | son dakika, olay yeri, ekonomi, karşılaştırma | gazete, neon-tabela |
| `nokta` | kara eşit aralıklı noktalardan oluşur, vurgu noktaları büyüyerek renklenir, noktalı rota | teknoloji, veri, şirket ya da ürün kapsamı | rontgen, neon-tabela, laboratuvar |

## Seçenekler

- **Vurgu rengi:** `renk: {Turkey: [[1.2, 'vurgu']], Yemen: [[.4, 'vurgu2']]}` stilin kendi iki vurgusunu kullanır (`plan` ve `el-cizimi` tarar, `nokta` noktaları büyütür, `kolaj` parçayı yeniden keser). Renk ya da `'--ana'` gibi görünüm değişkeni de olur; stilsiz çizim `'vurgu'` adını tanımaz.
- **Üstüne yazmak:** `renkler: {deniz, kara, sinir, kiyi, iz, yer, yazi, yaziZemin, vurgu, vurgu2}`. Görünüme bağlamak için `stil: 'yalin', renkler: {deniz: '--zemin', kara: '--zemin', kiyi: '--yazi', iz: '--ana', yer: '--ana', yazi: '--yazi', yaziZemin: '--zemin'}`. `kara`'ya tek renk verilirse `atlas` ve `kolaj` da tek renge iner.
  Renk değiştirince yazı karşıtlığını sen ölç (`karsitlik(yazi, yaziZemin)` ≥ 4,5); hazır tablolar `betik/test_harita.mjs` ile sınanır.
- **`titreme: 12`** (yalnız `el-cizimi`): çizgi saniyede 12 kez yeniden çizilir (üç çizim döner). Varsayılan 0: çizgi sabittir, film titremez.
- Stil tablosu `kit/harita-stil.js` → `STILLER`; yeni stil oraya bir satırdır, test tabloyu kendiliğinden gezer.

## Sınırlar

- Veri 1:50m ülke sınırıdır: sokak, arazi, nehir, göl, şehir ışığı yok. `gece` yalnız senin verdiğin yerleri parlatır. Genişliği ~5°'nin altındaki görüşte kıyı köşeli görünür.
- Sınırlar bugünkü Natural Earth sınırlarıdır. `antika` eski görünür ama eski sınırı göstermez; tarihsel olayda yanlış bilgi olabilir, tartışmalı bölgeyi kontrol et.
- Tarama aralığı ve el çizimi sadeleştirmesi kameranın ortalama genişliğine göre bir kez kurulur ve haritaya çapalıdır (kayınca titremez). Bir film içinde genişlik 4 kattan çok değişirse tarama seyrelir ya da sıklaşır; öyle planı iki ayrı haritaya böl.
- Yazı canvas'tadır: `okunur` görmez. Etiket sağa sığmazsa sola geçer, ama birbirine yakın iki yerin etiketleri üst üste binebilir; panoda bak. Yatay biçimde yazı kadraja göre küçük kalır (ölçü kısa kenara bağlı).
- `el-cizimi` ortalama görüşte ~4 pikselden küçük adaları çizmez; `nokta` bir hücreden küçük adayı göstermez.
- Hız: stiller yazılım tuvaliyle çizilir. 1080×1920'de bölge görüşünde kare başına 10–100 ms (en ağırı `el-cizimi`), 200° dünya görüşünde `atlas`, `antika`, `el-cizimi` 0,4–0,5 sn.
- `kolaj` ve `atlas` renkleri ülkenin kendisine değil komşuluğa göre dağıtılır (komşular ayrı renk alır); belirli ülkeye belirli renk için `renk` kullan.
