---
name: yt-script
description: "Ham fikirden YouTube video senaryosu yazar - 21 kalıba göre puanlanmış açılış (hook) seçenekleri; sonra tutma vuruşları işaretli, konuşulacak tam metin. \"YouTube senaryosu yaz\", \"video metni\", \"açılış cümlesi\", \"ne diyeyim\", \"bir sonraki videomu yaz\", \"ilk 15 saniye\" dendiğinde ya da kullanıcı kayda girmek üzereyken ilk on beş saniyesi yoksa kullan. English: write a YouTube video script with hook options - \"video script\", \"a hook\", \"opening line\", \"what should I say\", \"write my next video\"."
---

# yt-script

Tek fikirden, sonuna kadar izlenen bir senaryo.

Bu klasörde bir betik (`hookscore.py`) ve onun okuduğu 21 kalıplık `hooks.json` var; betik gerçekten çalışır. Kullan. Kancayı gözle tartma.

```bash
python3 hookscore.py hooks.txt              # rank your hook options
python3 hookscore.py --hook "one line"      # score a single one
```

## Yazmadan önce

1. Kanalın ses notlarını oku (proje uyarlaması; bir projede birden çok kanal olabilir, o yüzden
   ortak bir ses dosyası yok): projenin kanal başına ses ya da kimlik belgesi varsa onun anlatıcı ve
   kurallar bölümleri. Hiçbiri uymuyorsa kullanıcıya sor. `~/.claude/youtube/voice.md` dosyasını
   OLUŞTURMA. Projenin `CLAUDE.md`'sindeki kurallar (kaynaklar, AI beyanı, onaysız yayın yok) bu
   skill'den önce gelir.
2. Sayı, sonuç ya da kaynak uydurma. Bir rakam cümleyi güçlendirecekse ve elinde yoksa iste ya da
   cümleyi onsuz yaz.

**Türkçe metin:** `hookscore.py` İngilizce kalıpları puanlar; Türkçe kancada puan kanıt değildir. Kancayı
`dopamin` → `references/kanca-ve-bakis.md` §3 ile teşhis et, bakış açısını §1 ile seç.

## Biçim

**İşin tamamı ilk 15 saniyedir.** Üç şey yapar, yapmazsa video su kaçırır: başlığın vaat ettiği
tıklamayı doğrular, izleyicinin kapatamayacağı bir soru açar ve ödemenin var olduğunu kanıtlar.

1. **Kanca.** [21 kalıba](hooks.json) göre BEŞ tane yaz, `hookscore.py`'den geçir, ilk ikisini tut
   ve kullanıcıya ikisini de puanlarıyla göster. Tek kanca teslim etme.
2. **Dönüş** (0:15-0:45). Videonun ne yapacağını tek cümleyle söyle ve yapmaya başla. Kanal tanıtımı
   yok, "başlamadan önce" yok, abone çağrısı yok. 0:30 uçurumunun en yaygın tek nedeni bunlardır.
3. **Gövde.** Vuruş başına tek fikir. Her vuruşa yalnız ne söylendiğini değil, EKRANDA ne olduğunu da
   yaz; bakacak bir şeyi olmayan konuşan kafa podcast'tir.
4. **Ödeme.** Kancanın vaat ettiğini açıkça ver ve verdiğini söyle: "istem bu, açıklamada duruyor".
5. **Kapanış.** Tek istek. Üç değil.

## Geri vereceğin

- en iyi iki kanca, puan panolarıyla
- vuruş vuruş senaryo; her vuruşta `[ON SCREEN: ...]`
- dakikada 150 kelimeden süre tahmini
- kazanan kancanın hangi kalıbı kullandığını ve bu fikre neden uyduğunu söyleyen tek satır

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
