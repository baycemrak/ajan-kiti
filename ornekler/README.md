# Örnekler

Her klasör kitin bir denetleyicisini kötü bir girdide ve düzeltilmiş hâlinde gösterir. Çıktılar elle yazılmadı:
`komut*.txt` içindeki komut depo kökünden çalıştırıldı, yazdığı metin ve çıkış kodu `cikti*.txt`'ye kaydedildi.
Girdiler bu depo için yazılmış kurgu örneklerdir (ekşi maya, sipariş tablosu); gerçek bir projeden ya da kişiden
alınmadı.

Kendi makinende yeniden üret (Python 3, başka kurulum yok):

```bash
python3 ornekler/dogrula.py
```

Her komutu çalıştırır, kayıtlı çıktıyla karşılaştırır; fark varsa farkı basar ve 1 ile çıkar. Bir betiğin
iletisi bilerek değiştiyse `python3 ornekler/dogrula.py --guncelle` kayıtları yeniden yazar, `git diff` neyin
değiştiğini gösterir.

Dosya düzeni: `girdi.*` kötü hâl, `komut.txt` → `cikti.txt`; `duzeltilmis.*` bulguları giderilmiş hâl,
`komut-duzeltilmis.txt` → `cikti-duzeltilmis.txt`.

## Önce–sonra

| Klasör | Skill | Ne gösteriyor | Önce | Sonra |
| --- | --- | --- | --- | --- |
| [`kanca/`](kanca/) | `dopamin` | Kısa videonun ilk cümlesi: selamla açılış, yazılmamış ilk kare, sözü yineleyen ekran yazısı, cevabını kendi veren soru | 6 bulgu, çıkış 1 | 0 bulgu, çıkış 0 |
| [`aciklama-cagri/`](aciklama-cagri/) | `kisa-video` | Reels açıklaması: dört ayrı istek, beğeni yemi, ilk satırda istek, yorum kapısı, teşekkür kapanışı, konusuz etiket, 5 etiket sınırı | 7 bulgu, çıkış 1 | 0 bulgu, çıkış 0 |
| [`yapay-iz/`](yapay-iz/) | `anlatim-atolyesi` | Türkçe metinde kalıp söz, rapor dili ve düz ritim sayımı (`--esik 3`: 100 kelimede 3 izden çoğu kalır) | 6 iz, çıkış 1 | 0 iz, çıkış 0 |
| [`dagitim/`](dagitim/) | `dagitim` | Dockerfile ve compose: etiketsiz taban imaj, kök kullanıcı, ARG'de sır, önbellek sırası, sağlık denetimi, düz yazılmış anahtar | 14 bulgu, çıkış 1 | 0 bulgu, çıkış 0 |
| [`migration/`](migration/) | `migration-guvenligi` | PostgreSQL migration'ı: zaman aşımsız kilit, kilitleyen index, kolon silme, WHERE'siz UPDATE, tip değişimi | 5 bulgu, çıkış 1 | 0 bulgu, çıkış 0 |
| [`log/`](log/) | `gozlemlenebilirlik` | JSON satırlı log: düz metin satır, eksik zaman alanı, istek kimliği olmayan hata, yinelenen hata, hassas adlı alan | 6 bulgu, çıkış 1 | bulgu yok, çıkış 0 |
| [`fikir/`](fikir/) | `anlatim-atolyesi` | Fikir takip tablosu: boş kanca ve biçim, bayatlamış satır, yinelenen kanca, bozuk tarih (`--bugun` ile tarih sabit) | 5 bulgu, çıkış 1 | 0 bulgu, çıkış 0 |
| [`dudak/`](dudak/) | `dudak-senkronu` | Türkçe replik için ağız çizelgesi. `girdi.json` metne bakmadan aç-kapa yapan çizelgedir; `komut-cevir.txt` aynı repliği harften ağız şekline çevirip `duzeltilmis.json`'u yazar | 1 bulgu (5 dudak kapanışı kaçmış), çıkış 1 | 0 bulgu, çıkış 0 |

Okurken bilinecekler:

- Sıfır bulgu, girdinin iyi olduğunu göstermez; yalnız betiğin bildiği hataların olmadığını gösterir. Her
  betik bunu kendi `--help` çıktısında söyler.
- `dudak/` örneği ses dosyası kullanmaz (metin + süre kipi), bu yüzden iki sınama `ATLANDI` çıkar. Bu kip
  yalnız ön prova içindir; gerçek filmde çizelge kilitli kayıttan (`--wav`) üretilir.
- `dagitim/` çıktısındaki ".env izleme denetimi yapıldı" satırı git deposunun içinde çalışınca çıkar; depoyu
  zip olarak indirdiyseniz o satır farklı olabilir.
- `log/girdi.jsonl` ve `dagitim/girdi/compose.yml` içindeki parola, e-posta ve belirteç uydurmadır; denetleyicinin
  yakaladığını göstermek için oradadır.

## Hareketli örnek

[`film/film.html`](film/film.html) `film-atolyesi` motoruyla yazılmış 10 saniyelik bir filmdir: `kanca/`
örneğinin ilk taslağını, denetleyicinin saydığı 6 bulguyu ve ikinci taslağı gösterir (ekrandaki sayılar
`kanca/cikti*.txt` ile aynıdır). README'deki [`gorseller/ornek-film.gif`](../gorseller/ornek-film.gif) bu filmden
üretildi.

```bash
bash ornekler/film/uret.sh
```

Betik sırayla `kontrol` (aynı an aynı kareyi veriyor mu), `okunur` (yazı boyu, karşıtlık, ekranda kalma süresi)
ve `hareket` denetimini, 1920×1080 render'ı, `teslim.py`'yi çalıştırır, sonra ffmpeg ile 640 piksel genişlikte,
saniyede 10 karelik GIF'i yazar. Node 22+, Chrome, ffmpeg ve Python 3 ister; ağdan bir şey indirmez. MP4 geçici
klasörde kalır, depoya girmez. Film seslidir (hareketlerden üretilen efektler); GIF sessizdir.

Sınırı: GIF yeniden üretildiğinde bayt bayt aynı çıkmaz (iki ardışık çalıştırmada dosya özeti farklıydı), bu
yüzden `dogrula.py` filmi kapsamaz. `hareket` denetimi iki uyarı verir (okuma süresince izlenen öğeler
kıpırdamıyor); bilerek bırakıldı, uyarı çıkış kodunu değiştirmez.
