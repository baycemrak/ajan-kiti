---
name: yt-viral
description: "Kullanıcının YouTube nişinde gerçekten neyin tuttuğunu bulur, her videoyu kendi kanalının medyanını kaç kat aştığına göre sıralar ve kalıbı adlandırır. \"nişimde ne tutuyor\", \"viral videoları bul\", \"bu video neden patladı\", \"rakip araştırması\", \"hangi biçim tutuyor\", \"biçim tablosu\", \"format radarı\" dendiğinde kullan. English: find what is working in the user's niche - \"what's working right now\", \"find viral videos in my niche\", \"why did this blow up\", competitor research, \"swipe file\", \"find a niche\"."
---

# yt-viral

Ham izlenme sayısı fikri değil, kanalın büyüklüğünü sıralar. Bu skill **her kanalın kendi medyanının
kaç katı** olduğuna göre sıralar; sorunun videoyla ilgili tek hâli budur.

```bash
python3 swipe.py collected.json --min 2.0
```

## Girdiyi toplamak

Kanal başına **en az dört video** gerekir, yoksa medyanın anlamı kalmaz; betik o kanalı atlar ve
atladığını söyler. Videoları kullanıcı nasıl isterse öyle topla: kanal adresine
`yt-dlp --flat-playlist -J` en hızlısıdır, herkese açık sayfa da olur, elle liste de olur. Betik `yt-dlp -J`
çıktısını olduğu gibi okur (`entries` içinde `title`, `view_count`, `uploader` ya da `channel`). Kanal kökünde
`entries` sekmelerdir (Videos, Shorts), videolar onların `entries`'indedir; betik iç içe açar. İzlenmesi `null` olan
kayıt 0 sayılmaz, atlanır ve kaç kayıt atlandığı yazılır. Metin izlenmede `12.345` binliktir, `1.5` ondalık kalır
(`1.500` de 1500 okunur; önemliyse sayıyı düz yaz). Elle listenin biçimi:

```json
[{"channel":"...","title":"...","views":412000,"url":"...","duration":613}]
```

**Oku, kazıma.** Yalnız herkese açık listeler; giriş yapılmış oturum asla, kullanıcının kendi hesap
bilgileri asla.

## Çıktıyı okumak

Sinyal kattır. Kalıp satırı BAŞLIK hakkında bir yargıdır; [21 kalıpla](../yt-script/hooks.json)
eşleştirilir. Videonun neden tuttuğuna dair bir iddia değildir; sunarken bunu söyle.

Geri vereceğin: katlarıyla ilk beş, her birinin kullandığı kalıp ve ortak olan TEK yapısal şey. Sonra
daha zor satır: kullanıcı bunlardan hangisini bu hafta, kendi sesiyle, elindekiyle gerçekten yapabilir.

**Yinelenen konu tek videodan güçlüdür.** Aykırı videoları konuya göre öbekle: "15 aykırı videonun 4'ü aynı konu" ancak bu dördü
**farklı kanallardan** geldiyse kalıptır. Kata ek olarak ham izlenmeyi de yaz; küçük kanalın 19 katı birkaç on bin izlenme olabilir.
Seçilen konunun denenmesi: `ig-audit` → `references/deneme-kurgulari.md`.

## Biçim tablosu: konu değil, anlatış

"Ne anlatalım" değil "nasıl anlatalım" sorusunda, aynı listeye iki etiket eklenir ve içerik × görünüş tablosu çıkar:

```bash
python3 bicim.py etiketli.json
```

1. **Topla.** Nişten 8–10 kanal, kanal başına 20 dolayında video; komşu nişten 2–3 kanal `"grup": "komsu"`. İki haftadan
   yeni videoyu alma, izlenmesi daha oturmamıştır. Aynı kanalın videoları yakın dönemden olsun: eski video daha çok birikir.
2. **Etiketle.** `icerik` videonun ne yaptığıdır (neden/nasıl açıklama, tek olay hikâyesi, liste, iddia sınama, gelecek
   senaryosu…), `gorsel` ekranda ne göründüğü (konuşan kişi, arşiv + anlatım, 3B canlandırma, çizgi film…). Görünüşü
   başlıktan ya da kapaktan tahmin etme, videonun kendi karelerine bak: `https://i.ytimg.com/vi/<id>/1.jpg`, `2.jpg`, `3.jpg`.
   Listeyi kısa tut; her videoya bir etiket.
3. **Oku.** Kalın hücre rastlantıdan ayrılıyor, `?` yalnız ipucu. Betik üç liste verir: açık boşluk, komşudan ödünç,
   kalabalık. Liste boşsa cevap da budur: "bu örnekte biçim fark yaratmıyor" de, boşluk uydurma.

Sınırları söyleyerek sun: kanalların çoğu tek görünüşle çalışır ve o görünüş hakkında bilgi vermez (betik adlarını yazar);
boş hücre denenip bırakılmış olabilir; fark biçimden değil konudan gelebilir. Tutan biçimin yapısı alınır, video kopyalanmaz.

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
