# 2026-12-12 — alamin.8020ai "7 Claude animation skills" gönderisi

Kaynak: Instagram `p/Dg0NxX9kSWk` (8 slaytlık carousel, 11.12.2026). Depolar scratchpad'e klonlanıp okundu.

| # | Skill (depo, commit) | Karar | Neden |
| --- | --- | --- | --- |
| 1 | Remotion Best Practices (remotion-dev/skills, 95b307d) | alınmadı | Motor HyperFrames; Remotion kodu için `remotion-to-hyperframes` var. |
| 2 | Manim Video (affaan-m/everything-claude-code) | alınmadı | 01.12 ve 08.12 turlarında da elendi; HyperFrames aynı işi görüyor. |
| 3 | Motion Graphics Skill Pack (charlie947/motion-graphics-skills, 229022e, MIT) | **`vox-explainer` alındı** | Kaynak zorunlu, 30–60 sn belgesel açıklayıcı, `window.seek` → HyperFrames render; belgesele uyar. |
|   | — `animated-chart`, `reel-export` | skill olarak alınmadı; kuralları işlendi | Grafik için vox'un "Counter" çekimi yeter; dikey çıktı denetimi `short-video-distribution`'da. `reel-export`'un tek yeni bilgisi: H.264, `yuv420p`, `color_range=tv`, bt709, sessizse boş AAC izi. |
|   | — kalan 12 (launch-video, apple-launch-film, newsletter-promo…) | alınmadı | SaaS/bülten tanıtımı; kanallarımıza uymuyor. |
| 4 | GSAP Animation (notedit/happy-skills, 9a2d593) | alınmadı | GSAP+Remotion; HyperFrames zaten GSAP kullanıyor. |
| 5 | Slack GIF Creator (composiohq/awesome-claude-skills) | alınmadı | Slack GIF'i; çıktımız video. |
| 6 | Claude GIF (agricidaniel/claude-gif, 7bb7e47) | alınmadı | Remotion ile GIF; aynı neden. |
| 7 | Remotion Video (thatrebeccarae/claude-marketing, 3de384f) | alınmadı | Remotion pazarlama videosu; motor HyperFrames. |

Kurulum: önce yalnız symlink; aynı gün "Hangi skill ne zaman" tablosuna satır eklendi ve `kur.sh` çalıştırıldı
(kurulu bloklar kaynakla zaten aynıydı, yalnız bu satır yayıldı). Claude, Codex, Antigravity kopyalarında satır görüldü.
Sonra (aynı gün, kullanıcı onayı): `animated-chart` → `vox-explainer` "veri grafiği çekimi" eki; `reel-export` → `short-video-distribution` Adım 1 renk/kodlama eki.
