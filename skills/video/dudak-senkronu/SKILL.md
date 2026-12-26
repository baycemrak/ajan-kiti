---
name: dudak-senkronu
description: "Türkçe konuşmayı kurulumsuz ağız şekli çizelgesine çevirir ve çizelgeyi sınar: harf → ses → ağız şekli (viseme) doğrudan kodla; zamanlama kelime ya da karakter zamanlı JSON'dan, yalnız wav'dan ya da toplam süreden. 9, 7 ya da 4 çizimli Türkçe set ve Rhubarb A–H, X adları; sayı ve kısaltma okunuşu, en kısa tutma, düşmeyen p/b/m kapanışı; sessizlikte açık ağız, kaçan kapanış, donuk ağız ve kayma denetimi. \"Dudak senkronu\", \"ağız hareketi\", \"lip sync\", \"viseme\", \"karakter konuşsun\", \"ağız sese uymuyor\", \"Rhubarb kurulu değil\" dendiğinde kullan. Kullanma: okunuşu yazımından ayrılan dil (İngilizce), şarkı vokali, gerçek yüz videosuna dudak uydurma, ağız çizimlerini üretmek (yonetmen), sesi kaydetmek (voicestudio)."
---

# Dudak senkronu (Türkçe, kurulumsuz)

Türkçe yazıldığı gibi okunur; ses tanıma gerekmez, harften ağız şekline kodla gidilir. Tek dosya:
`betik/dudak.py` (yalnız Python standart kütüphanesi). Ağız çizimlerinin kendisi, yüz katmanları ve
oyunculuk `yonetmen` → `references/cizgi-film-mekanigi.md` §3'tedir; burası yalnız **hangi karede hangi ağız**.

## Akış (her adımın kanıtı yazılı)

1. **Ses kilitlenir.** Çizelge kilitli kayıttan çıkar; ses çizelgeye uydurulmaz. Müzikli miks değil, kuru
   konuşma kullanılır (eşik müziği konuşma sayar).
2. **Zamanlama kaynağı seçilir** (yukarıdaki varsa aşağıdakine inilmez):

   | Elde ne var | Komut | Doğruluk |
   | --- | --- | --- |
   | Karakter zamanlı JSON (TTS hizası) | `cevir --zaman z.json` | Harf sınırı kayıttan |
   | Kelime zamanlı JSON (ASR, whisper) | `cevir --zaman z.json --wav s.wav` | Kelimenin hangi ses adasında olduğu ASR'den; ada başı, sonu, duraklama ve kuyruk kayıttan; ada içi sınır ASR ipucuyla tahmin |
   | Metin + wav | `cevir --metin-dosya m.txt --wav s.wav` | Duraklamalar kayıttan, ada içi heceye orantılı tahmin |
   | Metin + süre | `cevir --metin "…" --sure 3.2` | Tümü tahmin; yalnız animatik ve ses gelmeden önceki prova |

   Kelime zamanlı JSON yoksa whisper.cpp üretir (16 kHz mono wav ister):
   `whisper-cli -m ~/.cache/whisper-cpp/ggml-medium.bin -l tr -ojf -sow -ml 1 -of zaman -f ses.wav` → `zaman.json`.
   Model dosyası whisper-cli ile gelmez, bir kez kendin indirirsin (`ggml-medium.bin`, 1,5 GiB): whisper.cpp deposundaki
   `models/download-ggml-model.sh medium` ya da aynı dosyanın durduğu https://huggingface.co/ggerganov/whisper.cpp ; `-m` indirdiğin yolu gösterir.
   Whisper kelimenin bitişini sonraki kelimenin başına kadar uzatır; gerçek seste kelimeyi duraklamanın içine
   yazdığı, bir kelimeye 0 ms verdiği de görüldü. Bu yüzden `--wav` birlikte verilir: ses adaları (gerçekten ses
   olan aralıklar) esas alınır, kelime değdiği adaya (sese değmiyorsa en yakınına) yazılır, ada kelimelerine
   baştan sona paylaştırılır, gerisi IDLE olur. `UYARI KELIME` sese değmeyen kelimeyi, `UYARI ADA` kelimesiz
   kalan sesi (nefes, gürültü, eksik metin) sayar; ikisinde de o saniyeyi karede kontrol et. `--wav` yoksa
   `UYARI WHISPER … --wav ekle` çıkar. Whisper'ın yazdığı metni kayıtla karşılaştır (sayıyı rakamla yazar, sorun değil).

3. **Çizelge üretilir:** `python3 betik/dudak.py cevir … --fps 24 -o agiz.json` (fps = rig'in kare hızı;
   tutuşlar tam kareye oturur). Çıktı `cizelge` (`[{t, sure, sekil, harf}]`), `kareler` (kare başına şekil),
   `--kume rhubarb`'da ayrıca `mouthCues`. stderr'deki `UYARI` kapatılır: belirsiz kısaltma ve yabancı harf
   `--sozluk` ile (`{"ibm": "ay bi em"}`); `HIZLI` konuşmanın o kare hızına sığmadığını söyler (fps yükselt ya
   da kabul et). Kanıt: 0 uyarı ya da her uyarının gerekçesi.
4. **Denetim:** `python3 betik/dudak.py denetle agiz.json --metin-dosya m.txt --wav s.wav`. Çıkış 0 olmadan
   canlandırmaya geçilmez; `ATLANDI` satırı sınanmamış demektir (metin ve wav'ı ver). Başka aracın çizelgesi
   (Rhubarb `mouthCues`, düz liste) aynı komutla sınanır.
5. **Karede doğrulama** (aşağıda). Denetim çizelgeyi sınar, rig'i sınamaz.

## Ağız seti: kaç çizim

| Set | Çizimler | Ne zaman |
| --- | --- | --- |
| `--cizim 9` (varsayılan) | IDLE MBP FV S L E A O U | Yakın plan, konuşan ana karakter |
| `--cizim 7` | MBP FV S E A O U (IDLE→MBP, L→S) | Orta plan; kapalı ağız tek çizim |
| `--cizim 4` | MBP S A O | Uzak plan, kalabalık, basit maskot |
| `--kume rhubarb` | X A G B H C D E F | Hazır Rhubarb rig'i; G/H/X yoksa G→B, H→C, X→A diye çizim eşle |

Harf tablosu, çizim rehberi, gerekçe ve kaynaklar: `references/turkce-agiz-sekilleri.md` (ağız seti çizdirilirken oku).

## Kodun uyguladığı kurallar (elle çizelge düzeltirken de bunlar)

- **Kapanış düşmez:** p/b/m her zaman en az 1 kare kapalı ağız; iki kapanış arasındaki ünlü de 1 kare kalır.
- **En kısa tutma:** 24 fps'te 2 kare, 12 fps'te 1 kare (83 ms); dudak sesleri (MBP, FV) sıkışınca 1 kareye
  iner. Kısa kalan zayıf ünsüz (s, t, n, l, r…) iki farklı ünlü arasında düşer; iki **aynı** ünlü
  arasındaysa ("ara") büyütülür, yoksa ağız donar. Çıktıdaki `en_kisa_kare` dudak sesi olmayan tutuşların
  sınırıdır: 24 fps'te `2` yazarken 1 karelik MBP ya da FV hata değildir, `denetle` de geçirir. Kapanışa süre
  veren kısa ünlü ("bu ka…"daki u) önce yanındaki ünlünün fazlasını alır; fazla yoksa ona karışır.
- **Dudakta görünmeyen sesler** (k, g, h, y, ğ) komşu ünlünün şeklini alır; ğ önceki ünlüyü uzatır.
- **Ön yuvarlama:** o/ö/u/ü'den hemen önceki ünsüz U olur ("su" tek U); v yuvarlak ünlü yanında FV değil U.
- **Sessizlik:** 0,20 sn'den kısa boşlukta ağız kapanmaz, uzununda IDLE. Ağız sesten 40 ms önce başlar (`--one-al`).
  Konuşma 0. saniyede başlıyorsa (`--sure` kipi hep öyledir) öne alınacak yer yoktur, pay ilk sesten düşer:
  ilk ses p/b/m ise çoğu zaman 1 karede kalır.
  `--wav` verilmişse kısa kalan tutuş soldaki (önceki) sessizlikten süre almaz (ağız sesten önce açılırdı); sağdaki
  sessizlikten ya da komşu sesten alır (ağız yalnız geç kapanır) ya da düşer. Adaya sığmayıp sessizliğe taşan
  konuşmada `cevir` de `UYARI SESSIZ-ACIK` yazar. `start`/`end` sonlu sayı değilse (Infinity, NaN) çıkış 2.
- **Okunuş:** rakam yazıya (`1.250` → bin iki yüz elli, `3,5`, `%50`, `007`), ünlüsüz kısaltma harf harf
  (`TBMM`), q/w/x → k/v/ks. Kalanı sözlük ister; uyarı bunun için çıkar.

## Denetim bulguları

| Kod | Yakaladığı | Eşik | Düzeltme |
| --- | --- | --- | --- |
| `SESSIZ-ACIK` | ≥ 0,20 sn sessizlikte açık ağız | kenarda 85 ms kapanma, 125 ms erken açılma payı | Metin kayıtla aynı mı; `--esik-db` |
| `KAPANIS` | Metinde p/b/m var, kapalı tutuş eksik ("baba" → `X D B X`) | sayı karşılaştırması | Aracın düşürdüğü kapanışı geri koy |
| `HIZLI` | En kısa tutmadan kısa şekil | 2 kare @24, 1 kare @12; MBP ve FV 1 kare | Zayıf ünsüzü düşür ya da fps'i yükselt |
| `DONUK` | Konuşurken açık ağız kıpırtısız | 0,50 sn (`--donuk`) | Uzun ünlüyse `--donuk` ile gerekçeli gevşet; değilse set çok küçük |
| `KAYMA` | Ağız, ses adasına göre erken/geç | 125 ms erken, 45 ms geç (kapalı tek çizimse +100 ms) | Çizelgeyi kaydır; ses dosyası doğru sürüm mü |

## Karede doğrulama (ses dalgası hizası kanıt değildir)

Render'dan sonra, konuşan yüzün yakın kırpımıyla:
1. Çizelgeden **3 kapanış** (`sekil` = MBP) ve **3 belirgin ünlü** (A, O/U) seç; `t × fps` karesini ve bir
   önceki-sonraki kareyi çıkar. Kapanış karesinde dudak kapalı, ünlü karesinde doğru açıklık görünmeli.
2. En uzun sessizliğin ortasından 1 kare: ağız kapalı, eski ağız çizimi altta kalmamış.
3. Kareleri 2–3'er sıçrayarak şeride diz: aynı ağız konuşma boyunca 12 kareden uzun durmuyor, kapanış dışında tek
   karelik sıçrama yok.
Altı karenin biri tutmuyorsa sorun çizelgede değil bağlamadadır (kare kayması, yanlış fps, ters eşleme).
Rapora kare numaraları ve gördüğün yazılır; "senkron tamam" tek başına kabul edilmez.

## Sınırlar

- Yalnız wav kipi kelimeyi adaya **hece sayısıyla** yerleştirir; yakın planda zamanlı JSON kullan.
- whisper.cpp yolu 26.12.2026'da whisper-cpp 1.9.6 + ggml-medium ile iki seste denendi: sentetik (macOS Yelda,
  5 sn) ve gerçek anlatım (klon ses, doğal duraklamalı, 12 sn, 8 ses adası). İkisinde de 12 ve 24 fps'te
  `denetle` 0 bulgu; gerçek kayıtta `UYARI KELIME 2` (whisper iki kelimeye ada başından 10–50 ms önce 0 ms
  yazmıştı). **Karede bir rig üzerinde izlenmedi.**
- Whisper'ın ada **içindeki** kelime sınırı kabadır (sentetik örnekte "ormanda" 260 ms, gerçek kayıtta 6 harfli
  kelime 150 ms). Ada içinde kelime payı, whisper süresi ile harf ağırlığı payının büyüğüdür; bu bir tahmindir,
  ölçüm değil: uzun adada (2 sn, 3+ kelime) kelime başı gerçeğinden kayabilir. Kareyle doğrula. Adaya yapışık
  nefes ya da gürültü (0,20 sn'den yakın) adayı uzatır, kelimeler ona da yayılır.
- `denetle` ünlüleri saymaz: kapanışlar (`KAPANIS`) metinle karşılaştırılır, ama hızlı konuşmada komşusuna
  karışıp düşen ünlü ya da zayıf ünsüz bulgu vermez. Tek heceli kelimelerin ağzını karede kontrol et.
- Şive, yutulan hece, gülme metinde yoksa çizelgede de yoktur; metni kayda göre düzelt. Ses ağırlıkları
  sezgiseldir (ölçülmedi). Betik değişince: `python3 betik/test_dudak.py`.
