# Kullandığımız araçlar

Skill'lerin çalıştırdığı dış programlar ve kütüphaneler. Kodları burada durmaz, kendi depolarından kurulur.
Commit, 25.12.2026'da bu bilgisayarda kurulu olan sürümdür. Skill'lerin kökeni ve lisansları: [`KAYNAKLAR.md`](KAYNAKLAR.md).

Dış depo klonları `~/.config/ajan-kiti/dis-depolar/<depo>/` altında aranır (earshot, lemo-opuscar, OpenMontage, video-shotcraft, video-use, Visualize).
Klonları başka yerde tutuyorsan bu yolu oraya sembolik bağ yap: `ln -s <klasörün> ~/.config/ajan-kiti/dis-depolar`.

## Tek komutla kur

Skill'lerin klonunu beklediği altı depo `araclar/dis_araclar.py` ile alınır (yalnız Python 3.9+ ve git ister; macOS, Linux
ve Windows'ta aynı betik). Sıra: plan, kur, kontrol.

| Komut | Ne yapar |
|---|---|
| `python3 araclar/dis_araclar.py` | Plan: ne, nereye, yaklaşık boyut, lisans. Hiçbir şey yazmaz |
| `python3 araclar/dis_araclar.py --kur earshot video-use` | Adı verilenleri klonlar (`--kur hepsi`: altısı da, toplam ~930 MB) |
| `python3 araclar/dis_araclar.py --kontrol` | Klonlar yerinde ve doğru commit'te mi; git, node (22.19+, HyperFrames için; eskiyse `ESKİ` yazar), ffmpeg, whisper-cli, magick, blender, `cizgi-film-motoru` için c++, pkg-config ve Cairo (`pkg-config --exists cairo`) var mı. Python paketlerine (numpy, Pillow, scipy) bakmaz; onlar skill'in sanal ortamındadır. Eksik için kurma komutunu yazar, kendisi kurmaz. Çıkış 0 tam, 1 eksik ya da eski |

Betik yalnız sığ klon alır (`git fetch --depth 1 <commit>`), tablodaki 40 haneli commit'e geçer ve `HEAD`'in onunla
birebir tuttuğunu doğrular. Klonlanan deponun hiçbir betiğini, `npm install` ya da `pip install` adımını çalıştırmaz:
aşağıdaki adımı ekrana yazar, okuyup kendin atarsın. Var olan klasörü ezmez; commit farklıysa söyler. Anahtar istemez.
Kök `AJAN_KITI_DIS_DEPOLAR` ortam değişkeniyle değişir (`~` açılır). Tablo: [`araclar/dis-araclar.tsv`](araclar/dis-araclar.tsv);
adresi `https://` ile başlamayan satır reddedilir.

| Depo | İsteyen skill | Klondan sonra elle atılacak adım | Dikkat |
|---|---|---|---|
| earshot | `earshot`, `real-sound` | Klonda `python3.12 -m venv .venv && .venv/bin/pip install -e .` (skill'ler `.venv/bin/earshot` bekler). Dinleme komutları `[listen]` ekini ister: ~2,2 GB model, ayrı karar | — |
| huashu-motion | `huashu-motion` | Yok (Node 22+, ffmpeg, Chrome) | Müzik ve çalgı paketleri isteğe bağlı iner |
| lemo-opuscar | `lemo-opuscar` | Kabuk profiline `export LEMO_OPUSCAR_HOME=<klon>`; paketler için skill'in `scripts/setup.sh deps` betiği (npm, pip, Playwright indirir) | Stil belgeleri CC BY-NC 4.0: ticari olmayan |
| OpenMontage | `openmontage` | O klasörde ayrı oturum; `pip install -r requirements.txt` ve `remotion-composer` içinde `npm install`. Bu kitte kurulup çalıştırılmadı | AGPL-3.0 |
| video-shotcraft | `video-shotcraft` | İlk gerçek işte klonda `npm install` | Remotion 3 kişiden büyük ekipte ücretli; depodaki Mixkit müzikleri ayrı lisanslı |
| video-use | `video-use` | Klonda `python3 -m venv .venv && .venv/bin/pip install -e .` (skill `.venv/bin/python` bekler) | — |
| Visualize | `visualize` | Klonda `node scripts/setup.mjs` (Node 24+) | Ortak galeriye yayımlama yalnız açık istekle |

Tabloda olmayanlar klon istemez: HyperFrames skill'leri kendi CLI'sini `npx` ile çağırır; `blender-3d` ve
`gbro-collage-broll` rehber ve betikleriyle kitin içindedir; python-audio-separator'ı hiçbir skill çağırmaz.
Windows'ta sanal ortam yolu `.venv\Scripts\` olur; skill notlarındaki `.venv/bin/` yolları macOS ve Linux içindir.

## Araç listesi

| Araç | Ne için | Kitteki skill | Kaynak (commit) | Lisans |
|---|---|---|---|---|
| HyperFrames | HTML'den video | `hyperframes` ve ailesi | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (v0.10.80, 8913247) | Apache-2.0 |
| VoiceStudio | Yerel seslendirme, transkript | `voicestudio` | [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) (v0.5.8) | AGPL-3.0; modeller ayrı |
| OmniVoice | VoiceStudio'nun ses modeli | `voicestudio` | [k2-fsa/OmniVoice](https://github.com/k2-fsa/OmniVoice) | Ağırlıklar CC-BY-NC (ticari olmayan) |
| Motion | Web arayüzü animasyonu | `web-ui-standard` | [motion.dev](https://motion.dev) | Kaynağına bak |
| ElevenLabs MCP | Onaylı metnin son sesi | — | [elevenlabs/elevenlabs-mcp](https://github.com/elevenlabs/elevenlabs-mcp) (c6dc168) | MIT; hizmet ücretli, anahtar kite yazılmaz |
| Huashu Motion | Ürün ve kampanya tanıtım filmi | `huashu-motion` | [alchaincyf/huashu-motion](https://github.com/alchaincyf/huashu-motion) (eae3d7f) | MIT; GSAP kendi lisansında |
| Lemo-Opuscar | Hazır film stilleri | `lemo-opuscar` | [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (439b98a) | Kendi lisansı |
| OpenMontage | Arşiv görüntüsünden montaj | `openmontage` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) (ba0f204) | AGPL-3.0 |
| earshot | Kodla ses efekti | `earshot` | [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (7a7f7c5) | MIT |
| video-use | Ham kaydı kurgulama | `video-use` | [browser-use/video-use](https://github.com/browser-use/video-use) (43cfc56) | MIT |
| video-shotcraft | Plan kartları, ritme kesme | `video-shotcraft` | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (4f563b9) | Apache-2.0 |
| Visualize | Etkileşimli 3B mekanizma dersi | `visualize` | [Aaryan1524/Visualize](https://github.com/Aaryan1524/Visualize) (7acb74b) | MIT |
| python-audio-separator | Vokal/çalgı ayırma | — | [nomadkaraoke/python-audio-separator](https://github.com/nomadkaraoke/python-audio-separator) (3f93d6c) | MIT |
| Remotion | React ile video | `remotion-rehberi` | [remotion-dev/remotion](https://github.com/remotion-dev/remotion) (4.0.551 belgeleri) | 3 kişiye kadar ücretsiz, üstü ücretli |
| three.js | 3B nesne filmi, uçuş küresi | `nesne-filmi`, `film-atolyesi` | [mrdoob/three.js](https://github.com/mrdoob/three.js) | MIT |
| Blender | 3B sahne, render | `blender-3d`, `yonetmen` | [blender.org](https://www.blender.org) (5.2 LTS) | GPL |
| whisper.cpp | Yerel transkript, kelime zamanı | `dudak-senkronu`, `video-use`, `yt-chapters` | [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) (1.9.6, Homebrew) | MIT; model dosyası ayrı indirilir |
| ImageMagick | Görsel dönüştürme | `hyperframes-cli` | [imagemagick.org](https://imagemagick.org) (7.1.2-38, Homebrew) | ImageMagick lisansı |
| Cairo | 2B vektör çizim kitaplığı (motorun kalemi) | `cizgi-film-motoru` | [cairographics.org](https://www.cairographics.org) (1.18.4, Homebrew) | LGPL-2.1 ya da MPL-1.1 |
| numpy · Pillow · scipy | Dizi, resim okuma/yazma, iz sürme | `cizgi-film-motoru` | [numpy.org](https://numpy.org) · [python-pillow.org](https://python-pillow.org) · [scipy.org](https://scipy.org) (pip) | BSD-3 · MIT-CMU · BSD-3 |
| ffmpeg | Video/ses işleme, kare okuma | `film-atolyesi`, `cizgi-film-motoru`, `yonetmen` (stil ölçeri), ses skill'leri | [ffmpeg.org](https://ffmpeg.org) | LGPL/GPL (derlemeye göre) |
