# ajan-kiti

Bu bilgisayardaki Claude (tüm hesaplar) ve Codex için **tek kaynaktan** ortak çalışma ilkeleri,
skill'ler ve uzman alt ajanlar. Hangi projede çalışılırsa çalışılsın (iş uygulamaları, web siteleri,
yeni işler) iki yapay zekâ da aynı kuralları ve yöntemleri kullanır. Hiçbir projenin içinde durmaz;
kurulum kullanıcı düzeyindedir.

2026-10-23'te iki çalışma birleştirildi: Claude oturumunun hazırladığı kit ve bir Codex oturumunun
kurduğu `~/Claude/agent-platform`. Kararlar: [`DEGERLENDIRME.md`](DEGERLENDIRME.md). Lisanslar:
[`KAYNAKLAR.md`](KAYNAKLAR.md). agent-platform'un araştırma/doğrulama kayıtları: `kayit/agent-platform/`.

## İçerik

```
global/DISIPLIN.md   Çalışma disiplini (Karpathy) — her oturumda yüklenir
global/AGENTS.md     Ortak ilkeler + "hangi skill ne zaman" tablosu (her oturumda yüklenir)
skills/cekirdek/     inceleme · denetim · uzman-inceleme · entegrasyon-guvencesi · kuskucu
                     hata-ayiklama · kanitla-bitir · sorgula · is-plani · domain-modeling
                     kaynaga-dayan · devir · ajan-yazimi · tdd · karpathy-guidelines
skills/seo/          kanitli-seo · schema · programmatic-seo · site-architecture · kaynakli-icerik
                     isletme-gorunurlugu
skills/tasarim/      design-taste-frontend (yalnız herkese açık web sayfaları) · ui-ux-pro-max (kapılı)
                     · frontend-design · web-design-guidelines · web-ui-standard
skills/youtube/      yt-package · yt-chapters · yt-shorts · yt-retention · yt-viral
                     (+ bağımlılık: yt-script hooks.json, yt-edit deadair.py)
skills/video/        hyperframes (+ hyperframes-cli · -registry · media-use · reverse-any-video · style-sampling
                     · slideshow · remotion-to-hyperframes · figma) · lemo-opuscar · el-cizimi-animasyon · gbro-collage-broll
                     · tek-plan-hareket (yönetmenlik yöntemi)
agents/claude/       11 uzman: guvenlik-denetcisi · hiz-muhendisi · kor-nokta-avcisi · tasarim-direktoru
                     urun-stratejisti · yaratici-stratejist · trafik-uzmani · donusum-uzmani
                     yonetim-kurmayi · inceleyici · kuskucu
kur.sh / kur.ps1     Kurulum, güncelleme, kaldırma, doğrulama
gecis.sh             Bir kerelik geçiş: eski agent-platform ve önceki kurulum kalıntılarını toplar
```

Uzman ajanlar Claude'da alt ajan olarak kurulur; Codex'te aynı roller `uzman-inceleme` skill'i
üzerinden okunur (`skills/cekirdek/uzman-inceleme/roller` → `agents/claude`).

`tdd`, `frontend-design`, `web-ui-standard`, `web-design-guidelines` ve kapılı `ui-ux-pro-max` 2026-12-02'den beri
kitin içinde. Kitte olmayan, kişiye ya da hesaba bağlı şeyler aşağıdaki "Yeni bilgisayar" bölümünde.

## Yeni bilgisayar — kitin dışında kalanlar

Kit skill'leri, ajanları, çalışma disiplinini ve ilkeleri taşır. Şunlar **kitte yoktur**, elle kurulur:

| Ne | Neden kitte değil | Nasıl |
| --- | --- | --- |
| MCP: `codebase-memory-mcp` | Ayrı ikili program | Kaynak deposundan kur; `~/.claude.json` ve `~/.codex/config.toml`'a ekle |
| MCP: 21st.dev (`https://21st.dev/api/mcp`) | Kişisel API anahtarı | Anahtarı 21st.dev'den al, başlık `x-api-key`; anahtar kite/commit'e yazılmaz |
| claude.ai hesap eklentileri (product-management, productivity, animated-website …) | Hesapla gelir; lisansı belirsiz olanlar kopyalanmaz | Aynı hesapla giriş yapınca gelir |
| Codex eklentileri (computer-use, browser, documents …) | Codex ile gelir | Codex kurulumu |
| Kişisel skill'ler (ör. iş paneli) | Kişisel iş verisi içerir; herkese açık kitte durmaz | Kendi özel deposundan |
| Proje hafızaları (`~/.claude/projects/*/memory`) | Makineye ve projeye özgü | Durum her projenin `docs/current-state.md`'sinde |
| `settings.json` izinleri, model tercihi | Kişisel tercih | Elle |

Ağır kütüphaneler (ör. lemo-opuscar'ın film kütüphanesi) kullanıldığı projenin `araclar/dis-depolar/` klasörüne klonlanır.

## Kurulum (Mac)

Kit `~/Claude/ajan-kiti` klasöründe durur; Claude ve Codex oradaki dosyalara bağlanır. Klasörü silmeyin.

**İlk kurulum / taşıma (bir kez):**

```
git clone https://github.com/baycemrak/ajan-kiti.git ~/Claude/ajan-kiti
bash ~/Claude/ajan-kiti/gecis.sh
bash ~/Claude/ajan-kiti/gecis.sh --uygula --eskileri-arsivle
```

İkinci komut yalnız plan gösterir; üçüncüsü uygular ve kurulumu çalıştırır. Hiçbir şey silinmez:
kaldırılan her şey `~/Claude/_arsiv/<tarih>/ajan-kiti-gecis-<saat>/` altına taşınır. Kit daha önce
başka bir klasörden kurulduysa (ör. `~/ajan-kiti-kaynak`), eski bağlantılar kendiliğinden yeni klasöre
çevrilir. `--eskileri-arsivle`, kitte Türkçe karşılığı olan yerel `grilling`, `handoff`,
`diagnosing-bugs` skill'lerini de arşive alır (yerine `sorgula`, `devir`, `hata-ayiklama`).

**Güncelleme:** `cd ~/Claude/ajan-kiti && git pull && bash kur.sh`

Kurulum şunları yapar ve tekrar çalıştırılması güvenlidir:
- `~/.claude/skills` ve `~/.claude/agents` altına kitin skill ve ajanlarını bağlar (symlink).
- Ortak ilkeleri `~/.claude/CLAUDE.md` ve `~/.codex/AGENTS.md` içine işaretli tek blok olarak yazar.
- Codex skill'lerini `~/.codex/skills` altına bağlar (`--codex-dizin` ile değiştirilebilir). Codex
  `~/.agents/skills`'i de okur; kit ikisine birden kurulursa her skill iki kez görünür.
- Aynı adlı kendi dosyanızı atlar; kitten çıkarılmış skill'lerin kırık bağlantılarını temizler.

**Hesaplar:** Claude ana/ikinci/üçüncü masaüstü uygulamaları yerelde aynı `~/.claude` yapılandırmasını
kullanır; tek kurulum hepsini kapsar. Ayrı bir `CLAUDE_CONFIG_DIR` kullanıyorsanız `--claude "DIZIN"` verin.

**Codex doğrulaması:** Kurulumdan sonra Codex'i yeniden açıp `/skills` yazın; `uzman-inceleme` görünmeli.
Eski kurulumdan `~/.agents/skills` altında kit bağlantısı kaldıysa onları kaldırın (çift görünmesin).

**Kaldırma:** `bash kur.sh --kaldir` — yalnız kitin eklediklerini siler.
**Doğrulama:** `bash kur.sh --kontrol` — her skill'in ad/açıklama/YAML geçerliliği.

### Windows

`powershell -ExecutionPolicy Bypass -File kur.ps1` — klasörler junction ile bağlanır, ajanlar
kopyalanır. Gerçek Windows'ta denenmedi.

### Kapsam

Kit yerel Claude Code ve Codex içindir. claude.ai'deki bulut oturumları ve Cowork bu klasörü görmez;
oralarda kurulu sayılmaz.

## Yeni skill ya da ajan eklemek

1. `skills/<paket>/<ad>/SKILL.md` — `name` klasör adıyla aynı, `description` "ne + ne zaman"
   (Türkçe tetikleyicilerle). Yazım kuralları: `ajan-yazimi` skill'i. Ajan: `agents/claude/<ad>.md`.
2. `global/AGENTS.md` tablosuna (ajan ise `uzman-inceleme` tablosuna) bir satır.
3. `bash kur.sh --kontrol`, sonra gerçek bir görevde dene; commit edip it.
4. Dışarıdan alındıysa `KAYNAKLAR.md`'ye kaynak, commit ve lisans; betiklerini önce oku.

Projeye özgü kurallar (ör. "ERP salt-okunur", satır düzeyi yetki kuralları) kite
**konmaz**; projenin kendi `CLAUDE.md`'sinde kalır. `inceleme`/`denetim` bu kuralları her seferinde
oradan okuyup kontrol listesine çevirir.
