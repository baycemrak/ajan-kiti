# ajan-kiti

English: [README.en.md](README.en.md)

Claude Code, Codex ve Antigravity için **tek kaynaktan** çalışma ilkeleri, 80 skill ve 25 uzman alt ajan.
Yazılım, otomasyon, web tasarımı, SEO, kodla video ve ses, YouTube ve Instagram işlerini aynı disiplinle
yaptırır: önce düşün, en küçük eksiksiz değişikliği yap, çalıştırıp kanıtla, neyi denemediğini söyle.

Gövdeler Türkçedir; yabancı projelerde de işe yarayan skill'lerin açıklamasında İngilizce tetik sözleri vardır.
Tek kişilik bir stüdyoda her gün kullanılıyor (iş uygulamaları, web siteleri, üç YouTube kanalı).

## Ne farkı var

- **Kanıt olmadan "bitti" yok.** Skill'lerin çoğu çalıştırılan bir denetimle biter. Kitte 20'den çok denetleyici
  betik var (SQL migration riski, PR ön taraması, cron/launchd, Dockerfile ve Actions, log, CSV, mobil proje,
  film karesi, dudak senkronu…); bulgu varsa çıkış 1 verir ve kendi birim testiyle gelir.
- **Bilerek küçük.** Skill açıklamaları her oturumda yüklenir. Kit bunu ölçer (`araclar/aciklama.py rapor`),
  açıklamaların birbirinin isteğini çalıp çalmadığını 359 gerçek cümleyle sınar (`araclar/tetik.py`) ve aynı
  isteğe yarışan skill'leri birleştirir.
- **Tek "video ajanı" değil, film ekibi.** `yonetmen` skill'i ve 13 alt ajan: yapımcı, yapım amiri, senarist,
  olgu denetçisi, kör izleyici, görüntü yönetmeni, sanat yönetmeni, oyunculuk yönetmeni, istem yazarı,
  canlandırıcı, kurgucu, ses yönetmeni. Her biri tek alanı yazar, hiçbiri kendi işini onaylamaz.
- **Kendi film motoru.** `film-atolyesi` bir HTML sayfasını kare kare videoya çevirir: belirleyici kareler,
  12 görünüm, 9 harita stili, hareket kütüphanesi, 12 animasyon ilkesinden ölçülebilenlerin denetimi, teslim
  kontrolü. Node, Chrome ve ffmpeg dışında kurulum istemez.
- **Türkçe için yazılmış araçlar.** Kurulumsuz Türkçe dudak senkronu, hece ve kafiye ölçen söz aracı,
  yapay zekâ kokusu sayacı, ondalık virgüllü CSV tanıma.
- **Lisans kayıtlı.** Dışarıdan alınan her dosya ve fikir kaynağı, commit'i ve lisansıyla
  [KAYNAKLAR.md](KAYNAKLAR.md)'de. Dağıtım izni olmayan skill'ler depoda yoktur; işlevleri bakılmadan, tariften
  yeniden yazıldı.

![Dokuz harita stili: atlas, antika, gece, plan, el çizimi, kolaj, yalın, haber, nokta](gorseller/harita-stilleri.jpg)

## Kurulum

```bash
git clone https://github.com/baycemrak/ajan-kiti.git ~/ajan-kiti
```

```bash
bash ~/ajan-kiti/kur.sh
```

Klasör istediğiniz yerde olabilir; `kur.sh` kendi konumundan çalışır.

Betiği çalıştırmadan önce okuyun (her kit için geçerli kural). `kur.sh` şunları yapar, tekrar çalıştırmak güvenlidir:

- Skill ve ajanları `~/.claude/skills`, `~/.claude/agents`, `~/.codex/skills` ve Antigravity yapılandırmasına bağlar (symlink).
- Ortak ilkeleri `~/.claude/CLAUDE.md` ve `~/.codex/AGENTS.md` içine işaretli tek blok olarak yazar.
- Aynı adlı kendi dosyanızı atlar; kitten çıkarılmış skill'lerin kırık bağlantılarını temizler.

| Komut | Ne yapar |
| --- | --- |
| `bash kur.sh --paket cekirdek,tasarim` | Yalnız seçilen paketleri kurar |
| `bash kur.sh --kontrol` | Hiçbir şey kurmadan her skill'in ad, açıklama ve YAML geçerliliğine bakar |
| `bash kur.sh --kaldir` | Yalnız kitin eklediklerini kaldırır |
| `cd ~/ajan-kiti && git pull && bash kur.sh` | Günceller |

Klasörü silmeyin: araçlar oradaki dosyalara bağlıdır. Ayrı bir `CLAUDE_CONFIG_DIR` kullanıyorsanız `--claude "DIZIN"`.
Codex `~/.agents/skills`'i de okur; kit ikisine birden kurulursa her skill iki kez görünür.

**Claude Code eklentisi olarak:** `claude plugin marketplace add baycemrak/ajan-kiti`, sonra
`claude plugin install ajan-kiti@ajan-kiti`. Eklenti dosyaları `claude plugin validate` ile doğrulandı; pazardan
kurulum henüz denenmedi. Eklenti ortak ilkeleri (`global/`) taşımaz ve adlar `ajan-kiti:` önekiyle gelir;
`kur.sh` ile birlikte kurulursa her skill iki kez görünür.

**Windows:** `powershell -ExecutionPolicy Bypass -File kur.ps1` (gerçek Windows'ta denenmedi).

**Kapsam:** kit yerel Claude Code, Codex ve Antigravity içindir. claude.ai bulut oturumları ve Cowork bu klasörü görmez.

## İçindekiler

`global/DISIPLIN.md` (çalışma disiplini) ve `global/AGENTS.md` (ortak ilkeler + "hangi skill ne zaman" tablosu)
her oturumda yüklenir. Gerisi yalnız iş ona uyduğunda açılır.

### Yazılım ve otomasyon — `skills/cekirdek/` (23)

| İş | Skill |
| --- | --- |
| Plan, belirsiz isteği netleştirme, alan dili | `is-plani` · `sorgula` · `domain-modeling` |
| Yazım | `tdd` · `kaynaga-dayan` (dış API'yi belgeye dayandır) · `entegrasyon-guvencesi` |
| İnceleme ve denetim | `inceleme` · `denetim` · `uzman-inceleme` (9 uzman rol) · `kuskucu` (çürütme) |
| Hata ve kanıt | `hata-ayiklama` · `kanitla-bitir` · `e2e-test` |
| Veritabanı ve yayın | `migration-guvenligi` · `dagitim` · `gozlemlenebilirlik` · `mobil` |
| İnsansız çalıştırma | `otomasyon` (cron/launchd/Actions, başsız ajan, kilit, nabız) |
| Veri ve iş | `veri-analizi` · `is-paneli` |
| Süreç | `pr-disiplini` · `devir` (oturumlar arası) · `ajan-yazimi` (CLAUDE.md, skill yazmak) |

### Web tasarımı — `skills/tasarim/` (7)

`design-taste-frontend` (herkese açık sayfa, slop karşıtı) · `hallmark` · `ui-ux-pro-max` (sıfırdan tasarım sistemi) ·
`frontend-design` · `web-design-guidelines` · `web-ui-standard` (animasyon ve dış bileşen politikası) ·
`kaydirmali-site` (videoyu kaydırdıkça oynatan sayfa)

### SEO — `skills/seo/` (6)

`kanitli-seo` · `schema` · `programmatic-seo` · `site-architecture` · `kaynakli-icerik` · `isletme-gorunurlugu`

### Video, animasyon, ses — `skills/video/` (31)

| İş | Skill |
| --- | --- |
| Yönetim (giriş noktası) | `yonetmen`: defter, plan listesi, 14 çizim stil kartı, aday turnuvası, denetim |
| Anlatım ve metin | `dopamin` (tutma, ritim) · `anlatim-atolyesi` (33 rehber, yapay iz sayacı) |
| Kodla film | `film-atolyesi` · `nesne-filmi` · `tek-plan-hareket` · `vox-explainer` · `el-cizimi-animasyon` · `gbro-collage-broll` · `lemo-opuscar` |
| HyperFrames ve Remotion | `hyperframes` (+ `-cli` · `-registry` · `media-use` · `reverse-any-video` · `style-sampling` · `slideshow` · `remotion-to-hyperframes` · `figma`) · `remotion-rehberi` · `video-shotcraft` |
| 3B | `blender-3d` (94 rehber) |
| Görsel/video modeli istemi | `boyali-kisa-film` |
| Kurgu | `video-use` (konuşarak kurgu) · `openmontage` |
| Ses ve müzik | `earshot` · `real-sound` · `sfxwright` · `voicestudio` · `muzik` (Türkçe söz ölçümü, kayıt denetimi) |
| Konuşan karakter | `dudak-senkronu` (Türkçe, kurulumsuz) |

### YouTube ve Instagram — `skills/youtube/` (13)

`kapak` (dört aday, rakiplerin arasında kör turnuva) · `yt-package` · `yt-script` · `yt-chapters` · `yt-shorts` ·
`yt-edit` · `yt-retention` · `yt-viral` · `ig-profile` · `ig-audit` · `ig-caption` · `short-video-distribution` ·
`kisa-video` (TikTok, Reels, Shorts: resmî kaynaklı platform farkları, tek istek, yem kuralı ve denetleyicisi)

### Alt ajanlar — `agents/claude/` (25)

- **Film ekibi:** `yonetmen` · `yapimci` · `yapim-amiri` · `senarist` · `olgu-denetcisi` · `izleyici` ·
  `goruntu-yonetmeni` · `sanat-yonetmeni` · `oyunculuk-yonetmeni` · `istem-yazari` · `canlandirici` · `kurgucu` · `ses-yonetmeni`
- **Kod:** `gelistirici` · `inceleyici` · `kuskucu`
- **Uzman incelemesi:** `guvenlik-denetcisi` · `hiz-muhendisi` · `kor-nokta-avcisi` · `tasarim-direktoru` ·
  `urun-stratejisti` · `yaratici-stratejist` · `trafik-uzmani` · `donusum-uzmani` · `yonetim-kurmayi`

Claude'da alt ajan olarak kurulur; Codex'te aynı roller `uzman-inceleme` skill'i üzerinden okunur.

## Nasıl kullanılır

Skill'ler iş ona uyunca kendiliğinden açılır; adını yazmak da yeter. Örnek cümleler:

| Söylediğiniz | Açılan |
| --- | --- |
| "Bu PR'ı incele, doğru mu yapılmış" | `inceleme` |
| "Test kırmızı, neden" | `hata-ayiklama` |
| "Bu rapor her sabah 7'de kendi çalışsın" | `otomasyon` |
| "Kolonu silen migration'ı güvenli yap" | `migration-guvenligi` |
| "Dönüşüm %2,1'den %2,6'ya çıktı, fark gerçek mi" | `veri-analizi` |
| "Landing page jenerik duruyor" | `design-taste-frontend` |
| "Çizgi film yap" / "sahneyi onayla" | `yonetmen` |
| "Karakter konuşsun, ağız sese uysun" | `dudak-senkronu` |
| "Bu videoya dört kapak fikri, hangisi tıklanır" | `kapak` |

Uçtan uca kod işi: `is-plani` → `gelistirici` → `inceleyici` → (yüksek riskte) `kuskucu` → `kanitla-bitir`.
Herkese açık site: `site-architecture` → `design-taste-frontend` → `kaynakli-icerik` → `schema` → `kanitli-seo` → `kanitla-bitir`.

Denetleyiciler ajan olmadan da çalışır:

```bash
python3 skills/cekirdek/migration-guvenligi/betik/riskli_sql.py migrations/
```

```bash
python3 skills/cekirdek/veri-analizi/betik/veri_tani.py tani satis.csv --anahtar siparis_no
```

```bash
python3 skills/video/dudak-senkronu/betik/dudak.py cevir --metin "Merhaba dünya" --wav ses.wav --fps 24 -o agiz.json
```

## Kitin kendi denetimi

| Komut | Neyi gösterir |
| --- | --- |
| `bash kur.sh --kontrol` | Her skill'in ad/açıklama/YAML geçerliliği |
| `python3 araclar/aciklama.py rapor` | Her oturumda yüklenen açıklama bütçesi |
| `python3 araclar/tetik.py rapor` | Açıklamalar arası sözcük çakışması (359 sorgu) |
| `python3 araclar/tetik.py istem` → model → `puanla --secim` | Gerçek bir modelin hangi skill'i seçtiği (API anahtarı gerekmez) |
| `python3 -m unittest discover -s testler` | Tetik puanlayıcısı ve eklenti dosyaları |

Aynı denetimler her push'ta `.github/workflows/kontrol.yml` ile çalışır. Son ölçümler ve bilinen sınırlar:
[`kayit/`](kayit/).

## Durum ve sınırlar

- macOS'ta Claude Code, Codex ve Antigravity ile denendi. Windows betiği denenmedi.
- Denetleyicilerin eşikleri başlangıç değeridir; çoğu sentetik örneklerle ayarlandı. Her skill hangi iddiasının
  doğrulanmadığını kendi dosyasında söyler.
- Yeni skill'lerin bir bölümü (`mobil`, `dagitim`, `gozlemlenebilirlik`, `veri-analizi`, `dudak-senkronu`)
  henüz gerçek bir projede kullanılmadı.
- Skill gövdeleri Türkçe; İngilizce gövde yok.

## Kitin dışında kalanlar

| Ne | Neden | Nasıl |
| --- | --- | --- |
| Dış programlar (HyperFrames, Blender, whisper.cpp, VoiceStudio…) | Kendi depolarından kurulur | [`ARACLAR.md`](ARACLAR.md) |
| Ağır kütüphaneler (ör. lemo-opuscar film kütüphanesi) | Depoyu şişirir | `~/.config/ajan-kiti/dis-depolar/` altına klonlanır (bkz. `ARACLAR.md`) |
| MCP sunucuları ve API anahtarları | Kişisel | Kaynak deposundan kurun; anahtar kite ya da commit'e yazılmaz |
| Hesap eklentileri (claude.ai, Codex) | Hesapla gelir | Aynı hesapla giriş |
| İş verisi, proje hafızası, `settings.json` | Kişisel ve projeye özgü | Projenin kendi belgelerinde |

Projeye özgü kurallar ("ERP salt okunur" gibi) kite konmaz; projenin kendi `CLAUDE.md` / `AGENTS.md` dosyasında
kalır ve çelişkide o kazanır.

## Katkı: yeni skill ya da ajan

1. `skills/<paket>/<ad>/SKILL.md`: `name` klasör adıyla aynı, `description` "ne + ne zaman" (Türkçe tetik
   sözleriyle, en çok 1024 karakter). Yazım kuralları `ajan-yazimi` skill'inde. Ajan: `agents/claude/<ad>.md`.
2. Betik varsa yalnız standart kütüphane, bulgu varsa çıkış 1, yanında başarısız olabilen birim testi.
3. `global/AGENTS.md` tablosuna bir satır; `testler/tetik.tsv`'ye en az iki sorgu ve bir komşu ayırt etme satırı.
4. `bash kur.sh --kontrol`, `python3 araclar/tetik.py kontrol`, sonra gerçek bir görevde deneyin.
5. Dışarıdan alındıysa `KAYNAKLAR.md`'ye kaynak, commit ve lisans; betiklerini önce okuyun.

Kararlar ve arkasındaki araştırma: [`DEGERLENDIRME.md`](DEGERLENDIRME.md), [`kayit/`](kayit/).

## Lisans

Kitin kendi yazımı [MIT](LICENSE). Dışarıdan alınan malzeme kendi lisansını korur:
[`KAYNAKLAR.md`](KAYNAKLAR.md) ve `lisanslar/`.
