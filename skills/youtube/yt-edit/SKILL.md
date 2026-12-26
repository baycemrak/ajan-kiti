---
name: yt-edit
description: "Ham kaydın transkriptinden kesim listesi (edit decision list) çıkarır - ölü boşluklar, dolgu sözleri ve yeniden alınan cümleler, zaman koduyla. \"boşlukları kes\", \"ölü boşluk\", \"kaydı sıkılaştır\", \"kesim listesi çıkar\", \"çok gevezelik ettim\" dendiğinde ya da görüntü transkript üzerinden kısaltılacaksa kullan. English: turn a raw recording's transcript into an edit decision list - \"edit this\", \"cut the dead space\", \"tighten this video\", \"I rambled\"."
---

# yt-edit

Zaman damgalı transkriptten kesim listesi. Betik kesimleri yazdırır; uygulamak sana kalır.

```bash
python3 deadair.py transcript.srt              # srt, vtt or whisper json
python3 deadair.py transcript.srt --floor 0.35 --json
```

Transkript yok mu? İste ya da önce üret: `whisper`, `faster-whisper` ya da liste dışı (unlisted)
yüklemede YouTube'un ürettiği altyazı izi, üçü de olur. Zamanlamayı tahmin etme.

## Ne bulur

- **DEAD** - tabandan (`--floor`) uzun boşluklar. ORTADAN kırpılır ki iki yanda da bir nefes kalsın.
  Konuşmaya yapışık kesmek, sıkılaştırılmış kaydı soluk soluğa duyurur.
- **FILLER** - yalnız "um", "so yeah", "basically" gibi dolgudan oluşan satırlar.
- **REPEAT** - baştan alınan cümle. Bir önceki satırla değil, gerçekten konuşma olan son satırla
  karşılaştırılır; çünkü çoğu yeniden alışta iki deneme arasında bir "um" vardır.

## Ne yapmaz

Medyaya dokunmaz. B-roll hakkında fikri yoktur. Raporda %40 kesim, KONUŞMANIN %40'ıdır; videoda uzun,
sessiz bir gösterim varsa bu sayı yanlıştır. Alttaki süreye güvenmeden önce raporu görüntüyle
karşılaştır.

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
