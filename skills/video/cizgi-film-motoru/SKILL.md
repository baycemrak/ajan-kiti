---
name: cizgi-film-motoru
description: "Çizilmiş poz sayfalarından 2B çizgi film sahnesi üreten çizim motoru: sayfadaki her pozu vektör hücreye çevirir (iz sürme), her karede kendi C++/Cairo kalemiyle yeniden çizer; poz çizelgesi, ikişer kare tutuş, ezme-uzatma, yere kilitli yürüyüş, Türkçe ağız bindirme, eşyayı ele bağlama, derinlikli kamera, kare şeridi ve MP4. \"Çizim motoru\", \"kendi karakterimi canlandır\", \"poz sayfasından animasyon\", \"karakter yürüsün, konuşsun, eşyayı alsın\", \"hücre animasyonu\", \"iz sür\", \"çizgi filmi kodla çiz\" dendiğinde kullan. Kullanma: fikir, plan listesi ve sahne onayı (yonetmen), yalnız ağız çizelgesi (dudak-senkronu), fırça dokulu p5 karakteri (el-cizimi-animasyon), 3B sahne (blender-3d), yazı ve grafik videosu (hyperframes)."
---

# Çizgi film motoru

Karakteri sen çizdirirsin, motor oynatır. Motor hazır resmi kaydırmaz: her pozu çokgenlere çevirir ve her karede o karenin
dönüşümüyle baştan boyar. Kitte karakter yoktur; `ornek/` altındaki kukla yalnız hattı gösteren deneme çizimidir.

| Dosya | İş |
| --- | --- |
| `betik/iz.py` | Poz sayfası → hücre (`.json`): siluet, boya adaları, çapalar |
| `betik/cizgifilm.py` | Motor: `Hucre`, `Cizelge`, `Yuruyus`, `Kamera`, `Film`, `agiz_cizelgesi`, `denetle` |
| `betik/kalem.cpp` | Kalem (Cairo); ilk kullanımda kendiliğinden derlenir |
| `ornek/kukla.py`, `ornek/sahne.py` | Çalışan örnek: sayfalar, çapalar, 8 saniyelik sahne |

## Kurulum (bir kez)

Python 3.10+, C++ derleyicisi, Cairo, ffmpeg; Python paketleri `numpy`, `Pillow`, `scipy`.

- macOS: `xcode-select --install`, `brew install cairo pkg-config ffmpeg`
- Debian/Ubuntu: `sudo apt install g++ libcairo2-dev pkg-config ffmpeg`
- Paketler, sanal ortamda: `python3 -m venv .venv && .venv/bin/pip install numpy Pillow scipy`

Kanıt (paketlerin kurulu olduğu Python ile): `.venv/bin/python ornek/sahne.py /tmp/deneme` → `/tmp/deneme/sahne.mp4` (8 sn, 1080p) ve `bulgular: yok` satırı.
`.venv/bin/python ornek/sahne.py /tmp/deneme pano` kare panosunu yazar. Ağız çizelgesi için komşu `dudak-senkronu` skill'i kurulu olmalı.

## Kendi karakterini çizdir

1. **Tarzı tek kareyle kilitle.** Karakter + mekân tek görselde; kullanıcı onaylamadan sayfa çizdirme.
2. **Model sayfası.** Önden, yandan, arkadan aynı karakter; sonraki her isteğe referans olarak verilir.
3. **Poz sayfaları.** Her hareket ayrı çizim; kod uzuv çizmez, eksik pozu uydurmaz. Sayfa kuralları:
   - Düz, tek renk zemin; karakterde olmayan bir renk (ör. açık mavi). Gölge, yer çizgisi, yazı, çerçeve yok.
   - Çizimler yan yana, birbirine değmeden, aynı ölçekte, tam boy (baştan ayak tabanına).
   - Kapalı koyu kontur, düz boya + en çok bir gölge tonu. Yumuşak geçiş ve doku iz sürmede benek olur.
   - Bir sayfada 3–5 çizim. Daha fazlası ölçeği ve yüzü bozar.
4. **En az gereken set.** Yürüyüş 8 çizim (temas, düz basış, geçiş, itiş; iki bacak için); dönüş 3–5 çizim; her oyun pozu
   (anlatma, gösterme, sevinme) ayrı; eşyaya dokunuş için hazırlık, uzanma, kavrama, kaldırma ayrı; ağız seti 9 şekil
   (`IDLE MBP FV S L A E O U`, bkz. `dudak-senkronu`); göz için açık, yarı, kapalı.
5. **İstem iskeleti** (görsel modeline; referans olarak model sayfasını ver):
   `Aynı karakter, aynı kıyafet ve oranlar. Tek sayfada yan yana <N> tam boy poz: <1. poz>, <2. poz>, ... Düz <renk> zemin,
   gölge ve yer çizgisi yok, çizimler birbirine değmez, hepsi aynı boyda. Kalın koyu kontur, düz boya, tek gölge tonu.`
   Pozu eklem eklem tarif et ("sağ kol omuzdan ileri uzanmış, avuç açık, iki ayak düz basıyor"). Sanatçı, stüdyo ya da yapım
   adı yazma; başkasının karakterini isteme.
6. **Sayfayı denetle, sonra iz sür.** Uzuv say (iki kol, iki bacak, beş parmak), ayak tabanı düz mü, ölçek öbür sayfalarla
   aynı mı bak. Bozuk çizimi düzeltmeye çalışma, yeniden çizdir.

## İz sürme ve çapalar

```
python3 betik/iz.py sayfa/oyun.png hucre --ad anlat,sevinc,goster --izgara --birim 760 --kalin 1
```

- `--izgara` sayfanın üstüne 100 piksellik ızgara ve bulunan kutuları yazar; çapa koordinatını oradan oku.
- Çapalar sayfa pikseliyle bir JSON'da durur, `--capa capalar.json` ile hücreye işlenir:
  `{"uzan": {"el": [912, 233]}, "y1": {"giris": [128, 814], "cikis": [350, 816]}}`
- `ayak` çapası kendiliğinden tabanın ortasıdır; kayıyorsa elle ver.
- `--birim`: ayakta duran karakterin sayfadaki boyu. Aynı karakterin bütün hücrelerinde aynı olmalı; sayfalar farklı
  ölçekte geldiyse baş yüksekliğini ölçüp oranla.
- Çizgi ince kaldıysa `--kalin 1` ya da `2`. Benek çoksa `--en-kucuk` büyüt; renkler birbirine karışıyorsa `--renk` büyüt.
- Küçük çizimler (ağız, göz) için `--en-kucuk-cizim 300 --en-kucuk 14`.

Yürüyüş çapaları: `giris` = önceki çizimle ortak yer noktası, `cikis` = sonrakiyle ortak yer noktası. Temas pozunda giris
arkadaki ayağın burnu, cikis öndeki ayağın topuğu; düz basışta ikisi de topuk; geçişte topuk → burun; itişte ikisi de burun.
`Yuruyus` bu noktaları dünyada sabit tutar, adım uzunluğu çizimden çıkar.

## Sahneyi kur

`ornek/sahne.py` iskelettir; kopyala ve şunları değiştir:

- **Çizelge:** `Cizelge([(kare, 'poz'), ...])`. Çizim ikişer kare tutulur (24 fps'te 12 çizim/sn). Büyük hareketten önce
  hazırlık pozu (ters yöne 4–8 kare), sonra hedef poz; poza girişte iki kare `ez` (ezme < 1, uzatma > 1), iki kare geri tepme.
- **Yerleşim eşyadan geriye kurulur:** önce uzanma pozundaki `el` çapasının dünyadaki yerini hesapla, eşyayı oraya koy,
  karakterin durduğu x'i ondan çıkar. Tersini yapınca el eşyaya varmaz.
- **Ağız:** `dudak.py cevir` çizelgesi → `agiz_cizelgesi(yol, fps)`; ağız hücresi `uste()` ile baştaki çapaya oturur ve
  başla birlikte döner, ezilir. Pozdaki çizili ağzı iz sürerken sil (`iz.hucre(..., sil=maske)`) ya da ağızsız çizdir.
- **Eşya:** tutulmadan önce dünyada sabit; tutulunca her karede `el` çapasına bağla (`c.nokta('el', **yer)`).
- **Kamera:** `Kamera.matris(x, y, yakinlik, derinlik)`. Fon `derinlik` < 1, oyun düzlemi 1, ön plan > 1; en az üç katman.
  Yakınlaşma tek başına animasyon sayılmaz, karakter oynarken kamera eşlik eder.
- **Fon:** boyalı resim için `Resim(yol)` + `tuval.resim`; karakter her zaman hücredir.

## Denetim (üreten onaylamaz)

Videoyu modele verme; kare şeridine bak (`film.pano(range(a, b, 2), 'serit.jpg')`). Teslimden önce:

| Ölçüt | Nasıl ölçülür |
| --- | --- |
| Siyah ya da donuk kare yok | `denetle(film.video(...), fps)` boş liste |
| Basan ayak kaymaz | Yürüyüş şeridinde ayak aynı pikselde; çizim değişiminde sıçrama ≤ 3 px |
| El eşyaya değer | `el` ve eşya çapası arası ≤ 8 px, kavradığı kareden bırakana kadar |
| Ölçek sabit | Bütün pozlarda baş yüksekliği ±%4 |
| Uzuv sayısı doğru | Her yeni poz ilk kullanıldığı karede sayılır |
| Ağız sese uyar | `dudak.py denetle`; p/b/m'de kapalı, susarken `IDLE` |
| Ayaklar yere basar | Gölge elipsi tabanın altında, pabuç zemin çizgisinde |

Sonra sahneyi taze göze ver (`yonetmen` alt ajanı ya da kullanıcı). İki denemede geçmeyen poz yeniden çizdirilir.

## Sınırlar

- Motor ara poz üretmez: iki çizim arasındaki hareket çizilmemişse sıçrama görünür; çözüm bir ara çizim daha.
- Karakter önden yana dönecekse dönüş çizimleri şart; aynalama (`ayna=True`) yalnız simetrik tasarımda geçer.
- Düşük çözünürlüklü sayfa (kısa kenar < 700 px) iri pikselli kontur verir; `--kalin` ile toparlanır ama yüz ayrıntısı gitmez.
- macOS ve Linux; Windows'ta derleme yolu yok (WSL ile çalışır). Derlenen kalem skill klasöründe `betik/.derleme/` altına yazılır; klasör yazılabilir olmalı.
- Sınamalar (aynı Python ile): `.venv/bin/python betik/test_motor.py`, `.venv/bin/python ornek/test_ornek.py`.
