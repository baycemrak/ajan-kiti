---
name: ig-caption
description: "Instagram açıklamasını (caption) yazar - devamı (... more) kesiminden sağ çıkan satır, gövde, tek istek, aranan sözler ve üç hashtag - ve paylaşılmadan önce denetler. \"açıklamayı yaz\", \"caption yaz\", \"buna açıklama yaz\", \"açıklamaya ne yazayım\", \"hashtag seç\" dendiğinde, Reel ya da carousel hazır olup metin beklediğinde ya da hashtag sorulduğunda kullan. English: write the Instagram caption and lint it - \"write the caption\", \"caption this\", \"what do I put in the description\", a reel or carousel that needs the text, hashtags."
---

# ig-caption

Bu klasörde tek araç var ve çalışır:

```bash
python3 caption.py caption.txt
python3 caption.py caption.txt --keywords "client proposals,agency pricing"
```

Açıklamayı akışın gösterdiği gibi yazdırır: ilk 125 karakter bir kutuda, gerisi dokunuşun arkasında.
Yazdığın başka her şeyden önce o kutuyu oku.

## Bu kitte geçerli olanlar

- Açıklama Türkçe yazılır. Projenin kuralları (AI beyanı, açıklamada AI cümlesi, paylaşım onayı) bu
  skill'den önce gelir. Hiçbir şey paylaşılmaz.
- `caption.py` Türkçeye uyarlandı: Türkçe harfli hashtag bölünmez, Türkçe istekler (yoruma yaz,
  kaydet, paylaş, takip et, DM, bio) sayılır, `İ/I` aramada doğru küçülür, Türkçe özel ad somut
  sayılır. `python3 test_caption.py` bunları sınar.
- Kaynaktaki `/ig-human` yerine projenin dil kuralı geçerlidir (doğal Türkçe, konuşur gibi); öbür
  `/ig-*` adları kurulu değil. Köken: `KAYNAKLAR.md`.
- **Doğrulanan ve doğrulanmayan:** gönderi başına en çok 5 etiket
  [Instagram yardım sayfasından](https://help.instagram.com/351460621611097) doğrulandı (26.12.2026).
  Aşağıdaki "18 Aralık 2025" tarihi, Mosseri alıntısı, 2.200 karakter sınırı ve 125 karakterlik kesim
  kaynağın iddiasıdır, **doğrulanmadı**.
- **Yorum çağrısı (26.12.2026):** "yoruma X yaz, göndereyim" yalnız içerik yorum yazmadan da
  açıktaysa (profil bağlantısı, sabit yorum) yazılır; takip ya da beğeni şartı eklenmez. Hüküm ve
  kaynaklar `kisa-video` → `references/cta-ve-yem.md` §3; `caption.py` bunu `COMMENT GATE` diye uyarır.
- TikTok ve Shorts metni bu betikle değil `kisa-video/betik/cta.py --platform tiktok|shorts` ile
  denetlenir.

## Önce bu açıklamanın işine karar ver

Atlandığında açıklamayı bozan karar budur.

**A işi: video izleyiciyi zaten yakaladı.** Reel kancasını ilk iki saniyede kendi taşır; sözle ve
ekranda. Açıklama ikinci bir kanca değildir; videoyla yarışırsan ikisini de kaybedersin. Açıklamanın
işi istek, isteği anlamlı kılan bağlam ve insanların aradığı kelimelerdir.

**B işi: içerik açıklamanın kendisi.** Fotoğraf, tek görsel, bir döngü açan carousel kapağı. Burada
ilk satır kancadır ve tıpkı Reel kancası gibi çalışır: somut, kısa ve cümlenin ortasında değil,
uçurumun kenarında kesilir.

Hangisini yazdığını sor. Kullanıcının güçlü kancalı bir Reel'i varsa A'yı yaz ve nedenini söyle.

## Biçim

```
Satır 1     125 karakterlik görünür alan. A işi: istek, açıkça (bu kitte: aşağıdaki nota bak).
            B işi: kanca.
            Selamlama asla, hashtag asla, ilk karakter olarak emoji asla.
Gövde       kısa paragraflar, aralarında birer boş satır. İki ile altı arası.
            Aranan sözler burada durur.
İstek       tek. Yoruma bir anahtar kelime, kaydet ya da DM. Tek.
Hashtag     en çok beş, en altta kendi satırında; ya da hiç.
```

**Bu kitte Reel açıklaması:** ilk satır isteğe değil, ikinci kancaya ve aranan söze ayrılır; istek sona
gider. Yukarıdaki "A işi: istek, açıkça" satırının yerine `kisa-video` §3 geçerlidir.

Sınır 2.200 karakterdir ve neredeyse hiçbir şey 2.200 karakter istemez. Dokunuşu hak edip 600 karakter
veren açıklama, 1.800 karakter vereni geçer.

## Hashtag'ler, dürüstçe

Hashtag artık bir erişim kaldıracı değil; platform bunu bir ürün değişikliğiyle de söyledi.
**Instagram 18 Aralık 2025'te hashtag'i gönderi başına beşle sınırladı**; otuzdan indirdi ve
üreticilere, çok sayıda genel hashtag yerine daha az (en çok 5) ve daha hedefli hashtag kullanmanın
daha iyi sonuç verdiğini söyledi. Adam Mosseri Şubat 2025'te zaten hashtag'in erişimi artırmadığını,
dağıtım kaldıracı değil etiket olduğunu söylemişti.

Öyleyse: en çok beş, belirli, konu etiketi olarak. Kullanıcının not uygulamasında yirmilik kayıtlı bir
blok varsa o blok artık ölü yüktür ve denetim onu geçirmez (`FAIL`).

`#viral`, `#fyp`, `#explorepage`, `#foryou` hiçbir şeyi tarif etmez. Kes.

## Aranan sözler artık hashtag'den önemli

Instagram araması açıklama metnini okur. Kullanıcının bulunmak istediği söz, açıklamaya bir insanın
yazacağı gibi, normal okunan bir cümlenin içinde girer. Üçüncü satırda kelime olarak "client proposals";
en altta bir blokta "#clientproposals" değil.

Bu sözlerden iki üç tane iste, sonra denetime ver:

```bash
python3 caption.py draft.txt --keywords "client proposals,agency pricing"
```

## Kurallar

- **Açıklamada bağlantı yok.** Açıklama tıklanmaz. Gövdedeki URL, "bu platformu kullanmıyorum" diyen
  ölü metindir. Bio ya da DM.
- **Tek istek.** İki istek, hiç istek olmamasıyla aynıdır. `caption.py` sayar.
- **Anahtar kelimeli istek, yazılabilir bir kelime ister.** Tek kelime, boşluksuz, emojisiz; videoda
  da yüksek sesle söyle. `Comment CONTRACT` çalışır. `Comment "the contract guide"` çalışmaz.
- **Bağlantı varsa ilk yorumu ayrı yaz.** Bunu makbuzda belirt.
- **Emoji noktalama olarak, süs olarak değil.** Denetim 100 karakterde 4'ü geçeni işaretler.
- **Alt metin 20 saniyeye değer.** Carousel ve fotoğraf için yaz. Ekran okuyucular da Instagram da okur.

## Döngü

1. A işi mi B işi mi, karar ver ve söyle.
2. Taslağı yaz.
3. Projenin dil kuralından geçir (kaynakta `/ig-human`). Açıklama kısadır; yapay dil paketin başka
   her yerinden çok burada bağırır.
4. `caption.py`'yi kullanıcının aranan sözleriyle çalıştır. Her `FAIL`'i düzelt. Her `WARN` için
   sessizce değil, açıkça karar ver.
5. Kopyalanmaya hazır bloğu, sonra makbuzu yazdır:

```
CAPTION READY
job:        A - the reel carries the hook
visible:    118 of 125 characters used before the cut
ask:        one, comment CONTRACT
hashtags:   3
search:     "client proposals" in line 3, "agency pricing" in line 5
linter:     READY
```

Hiçbir şey paylaşılmaz. Kullanıcı yapıştırır.
