# 15 Repo Değerlendirmesi (2026-10-23)

> Bu dosya 2026-10-23 tarihli gerekçe kaydıdır ve güncellenmez. Kitin güncel içeriği `README.md` ve
> `KAYNAKLAR.md`'dedir; o günden sonra değişen kararlar aşağıda "o tarihte" diye işaretlendi.

## İkinci tur: önceki yerel kit ile birleştirme

Aynı gün bir Codex oturumu aynı 15 repoyu inceleyip yerelde ayrı bir kit kurmuştu
(araştırma ve doğrulama kayıtları kit dışında). İki kit tek kaynakta birleştirildi:

| Önceki yerel kit | Karar |
| --- | --- |
| `integration-assurance` | **Alındı** → `entegrasyon-guvencesi`. Bu kitte karşılığı yoktu; pazaryeri/ERP'ye yazan bir iş uygulaması için en değerli parça. |
| `shared-review` + 9 uzman ajan | **Alındı** → `uzman-inceleme`; ajanlar kitin `agents/claude/` tek kaynağı oldu. Bu kitin `guvenlik-denetcisi`'si yerine sizinki (daha kapsamlı) kaldı. |
| `release-evidence` | **Birleştirildi** → `kanitla-bitir` (durum basamakları, migration/deploy hazırlığı eklendi). İki skill aynı tetikleyiciyi paylaşıyordu. |
| `evidence-seo` | **Alındı** → `kanitli-seo`. Bu kitin `seo-audit` ve `ai-seo`'su ayrı skill olmaktan çıktı; başvuru notları `kanitli-seo/references/` altında. Gerekçe: kanıt/hipotez ayrımı ve "puan uydurma" yasağı daha güvenli; üç SEO skill'inin aynı isteğe yarışması önlendi. |
| `schema`, `programmatic-seo` | Kısa, kanıtçı Türkçe uyarlamaları gövde oldu; upstream örnekleri `references/` altında kaldı. |
| `content-evidence` | **Alındı** → `kaynakli-icerik`. |
| `domain-modeling` | **Alındı** (projelerdeki `docs/glossary.md` ve `docs/adr/` konumlarına işaret eklendi). |
| `COMMON.md` | `global/AGENTS.md` ile birleştirildi: `codebase-memory-mcp` önceliği, HEAD/status kaydı, yerel tasarım skill'lerinin korunması, "kurulu olmak kalite kanıtı değildir". |
| `scripts/install.py` | Alınmadı. Tek kurulum `kur.sh`. |

Bu kitten çıkanlar ve değişenler:
- `ui-ux-pro-max`: yerel kapılı sürümünüz yetkili kaynak; kitteki kopya kaldırıldı. (O tarihte; kapılı sürüm sonradan kite alındı.)
- `design-taste-frontend`: yalnız herkese açık web sayfalarında tetiklenir. İç uygulama ekranlarında
  (iş uygulamalarının panelleri) projenin arayüz kuralları ve `web-ui-standard` ile çakışıyordu.
- Kurulum yalnız `~/.claude`'a yapılır; `~/.claude-ikinci`/`-ucuncu` masaüstü profilleri, hesap değil.
  (O tarihte; bugün `kur.sh` Codex ve Antigravity'ye de kurar.)

Aşağıdaki ilk tur tabloları gerekçe kaydı olarak duruyor; güncel içerik yukarıdaki gibidir.

Her repo klonlandı, skill'leri, betikleri, hook'ları ve lisansları incelendi; mevcut düzenimizle
(iki iş projesinin CLAUDE.md/AGENTS.md'si, devir kayıtları) karşılaştırıldı.
Ölçüt: **her oturumda, Claude ve Codex'te, az bağlam yüküyle gerçek iş kazandırıyor mu?**

Kısaltmalar: **Alındı** = olduğu gibi kitte · **Sentez** = birden çok kaynaktan Türkçe, bize göre
yeniden yazıldı · **Var** = bizde zaten var · **Alınmadı** = gerekçesiyle.

## Yazılım ve düşünme yapıları

| # | Repo | Karar | Ne alındı / neden |
| --- | --- | --- | --- |
| 1 | obra/superpowers | Sentez | `systematic-debugging` → `hata-ayiklama`, `verification-before-completion` → `kanitla-bitir`, `brainstorming`+`writing-plans` → `is-plani`. **Alınmadı:** "her yanıttan önce skill çağır" meta kuralı + SessionStart hook'u (her turda ek token, sizin kısa/cerrahi çizginizle çatışır), worktree/branch-finishing (Claude Code'da yerleşik), subagent-driven-development (ağır süreç). |
| 2 | mattpocock/skills | Sentez | `grilling` → `sorgula`, `handoff` → `devir`, `writing-for-agents` → `ajan-yazimi`, `diagnosing-bugs` → `hata-ayiklama`, `improve-codebase-architecture` (silme testi) → `denetim`. **Alınmadı:** issue-tracker'a bağlı akışlar (to-tickets, triage, wayfinder) — siz belge tabanlı çalışıyorsunuz; misc (shoehorn, exercises) ilgisiz; `git-guardrails` hook olduğu için onayınıza bırakıldı. |
| 3 | multica-ai/andrej-karpathy-skills | **Var** | Dört ilke iş projelerinin CLAUDE.md'lerinde ("Token disiplini (Karpathy)", kural 12/14) zaten var. **Bizimki daha iyi:** kural 14 aynı felsefeyi `knip` CI ile zorluyor. İlkeler Ponytail merdiveniyle birleştirilip `global/AGENTS.md`'ye kondu. |
| 4 | anthropics/skills | Kısmen **Var** | `docx/pdf/pptx/xlsx` tescilli lisanslı (kopyalanamaz) ve `skill-creator` ile birlikte Claude hesabınızda `anthropic-skills:` eklentisiyle zaten var. `frontend-design` iyi ama taste-skill aynı işi daha derin yapıyor → alınmadı (o tarihte; sonradan kite alındı). `mcp-builder`, `webapp-testing`: kendi MCP sunucunuzu yazmaya karar verirseniz aday. `brand-guidelines` Anthropic'in kendi markası → ilgisiz. |
| 5 | dietrichgebert/ponytail | Sentez | En iyi inceleme formatı: `ponytail-review` → `inceleme`, `ponytail-audit` → `denetim`; "en küçük eksiksiz değişiklik" merdiveni ve `shortcut:` yorumu → `global/AGENTS.md`. **Alınmadı:** "band/board" yerel telemetri paneli (bulutta çalışmaz), mod seviyeleri. |
| 6 | juliusbrussee/caveman | Alınmadı (fikir alındı) | Kurulumu tüm ajanları global değiştiriyor; bulut/proxy/telemetri katmanı var; `caveman-compress` metni model sağlayıcısına gönderiyor; "mağara adamı" Türkçesi okunabilirliği bozar. `verify-and-stop`/`investigate-first` fikirleri `kanitla-bitir`/`hata-ayiklama`'ya girdi. Asıl token kaybınız başka yerde (aşağıda). |
| 7 | Graphify-Labs/graphify | Alınmadı | Python CLI + tree-sitter kod grafı. Her oturumda gereksiz; büyük bir monorepoda tek seferlik mimari keşif için isteğe bağlı araç olabilir (kod yerelde kalır, belgeler için model çağırır). Bulut ürününe yönlendiriyor. |
| 8 | addyosmani/agent-skills | Sentez | `doubt-driven-development` → `kuskucu` (**Claude ↔ Codex çapraz model** kontrolü eklendi — iki aracı birden kullanmanızın en güçlü getirisi), `source-driven-development` → `kaynaga-dayan`, `code-reviewer`/`security-auditor` → Claude alt ajanları. **Alınmadı:** geri kalan 20 skill superpowers ile örtüşüyor ve her biri 200-400 satır. **Bizimki daha iyi:** "Production deploy değişmezleri" `shipping-and-launch`'tan sıkı. |

## Grafik arayüz, web sitesi, UI/UX

| # | Repo | Karar | Ne alındı / neden |
| --- | --- | --- | --- |
| 9 | leonxlnx/taste-skill | **Alındı** | `design-taste-frontend` olduğu gibi: landing/site için yönler kütüphanesi (247 site), panel/admin ekranları için ayrı "app-screens" kipi, gerçek tarayıcıda (Node 22+, Chrome) denetleyici. Ağ erişimi yalnız açık arşivlerden (Wikimedia, Met, NASA…) görsel ararken. |
| 10 | nextlevelbuilder/ui-ux-pro-max-skill | Kısmen alındı | Yalnız çekirdek `ui-ux-pro-max`: 119 UX kuralı (o tarihteki sayım; skill'in güncel açıklaması 98 der), erişilebilirlik, palet/font/stil verisi, çevrimdışı arama betiği (dosya yolu yamalandı). **Alınmadı:** banner/brand/slides/design/ui-styling alt skill'leri (+6 MB, taste ve hesabınızdaki pptx ile çakışır). |

Tasarım skill'leri projedeki `docs/brand.md` (projenin kurumsal kimliği) ile çelişirse **brand.md kazanır** — `global/AGENTS.md`'de yazılı.

## SEO

| # | Repo | Karar | Ne alındı / neden |
| --- | --- | --- | --- |
| 11 | AgricIDaniel/claude-seo | Alınmadı (eklenti önerisi) | En kapsamlı teknik SEO (25 skill, 19 alt ajan, Python betikleri, GSC/GA4/DataForSEO). Ama her Edit/Write'ta Python çalıştıran hook ve ücretli API eklentileri içeriyor; Codex'e taşınmıyor. Derin teknik denetim/Search Console verisi gerekince yalnız Claude'a eklenti olarak kurun. |
| 12 | zubair-trabzada/geo-seo-claude | Alınmadı | Ajans odaklı (teklif, müşteri CRM'i, white-label PDF). GEO ihtiyacı `ai-seo` ile karşılanıyor. |
| 13 | coreyhaines31/marketingskills — Schema | **Alındı** | `schema`: JSON-LD (Product, Organization, Breadcrumb, FAQ…), betik yok, Claude ve Codex'te aynen çalışır. |
| 14 | coreyhaines31/marketingskills — Programmatic SEO | **Alındı** | `programmatic-seo` + aynı repodan `seo-audit`, `ai-seo`, `site-architecture`. (13 ve 14 aynı repo.) Not: `ai-seo` Claude hesabınızda `anthropic-skills:ai-seo` olarak da var; Codex'te yok. İleride aday: `copywriting`, `cro` (ürün/landing sayfaları). |
| 15 | AgriciDaniel/claude-blog | Alınmadı (şimdilik) | 31 skill'lik blog üretim motoru. Düzenli blog/içerik üretimine başladığınızda ayrı eklenti olarak. |

## Bizde zaten olan ya da daha iyi olan

- **Devir kaydı disiplini** (ne / neden / nasıl doğrulandı / ne kaldı; "kullanıcı kararı" etiketi;
  "canlıda denenmedi" dili) — incelenen repoların hiçbirinde bu olgunlukta yok.
- **"Uydurma yok — tanımsız ≠ sıfır", `certainty`, "canlı sonda önce + recordings"** (bir iş projesinin kuralları) —
  `source-driven-development`'tan güçlü; `kaynaga-dayan` bunlara işaret eder.
- **Production deploy değişmezleri** (bir lojistik uygulaması) ve **paket sınırlarını eslint/knip ile zorlamak** (öbür iş projesi).
- **Bir projede `AGENTS.md → CLAUDE.md` symlink'i**: tek kaynak, Codex ve Claude aynı kuralları okuyor.

## Bulunan sorunlar (kitin çözdüğü / önerdiği)

1. **En büyük verim kaybı: devir kayıtları.** bir iş projesinin `docs/current-state.md`'si 2701 satır /
   208 KB (~60 bin+ token), bir başkasınınki 675 satır / 78 KB; ikisi de "her oturumda oku" deniyor.
   Kitteki tüm skill'lerin toplamı bunun yanında küçük (~4-5 bin token; o tarihteki kit için tahmin, kit o günden beri büyüdü). → ilk projenin CLAUDE.md'si
   "yalnız en yeni ~150 satır, eskisi için grep" olarak güncellendi; `devir` skill'inin **budama**
   kipi arşive taşıma yöntemini tanımlıyor (onayınızla yapılmalı).
2. **Hiç skill/alt ajan yoktu**; Claude ile Codex arasında yalnız AGENTS.md paylaşılıyordu.
3. **Çoklu oturum koordinasyonu yazılı değildi** (aynı dosyaya paralel yazım, dal disiplini) →
   `global/AGENTS.md`.
4. **Çapraz model kontrolü yoktu** → `kuskucu`.

## MCP önerisi

Kit MCP eklemiyor: her MCP sunucusu her oturuma araç tanımı yükü ve yeni bir güvenlik yüzeyi getirir.
İhtiyaç doğunca: Search Console verisi (SEO işi başlayınca), tarayıcı otomasyonu (taste kendi CDP
betiğini taşıdığı için şart değil). Not: bu bulut oturumunda tanımlı Asana/Notion/Slack/Linear vb.
eklenti MCP'leri ağ politikası nedeniyle (proxy 403) bağlanamadı.
