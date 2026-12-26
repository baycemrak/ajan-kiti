# Türkçe metinde yapay izler (Referans)

> Seslendirme metni, başlık, açıklama ve biyografi için son süzgeç. Fikir: content-skills `anti-ai-writing` (MIT); Türkçe örnekler bizim.
> Kural değil işarettir: cümle bu izle daha iyiyse kalır. Sıra: **doğru > açık > özgül > sesli > şık**.

## Beş hastalık: önce adını koy
| Hastalık | Yapay | İnsan |
|---|---|---|
| Belirsizlik | "Şirket zor günler yaşadı." | Kaynaktaki olay: kim, hangi gün, ne oldu |
| Önem şişirme | "Bu, tarihin akışını değiştiren bir dönüm noktasıydı." | Olayı söyle, önemini izleyici kursun |
| Kaçak iddia | "Denilebilir ki…", "bir bakıma" | İddia et ya da sil |
| Düz ritim | Her cümle 8–10 kelime, hepsi "-dı" ile bitiyor | Bir uzun, iki kısa; arada yüklemsiz cümle |
| Ödünç otorite | "Uzmanlara göre", "araştırmalar gösteriyor" | Kimin, nerede, ne bulduğu |

## Türkçede en sık görülen izler
- **"Sadece X değil, aynı zamanda Y"** ve **"Bu bir X değil, bir Y"**. Y somutsa ve metin onu ödüyorsa kalır; "mesele para değil, zihniyet" gibi boşsa silinir.
- **Üçleme refleksi:** "hızlı, güçlü ve etkileyici". Gerçekten üç şey yoksa bire indir.
- **Çeviri kokusu:** "günün sonunda", "bir adım geri atalım", "oyunun kurallarını değiştirdi", "… olduğu ortaya çıktı" (art arda), gereksiz "bir", gereksiz "o/onlar", "tarafından" ile edilgen.
- **Rapor dili:** "gerçekleştirildi", "söz konusu", "bağlamında", "önem arz ediyor", "-mekte/-makta". Karşılığı: yaptı, bu, için, önemli, -yor.
- **Boş giriş:** "Günümüzde…", "Hiç düşündünüz mü?", "Gelin birlikte bakalım", "İşte tam da bu noktada".
- **Boş kapanış:** "Belki de asıl soru şu:", "Kim bilir…", "Tarih bize gösteriyor ki…".
- **Süs mecazı:** yolculuk, mozaik, dokunmak, ilmek ilmek, buzdağının görünen kısmı. Nesneyi doğrudan söyle.
- **Aynı kişiye sıfat dolaştırma:** "Arnold → ünlü mühendis → deneyimli isim". Adını ya da "o"yu kullan.

## Say
`python3 ../betik/yapay_iz.py metin.md` bu listedeki kalıpları, üçlemeyi ve düz ritmi satır numarasıyla sayar (`--esik 3`: 100 kelimede 3'ten çok izde çıkış 1). İşarettir: her satıra bak, iyi olanı bırak. Sıfır iz iyi metin demek değildir; belirsizliği ve herkese uyan cümleyi betik göremez.

## Geçiş
1. İlk cümleyi sil, yeniden oku. Metin hâlâ duruyorsa o cümle boğaz temizlemeymiş.
2. Sayısı, adı ya da karşılaştırması olmayan her sıfatı sil. Yerine koyacak olgu kaynakta yoksa uydurma, sıfatsız bırak.
3. Sesli oku: art arda aynı uzunlukta ya da aynı ekle biten üç cümleyi kır. Nefes yetmiyorsa böl.
4. Bir arkadaşına anlatır gibi söyle; ağzından çıkan kelime metindekinden farklıysa ağızdakini yaz.
5. "Bunu başka on kanal da yazabilir miydi?" Evetse yalnız bu konuda olabilecek ayrıntıyı bul ve öne al.
6. Son cümle öğüt ya da özetse kes.

Fazla düzeltme de yapaydır: her cümleyi kısaltma, zorla argo ekleme, izleyicinin bildiği terimi kaldırma.
Soru cümlesi yasak değildir; olaydan doğmayan soru yasaktır (`dopamin` §1 E).
