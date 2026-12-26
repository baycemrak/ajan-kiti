# 2026-12-10 — Bir Instagram reel'i: "AI yapımı görünmeyen site için 5 araç"

Kaynak: https://www.instagram.com/reels/Dgubd5TRab8/ (42 sn; açıklama + video kareleri okundu, ses dinlenmedi).

| Araç | Ne | Karar | Gerekçe |
| --- | --- | --- | --- |
| Hallmark — github.com/Nutlope/hallmark (04977e1, MIT) | Anti-AI-slop tasarım skill'i (Claude Code/Codex/Cursor); 50 tema, `sloplint` | **Kuruldu** → `skills/tasarim/hallmark` | Betikler okundu: ağ yalnız `imagegen.mjs` (Together AI, ücretli, anahtar ister) ve `theme.mjs photos --save` (Wikimedia). `install-hook.mjs` ayar dosyasına hook yazar → çalıştırılmaz. `design-taste-frontend` ile örtüşür → yalnız adı geçince ya da slop testi için. |
| Astryx — github.com/meta/astryx (MIT) | Meta'nın React 19 + StyleX tasarım sistemi; CLI, `astryx mcp`, `init` | **Kurulmadı** | Proje bağımlılığı; global kurulum (`npm i -g @astryxdesign/cli`) ev klasörüne her ajan için "Astryx kullan" rehberi yazar → React/StyleX kullanmayan projelerde ajanları yanlış yönlendirir. Bir proje Astryx'i seçerse o projede `npm install @astryxdesign/core …` + `npx astryx init`. |
| Hairline — github.com/lucasmarkes/hairline (MIT) | Fareye tepki veren 33 izometrik çizgi figür (npm `@lucasmarkes/hairline`); `hairline-create`/`-adopt` skill'leri | **Kurulmadı** | Proje kütüphanesi (`npm i @lucasmarkes/hairline`); global ajan aracı değil. Skill'ler yalnız yeni figür çizmek için, dar kullanım. |
| 21st MCP — https://21st.dev/api/mcp | 21st.dev bileşen kataloğu araması | **Claude'da zaten var** (`~/.claude.json`, kullanıcı kapsamı); Codex ve Antigravity'ye eklenmedi | Kişisel API anahtarı ister; anahtar bir araçtan ötekine kopyalanmadı. Kullanıcı isterse kendisi ekler (komutlar aşağıda). |
| Unslop — oleg.design/unslop, github.com/0design/unslop-skill (12a35cc, MIT + CC BY 4.0 kurallar) | Bitmiş siteyi AI-tasarım izleri için denetleyip `plans/` altına düzeltme planı yazan eklenti | **Kurulmadı** | Kurallar her çalıştırmada uzak MCP'den (`oleg.design/unslop/mcp`, salt kaynak, kod göndermez) gelir → içerik yazarın sunucusunda her an değişebilir; tek yazar, 37 yıldız/0 izleyici, 2 aylık; helper için `npm install` gerekir; skill adı `audit` genel. Aynı işi `hallmark audit` + `sloplint` ve `tasarim-direktoru` yerel olarak görüyor. |

21st MCP'yi elle eklemek (anahtar `21st.dev`'den, komut satırına kendiniz yapıştırın):
- Codex: `~/.codex/config.toml` → `[mcp_servers.21st]` `url = "https://21st.dev/api/mcp"`, `http_headers = { "x-api-key" = "…" }`
- Antigravity: `~/.gemini/config/mcp_config.json` → `{"mcpServers":{"21st":{"url":"https://21st.dev/api/mcp", …}}}`. Antigravity'nin
  belgesi (`builtin/skills/agy-customizations/docs/mcp_servers.md`) uzak sunucu için yalnız `url` anlatıyor; başlık (`x-api-key`) desteği
  belgede yok → **doğrulanmadı**.

Antigravity: kullanıcı düzeyi kök `~/.gemini/config/` (skill: `~/.gemini/config/skills/<ad>/SKILL.md`). `kur.sh` Antigravity'ye kurmaz;
`hallmark` elle bağlandı (symlink → bu kit).
