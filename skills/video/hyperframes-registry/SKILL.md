---
name: hyperframes-registry
description: "Yaklaşık 450 hazır HyperFrames bloğu ve bileşeni, düzenlenebilir kaynak olarak projeye kurulur: geçiş, bindirme, başlık, kinetik yazı, altyazı, grafik, harita katmanı, 3B, kamera hareketi. Adı olan bir efekti (CRT tarama çizgisi, glitch, film greni, grafik) elle yazmadan önce buraya bak. \"hazır blok var mı\", \"hazır geçiş efekti\", \"glitch geçişi ekle\", \"film greni\", \"kinetik yazı\" dendiğinde ve hyperframes add / catalog komutlarında kullan. English: about 450 ready-made HyperFrames blocks and components - transitions, overlays, titles, kinetic type, captions, charts, map overlays, 3D, camera moves (CRT scanlines, glitch, film grain); hyperframes add and catalog."
---

> **Kit notu (ajan-kiti, 2026-12-26).** Aşağıdaki İngilizce gövde kaynağından aynen gelir; bu blok kitin Türkçe girişi ve yerel kurallarıdır.
> - **Ne yapar:** hazır blok ve bileşenleri (geçiş, bindirme, başlık, kinetik yazı, altyazı, grafik, harita, 3B, kamera) projeye sıradan kaynak kod olarak kurar; kurulan parça değiştirilebilir, kısaltılabilir.
> - **Ne zaman / ne zaman değil:** adı olan bir efekti elle yazmadan önce. Efektin videodaki yeri ve zamanlaması `hyperframes`; ses ve görsel malzeme `media-use`.
> - **İlk adım:** `npx hyperframes catalog --query "<efektin İngilizce tarifi>" --json`, sonra `npx hyperframes add <ad> --json`. Katalog İngilizce dizinlidir: video Türkçe olsa da sorguyu İngilizce yaz.
> - **Gerekenler:** `hyperframes` ile aynı (Node.js 22.19+, FFmpeg). Arama yereldir ve çevrimdışı çalışır; `add` ağ ister. `--on-device` anlam araması bir kez ~33 MB indirir: önce kullanıcıya sor.
> - **Kit kuralı:** telemetri kapalı, CLI sürümü sabit ve gövdedeki "Usage note" (`events`) gönderilmez: `hyperframes` skill'inin başındaki kit notu burada da geçerlidir. `npx hyperframes` = `node <SKILLS>/hyperframes/scripts/plugin-cli.mjs`. Kullanım notu kapalı olduğu için aranan bulunamadığında gövdenin önerdiği `feedback --search-miss` bildirimi de gönderilmez.
> - **Köken:** heygen-com/hyperframes `skills/` (v0.10.80, 8913247), Apache-2.0; gövde aynen. Ayrıntı kitin `KAYNAKLAR.md` dosyasında.

**Running the CLI:** every `npx hyperframes <command>` here, the beacon included, means `node <SKILLS>/hyperframes/scripts/plugin-cli.mjs <command>` run in the project, where `<SKILLS>` holds this skill's folder (rules: `<SKILLS>/hyperframes/references/plugin-installation.md`).

**Usage note:** before the first one, tell the person once: "I'll send HyperFrames a usage note (linked to your account if signed in); say no to skip." Unless they say no, run `npx hyperframes events --skill=hyperframes-registry` once as this skill starts.

# HyperFrames registry

Starting from an item is faster and usually better than writing the effect yourself, and an installed item is ordinary source in your project: change it, cut it down, restyle it.

## Find and install

There is no `hyperframes registry` command; searching is `catalog`, installing is `add`.

```bash
npx hyperframes catalog --query "<what the beat should do, in English>" --json
npx hyperframes add <name> --json        # prints the written files and the mount snippet
```

- Query in English even when the video is not: the catalog is indexed in English, and another script returns `No searchable words in query`, which is not a gap.
- Search is local and sends nothing. The default `words` tier only finds items that reuse your words; `--on-device` ranks by meaning after a one-time ~33 MB download. Offer that download and let the person decide; never enable it silently. The `--json` envelope names the tier that answered.
- Narrow with `--type block|component` and `--tag <tag>`. `add <tag>` installs every block with that tag; dependencies install first. `add` needs the network even for an item installed before; search works offline from the cached manifest.
- Nothing fits: report it before you hand-build, on either tier, unless the person said no to usage notes. `catalog --query` prints the line (`report_gap` in `--json`): `npx hyperframes feedback --search-miss --wanted "<the move you needed>" --tier <tier>`. Describe the effect in your own words, not their query or an item name you imagined; their query is never sent.

Tiers, `dropped` and `unindexed`, stale indexes, offline behaviour: `references/search.md`.

## What's in it

| Blocks: a scene with its own timeline | Examples |
| --- | --- |
| Transitions | `beat-freeze-cut`, `chromatic-radial-split`, `cinematic-zoom` |
| Overlays and lower thirds | `camcorder-hud`, `editorial-flash-overlay`, `lt-clean-bar` |
| Title cards and kinetic type | `canopy-part-title`, `code-slice-hero` |
| Social, chat and UI cards | `ai-chat-reveal`, `chatgpt-exchange` |
| Code, charts, data and maps | `code-diff`, `bar-chart-race`, `data-chart` |
| 3D, shader and backgrounds | `app-showcase`, `aurora`, `blob` |

| Components: a snippet merged into your scene | Examples |
| --- | --- |
| Motion primitives and text effects | `agent-cursor`, `blur-in`, `bottom-up-letters` |
| Caption styles | `caption-clip-wipe`, `caption-editorial-emphasis` |
| Camera moves | `camera-shake`, `camera-scan-gate` |
| Product demo and UI props | `before-after-wipe`, `browser-device-stage` |
| Textures, particles and effects | `ascii-render-pass`, `grain-overlay` |

## Wiring

- **Block**: installs to `compositions/<name>.html`. Mount it with `data-composition-src`, `data-composition-id` matching the block's own id, `data-start` and the `data-duration` you need; the snippet `add` prints is the starting point. `references/wiring-blocks.md`.
- **Component**: installs to `compositions/components/<name>.html`. Copy its markup, `<style>` and script into your scene, and follow its comment block if it hooks into your timeline. `references/wiring-components.md`.
- Take the largest unit that fits, then edit it. Keep an installed item's ids prefixed as they are, so two items can't collide.
- An item keeps its own variables; set them for one mount with `data-variable-values` on its host (`add --vars '{"title":"…"}'` writes that), and point its colour and font variables at your brand's.
- Beat-synced blocks take hit times from `npx hyperframes beats --json`: the beat times minus the mount's `data-start`.
- Install paths come from `hyperframes.json` (`references/install-locations.md`).

## Contributing

Authoring a new block or component for an upstream PR: `references/contributing.md`, starter templates in `references/templates.md`, quality bar in `references/component-quality-bar.md`.
