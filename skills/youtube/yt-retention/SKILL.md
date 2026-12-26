---
name: yt-retention
description: "YouTube Studio'nun kitleyi elde tutma (audience retention) dışa aktarımını okur, izleyicinin gerçekten nerede gittiğini bulur ve neyin değişeceğini söyler. \"nerede kapatıyorlar\", \"tutma grafiği\", \"tutma oranı\", \"izleyici neden gidiyor\", \"izlenme süresi düşük\", \"tempoyu düzelt\" dendiğinde ya da tutma grafiği ya da CSV'si yapıştırıldığında kullan. English: read a retention export - \"why do people stop watching\", \"my retention is bad\", a pasted retention chart or CSV, \"fix my pacing\"."
---

# yt-retention

Tutma grafiği YouTube'un verdiği tek dürüst geri bildirimdir. Neredeyse kimse dışa aktarmaz.

```bash
python3 retention.py retention.csv --duration 600
python3 retention.py retention.csv --duration 600 --transcript transcript.srt
```

`--duration` videonun saniye cinsinden uzunluğudur: Studio dışa aktarımında konum yüzdedir, betik onu bu
sayıyla saniyeye çevirir. Konum yüzdeyken `--transcript` süresiz çalışmaz (betik hata verir, 2 ile çıkar).
Konum saniyeyse ve video 100 saniyeden kısaysa (Shorts) `--axis seconds` ekle.

Dosyayı almak: Studio -> bir video -> Analiz (Analytics) -> Etkileşim (Engagement) -> kitleyi elde
tutma grafiği -> indirme simgesi -> "Kitleyi elde tutma" ("Audience retention").

## Üç ayrı sorun

- **HOOK LEAK** (kanca kaçağı) - ilk 30 saniyede kaybedilen. %25'in altı sağlıklıdır. İlk düzeltilecek
  şey hep budur ve hep metnin ilk on beş saniyesidir, kurgu asla.
- **CLIFFS** (uçurumlar) - tek tek dik düşüşler. Uçurum bir andır: işaretsiz konu değişimi, sponsor
  okuması, uzun bir hazırlık. `--transcript` ile betik o anda ne söylendiğini yazdırır; raporu ilginç
  olmaktan çıkarıp iş yapılır hâle getiren budur.
- **SLIDE** (kayma) - orta boyunca süren sabit kan kaybı. Düz bir kayma tempo sorunudur. Çaresi
  yeniden yazmak değil, kesmektir.

İnsanı, engeli ya da ödemesi olmayan bir sahnedeki uçurum kesim sorunu değil, hikâye sorunudur:
`dopamin` §1'e ver.

## Geri vereceğin

En büyük tek kaçağı ve onun için tek değişikliği söyle. Beş maddelik liste değil. Gerisini yalnız
sorulursa ver. Kanca kaçağı sağlıklı ve kayma düzse videonun iyi, sorunun paket olduğunu söyle;
`/yt-package`'e yolla.

## Kapı

Bu skill hiçbir şey yayımlamaz. Skill yazar, yayımlayan kullanıcıdır. Her çıktı kullanıcının
kopyalayacağı bir blokla biter; her çalıştırmanın son satırı şu sorudur: **yayımlayalım mı,
değiştirelim mi?**
