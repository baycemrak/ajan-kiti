---
name: nesne-filmi
description: Bir nesnenin başına gelen tek olayı 6–15 saniyelik, sesi de kodla yazılmış bir filme çevirir (three.js ya da canvas); kare denetimi ve MP4 çıkışı film-atolyesi motorundadır. "nesne filmi", "tek nesnelik film", "kısa 3B film", "ürün nesnesini canlandır", "ara plan üret", "kodla kısa film", object film, 3D loop dendiğinde kullan. Öykülü film ve çizgi film için yonetmen; uzun kurgu için hyperframes.
---

# Nesne filmi

Bir nesne, bir dönüşüm, bir son. Film bir HTML sayfasıdır; `film-atolyesi` skill'inin `betik/render.mjs`'i onu kare kare MP4'e çevirir (aşağıdaki yol bu klasöre göredir).
Paket kurulmaz: Node 22+, Chrome ve ffmpeg yeter. 3B için `three` paketinin klasörü gerekir (projede kuruluysa yeniden indirme).

## 1. Yönetmen kâğıdı (koddan önce, `film.md`)

| Satır | Yaz | Geçme şartı |
|---|---|---|
| Fikir | Nesneye ne olur, sonunda ne değişmiştir | Tek cümle; "döner ve parlar" değil, bir olay |
| İlk kare | 0. saniyede ne görünür | Sessiz ve durağan hâliyle soru sordurur |
| Hareket | An an: ne, hangi kuvvetle, neye direnerek | Her hareketin görünür bir sebebi ve ağırlığı var |
| Işık | Ana ışık nereden, olayla nasıl değişir | Nesne fondan ayrılır; ışık en az bir kez anlatır |
| Kamera | Başta, dönüşte ve sonda nerede | Tek niyet; dönüşte yer değiştirir |
| Ses | 3–6 ses, saniyesi ve malzemesi | Hepsi aynı odada; en az bir sessizlik |
| Son kare | Neyle kapanır | Başa dönüyorsa dikişsiz, dönmüyorsa kapanmış |

Üç ayrı fikir yaz, en şaşırtıcısını seç. Kullanıcı seçmek istiyorsa üçünü ilk cümleleriyle sun.

## 2. Kur

`ornek/kibrit-2b.html` ya da `ornek/topac-3b.html`'i yapı örneği olarak oku; konusunu ve görünüşünü alma. Sayfanın sözleşmesi:

- `window.FILM = {en, boy, fps, sure}` ve `window.ciz(t)`: `t` saniyesindeki kareyi baştan çizer.
- `window.hazir` (isteğe bağlı Promise): doku, model ya da yazı tipi yüklenince çözülür.
- `window.ses(ctx)` (isteğe bağlı): sesi `OfflineAudioContext` üzerine zamanlar.
- `/kit/kit.js`: eğri, yay, anahtar kare, tohumlu rastgele, el kamerası ve tek yankılı ses odası.
- `/kit/sahne3b.js`: three.js sahne takımı (cisimler, zemin, temas gölgesi, beş ışık kurulumu).

`ciz(t)` saf işlevdir: `Math.random`, `Date`, önceki kareden taşınan değer kullanılmaz. Hız gibi birikimli bir şey gerekiyorsa topaç örneğindeki gibi baştan tabloya toplanır.

### Ağırlık ve sahne takımı

Hareketin ağırlığı üç yerden gelir: hazırlık, varış biçimi, artçı. Hepsi `t`'nin saf işlevidir; tablo [`hareketler.md`](../film-atolyesi/references/hareketler.md)'de.

- `hamle(t, a, b, bas, sure, {hazirlik, artci})`: nesne önce ters yöne kurulur, hedefe gider, varınca sallanıp durur. Ağır nesnede hazırlık uzun ve artçı küçük, hafif nesnede tersi.
- `egri.firla` atılan, `egri.dus(k, sekme)` düşen ve seken, `egri.otur` yerine yerleşen nesne içindir: `anahtar(t, [[0, 3], [1, 0, k => egri.dus(k, 2)]])`.
- `sahne3b.js` işlevleri THREE'yi ilk parametre alır: `yuvarlakKutu`, `torna`, `boru`, `levha` geometri; `zemin` ve `temasGolgesi` mesh döndürür.
  Işık tek çağrıdır: `const isik = isikKur(T, sahne, 'uclu', odak)`; nesne yer değiştirirse `isik.odakla(yeniOdak)`. Kurulumlar: `uclu` (anahtar + dolgu + kenar), `tepe`, `yan` (sert), `siluet`, `studyo` (yumuşak).
  Yönetmen kâğıdındaki ışık satırına göre birini seç; parlama ve bulanıklık bindirme, ışık anlatmıyorsa kurulumu ya da kamerayı değiştir.
  "Gerçekçi yap" denirse [`gercekci-sahne.md`](../blender-3d/references/gercekci-sahne.md): 12 basamak, parlama ancak sondan bir önce.

## 3. Denetle, sonra bak

```
node ../film-atolyesi/betik/render.mjs kontrol film.html [--three …/node_modules/three]
node ../film-atolyesi/betik/render.mjs pano film.html --cikti pano.png
```

`kontrol` aynı anı iki sırada çizip karşılaştırır, duran filmi ve sessiz sesi yakalar. Panoyu açıp bak:
ilk kare tek başına ilgi çekiyor mu · nesne her karede okunuyor mu · olay panodan anlaşılıyor mu · son kare kapanıyor mu.
Hızlı anlarda pano yetmez; o aralığı videodan ardışık karelerle incele. En çok iki düzeltme turu, sonra kullanıcıya göster.

## 4. Render

```
node ../film-atolyesi/betik/render.mjs video film.html --cikti taslak.mp4 --olcek 0.5
node ../film-atolyesi/betik/render.mjs video film.html --cikti film.mp4 --olcek 2 --ornek 6
```

`--ornek` hareket bulanıklığıdır (kare başına alt kare sayısı; süre o kadar katlanır, uzun işi arka planda çalıştır). Çizgi film görünüşünde 1 kalır.
`--olcek 2` 1080p sayfayı 4K verir. Tuval ve three.js çizeri `devicePixelRatio` ile kurulur (örneklerdeki gibi); yoksa görüntü büyütülmüş olur.

## 5. Teslim

`python3 ../film-atolyesi/betik/teslim.py film.mp4` geçer; kullanıcı `oynatici.mjs` ile izleyip not bırakır.

Filmi, panoyu ve kâğıdı ver; ses −14 LUFS hedefiyle yazılır. Sesi duymadığını söyle: ölçü "güzel" demek değildir, kullanıcı dinler.
