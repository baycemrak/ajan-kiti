---
name: yt-shorts
description: "Uzun videonun içinde saklı Shorts'ları bulur ve yazar; transkriptten kendi başına ayakta duran anları seçer. \"Shorts çıkar\", \"bu videodan kısa kes\", \"hangi anı keselim\", \"Short'tan uzun videoya köprü\" dendiğinde kullan. English: find the Shorts hiding inside a long video - \"cut this into shorts\", \"clip this\", \"repurpose this video\", \"what should I clip\"."
---

# yt-shorts

Uzun videodan kesilen Short, en iyi anın klibi değildir. **Çevresindeki video olmadan ayakta kalan**
andır; bu çok daha küçük bir kümedir.

## Seçmek

Transkripti oku ve şu üçünün birden doğru olduğu 20-55 saniyelik aralıkları bul:

1. Tamamlanmış bir düşünceyle açılır. İlk cümle önceki dakikaya muhtaçsa Short değildir.
2. İçinde bir dönüş vardır: bir iddia, sonra onu karmaşıklaştıran ya da kanıtlayan bir şey.
3. Sönerek değil, bir cümleyle biter.

Adayları sırala; kullanıcıya ilk beşini zaman kodu ve ilk cümlesiyle göster ki bütün transkripti
okumadan birini eleyebilsin.

## Her birini yazmak

- **YENİ bir ilk cümle.** Uzun videonun cümlesi bu izleyicide olmayan bir bağlamı varsayar. Yerine
  geçecek cümleyi yaz. İngilizce: `../yt-script/hookscore.py`'den geçir. Türkçe: o betik yalnız
  İngilizce kalıpları tanır; onun yerine, varsa, projenin kural defterini kullan.
- **İlk iki saniye için ekran yazısı;** söylenen cümleden farklı kelimelerle.
- **Döngü noktası:** son cümle neyi kurar ki ilk cümle onu yanıtlasın.
- **Bir kapak** (`kapak.jpg`, 9:16) ve aynı konudaki, **işaret ettiği uzun video.** Sözlü "abone ol / paylaş" yok.
- Dikey kadraj notu: 16:9 kareden ne kırpılıyor ve bu önemli mi.

## Uzun videoya köprü

Short, uzun videonun yanıtladığı sorunun ilk yarısıdır; özeti değil. Aynı konuda uzun video varsa
`references/uzun-videoya-kopru.md`'yi oku (YouTube Yardım'a göre hangi yüzeyler gerçekten var, hangileri
tıklanıyor) ve oradaki `KÖPRÜ` bloğunu çıktıya ekle. Yoksa bunu söyle ve eksik olan uzun videonun adını
koy.

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
