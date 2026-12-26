# Kullandığımız araçlar

Skill'lerin çalıştırdığı dış programlar ve kütüphaneler. Kodları burada durmaz, kendi depolarından kurulur.
Commit, 25.12.2026'da bu bilgisayarda kurulu olan sürümdür. Skill'lerin kökeni ve lisansları: [`KAYNAKLAR.md`](KAYNAKLAR.md).

Dış depo klonları `~/.config/ajan-kiti/dis-depolar/<depo>/` altında aranır (earshot, lemo-opuscar, OpenMontage, video-shotcraft, video-use).
Klonları başka yerde tutuyorsan bu yolu oraya sembolik bağ yap: `ln -s <klasörün> ~/.config/ajan-kiti/dis-depolar`.

| Araç | Ne için | Kitteki skill | Kaynak (commit) | Lisans |
|---|---|---|---|---|
| HyperFrames | HTML'den video | `hyperframes` ve ailesi | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (ef8726b) | Apache-2.0 |
| VoiceStudio | Yerel seslendirme, transkript | `voicestudio` | [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) (v0.5.8) | AGPL-3.0; modeller ayrı |
| OmniVoice | VoiceStudio'nun ses modeli | `voicestudio` | [k2-fsa/OmniVoice](https://github.com/k2-fsa/OmniVoice) | Ağırlıklar CC-BY-NC (ticari olmayan) |
| Motion | Web arayüzü animasyonu | `web-ui-standard` | [motion.dev](https://motion.dev) | Kaynağına bak |
| ElevenLabs MCP | Onaylı metnin son sesi | — | [elevenlabs/elevenlabs-mcp](https://github.com/elevenlabs/elevenlabs-mcp) (c6dc168) | MIT; hizmet ücretli, anahtar kite yazılmaz |
| Lemo-Opuscar | Hazır film stilleri | `lemo-opuscar` | [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (439b98a) | Kendi lisansı |
| OpenMontage | Arşiv görüntüsünden montaj | `openmontage` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) (ba0f204) | AGPL-3.0 |
| earshot | Kodla ses efekti | `earshot` | [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (7a7f7c5) | MIT |
| video-use | Ham kaydı kurgulama | `video-use` | [browser-use/video-use](https://github.com/browser-use/video-use) (43cfc56) | MIT |
| video-shotcraft | Plan kartları, ritme kesme | `video-shotcraft` | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (4f563b9) | Apache-2.0 |
| python-audio-separator | Vokal/çalgı ayırma | — | [nomadkaraoke/python-audio-separator](https://github.com/nomadkaraoke/python-audio-separator) (3f93d6c) | MIT |
| Remotion | React ile video | `remotion-rehberi` | [remotion-dev/remotion](https://github.com/remotion-dev/remotion) (4.0.551 belgeleri) | 3 kişiye kadar ücretsiz, üstü ücretli |
| three.js | 3B nesne filmi, uçuş küresi | `nesne-filmi`, `film-atolyesi` | [mrdoob/three.js](https://github.com/mrdoob/three.js) | MIT |
| Blender | 3B sahne, render | `blender-3d`, `yonetmen` | [blender.org](https://www.blender.org) (5.2 LTS) | GPL |
| whisper.cpp | Yerel transkript, kelime zamanı | `dudak-senkronu`, `video-use`, `yt-chapters` | [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) (1.9.6, Homebrew) | MIT; model dosyası ayrı indirilir |
| ImageMagick | Görsel dönüştürme | `hyperframes-cli` | [imagemagick.org](https://imagemagick.org) (7.1.2-38, Homebrew) | ImageMagick lisansı |
| ffmpeg | Video/ses işleme, kare okuma | `film-atolyesi`, `yonetmen` (stil ölçeri), ses skill'leri | [ffmpeg.org](https://ffmpeg.org) | LGPL/GPL (derlemeye göre) |
