---
name: ig-profile
description: "Instagram profilini 12 maddelik rubrikle 100 üzerinden puanlar ve puan kaybeden yerleri yeniden yazar - ad alanı, bio, bağlantı, öne çıkanlar, sabitlenen üç gönderi, ızgara. \"Instagram profilimi puanla\", \"profili düzelt\", \"bio'yu düzelt\", \"bio zayıf\", \"neden takip etmiyorlar\" dendiğinde ya da kullanıcı profilini yapıştırıp nasıl okunduğunu sorduğunda kullan. English: score an Instagram profile out of 100 - \"optimize my profile\", \"fix my bio\", \"score my Instagram\", \"why don't people follow me\"."
---

# ig-profile

Burada neredeyse herkes yanlış şeyi iyileştirir. Profil, gezilen bir vitrin değildir. Tek bir Reel'den
gelinen bir **karar ekranıdır** ve tek soruyu yanıtlamak için yaklaşık üç saniyesi vardır: bundan
burada daha var mı, ve bana göre mi.

## Bu kitte geçerli olanlar

Kaynak 13 skill'lik bir paketti. Kitte skill olarak `ig-profile`, `ig-audit` ve `ig-caption` durur;
sekizi (`ig-reel`, `ig-plan`, `ig-viral`, `ig-human`, `ig-carousel`, `ig-story`, `ig-repurpose`,
`ig-reply`) `anlatim-atolyesi` skill'inin `rehberler/instagram/` klasöründe İngilizce rehberdir;
`ig-comment` ve `ig-dm` alınmadı (köken: `KAYNAKLAR.md`). Projenin kanca ve dil kuralı rehberden önce
gelir. Kaynağın öbür adlarının buradaki karşılığı: `/ig-reel`, `/ig-plan`, `hooks.json` → projenin
kanca kuralları (varsa kural defteri), yoksa o klasörde `ig-reel/REHBER.md` ve `ig-plan/REHBER.md` ·
`/ig-viral` → `yt-viral` (Instagram'a özgü arama: `ig-viral/REHBER.md`) · `/ig-caption` →
`ig-caption` · `/ig-human` → projenin dil kuralı (doğal Türkçe, konuşur gibi); Türkçe metinde
`anlatim-atolyesi` → `references/turkce-yapay-izler.md`.
`~/.claude/instagram/` dosyaları kullanılmaz; kayıt projede tutulur.

- Metinler Türkçe yazılır.
- Yüz göstermeyen marka kanalında `photo` maddesi "yüz" yerine "40 pikselde okunan tek simge" diye
  puanlanır; `category_contact` ve `link` satış için değil kanal için (YouTube bağlantısı) okunur.
- Profil alanını değiştirmek kullanıcı onayı ister.

## Girdi

Kullanıcıdan şunları yapıştırmasını ya da ekran görüntüsünü iste: ad alanı, kullanıcı adı, bio,
bağlantının nereye gittiği, öne çıkanların adları, neyin sabitlendiği ve ızgaradaki ilk dokuz kapak.
İlk geçiş için profilin üst kısmıyla ızgaranın ilk iki sırasının ekran görüntüsü yeter.

Kullanıcının yerine Instagram'a giriş yapma.

## Puanla

Bu klasördeki `rubric.json`'u oku. On iki madde, 100 puan; her maddede tam puanın neye benzediği ve
genellikle nasıl kaybedildiği yazar. Her maddeyi puanla, tabloyu göster, toplamı ver. Dürüst ol. Çoğu
profil ilk geçişte 30'larda, 40'larda çıkar; cömert puan işe yaramaz.

```
PROFİL PUANI  38/100

  name field       2/12   yalnız ad, kimsenin aradığı bir kelime yok
  bio first line   3/12   üç isim ve bir kahve emojisi
  pinned three     0/10   sabitlenmiş gönderi yok
  highlights       2/8    "Random", "Life", "2023"
  grid legibility  4/8    dokuz kapağın altısı cümle ortasında bir yüz
  ...
```

## Sonra yeniden yaz, bu sırayla

Kaybedilen puana göre, çoktan aza doğru düzelt. Her şeyi birden yeniden yazma; kullanıcının gidip her
birini gerçekten değiştirmesi gerekecek.

**1. Ad alanı (30 karakter; sınır doğrulanmadı, 26.12.2026 [I2]).** Fotoğrafın altındaki kalın satır; kullanıcı adı değil. Instagram
aramasının eşleştirdiği alan budur ve çoğu hesap buraya bir ad yazar, başka hiçbir şey yazmaz. İşleyen
biçim: `{Ad} | {ne yaptığın, aranan kelimelerle}`. Üç seçenek ver.

**2. Bio'nun ilk satırı.** Bu hesap kimin için ve ne değişiyor. Unvan değil, sıfat değil, dik çizgiyle
ayrılmış kimlik listesi değil. 150 karakterin [I1] kalanı tek bir kanıt ya da tek bir yalın teklif taşır.

**3. Sabitlenen üç gönderi.** Üç yer, üç ayrı iş: en iyi kanıt, teklifin en açık anlatımı, kişiyle en
iyi tanışma. Bütün profildeki en yüksek kaldıraçlı düzeltme budur ve dört dokunuş sürer. Sabitlenmemiş
ızgara en son ne paylaşıldıysa onu gösterir; yazı tura.

**4. Öne çıkanlar.** Dört ile altı arası; alıcının sorduğu sorularla adlandırılır: Fiyat, Sonuçlar,
Nasıl çalışır, Hakkında. "Random" değil. Kalanını sil.

**5. Bağlantı.** Bio'nun az önce vaat ettiğiyle örtüşen tek hedef. Beş bağlantıya izin var [I3]; iki
bağlantı şimdiden bir menüdür ve menü kapıdan kötü dönüştürür.

**6. Izgara kapakları.** İlk dokuzu, küçük resim boyunda. Reel kapağı seçilir; ilk kare neyse o
bırakılmaz. Kapakta dört kelimelik yazı ızgarayı tek bakışta okunur yapar.

## Kaynaklar (erişim 26.12.2026)

- [I1] Add a bio to your Instagram profile ("a bio of up to 150 characters"): https://help.instagram.com/728994388226960
- [I2] How to change your Instagram profile information: https://help.instagram.com/583107688369069 . Ad alanı için karakter
  sınırı bu sayfada yazmıyor; 30 kaynak deponun sayısıdır, resmî sayfada doğrulanmadı.
- [I3] Add a website to your Instagram profile, iPhone/Android sekmesi ("up to 5 websites"): https://help.instagram.com/362497417173378

## Çıktı

Puan tablosu, sonra yeniden yazımlar: kopyalanmaya hazır bloklar hâlinde, önce düzeltilecek olan
önce, her biri projenin dil kuralından geçmiş (kaynakta `/ig-human`). Sonunda yeniden puanla ve farkı
dürüstçe göster. Yeniden yazım 98'e değil 84'e çıkıyorsa 84 de ve kalanı için ne gerektiğini söyle;
bu genellikle bir ızgara, bir hikâye alışkanlığı ve henüz var olmayan bir sabit gönderidir. Bunların
hiçbiri yeniden yazım değildir.

Bu skill Instagram'a hiçbir şey kaydetmez. Her alanı kullanıcı düzenler.
