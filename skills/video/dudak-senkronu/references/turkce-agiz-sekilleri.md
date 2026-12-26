# Türkçe ağız şekilleri: tablo, gerekçe, çizim rehberi

`betik/dudak.py` bu tabloyu uygular; harf → şekil eşlemesinin tek kaynağı burasıdır. Şekil kodları `yonetmen` →
`references/cizgi-film-mekanigi.md` §3'teki dokuz kodla aynıdır; çene açıklığı ve dudak genişliği sayıları
oradadır, burada yinelenmez.

## 1. Harf → şekil

| Şekil | Harfler | Dudakta görünen | Rhubarb |
| --- | --- | --- | --- |
| `IDLE` | sessizlik ≥ 0,20 sn | kapalı, gevşek; duyguya göre | `X` |
| `MBP` | p b m | iki dudak bastırılmış | `A` |
| `FV` | f v | alt dudak üst dişe değer | `G` |
| `S` | s z ş j c ç t d n | dişler yakın, dudak aralık | `B` |
| `L` | l r | orta açık, dil ucu yukarıda | `H` |
| `E` | e · i ı | yayık; e orta açık, i/ı dar | `C` (e) · `B` (i, ı) |
| `A` | a | çene düşük, en açık | `D` |
| `O` | o ö | yuvarlak, orta açık | `E` |
| `U` | u ü | yuvarlak, dar, öne uzanmış | `F` |
| (yok) | k g h y ğ | dudakta görünmez | komşu ünlünün şekli |

Gerekçe:

- **Sekiz ünlü, dört çizim.** Dudak yuvarlaklığı ve çene açıklığı görünür, ön/arka ayrımı (dilin yeri)
  görünmez. Bu yüzden ö ile o, ü ile u, ı ile i aynı çizimdir. Sınıflar: a açık düz · e orta düz · ı, i
  kapalı düz · o, ö orta yuvarlak · u, ü kapalı yuvarlak [K1]. e ile i/ı çene açıklığında ayrılır; 9'lu
  sette tek çizimdir (`E`), Rhubarb adlarında ayrıdır (`C` ve `B`), 4'lü sette e → `A`, i/ı → `S`.
- **p b m:** üçü de çift dudak sesi [K1]. Kapalı dudak izleyicinin en kolay yakaladığı karedir; bu yüzden
  betikte hiçbir koşulda düşmez.
- **f v:** diş-dudak. v, biri yuvarlak olan iki ünlü arasında çift dudak yaklaşma sesine, yuvarlak ünlü
  komşuluğunda çift dudak sürtünmelisine döner [K1]; betik bu durumda `FV` yerine `U` yazar ("tavuk",
  "kavun"). Diş-dudak çizimi orada yanlış okunur.
- **k g h y ğ:** art damak, damak ve gırtlak sesleri [K1]; dudak o sırada sonraki (yoksa önceki) ünlünün
  şeklindedir. h'yi tam açık `A`'ya bağlamak "hiç"te ağzı gereksiz açar; k ve g'yi `S`'ye bağlamak "oku"da
  yuvarlak dudağı bozar.
- **ğ:** kelime sonunda ve ünsüzden önce önceki ünlüyü uzatır, ünlüler arasında çoğunlukla hiç seslenmez
  [K1]. Betikte kendi şekli yoktur, süresi önceki ünlüye eklenir.
- **Ön yuvarlama:** o/ö/u/ü'den hemen önceki s, t, n, l, r… `U` olur. Dudak ünlüye gelmeden yuvarlanır;
  "su"da dişli `S` karesi gösterip sonra yuvarlamak geç kalmış görünür. Genel fonetik bilgisi
  (anticipatory coarticulation); Türkçe için ölçüm kaynağına bakılmadı — **doğrulanmadı**.
- **ş, ç, c, j** bazı dillerde dudak yuvarlamasıyla söylenir; Türkçe için kaynak bulunmadı, betik bunları
  düz `S` sayar — **doğrulanmadı**.

## 2. Rhubarb adlarına eşleme

Rhubarb'ın şekilleri [K2]: `A` P/B/M kapalı · `B` çoğu ünsüz ve "ee" · `C` "eh", "ae" · `D` "aa" · `E`
"ao", "er" · `F` "uw", "ow", "w" · `G` F/V · `H` uzun L · `X` boşta. `G`, `H`, `X` isteğe bağlıdır.
`--kume rhubarb` çıktısında `mouthCues` (`start`, `end`, `value`) Rhubarb JSON'uyla aynı alan adlarını taşır [K2].

Rig'de isteğe bağlı çizim yoksa: `X` → `A` (Rhubarb'ın kendi davranışı [K2]); `G` → `B` ve `H` → `C` bu
belgenin önerisidir, Rhubarb belgesi yerine koyulacak şekli söylemez.

## 3. Küçük setler: hangi ikisi birleşir

| Set | Birleşenler | Kaybedilen |
| --- | --- | --- |
| 9 | (yok) | e ile i/ı farkı |
| 7 | `IDLE`→`MBP`, `L`→`S` | Susan ağız ile kapanış aynı çizim; l/r'de dil görünmez |
| 4 | `IDLE`,`MBP`→`MBP` · `FV`,`S`,`L`,i,ı→`S` · e,`A`→`A` · `O`,`U`→`O` | Diş-dudak, dar/geniş yuvarlak farkı |

Birleştirme sırası görünürlüğe göredir: önce dilin işi (l, r), sonra susan ağız, en son dudak şekli. Kapalı
ağız ve en az bir yuvarlak şekil hiçbir sette birleşmez: 4'ün altı (aç-kapa) Türkçe'de "u/ü/o/ö" içeren
her kelimede yanlış okunur. 4'lü sette `DONUK` bulgusu sık çıkar ("gelen": hep `A`/`S`); yakın planda kullanılmaz.

## 4. Çizim rehberi

Her set aynı kafaya, aynı çene çizgisine ve aynı ağız merkezine çizilir; yalnız ağız ve çene altı değişir.
Sıra: önce `MBP`, `A`, `U` (üç uç), sonra aradakiler bu üçe bakarak.

| Şekil | Nasıl çizilir | Sık hata |
| --- | --- | --- |
| `IDLE` | Kapalı, gevşek çizgi; köşeler duyguya göre. `MBP`'den farkı: bastırma yok | Sabit sırıtış |
| `MBP` | Dudaklar içe bastırılmış, çizgi `IDLE`'dan biraz kısa ve düz; diş yok | `IDLE` ile aynı çizim (7'lide kabul) |
| `FV` | Üst dişler görünür, alt dudak dişin altına kıvrık; çene neredeyse kapalı | Açık ağız + diş |
| `S` | Dişler kenetliye yakın, dudaklar aralık ve hafif yayık; dil görünmez | Fazla açık çizip `E` ile karışması |
| `L` | `S`'den açık; üst dişin arkasında dil ucu görünür | Dilsiz çizilirse `E`'den ayrılmaz |
| `E` | Yanlara yayık, orta açık; üst diş sırası görünür, ağız içi sığ | `A` kadar açmak |
| `A` | Çene en düşük; ağız içi koyu, dil altta; genişlik `E`'den dar | Çeneyi oynatmadan yalnız ağzı büyütmek |
| `O` | Oval, orta açık; dudak kenarı kalın, diş yok ya da az | `A`'nın küçüğü gibi çizmek (yuvarlaklık okunmaz) |
| `U` | Küçük, dar, öne büzülmüş halka; en dar genişlik | `O` ile aynı boy |

Kabul sınaması: dokuz çizim yan yana küçük boyda (yaklaşık 64 px ağız) konur; her biri etiketsiz ayırt
edilebiliyorsa set tamamdır. `E`–`S` ve `O`–`U` çiftleri ayrılmıyorsa set fiilen 7'lidir, `--cizim 7` kullan.

## 5. Zamanlama sayıları ve dayanağı

| Sayı | Değer | Dayanak |
| --- | --- | --- |
| En kısa tutma | 24 fps'te 2 kare, 12 fps'te 1 kare (83 ms); MBP ve FV sıkışınca 1 kare | İkili çekim alışkanlığı; kaynak açılmadı — **doğrulanmadı** |
| Kare ızgarası | `--fps` verilince her sınır tam karede; karesiz kalan dudak sesi ve ünlü 1 kare alır, sonraki sınır en çok 1 kare itilir | Olağan hızda (13 ses/sn) 12 ve 24 fps'te `denetle` 0 bulgu; sığmayan konuşmada `cevir` `UYARI HIZLI` yazar |
| Öne alma | 40 ms (`--one-al`) | `cizgi-film-mekanigi.md` §3'teki 40–60 ms ile uyumlu; ölçüm yok — **doğrulanmadı** |
| Kapanmayan boşluk | < 0,20 sn | Aynı belgedeki 220 ms eşiğine yakın seçildi |
| Sessizlik eşiği | 95. yüzdelik RMS'in 28 dB altı, 10 ms pencere | Sentetik ve tek bir sentetik konuşma kaydında denendi; gürültülü kayıtta `--esik-db` ayarlanır |
| Ses ağırlıkları | ünlü 1,0 · sürtünmeli 0,9 · patlamalı/genizsi 0,7 · l, y, h, ğ 0,6 · r 0,4 | Sezgisel; ölçülmüş Türkçe ses süresi değil — **doğrulanmadı** |

## 6. Zamanlama girdileri

| Biçim | Alanlar | Durum |
| --- | --- | --- |
| Karakter hizalı (ElevenLabs TTS, zaman damgalı) | `alignment.characters`, `character_start_times_seconds`, `character_end_times_seconds`; saniye | Alan adları belgeden doğrulandı [K3]; gerçek API yanıtıyla denenmedi |
| Kelime listesi (openai-whisper `word_timestamps`) | `segments[].words[]`: `word`, `start`, `end`; saniye | Koddan doğrulandı [K4]; kelimenin başındaki boşluk kırpılır (boşluklu geldiği doğrulanmadı) |
| Kelime listesi (ElevenLabs konuşmadan yazıya) | `words[]`: `text`, `start`, `end`, `type` (`word`/`spacing`/`audio_event`) | Belgeden doğrulandı [K5]; `spacing` ve `audio_event` atlanır |
| whisper.cpp (`whisper-cli -oj`) | `transcription[]`: `text`, `offsets.from`/`offsets.to` (milisaniye); `-ojf`'de ayrıca `tokens[]`: `text`, `offsets` | Kaynak koddan ve `whisper-cli --help` (1.9.6) çıktısından doğrulandı [K6]; 26.12.2026'da whisper-cpp 1.9.6 + ggml-medium ile (`-l tr -ojf -sow -ml 1`) sentetik (macOS Yelda) seste ve gerçek anlatım sesinde (klon ses, 12 sn) denendi; karede bir rig üzerinde izlenmedi |

whisper.cpp'de kelime düzeyi için `-ml 1 -sow` gerekir (bölüm başına bir kelime). Çok kelimeli bölüm gelirse
`-ojf` token'ları boşlukla başlayan parçadan kelimeye toplanır; token metni bölüm metnini vermiyorsa bölüm
kendi aralığına yayılır ve `UYARI WHISPER` çıkar. `[_BEG_]`, `[_TT_…]` gibi özel token'lar ve boş metinli bölüm atlanır.

Gerçek çıktıda görülen: kelimenin bitişi sonraki kelimenin başıdır (`" aldı."` 1650–2240 ms, ses 1940'ta bitiyor),
yani duraklama ve kuyruk sessizliği son kelimeye yazılır; `-ojf`'de noktalama token'ı da kelimeyi uzatır.
Gerçek anlatım sesinde (klon ses, doğal duraklamalı, 12 sn, 8 ses adası, 24 kelime; 26.12.2026) ayrıca görülen:
iki kelimeye 0 ms yazıldı ve ikisi de ada başından 10–50 ms önceydi; bir adanın ilk kelimesine (6 harf) 150 ms
verildi; ada sonundaki kelimeler duraklamaya 240–410 ms taştı. Kelimeyi olduğu yerde kırpmak bu kayıtta
24 fps'te 4 bulgu veriyordu (1 `SESSIZ-ACIK`, 3 `KAYMA`: ağız sesten 147–163 ms erken).

Bu yüzden `cevir --zaman … --wav …` kelime listesi biçimlerinde ses adalarını esas alır, kelime zamanı ipucudur:
- Kelime en çok örtüştüğü adaya yazılır; sese hiç değmiyorsa en yakın adaya (eşitlikte sonrakine). Sıra geri
  dönmez. Çok kelimeli bölüm, 60 ms'den uzun değdiği adalara hece sayısıyla bölünür.
- Her ada kelimelerine baştan sona paylaştırılır. Kelimenin payı, adaya düşen whisper süresi ile harf
  ağırlığına düşen sürenin büyüğüdür: whisper kelimeyi uzatabilir, ezemez.
- Kısa kalan tutuş soldaki (önceki) ölçülmüş sessizlikten süre almaz (yoksa hızlı ilk hece ağzı sesten önce açar);
  sağdaki sessizlikten alır: 70 ms'lik tek ünlülü ada ("O!") 25 fps'te 1 karede kalmaz, ağız yalnız geç kapanır.
- `UYARI KELIME n`: sese değmeyip taşınan kelime sayısı. `UYARI ADA n`: kelime düşmeyen ses adası (IDLE kalır;
  `denetle` bunu ayrıca `KAYMA … ağız açılışı yok` diye bulur).

Aynı kayıtta sonuç: 12 ve 24 fps'te 0 bulgu, `UYARI KELIME 2`; ağız açılışı ada başından 22–120 ms önce
(120 ms dosyanın ilk 0,12 sn'lik sessizliği: en kısa tutmadan kısa olduğu için ilk sese katılır). Kelime başları
whisper'ınkinden en çok 148 ms (sentetik örnekte 200 ms, "ormanda") kaydı; hangisinin doğru olduğu karede
ölçülmedi. Çizelge wav süresine uzar. Karakter hizalı biçim adalara taşınmaz. `--wav` yoksa whisper.cpp
biçiminde `UYARI WHISPER … --wav ekle` çıkar.

`normalized_alignment` kullanılmaz: sayıları kimin dilinde açtığı doğrulanmadı; betik `alignment`'taki özgün
yazıdan kendi okunuşunu çıkarır ve sayı/kısaltma içeren kelimeyi o kelimenin zaman aralığına yayar.

## Kaynaklar (erişim 26.12.2026)

- [K1] Turkish phonology, Wikipedia: https://en.wikipedia.org/wiki/Turkish_phonology — ünlü çizelgesi,
  ünsüzlerin boğumlanma yeri, /v/ ve ğ. Sayfa ünlü yüksekliğinde kendi içinde tutarsız (a'yı bir yerde ön
  açık sayıyor); burada ünlü çizelgesindeki sınıflar alındı. Birincil kaynak (Zimmer ve Orgun 1999) açılmadı.
- [K2] Rhubarb Lip Sync README: https://github.com/DanielSWolf/rhubarb-lip-sync — şekil tanımları, isteğe
  bağlı şekiller, JSON alanları. Yalnız olgu alındı; kod ya da metin kopyalanmadı.
- [K3] ElevenLabs, text to speech with timestamps: https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps
- [K4] openai/whisper `whisper/timing.py`: https://github.com/openai/whisper/blob/main/whisper/timing.py
- [K5] ElevenLabs, speech to text: https://elevenlabs.io/docs/api-reference/speech-to-text/convert
- [K6] whisper.cpp `examples/cli/cli.cpp` (`output_json`): https://github.com/ggml-org/whisper.cpp/blob/master/examples/cli/cli.cpp
