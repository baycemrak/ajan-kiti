# Kaynaklar ve Lisanslar

Tüm kaynaklar 2026-10-23'te aşağıdaki commit'lerden alındı. Lisans metinleri `lisanslar/` altında.

| Kitteki yer | Kaynak (commit) | Lisans | Değişiklik |
| --- | --- | --- | --- |
| `skills/tasarim/design-taste-frontend/` | leonxlnx/taste-skill `skills/taste-skill` (6010f91) | MIT | Klasör adı `name` alanına eşitlendi; `evals/` çıkarıldı; açıklama yalnız herkese açık sayfalara daraltıldı. |
| `skills/seo/site-architecture/` | coreyhaines31/marketingskills (e85f3cb) | MIT | `evals/` çıkarıldı; `seo-audit` atıfları `kanitli-seo` yapıldı. |
| `skills/seo/{schema,programmatic-seo}/` | coreyhaines31/marketingskills (e85f3cb) + agent-platform | MIT | Gövde: agent-platform'un kısa Türkçe uyarlaması; `references/` upstream. |
| `skills/seo/kanitli-seo/` | AgricIDaniel/claude-seo (6be93f4) yaklaşımı, agent-platform `evidence-seo`; `references/` marketingskills `seo-audit` + `ai-seo` | MIT | Türkçe uyarlama. |
| `skills/seo/kaynakli-icerik/` | AgriciDaniel/claude-blog (3544423) yaklaşımı, agent-platform `content-evidence` | MIT | Türkçe uyarlama. |
| `skills/cekirdek/entegrasyon-guvencesi/` | addyosmani/agent-skills (api-and-interface-design, observability), agent-platform `integration-assurance` | MIT | Canlı veri kurallarıyla daraltılmış uyarlama. |
| `skills/cekirdek/uzman-inceleme/` | agent-platform `shared-review` (yerel) | — | Rol dosyaları `agents/claude/`. |
| `skills/cekirdek/domain-modeling/` | mattpocock/skills (5beb35b) via agent-platform | MIT | Yerel kapsam bölümü eklendi. |
| `agents/claude/` 9 uzman (guvenlik-denetcisi … yonetim-kurmayi) | Kullanıcının mevcut `~/.claude/agents` kadrosu | — | Aynen; kitin tek kaynağı oldu. |
| `skills/cekirdek/inceleme`, `denetim` | dietrichgebert/ponytail (09c434a), addyosmani/agent-skills (aeac41d), mattpocock/skills (5beb35b) | MIT | Türkçe yeniden yazım, proje kurallarını kontrol listesine çevirme adımı eklendi. |
| `skills/cekirdek/hata-ayiklama` | mattpocock/skills, obra/superpowers (2ce8aa1), juliusbrussee/caveman (b4531df) | MIT / Apache-2.0 | Türkçe sentez. |
| `skills/cekirdek/kanitla-bitir` | obra/superpowers, juliusbrussee/caveman, agent-platform `release-evidence` | MIT / Apache-2.0 | Türkçe sentez; sürüm hazırlığı basamakları eklendi. |
| `skills/cekirdek/kuskucu` | addyosmani/agent-skills | MIT | Claude ↔ Codex çapraz model adımı eklendi. |
| `skills/cekirdek/sorgula`, `devir`, `ajan-yazimi` | mattpocock/skills | MIT | Türkçe uyarlama; `devir`'e budama kipi eklendi. |
| `skills/cekirdek/is-plani` | obra/superpowers, addyosmani/agent-skills, mattpocock/skills | MIT | Türkçe sentez. |
| `skills/cekirdek/kaynaga-dayan` | addyosmani/agent-skills | MIT | Türkçe uyarlama, proje sonda/kayıt pratiğine bağlandı. |
| `agents/claude/{inceleyici,kuskucu}` | addyosmani/agent-skills (`agents/`) | MIT | Türkçe uyarlama. |
| `skills/seo/isletme-gorunurlugu/` | orca.agentics Instagram videosu "30 places to list your business so ChatGPT recommends you" (2026-11-29) | — (yalnız fikir) | Beş grup ve "her yerde aynı ad/adres/açıklama" kuralı alındı; Türkiye platformları, kimlik kartı → site/JSON-LD bağı, yetki sınırı ve ölçüm eklendi; ABD'ye özgü platformlar ve etkileşim kancası ayıklandı. |
| `skills/youtube/yt-*` (7) | Jakeschincariol/youtube-agent-skill (a2feb21) | MIT | 11 skill'den 7'si (5 + yt-script/yt-edit bağımlılık); yt-package ve yt-script'te global `~/.claude/youtube/voice.md` yerine projenin kanal ses notları; kod aynen. 2026-11-30 eklendi; değerlendirme `~/Claude/icerik-kanallari/docs/arastirma/08-youtube-agent-skill.md`. |
| `skills/video/{hyperframes,hyperframes-cli,hyperframes-registry,media-use,reverse-any-video,style-sampling,slideshow,remotion-to-hyperframes,figma}` | heygen-com/hyperframes `skills/` (ef8726b) | Apache-2.0 | Aynen; `hyperframes` ve `media-use` başına yerel not: telemetri kapalı, CLI 0.10.2 sabit, usage beacon yok, önce yerel/ücretsiz araç, HeyGen/ElevenLabs yalnız açık istekle. |
| `skills/video/lemo-opuscar/` | lemomo-ai/lemo-opuscar `plugin/skills/lemo-opuscar` (439b98a) | MIT (kod) + CC BY-NC 4.0 (belgeler; kendi filmlerimiz için ek izin) | Başa yerel not: kütüphane `LEMO_OPUSCAR_HOME` ile projedeki sabit klon; dışarı paylaşım yok. Kit deposu özel. |
| `skills/video/gbro-collage-broll/` | pyang5166/gbro-collage-broll (a1a4ee2) | MIT | Başa Türkçe not: ücretli Gemini API uyarısı, AI beyanı. |
| `skills/video/el-cizimi-animasyon/` | JohnHeibel/ClaudeAnimationBase (0ac8bf2) şablonu `sablon/` | MIT (kod; Clawd karakteri kapsam dışı) | SKILL.md bizim; Clawd model sayfası görselleri çıkarıldı; yayında kendi karakter. |
| `skills/video/tek-plan-hareket/` | feitangyuan/onetake (4e024be) — **yalnız fikir** | onetake: PolyForm Noncommercial (kod/metin alınmadı) | Genel yönetmenlik ilkeleri (referansı ölçme, üç ana fikir, taşıma, tempo, kamera, bulanıklık, tek oda ses, ikinci dil) bağımsız Türkçe yazıldı; araç olarak HyperFrames/Remotion. onetake'in kendisi para kazanan işte kullanılmaz. |
| `skills/video/voicestudio/` | debpalash/VoiceStudio `skills/voicestudio` (a28e421); uygulama v0.5.8 `/Applications` (SHA256 + notarize doğrulandı) | AGPL-3.0 (uygulama); model ağırlıkları ayrı (OmniVoice CC-BY-NC) | Başa yerel not: yalnız Apache/MIT doğrulanmış modeller para kazanan işte, model indirme onaylı, analitik onayı kullanıcıda. `voicestudio-maintainer` alınmadı (depo geliştiricisi için). 2026-12-01; kaynak aykutucesai Instagram reel'i. |
| `skills/youtube/short-video-distribution/` | affaan-m/everything-claude-code (4adeee6) | MIT | Yalnız bu skill; başa yerel not (kitte olmayan skill adlarının karşılığı, tarayıcıdan yükleme yok, proje onay kuralı önce). ECC'nin kalan 327 skill'i, 72 ajanı, hook'ları ve `install.sh`'i alınmadı: her oturuma yüzlerce açıklama yükler, hook'lar her turda çalışır; değerlendirme `~/Claude/icerik-kanallari/docs/arastirma/12-reel-turu-2026-12-01.md`. 2026-12-01. |
| `skills/cekirdek/tdd/` | mattpocock/skills `skills/engineering/tdd` (fe3b143 sonrası yerel kopya) | MIT | Yerel uyarlama (upstream'den farklı); 2026-12-02 kite alındı. |
| `skills/cekirdek/karpathy-guidelines/` | multica-ai/andrej-karpathy-skills (2c60614) | MIT (README) | Aynen. |
| `skills/tasarim/ui-ux-pro-max/` | nextlevelbuilder/ui-ux-pro-max-skill | MIT | Başa yerel KAPI bölümü; 2026-12-02 kite alındı. |
| `skills/tasarim/frontend-design/` | anthropics/skills `skills/frontend-design` | Apache-2.0 (klasörde LICENSE.txt) | Aynen. |
| `skills/tasarim/web-design-guidelines/` | vercel-labs/agent-skills (5a37a63) | MIT (README) | Aynen; kurallar çalışırken kaynaktan çekilir. |
| `skills/tasarim/web-ui-standard/` | Kullanıcının kendi skill'i | — | Proje adları genelleştirildi. |
| `global/DISIPLIN.md` | Kullanıcının `~/.claude/CLAUDE.md` çalışma disiplini (Karpathy gözlemlerinden) | — | 2026-12-02 kite taşındı; `kur.sh` AGENTS.md ile birlikte bloğa yazar. |
| `global/AGENTS.md` | multica-ai/andrej-karpathy-skills (2c60614), dietrichgebert/ponytail + mevcut CLAUDE.md kuralları | MIT | Bu kite özgü sentez. |

## Güncelleme yöntemi

1. Kaynak repoyu klonla, yukarıdaki commit ile son hâli arasındaki farka bak (`git log <commit>..`).
2. **Olduğu gibi alınanlar** (tasarım, SEO): klasörü yeniden kopyala, tablodaki değişiklikleri yeniden uygula.
3. **Sentezler**: farktaki yeni fikir gerçekten değer katıyorsa Türkçe metne elle işle; körlemesine kopyalama.
4. Bu tablodaki commit'i güncelle, `bash kur.sh --kontrol` çalıştır.
5. Kaynak repolardaki betik ve hook'ları kitte çalıştırmadan önce oku (ağ, telemetri, dosya yazma).
