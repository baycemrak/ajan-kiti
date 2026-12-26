---
name: lemo-opuscar
description: "Tamamen kodla yapılan kısa filmi Lemo-Opuscar kitaplığının stillerinden biriyle yönetir ve üretir (ör. yağlı boya, suluboya, Ukiyo-e, uydu brifingi, ürün sökümü). Kullanıcı adı verilen bir stilde video, kısa film, tanıtım, açıklayıcı ya da animasyon istediğinde; uydu görüntüsü, lazer tarama, CAD ya da arşiv taraması gibi gerçek malzemeden açıklayıcı kurarken; stil seçtirirken ya da kişi kendi stilini kurarken kullan: \"yağlı boya stilinde kodla film\", \"suluboya stilinde kısa film\", \"Ukiyo-e stilinde kısa film\", \"hangi film stilleri var\", \"kendi film stilimi kur\". Var olan videoyu kesmek, kırpmak, dönüştürmek için değil. English: direct and produce a short film made entirely in code in a Lemo-Opuscar style (Impasto Oil Painting 油画厚涂, Watercolor Brush 水彩笔刷, Ukiyo-e 浮世绘, Satellite Briefing 卫星简报, Exploded Teardown 产品拆解); a video, film, short, promo, explainer or animation (视频、短片、动画、宣传片) in a named style; \"which film styles are there\"."
---

> **Kit notu (ajan-kiti, 2026-12-26; ilk not 2026-11-30).** Aşağıdaki İngilizce gövde kaynağından aynen gelir; bu blok kitin Türkçe girişi ve yerel kurallarıdır.
> - **Ne yapar:** tamamen kodla yapılan kısa filmi Lemo-Opuscar kitaplığının stillerinden biriyle yönetir. Bu skill kitaplığı getirir ve işi onun kılavuzlarına (`$LIB/AGENTS.md`) devreder.
> - **Ne zaman / ne zaman değil:** adı verilen bir stilde film, açıklayıcı ya da animasyon istendiğinde; stil seçtirirken; kişi kendi stilini kurarken. Var olan videoyu kesmek `video-use`; bir dizinin stilinde bölüm `style-sampling`; filmin fikri ve plan listesi `yonetmen`.
> - **İlk adım:** `export LEMO_OPUSCAR_HOME="$HOME/.config/ajan-kiti/dis-depolar/lemo-opuscar"`, sonra `sh "<skill klasörü>/scripts/setup.sh"`; son satırı `LIB=<yol>` verir. Ardından `$LIB/AGENTS.md`.
> - **Gerekenler:** git, Node, ffmpeg, Python (eksik olanı betik listeler; sistem yazılımını kendin kurma). `setup.sh deps` npm/pip/Playwright indirir: ilk kez çalıştırmadan önce kullanıcıya söyle. ✦ işaretli stiller kullanıcının sağladığı bir görsel üretici ister; onun lisansı projenin kaynak kaydına yazılır. Kitin dış araç listesi `ARACLAR.md`; dış araçları `araclar/dis_araclar.py` kurar.
> - **Kit kuralı:** kitaplık `~/lemo-opuscar` yerine yukarıdaki sabit klonda durur (kit 439b98a ile denendi). Klon elle ya da kitin betiğiyle kurulduysa `setup.sh` onu güncellemez, yükseltme elledir; klasör boşken `setup.sh` kendisi indirirse (`lemo.managed=true`) her çalıştırmada `main` dalına eşitler. Demo filmlerdeki Edge/Doubao TTS anlatımları hiçbir lisansın kapsamında değildir, yeniden kullanılmaz; ses için yerel Kokoro ya da projenin onaylı sesi.
> - **Lisans (klondaki `LICENSE`, 439b98a):** kod MIT. Belgeler — her `.md` (stil belgeleri, kılavuzlar ve bu `SKILL.md` dahil) ve görsel üretim istemleri — **CC BY-NC 4.0**: atıfla ("Lemo-Opuscar by Lemomo (LemoLab)", depo ve lisans bağlantısı, değişiklik belirtilerek) ticari olmayan paylaşım ve uyarlama serbesttir. Ek izinle belgeler kendi filmlerin için (ticari ve müşteri filmleri dahil) okunur, uyarlanır ve o filmin teslim dosyalarına konabilir. Belgeleri satmak ya da ticari bir ürün/hizmetin içine koymak ayrı ticari lisans ister. Kitaplıkla yaptığın filmler senindir (ticari dahil), kredi gerekmez; içindeki üçüncü taraf malzeme kendi şartında kalır.
> - **Köken:** "Lemo-Opuscar by Lemomo (LemoLab)", https://github.com/lemomo-ai/lemo-opuscar `plugin/skills/lemo-opuscar` (439b98a); bu dosya [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) altındadır, kitin MIT lisansı onu kapsamaz. Değişiklik: açıklama (description) Türkçeleştirildi ve bu not eklendi; gövde aynen. Ayrıntı kitin `KAYNAKLAR.md` dosyasında.

# Lemo-Opuscar

The styles, guides and tools live in the Lemo-Opuscar library (github.com/lemomo-ai/lemo-opuscar). This skill fetches it and hands you over to it.

1. **Get the library.** Run `sh "<skill base directory>/scripts/setup.sh"`. It clones or updates the library (default `~/lemo-opuscar`; a clone the user is standing in is used as it is), lists any missing system tools (Node, ffmpeg, Python) and prints `LIB=<path>` on its last line.
2. **Install the core tools early.** Start `sh "<skill base directory>/scripts/setup.sh" deps` right away, in the background if you can: it takes a few minutes the first time. Add `deps voice` or `deps music` later, only if the film needs them (`$LIB/TECHNIQUE.md` §1). Report missing system tools (Node, ffmpeg, Python) in your one round of questions; don't install system software yourself. A style marked ✦ also needs an image generator the user provides (`$LIB/AGENTS.md`, Workflow, Brief). Packages a style needs (its `STYLE.md` lists them) you install yourself, into the project folder.
3. **Follow the library.** Read `$LIB/AGENTS.md` and do what it says, starting with **Start** (the user's own styles in `~/lemo-my-styles/`; when they started the skill without writing anything, the language question first, then the ways in): finding the style or making their own, the one round of questions, the treatment, production and delivery.

What changes in skill mode:

| | |
|---|---|
| Project folder | `<name>/` in the folder the user started from (lowercase letters, digits, hyphens; avoid `#` and `?` in the path). Wherever the guides say `films/<name>/`, read this folder |
| Running tools | from `$LIB`, with the project's absolute path: `cd "$LIB" && node core/render/still.mjs "<project>" 1.5 3` |
| Library files in pages | absolute URLs: `/core/lib.js`, `/node_modules/three/…` (the project is served at `/@film/`) |
| Library files in scripts and `build.sh` | `$LIB/…`, with `LIB=<path>` at the top of `build.sh`; never `../..` |
| Demo source | not downloaded. `sh "<skill base directory>/scripts/setup.sh" demo <slug>`, only after your `TREATMENT.md` is written, to read its techniques; it is not meant to be rendered. An Edit & Documentary style is the exception: fetch it before the treatment to use the material tools its `STYLE.md` names in `demo/tools/` (`$LIB/AGENTS.md`, "Treatment first") |

Deliver what `$LIB/DIRECTOR.md` §11 lists, in the project folder, and tell the user where it is.
