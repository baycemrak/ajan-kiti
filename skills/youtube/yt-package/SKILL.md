---
name: yt-package
description: "YouTube videosunun başlığını ve kapak yazısını tek bir çift olarak yazar ve denetler; yayından önce kesilmeye, tekrara ve belirsizliğe bakar. \"başlık öner\", \"başlık fikirleri\", \"videonun adı ne olsun\", \"kapak yazısı\", \"tıklama oranım düşük\", \"başlığı değiştir\", \"paket hazırla\" dendiğinde ya da yayındaki bir video yeniden adlandırılacak, yeniden paketlenecekse kullan. English: write and lint title and thumbnail as one pairing - \"title ideas\", \"what should I call this\", \"thumbnail text\", \"my CTR is bad\", packaging, rename or repackage an existing video."
---

# yt-package

Başlık ve kapak TEK birimdir. Çoğu paketin tutmamasının nedeni ikisini ayrı yazmaktır: kapak başlığı
tekrarlar, tıklanacak yüzeyin yarısı aynı şeyi iki kez söyler.

```bash
python3 title.py --title "..." --thumb "AI RAN IT"
python3 title.py titles.txt            # one per line, ranked
```

## Yazmadan önce

1. Kanalın ses notlarını oku (proje uyarlaması; bir projede birden çok kanal olabilir, o yüzden
   ortak bir ses dosyası yok): projenin kanal başına ses ya da kimlik belgesi varsa onun anlatıcı ve
   kurallar bölümleri. Hiçbiri uymuyorsa kullanıcıya sor. `~/.claude/youtube/voice.md` dosyasını
   OLUŞTURMA. Projenin `CLAUDE.md`'sindeki kurallar (kaynaklar, AI beyanı, onaysız yayın yok) bu
   skill'den önce gelir.
2. Sayı, sonuç ya da kaynak uydurma. Bir rakam cümleyi güçlendirecekse ve elinde yoksa iste ya da
   cümleyi onsuz yaz.

## Betiğin dayattığı kurallar ve nedenleri

- **60 karakter** masaüstü aramanın kestiği yerdir, **40** mobil ana akışın. İkisi de raporlanır,
  çünkü farklı bozulurlar: masaüstü kesimi kuyruğu götürür, mobil kesim özneyi götürebilir.
- **Kapak başlığı tekrarlamaz.** Farklı kelimeler, aynı vaat.
- **Kapakta en çok üç kelime.** Akış boyunda dördüncü kelime gri bir lekedir.
- **Bir sayı, bir ad ya da bir tarih** elindeki bütün sıfatlardan iyidir.
- **Tamamı büyük harfli iki kelime tavandır;** fazlası başlığı spam gibi okutur.

## Çift doğru olmalı (proje kuralı; reddedilen bir paketten sonra eklendi)

Başlığı ve kapağı birlikte, tek cümle gibi, bir yabancının okuyacağı gibi oku:
- **Aynı özne.** Resimdeki nesne başlığın sözünü ettiği nesnedir. Başka bir oyuncağın yanında "bu bebek" yazmak, iki yarısı ayrı ayrı doğru olsa da yanlış bir iddiadır.
- **Vaat erken ödenir.** Metnin ilk 30 saniyesinde vaadi ödeyen cümleyi alıntıla. Öyle bir cümle yoksa paketi ya da açılışı değiştir.
- **Kanalın amacını taşır.** Kanal amacını projenin `CLAUDE.md`'sinden oku. Çift, videonun üstüne kurulduğu tek şaşırtıcı olguyu, şakayı ya da görüntüyü göstermeli; ama can alıcı cümleyi ya da cevabı vermeden. O anı zaman koduyla söyleyemiyorsan video paketlenmeye hazır değildir.
- **Stok kanıt değildir.** Stok fotoğraf ya da AI görseli gerçek kişinin, nesnenin ya da olayın yerine geçmez.

## On yaz, üç göster

On başlık üret, hepsini `title.py`'den geçir, kullanıcıya ilk üçünü puanlarıyla ve her birindeki belirli
sorunla göster. Puan denetimi sıralar, çekiciliği değil; bunu söyle. Kazanan için kapak brifini yaz:
ifade, kadraj, üç kelime ve akış boyunda kontrastı tutmak için fonun ne yapması gerektiği. Uzun videoda
YouTube'un "Test ve karşılaştır"ı ("Test & compare") için en az iki farklı kapak brifi ver.

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
