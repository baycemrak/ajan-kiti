---
name: ui-ux-pro-max
description: "UI/UX tasarım veritabanı ve kontrol listesi (84 stil, 192 renk paleti, 74 font eşleşmesi, 98 UX kuralı, 22 stack). SADECE şunlarda kullan: sıfırdan yeni ekran ya da ürün arayüzü için stil/palet/font seçimi, yeni marka, veya kullanıcı açıkça 'tasarımı elden geçir', 'design system kur', 'bu ekranı yeniden tasarla', 'UI denetimi yap' dediğinde. KULLANMA: mevcut bileşende ufak düzeltme, tek renk/boşluk/metin değişikliği, bug fix, backend/API/veritabanı işi. Design database for NEW page/screen/brand design or explicit design-system requests only — not for small edits to existing components."
---

> **Kit notu (ajan-kiti, 2026-12-26).** Aşağıdaki İngilizce gövde kaynağından aynen gelir; bu blok kitin Türkçe girişi ve yerel kurallarıdır.
> - **Ne yapar:** aranabilir tasarım veritabanı (stil, renk paleti, font eşleşmesi, UX kuralı, teknoloji yığını rehberi) ve öncelik sıralı denetim listesi; `--design-system` ürün tipine göre öneri seti çıkarır.
> - **Ne zaman / ne zaman değil:** yalnız sıfırdan ekran, ürün arayüzü ya da marka için stil/palet/font seçiminde ve açık "design system kur", "UI denetimi yap" isteğinde. Var olan bileşende ufak düzeltmede kullanma. Herkese açık sayfa `design-taste-frontend`; yalnız estetik yön `frontend-design`; animasyon ve dış bileşen `web-ui-standard`.
> - **İlk adım:** aşağıdaki "KAPI" bölümünden geç (Adım 0–0e); geçerse `python3 <bu klasör>/scripts/search.py "<ürün tipi, sektör, anahtar sözcük>" --design-system`. Gövdedeki komutlar `$HOME/.claude/skills/ui-ux-pro-max/` yolunu varsayar; skill başka yere kuruluysa bu klasörün yolunu kullan.
> - **Gerekenler:** Python 3; dış bağımlılık yok.
> - **Gövdeyi okurken:** gövdedeki README göndermesi (klasörde README yok) ve bazı sayılar kaynaktaki hâliyle durur; veri dosyaları (`data/`) esastır.
> - **Köken:** nextlevelbuilder/ui-ux-pro-max-skill, MIT; gövde aynen, "KAPI" bölümü kitin yerel eki. Ayrıntı kitin `KAYNAKLAR.md` dosyasında.

# UI/UX Pro Max - Design Intelligence

Searchable database of UI/UX design rules with priority-based recommendations: 84 styles, 192 color palettes, 74 font pairings, 192 product types with reasoning rules, 98 UX guidelines, 104 icon entries, 16 GSAP motion presets, and 25 chart types across 22 technology stacks.

## ⚠️ KAPI — önce buradan geç (yerel uyarlama, Karpathy kuralları)

> Bu bölüm upstream'e sonradan eklendi. Kitin kurduğu çalışma disiplini (`global/DISIPLIN.md`, bölüm 0–9;
> kurulumda `~/.claude/CLAUDE.md` içine yazılır) bu skill'in talimatlarını **ezer**. Çakışma olursa disiplin kazanır.

**Adım 0 — Bu skill gerçekten gerekli mi?** Aşağıdaki tabloyu uygula:

| Görev | Bu skill | Ne yap |
|---|---|---|
| Sıfırdan sayfa / landing / yeni ürün arayüzü / yeni marka | ✅ Tam akış | Adım 1'den devam et |
| "Tasarımı elden geçir", "design system kur", "UI denetimi" | ✅ Tam akış | Adım 1'den devam et |
| Mevcut ekrana yeni bileşen ekleme | ⚠️ Sadece nokta atışı | `--domain` ile **tek** arama yap, `--design-system` ÇALIŞTIRMA |
| Renk/boşluk/metin/kopya düzeltmesi, bug fix | ❌ Kullanma | Skill'i kapat, doğrudan düzeltmeyi yap |
| Backend, API, veritabanı, DevOps, script | ❌ Kullanma | Skill'i kapat |

Emin değilsen **kullanma**. Yanlış tetiklenmenin maliyeti, kaçırmanın maliyetinden yüksek:
gereksiz bir design system üretimi, çalışan bir arayüzü yeniden yazma isteği doğurur.

**Adım 0b — Projenin zaten bir tasarım dili var mı?** (Disiplin §3: Surgical Changes)

Devam etmeden önce bak: `tailwind.config.*`, `globals.css`, `theme.ts`, mevcut bileşenler,
`design-system/` klasörü. **Varsa, tespit ettiğin dili raporla ve ona uy.**
Çalışan bir arayüzün paletini/tipografisini bu veritabanı "daha iyisini öneriyor" diye değiştirme.
Bu skill'in çıktısı **boş alan için öneridir, mevcut karar için itiraz değildir.**

Canlıda çalışan projelerde görsel dili değiştirmek, kullanıcı açıkça istemedikçe
kapsam dışıdır.

**Adım 0c — Öneriler seçenektir, emir değildir.** (Disiplin §1: Think Before Coding)

Skill tek bir stil/palet döndürdüğünde onu sessizce uygulama. Kullanıcıya
**2-3 seçeneği tek satırlık gerekçeyle sun**, seçimi ona bırak. Veritabanı senin yerine
tasarım kararı vermez; seçenekleri daraltır.

**Adım 0d — `--persist` varsayılan olarak KAPALI.** (Disiplin §3)

`--persist` projeye `design-system/` klasörü ve `MASTER.md` yazar. Bu, istenmemiş dosya
üretmektir. **Sadece kullanıcı açıkça "design system'i dosyaya kaydet" derse kullan.**

**Adım 0e — Bitişte doğrula.** (Disiplin §4: Goal-Driven Execution)

İş bitince önceliklerden **1-2-3'ü** (erişilebilirlik, dokunma hedefi, performans) fiilen
kontrol et ve sonucu yaz. "Tasarım sistemi uyguladım" bir doğrulama değildir.
Doğrulanabilir hâli: kontrast oranı ölçüldü, dokunma hedefi ≥44px, `prefers-reduced-motion`
destekleniyor, klavye ile gezilebiliyor.

---

## When to Apply

Use this Skill when the task involves **UI structure, visual design decisions, interaction patterns, or user experience quality control** — subject to the gate above.

Skip it for pure backend logic, API/database design, non-visual performance work, infrastructure/DevOps, or non-visual scripts — unless the task changes how something **looks, feels, moves, or is interacted with**.

## Rule Categories by Priority

*Follow priority 1→10 to decide which category to focus on first; use `--domain <Domain>` to query full details. The full rule text for every category lives in `references/quick-reference.md` — read it on demand rather than loading it every time.*

| Priority | Category | Impact | Domain | Key Checks (Must Have) | Anti-Patterns (Avoid) |
|----------|----------|--------|--------|------------------------|------------------------|
| 1 | Accessibility | CRITICAL | `ux` | Contrast 4.5:1, Alt text, Keyboard nav, Aria-labels | Removing focus rings, Icon-only buttons without labels |
| 2 | Touch & Interaction | CRITICAL | `ux` | Min size 44×44px, 8px+ spacing, Loading feedback | Reliance on hover only, Instant state changes (0ms) |
| 3 | Performance | HIGH | `ux` | WebP/AVIF, Lazy loading, Reserve space (CLS &lt; 0.1) | Layout thrashing, Cumulative Layout Shift |
| 4 | Style Selection | HIGH | `style`, `product` | Match product type, Consistency, SVG icons (no emoji) | Mixing flat & skeuomorphic randomly, Emoji as icons |
| 5 | Layout & Responsive | HIGH | `ux` | Mobile-first breakpoints, Viewport meta, No horizontal scroll | Horizontal scroll, Fixed px container widths, Disable zoom |
| 6 | Typography & Color | MEDIUM | `typography`, `color` | Base 16px, Line-height 1.5, Semantic color tokens | Text &lt; 12px body, Gray-on-gray, Raw hex in components |
| 7 | Animation | MEDIUM | `ux`, `gsap` | Duration 150–300ms, Motion conveys meaning, Spatial continuity | Decorative-only animation, Animating width/height, No reduced-motion |
| 8 | Forms & Feedback | MEDIUM | `ux` | Visible labels, Error near field, Helper text, Progressive disclosure | Placeholder-only label, Errors only at top, Overwhelm upfront |
| 9 | Navigation Patterns | HIGH | `ux` | Predictable back, Bottom nav ≤5, Deep linking | Overloaded nav, Broken back behavior, No deep links |
| 10 | Charts & Data | LOW | `chart` | Legends, Tooltips, Accessible colors | Relying on color alone to convey meaning |

For the full rule list per category (all ~98 UX guidelines with rationale), read `references/quick-reference.md`. For app-specific polish rules (icons, touch feedback, dark mode contrast, safe areas) and the canonical pre-delivery checklist, read `references/pro-rules.md`.

---

## Running the search tool

The search script lives inside this skill's own directory, not the project directory. Always invoke it by its full path — do not assume a particular working directory:

```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "<query>" --domain <domain>
```

If `python` is not found, try `python3`, then `py -3`. Requires Python 3.x, no external dependencies (see README for install instructions if Python is missing).

## Workflow

### Step 1: Analyze User Requirements

Extract from the user request:
- **Product type**: SaaS, e-commerce, portfolio, dashboard, entertainment, tool, productivity, or hybrid
- **Target audience & context**: age group, usage context (commute, leisure, work)
- **Style keywords**: playful, vibrant, minimal, dark mode, content-first, immersive, etc.
- **Stack**: detect from the project — check `package.json` deps (react/next/vue/svelte/nuxt/@angular), `pubspec.yaml` (Flutter), `*.xcodeproj`/`Package.swift` (SwiftUI), `composer.json` (Laravel), or React Native markers (`app.json` + `react-native` dep). If nothing is detectable, ask the user or default to `html-tailwind`. **Never assume a stack** — a hardcoded default silently misroutes every recommendation.

### Step 2: Generate Design System (sadece Kapı'dan "Tam akış" çıktıysa)

> **Yerel uyarlama:** Upstream burada "REQUIRED / Always start" diyordu. Kaldırıldı.
> `--design-system` yalnızca **yeni sayfa/ürün/marka** işlerinde çalıştırılır.
> Mevcut bir arayüze dokunuyorsan bu adımı ATLA, doğrudan Adım 3'te tek bir
> `--domain` araması yap. Adım 0b'de mevcut bir tasarım dili tespit ettiysen,
> bu adımın çıktısı o dili ezmek için değil, boşlukları doldurmak içindir.

Yeni tasarım işlerinde `--design-system` kapsamlı öneri üretir:

```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "<product_type> <industry> <keywords>" --design-system [-p "Project Name"]
```

This searches product/style/color/landing/typography domains in parallel, applies reasoning rules from `ui-reasoning.csv`, and returns pattern, style, colors, typography, effects, and anti-patterns to avoid.

**Example:**
```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "beauty spa wellness service" --design-system -p "Serenity Spa"
```

### Step 2b: Persist Design System — ⛔ VARSAYILAN KAPALI

> **Yerel uyarlama (Disiplin §3):** `--persist` projeye `design-system/` klasörü ve `MASTER.md`
> yazar — yani istenmemiş dosya üretir. **Kendiliğinden kullanma.**
> Sadece kullanıcı açıkça "tasarım sistemini dosyaya kaydet" derse çalıştır.
> Çalıştırmadan önce projenin git durumunun temiz olduğunu doğrula ve hangi dosyaların
> oluşacağını kullanıcıya söyle.

To save the design system for retrieval across sessions, add `--persist` **and always pass `--output-dir` pointed at the project root** — without it, files are written relative to whatever directory the tool happens to run from:

```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "<query>" --design-system --persist -p "Project Name" --output-dir "<project-root>"
```

This creates:
- `design-system/<project-slug>/MASTER.md` — Global Source of Truth
- `design-system/<project-slug>/pages/` — Folder for page-specific overrides

With a page-specific override, add `--page "dashboard"` to also create `design-system/<project-slug>/pages/dashboard.md`.

If `design-system/<project-slug>/MASTER.md` already exists, `--persist` **skips writing and leaves it untouched** unless you also pass `--force` — check whether it exists first (and read it) before regenerating, so you don't silently discard prior decisions the user or a teammate made.

**Retrieval when building a specific page:**
1. Read `design-system/<project-slug>/MASTER.md`
2. Check if `design-system/<project-slug>/pages/<page-name>.md` exists — if so, its rules override Master
3. Otherwise use Master rules exclusively

### Step 2c: Design Dials (optional)

Three optional 1-10 sliders that tune `--design-system` output without changing your query. Add any combination of them to the same command:

```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "<query>" --design-system --variance <1-10> --motion <1-10> --density <1-10>
```

| Dial | Low (1-3) | Mid (4-7) | High (8-10) |
|------|-----------|-----------|-------------|
| `--variance` | Centered / minimal (biases toward Minimalism-style categories) | Balanced / modern | Bold / asymmetric (biases toward Brutalism, Bento Grids) |
| `--motion` | Subtle micro-interactions | Standard scroll/stagger motion | Complex choreography (pin, Flip, SplitText) |
| `--density` | Spacious (24-96px spacing scale) | Standard (16-64px, current default) | Dense/dashboard (8-32px spacing scale) |

- `--motion` attaches a ready-to-use GSAP snippet (with framework notes, Do/Don't, and performance notes) pulled from `--domain gsap`, matched to the resolved tier (Subtle/Standard/Complex).
- `--density` overrides the `--space-*` CSS variable table in the ASCII/markdown/MASTER.md output — use it for dashboards (high) vs. marketing pages (low) without hand-editing tokens.
- Leaving a dial unset keeps that part of the output exactly as it was before (no behavior change).

**Example:**
```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "internal analytics dashboard" --design-system --variance 8 --motion 7 --density 8 -p "Ops Console"
```

### Step 3: Supplement with Detailed Searches (as needed)

```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "<keyword>" --domain <domain> [-n <max_results>]
```

| Need | Domain | Example |
|------|--------|---------|
| Product type patterns | `product` | `--domain product "entertainment social"` |
| More style options | `style` | `--domain style "glassmorphism dark"` |
| Color palettes | `color` | `--domain color "entertainment vibrant"` |
| Font pairings | `typography` | `--domain typography "playful modern"` |
| Individual Google Fonts | `google-fonts` | `--domain google-fonts "sans serif popular variable"` |
| Chart recommendations | `chart` | `--domain chart "real-time dashboard"` |
| UX best practices | `ux` | `--domain ux "animation accessibility"` |
| Landing page structure | `landing` | `--domain landing "hero social-proof"` |
| Icon recommendations | `icons` | `--domain icons "navigation outline"` |
| GSAP animation presets | `gsap` | `--domain gsap "scroll reveal stagger"` |
| React/Next.js performance | `react` | `--domain react "rerender memo list"` |
| App/native interface guidelines | `web` | `--domain web "accessibilityLabel touch safe-areas"` |

Domain is auto-detected from the query if `--domain` is omitted — but auto-detection can misroute overlapping terms (e.g. "font" matches both `typography` and `google-fonts`). If results look off-topic, pass `--domain` explicitly.

### Step 4: Stack Guidelines

```bash
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "<keyword>" --stack <stack>
```

**Available stacks:** `react`, `nextjs`, `vue`, `svelte`, `astro`, `nuxtjs`, `nuxt-ui`, `angular`, `laravel`, `swiftui`, `react-native`, `flutter`, `jetpack-compose`, `html-tailwind`, `shadcn`, `threejs`, `javafx`, `wpf`, `winui`, `avalonia`, `uno`, `uwp`. Use the stack detected in Step 1.

---

## If a search returns 0 results

Do not fabricate output. Instead:
1. Retry once with broader or differently-worded keywords (try product + style separately rather than combined).
2. If still empty, fall back to the priority table above and say explicitly to the user that this recommendation came from the built-in defaults, not a database match (e.g. "no palette match for X, using general SaaS defaults").
3. Never present a 0-result search as if it returned data.

## Example Workflow

**User request:** "Make an AI search homepage." (stack detected as Next.js from `package.json`)

```bash
# Step 2: design system
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "AI search tool modern minimal" --design-system -p "AI Search"

# Step 3: supplement
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "search loading animation" --domain ux

# Step 4: stack guidelines
python3 "$HOME/.claude/skills/ui-ux-pro-max/scripts/search.py" "suspense streaming bundle" --stack nextjs
```

Then synthesize the design system + detailed searches and implement.

## Output Formats

`--design-system` supports `-f ascii` (default, terminal display), `-f markdown` (documentation), and `--json` (machine-readable, includes the raw design system dict plus persistence status).

## Tips for Better Results

- Use **multi-dimensional keywords** — combine product + industry + tone + density: `"entertainment social vibrant content-dense"`, not just `"app"`
- Try different phrasings for the same need: `"playful neon"` → `"vibrant dark"` → `"content-first minimal"`
- Use `--design-system` first for full recommendations, then `--domain` to deep-dive any dimension you're unsure about
- Pass the detected stack explicitly for implementation-specific guidance

| Problem | What to Do |
|---------|------------|
| Can't decide on style/color | Re-run `--design-system` with different keywords |
| Dark mode contrast issues | `references/quick-reference.md` §6: `color-dark-mode` + `color-accessible-pairs` |
| Animations feel unnatural | `references/quick-reference.md` §7: `spring-physics` + `easing` + `exit-faster-than-enter` |
| Form UX is poor | `references/quick-reference.md` §8: `inline-validation` + `error-clarity` + `focus-management` |
| Navigation feels confusing | `references/quick-reference.md` §9: `nav-hierarchy` + `bottom-nav-limit` + `back-behavior` |
| Layout breaks on small screens | `references/quick-reference.md` §5: `mobile-first` + `breakpoint-consistency` |
| Performance / jank | `references/quick-reference.md` §3: `virtualize-lists` + `main-thread-budget` + `debounce-throttle` |

## Before Delivering App UI

Read `references/pro-rules.md` and run through its canonical Pre-Delivery Checklist. It covers icon/visual-element discipline, interaction feedback, light/dark contrast, safe-area layout, and accessibility — scoped to native/mobile app UI (iOS/Android/React Native/Flutter).

---

## Kaynak ve bakım notu

- **Upstream:** https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (MIT)
- **Kurulum tarihi:** 2026-07-26 · **Kurulum yöntemi:** repodan doğrudan kopya (`npx`/CLI aracısı kullanılmadı)
- **Güvenlik denetimi:** `scripts/*.py` yalnız stdlib (`csv, json, os, re, sys, io, argparse, pathlib, datetime, math, collections`).
  Ağ çağrısı yok, `subprocess` yok, `eval/exec` yok. Tek dosya yazma yolu `--persist` (yukarıda kapatıldı).
- **Not:** Upstream'in 110k yıldızı var ama yalnız ~486 watcher ve repo Kasım 2025'te açılmış.
  Bu oran anormal. Skill içerik kalitesi nedeniyle kuruldu, popülerlik metriği nedeniyle değil.

### Upstream'i güncellerken tekrar uygulanacak yerel değişiklikler

1. `description` daraltıldı (yeni sayfa/marka işlerine kapılandı).
2. `## ⚠️ KAPI` bölümü eklendi (Adım 0/0b/0c/0d/0e — Karpathy kuralları).
3. `${CLAUDE_PLUGIN_ROOT}/.claude/skills/...` → `$HOME/.claude/skills/...` (11 yer).
   **Upstream yolu bu kurulumda kırıktır** — `CLAUDE_PLUGIN_ROOT` yalnız plugin kurulumunda tanımlı.
4. Step 2'deki "REQUIRED / Always start" zorunluluğu kaldırıldı.
5. Step 2b (`--persist`) varsayılan kapalı işaretlendi.

İlgili: `~/.claude/skills/web-ui-standard/SKILL.md` (Motion + bileşen kaynağı politikası).
