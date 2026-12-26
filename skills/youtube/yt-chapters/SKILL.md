---
name: yt-chapters
description: "Transkriptten YouTube bölümlerini (chapters) yazar ve YouTube'un kendi kurallarına göre doğrular; liste gerçekten bölüm olarak görünsün diye. \"bölüm ekle\", \"zaman damgası\", \"bölümlere ayır\", \"bölüm başlıkları\" dendiğinde kullan. English: write YouTube chapters from a transcript - \"add chapters\", \"timestamps\", \"break this video into sections\"."
---

# yt-chapters

```bash
python3 chapters.py transcript.srt --target 8
```

## Kurallar (pazarlığı yok)

Bunlardan birini bozan liste sessizce bölüm olmaktan çıkar; blok açıklamada öylece durur, hiçbir işe
yaramaz:

- İlk satır **00:00** olmalı.
- **En az üç** bölüm olmalı.
- Her bölüm **en az 10 saniye** sürmeli.

Betik üçünü de denetler. Liste geçersizse bloğu basmaz, hangi kuralın bozulduğunu yazar ve 1 ile çıkar
(`--json` çıktısında `valid: false`); 2, okunamayan dosya ya da hatalı seçenektir.

## Her satırın adını yeniden yaz

`chapters.py` SINIRLARI iyi bulur: gerçekten verdiğin araları, öncesiyle sonrası arasında söz dağarcığı
ne kadar değişiyor diye puanlar. Verdiği başlıklar ise konu sözcükleridir, yani taslaktır.
"Thumbnails Titles Packaging" adlı bir bölüm yer tutucudur. Her başlığı o bölümün vaadi olarak,
kullanıcının sesiyle, üç-beş kelimeyle yeniden yaz.

Bölümler aynı zamanda bir tutma teşhisidir: beş kelimeyle adlandırılamayan bölüm ya iki bölümdür ya da
dolgudur.

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
