# Üçüncü tur: birleştirme ve dış kaynak taraması (26.12.2026)

Kullanıcı isteği: kopyaları en iyisinde birleştir, kiti her kanatta geliştir, dışarıda kim ne yapmış bak.
Üç araştırma ajanı (kodlama/altyapı, görsel, yazı/yayın/müzik) depoları `gh api` ile doğruladı (yıldız, lisans, son itme).
**Sınır:** depoların çoğunda yalnız README okundu; SKILL.md ve betikler okunmadı. Aşağıdaki her alım, kendi turunda
klon → betik okuma → sabit commit ile yapılır (ilke: "Third-Party Install Guardrail"). Makale bulguları özetten okundu.

## 1. Bu turda yapılanlar

| Ne | Neden | Kanıt |
|---|---|---|
| `karpathy-guidelines` skill'i ve Claude eklentisi kaldırıldı | Aynı dört ilke `DISIPLIN.md` + skill + eklenti olarak üç kez yükleniyordu | `kur.sh`: 72 skill geçerli |
| `araclar/aciklama.py` (rapor · kontrol · yaz); `kur.sh --kontrol` buna bağlandı | PyYAML kurulu değildi, uzunluk denetimi sessizce atlanıyordu; `earshot` 1.327 karakterdi (sınır 1.024) | `kontrol` önce KALDI, kısaltınca geçti |
| `earshot`, `real-sound`, `sfxwright`, `gbro-collage-broll`, `site-architecture` açıklamaları kısaldı, komşu sınırı yazıldı | Açıklamalar her oturumda yüklenir: 29.640 → 27.759 karakter | `aciklama.py rapor` |
| Eski yerel `is-paneli` kopyası yerel arşive (kit dışı) | Kitteki genelleştirilmiş sürümü gölgeliyordu | bağlantı kite gidiyor |
| `boyali-kisa-film`: görünüş envanteri, referans dökümü, eşya kilidi, ayar tablosu, vuruş iskeletleri, denetçiye iki kural | `animated-short-film`'de olup bizde eksik kalan işlevler (bağımsız yazım) | `test_istem_denetle.py` 3/3 |

Yabancı dört skill (`onetake`, `director`, `animated-short-film`, `remotion-best-practices`) ve `animated-website`
lisansları yüzünden GitHub'a konamaz. Yol: işlevleri **bakmadan, tariften** kendi skill'lerimize yazılır, sonra yabancılar
arşive kalkar. Karşılaştırma (iki salt-okur ajan) eksikleri çıkardı; liste §4'te.

## 2. Alınmaya aday dış kaynaklar (öncelik sırasıyla)

| Kanat | Kaynak (lisans) | Alınacak | Kitte nereye |
|---|---|---|---|
| Müzik | [bitwize-music-studio/claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills) (CC0) | söz yazarı ve söz denetimi listeleri, kayıt denetimi, master hedefleri; MCP ve veritabanı alınmaz | yeni `muzik` skill'i (Türkçe prozodi bizim yazımımız) |
| Müzik araçları | [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) (MIT), [librosa](https://github.com/librosa/librosa) (ISC), [matchering](https://github.com/sergree/matchering) (GPL-3: yalnız yerel araç) | LUFS ölçümü, onset, referansa göre master | `muzik` betikleri |
| Senaryo | [arXiv 2510.01171](https://arxiv.org/abs/2510.01171) olasılıklı çoklu aday · [2606.00022](https://arxiv.org/abs/2606.00022) ikili seçim · [2611.01284](https://arxiv.org/abs/2611.01284) klişe sayacı · [2602.14770](https://arxiv.org/abs/2602.14770) tartışma hafızası | dört yöntem | `yonetmen/references/senaryo-oda.md` eki |
| Senaryo | [haowjy/creative-writing-skills](https://github.com/haowjy/creative-writing-skills) (Apache-2.0) | karakterle söyleşi, "kim neyi biliyor" testi | `senaryo-derin.md` |
| Senaryo | [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) (MIT; kitap alıntıları hariç) | dizi motoru, 22 adım yalnız fark olarak | `senaryo-kitaplik.md` |
| Yazı | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) (MIT) | tespit/yeniden yazım ayrımı ve puan iskeleti; kalıplar Türkçe yazılır | `anlatim-atolyesi/references/turkce-yapay-izler.md` |
| Araştırma | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) (MIT; yerelde klonlu) | trend radarı | yeni skill, betik okumasından sonra |
| Araştırma | [wshuyi/deep-research](https://github.com/wshuyi/deep-research) (MIT) | olgu kartı, kaynak kademesi | `olgu-denetcisi` |
| Kapak | (açık kaynakta değerli skill yok) | kendi yöntemimiz: 4+ fikir → 320 px → rakip kapakların arasında kör ikili turnuva → en iyi 3 teste; kazananı izlenme süresi payı belirler ([YouTube yardım](https://support.google.com/youtube/answer/16391400)) | yeni `kapak` skill'i |
| Çizim | [2MeterScale/figure-drawing](https://github.com/2MeterScale/figure-drawing) (MIT; çok yeni) | SVG ile insan çizimi, model sayfası | `sanat-yonetmeni`; kol/el kuralı için önce oku |
| İstem | [smixs/visual-skills](https://github.com/smixs/visual-skills) (CC-BY-4.0: atıf) | model başına sözdizimi, dramaturji | `istem-yazari` |
| Animasyon | [dylantarre/animation-principles](https://github.com/dylantarre/animation-principles) (MIT) | 12 ilke tek dosyaya damıtılır | `oyunculuk-yonetmeni` |
| Kukla | [zaffre001/woora](https://github.com/zaffre001/woora), [zeikar/iki](https://github.com/zeikar/iki) (MIT; genç) | ajanla katmanlı karakter riglemesi | 15 sn pilot, sonra karar |
| Harita | [protomaps/basemaps](https://github.com/protomaps/basemaps) (BSD-3), [versatiles-style](https://github.com/versatiles-org/versatiles-style) (MIT), [rough](https://github.com/rough-stuff/rough) (MIT), [natural-earth-vector](https://github.com/nvkelso/natural-earth-vector) (kamu malı), [iart-ai/map-animation-skills](https://github.com/iart-ai/map-animation-skills) (MIT) | harita **stil ailesi** (siyasi, kabartma, eski harita, el çizimi) ve belgesel hareket dili | `film-atolyesi/kit/harita.js` + `remotion-rehberi/references/harita.md` |
| Stil | [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations) (MIT), [sdxl_prompt_styler](https://github.com/twri/sdxl_prompt_styler) (MIT, biçim) | adlandırılmış stil + palet kartları | yeni veri: `stil-kartlari/*.json` |
| Blender | [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) (MIT) | başsız doğrulama araçları | `blender-3d` ile karşılaştır |
| Güvenlik | [trailofbits/skills](https://github.com/trailofbits/skills) (CC-BY-SA-4.0: uyarlama aynı lisansla) | tedarik zinciri denetimi, güvensiz varsayılanlar | `guvenlik-denetcisi` referansı |
| Test | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) (Apache-2.0) | uçtan uca test | yeni `e2e-test` |
| Kod | planetscale/database-skills, addyosmani `deprecation-and-migration` (MIT) | migration güvenliği | yeni kısa skill |
| Kod | getsentry/skills `commit`, `pr-writer`, `iterate-pr` (Apache-2.0) | PR disiplini | yeni kısa skill |
| Erişilebilirlik | addyosmani/agent-skills `accessibility-engineering` (MIT) | denetim listesi | `tasarim-direktoru` |

## 3. Alınmayanlar

- spec-kit, OpenSpec: `is-plani` aynı işi daha hafif yapıyor. ruflo, oh-my-claudecode: ağır orkestrasyon ve hook.
- caveman 5.x: proxy çalışma zamanına döndü. context-engineering-kit: GPL-3, yalnız fikir.
- IQA-PyTorch: PolyForm Noncommercial. Inochi2D, OpenToonz, Tahoma2D: arayüz merkezli, ajana uymuyor.
- Blender MCP: soket açar; başsız `blender -b -P` yetiyor. Yeni YouTube analitik MCP'si: projede `yt.py` var.
- Ayrı `gorsel-denetim` skill'i yazılmadı: `teslim.py`, `karsilastir.py`, `ritim_olc.py`, `kare_kaniti.py`, `pano.py` aynı işi görüyor.
- Hook: kit varsayılanı hook'suz kalır. İsteğe bağlı tek `PreToolUse` bariyeri ayrı karar.

## 4. Sıradaki işler

1. Yabancı kopyaların kalan işlevleri: taşıma ölçeri, hareket satırı denetimi, uyarlamalı ve kesmeye saygılı bulanıklık (`film-atolyesi`); Remotion'da sabit harita levhası, özne ayırma, saydam çıkış, 3B (`remotion-rehberi`). Bitince dört yabancı klasör arşive.
2. Yeni skill'ler: `muzik`, `kapak`; sonra `e2e-test`, `migration-guvenligi`, `pr-disiplini`.
3. Tetik testi: karışması en olası çiftler (inceleme/denetim/uzman-inceleme, kuskucu/sorgula, earshot/real-sound/sfxwright) için 20'şer sorgu.
4. Dağıtım: `.claude-plugin/marketplace.json`; Codex'in `~/.codex/skills`'i hâlâ okuduğu yeni oturumda doğrulanacak (güncel belge yalnız `~/.agents/skills` diyor; ikisine birden kurmak çift gösterir).
5. Araç kurulumu kullanıcı onayıyla: Blender PATH bağlantısı, whisper.cpp, ImageMagick, sox, Rhubarb, Manim, Inkscape.

## 5. Proje belgelerine not

- YPP sayfası (25.12.2026'da açıldı) özetinde 01.02.2027 sonrası için "8.000 saat / 20 M Shorts" rakamları görünmedi; projenin ilgili araştırma notu sayfayla yeniden karşılaştırılmalı. Özetleyici kaçırmış olabilir: **doğrulanmadı**.
- YouTube Data API: `videos.insert` ve `search.list` günde 100'er çağrılık ayrı kovada; doğrulanmamış projeden yüklenen video artık özel moda kilitlenmiyor ([kota](https://developers.google.com/youtube/v3/determine_quota_cost), [denetim](https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits)).
- Test ve karşılaştır: en çok 3 seçenek, kazananı izlenme süresi payı belirler, Shorts uygun değil.

## 6. Günün sonu (26.12.2026)

- `film-atolyesi`: `pano --an`, kadraj ve hız denetimi, `isik`, `--surdur`, `sesle`, `--gpu`; sonra `hareket` (hareket satırı denetimi, bölüm sınırında taşıma ölçeri) ve `--ornek oto` (kesmeye saygılı uyarlamalı bulanıklık). Kanıt: `node betik/test_render.mjs` 12 adım "hepsi geçti".
- `onetake` ve `director` yerel arşive kalktı (kit dışı); kitte yabancı kopya kalmadı, `kur.sh --kontrol` 70 skill.
- Açık: `hareket` ve `isik` eşikleri gerçek filmde ayarlanmadı; `--ornek oto` 4K'da denenmedi; sabit `--ornek N` ızgara dışı kesmede iki sahneyi hâlâ karıştırır (`kesmeOku` oraya bağlanabilir).

## 7. Yol haritası turu (26.12.2026, ikinci yarı)

- **Yeni skill'ler (kendi yazımımız):** `otomasyon` (zamanlayıcı, başsız ajan, denetleyici, iskelet; 19 test), `e2e-test`, `migration-guvenligi`, `pr-disiplini` (5 + 7 + 6 test). Dış davranışlar resmî belgeden; doğrulanamayanlar dosyalarda işaretli. Hiçbiri gerçek bir görevde denenmedi.
- **Tetik denetimi:** `araclar/tetik.py` + `testler/tetik.tsv` (204 sorgu). Sözcük puanıdır, modelin seçimini kanıtlamaz. 21 açıklama düzeltildi: ilk sırada %80,7 → %92,7, ilk üçte %90,6 → %97,4; "hiçbiri" sorgularında sessiz kalma 9/12 → 8/12. Sınır: eklenen tetik sözlerinin bir kısmı sorgu setindeki cümlelere yakın; kazancın bir bölümü ölçünün kendisine uydurmadır. Gerçek ölçüm `tetik.py --model` ile (API anahtarı ister, çalıştırılmadı).
- **Dağıtım:** `.claude-plugin/` (belgeye göre; `claude plugin validate` çalıştırılamadı), `.github/workflows/kontrol.yml` (GitHub'da henüz koşmadı).
- **Senarist:** `yonetmen/references/aday.py` (aday çeşitliliği, kör ikili turnuva), `anlatim-atolyesi/betik/yapay_iz.py` (Türkçe yapay iz sayacı).
- **Açık:** LICENSE kararı; eklenti kurulumunda çıplak ajan adları (`inceleyici`) `ajan-kiti:` önekiyle gelir, gövdelerdeki çağrılar sınanmadı; `tdd` gövdesi İngilizce; README skill listesi video/tasarım paketlerinde eksik.

## 8. Kapanış turu (26.12.2026, üçüncü yarı)

- **Yeni skill'ler (kendi yazımımız):** `mobil` (29 test), `dagitim` (25), `gozlemlenebilirlik` (37), `veri-analizi` (49), `dudak-senkronu` (Türkçe, kurulumsuz; iki gerçek konuşma kaydında 12 ve 24 fps'te kendi denetiminden 0 bulgu). Kit 79 skill.
- **yonetmen:** 14 çizim stil kartı + `stil_karti.py` (dogrula / olc / karsilastir; 16 test; gerçek karede bir kez denendi).
- **film-atolyesi:** `hareket`e yay, ezme–esneme hacmi, ani duruş, ikiz hareket; sabit `--ornek N` bildirilen kesmede sahne karıştırmıyor; `references/animasyon-ilkeleri.md`; harita stil ailesi (9 stil). Örnek tanıtım `window.izle` bildiriyor, `hareket` gerçek örnekte çalıştırıldı.
- **Tetik, gerçek modelle:** `tetik.py istem` / `puanla` eklendi (API anahtarı gerekmez). 234 sorgu tek istemde Haiku ve Sonnet alt ajanlarına verildi: ikisi de 233/234; tek ayrışma sorgunun etiketiydi (düzeltildi). Sözcük puanı aynı sette ilk-1 %91,4, ilk-3 %95,9. Sınır: sorguları açıklamaları yazan taraf yazdı ve 234 sorgu tek yanıtta toplu soruldu; gerçek oturumdaki seçimden iyimserdir.
- **Eklenti:** `claude plugin validate .` geçti (masaüstü uygulamasının içindeki Claude Code 2.1.358 ile); sürüm 1.0.0 ve simge eklendi. Pazardan kurulum denenmedi.
- **Bağımsız inceleme** (`inceleyici`, `7f04f02..e7403e3`): 4 "mutlaka", 7 "düzeltilmeli", 2 "iyi olur" bulgu; hepsi yeniden üretimli. CI'ı kıracak ikisi (eksik tetik sorgusu, ffmpeg isteyen test) ve geri kalanı aynı turda düzeltildi.
- **İkinci bağımsız inceleme** (`mobil`, `dagitim`, `gozlemlenebilirlik`, `veri-analizi`, `tetik.py puanla`): 27 bulgu, hepsi yeniden üretimli; ikisi ağırdı (log denetleyicisi hata iletisindeki adı ve parolayı çıktıya basıyordu; mobil denetleyici React Native düzeninde gerçek imza parolasını kaçırıyordu). Hepsi önce kalan testle düzeltildi; Wilson/Newcombe aralıkları ve IQR çitleri bağımsız hesapla doğrulandı. Düzeltmelerin kendisi üçüncü bir incelemeden geçmedi.
- **Kararlar (kullanıcı):** lisans MIT; Karpathy eklentisi kapalı kalır (dört ilke `global/DISIPLIN.md`'de); araçlardan Blender komutu, whisper.cpp 1.9.6, ImageMagick 7.1.2-38 kuruldu; sox, Inkscape, manim, Rhubarb kurulmadı (hiçbir skill çağırmıyor).
- **`tdd`** Türkçeye çevrildi; README'ler herkese açık vitrin olarak yeniden yazıldı.
- **whisper.cpp ile deneme (26.12, öğleden sonra):** ggml-medium indirildi (`~/.cache/whisper-cpp/`); gerçek çıktı bir eksik gösterdi: whisper kelime bitişine duraklamayı da yazıyor, ağız sessizlikte açık kalıyordu. `cevir --zaman … --wav …` artık kelimeyi sese kırpıyor; sentetik (macOS) seste 12 ve 24 fps'te 0 bulgu. İnsan sesiyle denenmedi.
- **Gerçek seste dudak (26.12):** yayımlanmış bir anlatım kaydının 12 saniyesinde iki hata çıktı: whisper'ın 0 ms verdiği kelimede çökme ve kelime sınırı kaydığı için duraklamada erken açılan ağız. Wav verilince kelimeler artık ses adalarına oturuyor; gerçek kayıtta ve bilgisayar sesinde 12/24 fps'te 0 bulgu. Ada içindeki kelime sınırının doğruluğu ölçülmedi; karede izlenmedi.
- **Denetleyicilerin ilk gerçek proje denemesi (26.12):** beş gerçek projede (yalnız okuma) `dagitim` 222 bulgunun 175'i yanlış alarmdı (çoğu iç çalışma ağacı kopyaları); `log` 322 bulgunun 278'i tartışmalı (yapısız logger kullanan tek projede DUZ); `veri` 18 uyarıda yanlış alarm yok, sayılar bağımsız okumayla tuttu; `mobil` bir kaçak. Yedi kural önce kalan testle düzeltildi. Düzeltmeden sonra dağıtımda 48 bulgu: 22 doğru, 3 yanlış alarm, 23 tartışmalı. Bilinen sınırlar betiklerin belge dizgisinde.
- **Zayıflık turu (26.12, akşam):** üslup sözlüğünden sanatçı, stüdyo ve yapım adları çıkarıldı; `log_denetle` tekrar eden bulguyu özetliyor; `tetik` tek ortak kökle tetiklemiyor (kör tutma kümesinde hiçbiri 11 → 20/24, sınama dosyası 337 sorgu); `mobil` `app.config.js/ts` okuyor; `dagitim` compose'da etiketsiz imajı yakalıyor. Bağımsız inceleme bugünkü gevşetmelerde iki gerileme buldu (çapa kullanan compose servisi ve alt depodan kurulan Dockerfile denetimsiz geçiyordu); ikisi ve öbür bulgular düzeltildi.
- **Açık:** dudak çizelgesi hiçbir rig'de karede izlenmedi; ada içindeki kelime sınırının doğruluğu ölçülmedi; hareket ve stil eşikleri gerçek filmde ayarlanmadı; `tetik`te dokuz yanlış tetik ve açıklaması yalnız İngilizce olan skill'lerin Türkçe sorguda eşleşmemesi duruyor; `app.config` okuyucusu JavaScript çalıştırmaz (sarmalayıcı ve koşullu dönüş okunmaz).
