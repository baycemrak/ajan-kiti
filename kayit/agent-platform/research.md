# Repo incelemesi ve seçim kararı — 23.10.2026

## Sonuç ve kapsam

9 özel ajan zaten var. Öncelikli açık, yerel Claude ve Codex arasında erişim/talimat tutarlılığı ve entegrasyon → sürüm → canlı kanıt zinciri. Yeni paket sekiz odaklı skill içeriyor; mevcut ajan kadrosu çoğaltılmıyor.

Bu belge tam güvenlik sertifikası veya tüm repoların satır satır denetimi değildir. 14 benzersiz repo klonlandı; README/skill katalogları, seçilmiş giriş talimatları, manifestler ve kurulum/çalıştırma yüzeyleri incelendi. Script/config dosyalarında import, ağ, subprocess/eval ve yazma/silme desenleri statik tarandı. İşaret bir zafiyet kanıtı değildir. Alınmayan büyük runtime’ların tüm çağrı zincirleri ve testleri çalıştırılmadı. Upstream README başarı/benchmark sayıları bağımsız doğrulanmadı.

## Yerel bulgular

- Ana Claude’da 11 yerel skill, 9 özel ajan; Karpathy ayrıca plugin olarak etkin. Codex’te 6 kullanıcı skill’i (runtime placeholder sayılmadan); 3’ü zaten Claude kaynağına symlink.
- animated-website ve frontend-design ayrı fiziksel kopyalar fakat giriş dosyaları aynı; bu görevde arşivleyip taşınmadı. İleride fark üretme riski sürüyor. ui-ux-pro-max/web-ui-standard/web-design-guidelines tek kaynağa bağlı.
- İkinci/üçüncü klasörleri Electron masaüstü profilleri. Çalışan 16 Code sürecinde HOME aynı, CLAUDE_CONFIG_DIR yok. Bu kanıt yerel Code için ortak default dizini destekler; her model oturumunda skill yükleme testi değildir.
- Claude global talimatı Graphify derken Codex codebase-memory-mcp önceliği veriyor. Ortak ek kurallar kod keşfi önceliğini aynı yönde toplar.
- Mevcut inceleme-paneli tam panel için sabit 1,5–2 milyon token tahmini ve Claude araç isimleri içeriyor. Codex için shared-review bunları gerçek maliyet saymadan, rol bazlı ve ortam araçlarına uygun kullanır.
- is-paneli kişisel mikro-SaaS gelir hedefi ve özel görev dağılımı içeriyor; şirket çapında genel yönetim skill’i diye dağıtılmadı.
- Mega current-state, proje CLAUDE.md, package.json, git status/son commitler okundu. current-state uzundu: başlangıç güncellemeleri ve dönen son bölümler incelendi, tamamı satır satır okunmadı. İş kodu/üretim DB’si incelenmedi; canlı arıza tespiti iddia edilmiyor.

## Repo kararları

### leonxlnx/taste-skill

Kaynak: https://github.com/leonxlnx/taste-skill · commit `6010f91a9935f1c167dfc500fb1a475681892e6b`

**Karar: Tam paket alınmadı.** Art direction ve gerçek tarayıcı eleştirisi yararlı; mevcut frontend-design/tasarim-direktoru ile örtüşüyor. v2 scripts/draw.mjs kullanıcı home geçmişi ve proje dosyası yazar; assets.mjs ağdan görsel indirir; lib/cdp.mjs tarayıcı süreci açıp kendi geçici profilini siler. Mutlak ev stili kuralları mevcut iş uygulamalarının tasarımını ezmemeli. Yeni bir tasarım işi için izole deneme adayı.

Statik tarama: 25 script/config dosyası, 79 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### addyosmani/agent-skills

Kaynak: https://github.com/addyosmani/agent-skills · commit `aeac41d4d005999432bb7312f7ff06383a91d59d`

**Karar: Seçilmiş uyarlama.** API idempotency, unknown sonuç, atomik sahiplenme ve observability fikirleri integration-assurance içine alındı. Tam lifecycle/hook/komut paketi alınmadı. Repo README bireysel skill kopyasında ../../references bağlantılarının kırılabileceğini söylüyor; yeni uyarlama kendine yeterli. Her PR için geniş süreç zorunluluğu yerine risk odaklı kapsam.

Statik tarama: 45 script/config dosyası, 223 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### juliusbrussee/caveman

Kaynak: https://github.com/juliusbrussee/caveman · commit `b4531dfc05a3ef0ba93b57e8bfa5f48564a4b4d6`

**Karar: Alınmadı.** v4 README altı parçanın kurulum sonrası açık olduğunu söylüyor; yalnız kısa cevap promptu değil, proxy/model yönlendirme, bellek ve sıkıştırma bileşenleri var. Şirket entegrasyonlarında yeni veri/kimlik geçiş katmanı için gereksiz kapsam. Temel skill kısa yazı ve kritik olumsuzlukları koruma bakımından makul; mevcut iletişim kuralları zaten yeterli. Tüm runtime güvenlik denetimi yapılmadı.

Statik tarama: 384 script/config dosyası, 1828 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### Graphify-Labs/graphify

Kaynak: https://github.com/Graphify-Labs/graphify · commit `c588b72d936927790a87ad009955078ed40562a3`

**Karar: Mevcut kurulum korunuyor; yükseltilmedi.** Yerelde graphifyy 0.9.23 var; kaynak pyproject 0.9.94. Güncel repo belge/PDF/medya, MCP ve farklı LLM sağlayıcı seçenekleri içeriyor; hooks.py arka plan süreçleri başlatabiliyor. Codebase-memory-mcp Claude ve Codex yapılandırmalarında var; kod keşfinde ikinci zorunlu graf gereksiz. Belge/çoklu medya grafı ayrı kullanım olabilir. Mevcut binary sağlık testi ve karşılaştırmalı retrieval benchmark yapılmadı; daha iyi olduğu iddia edilmez.

Statik tarama: 123 script/config dosyası, 1316 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### nextlevelbuilder/ui-ux-pro-max-skill

Kaynak: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill · commit `d14efff8ed1faa4187f004f79926f428c8074ec7`

**Karar: Yerel sürüm/kapı korundu.** Claude kaynağı Codex’te symlink. Yerel kapı küçük UI işlerini gereksiz tasarım sürecine sokmuyor ve Motion politikasını koruyor. Upstream genişleyen design/brand/banner/slides paketleri ek bağımlılık ve çakışma yaratır. Arama girişindeki persist varsayılan kapalı; otomatik veri/CLI güncellemesi yapılmadı. Tüm veri setlerinin kalite veya güncellik eşitliği kanıtlanmadı.

Statik tarama: 161 script/config dosyası, 495 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### dietrichgebert/ponytail

Kaynak: https://github.com/dietrichgebert/ponytail · commit `09c434ab73ca43761c5d8b0c5d341926c2fba710`

**Karar: Ayrı kurulum alınmadı.** Mevcut CLAUDE.md’de kapsam, mevcut kod → standart özellik → kurulu bağımlılık tercihi, shortcut işareti, riskli mantığa test ve atlanan kontrollerin raporlanması zaten bulunuyor. Temel Ponytail skill’inde aynı ilkeler var. Ek oturum modu ve hook yerine mevcut kurallar daha az çakışmayla aynı ihtiyacı karşılıyor. Bu bir üretkenlik benchmark sonucu değildir.

Statik tarama: 50 script/config dosyası, 95 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### anthropics/skills

Kaynak: https://github.com/anthropics/skills · commit `dbd4588f9e1033efb41dad4bef2f7947c8993d44`

**Karar: Toplu kurulum alınmadı.** frontend-design zaten iki tarafta mevcut ve yerel kopyaları byte düzeyinde aynı. Codex doküman/PDF/sunum/sheet araçları bu oturumun plugin kataloğunda mevcut; Claude hesaplarının bütün yerleşik yetenekleri denetlenmedi. Kaynak README belge skill’lerinin source-available olup tüm reponun tek tip açık lisans olmadığını söylüyor. webapp-testing kaynak okumadan script çalıştırmayı öneriyor: yerel kurulum korumasıyla çelişiyor. canvas-design/algorithmic-art görev özelinde değerlendirilebilir; şirket marka kılavuzu diye Anthropic markası kurulmaz.

Statik tarama: 76 script/config dosyası, 514 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### multica-ai/andrej-karpathy-skills

Kaynak: https://github.com/multica-ai/andrej-karpathy-skills · commit `2c606141936f1eeef17fa3043a72095b4765b9c2`

**Karar: Zaten var; korunuyor.** Codex karpathy-guidelines SKILL.md dosyası incelenen upstream ile byte düzeyinde aynı. Claude’da karpathy plugin etkin. Yerel global talimatlar canlı veri, birlikte çalışma ve kanıt raporlama kurallarıyla daha özel. İkinci kopya kurulum yok. GitHub API üst düzey lisansı null döndürdü; skill manifesti MIT beyan ediyor, yeni dağıtım yapılmadı.

Statik tarama: 2 script/config dosyası, 0 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### mattpocock/skills

Kaynak: https://github.com/mattpocock/skills · commit `5beb35b040e3de97e54fa9e386d7e42d15c295c2`

**Karar: domain-modeling alındı; mevcut TDD/debug ortak erişime açıldı.** Domain modeling ve iki biçim referansı sabit committen alındı, mevcut proje belgelerini koruma ve salt okunur incelemede karar yazmama kalibrasyonu eklendi. Yerel tdd ve diagnosing-bugs upstream ile aynı değil; korunuyor. tdd her test sınırında onay istiyor, debugging kod okumayı tekrar üretimden önce aşırı kısıtlıyor: COMMON.md bunu mevcut yetki ve gerekli keşif lehine kalibre ediyor. grilling/handoff ana Claude’da var; zorunlu sorgulama/ticket/commit akışı eklenmedi.

Statik tarama: 11 script/config dosyası, 6 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### obra/superpowers

Kaynak: https://github.com/obra/superpowers · commit `2ce8aa15d05bd57213e6f746f953aafb7ded7a8b`

**Karar: Tam paket alınmadı; doğrulama yaklaşımıyla uyumlu yerel akış.** using-superpowers her konuşma öncesi ve yüzde 1 ihtimalde skill yükleme ister; SessionStart hook’u var. Küçük işi büyütmemek ve görev bazlı seçim ilkeleriyle çakışma riski. TDD/debug zaten var. release-evidence yerel kurallar üzerine kuruldu; Superpowers kod/scripti kopyalanmadı. Otomatik alt ajan, worktree ya da commit rejimi kurulmadı.

Statik tarama: 30 script/config dosyası, 31 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### AgricIDaniel/claude-seo

Kaynak: https://github.com/AgricIDaniel/claude-seo · commit `6be93f45064ffbadced572b5d5c95f55fd263af0`

**Karar: evidence-seo içine seçilmiş uyarlama.** Geniş teknik/içerik/ürün kapsamı yararlı. Hub 25 alt skill/19 ajan tanımlıyor; tam denetimde çok sayıda agent ve API açılabiliyor. Runtime setup kapısının açık olması iyi; Google/IndexNow ve diğer yazıcı scriptleri ayrı yetki gerektiriyor. Community Footer ve sürekli PDF teklifi bizim işimiz için gereksiz. Python runtime, Chromium, OAuth, hooks ve ücretli uzantılar kurulmadı.

Statik tarama: 97 script/config dosyası, 691 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### zubair-trabzada/geo-seo-claude

Kaynak: https://github.com/zubair-trabzada/geo-seo-claude · commit `989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c`

**Karar: Tam paket alınmadı.** Kurucu tüm geo skill/ajanlarını ~/.claude içine kopyalar, eski venv’i rm -rf ile değiştirir ve bağımlılıklar kurar. geo-citability sayısal ağırlıklarla iç puan, genel citation oranları ve tahmini puan artışı üretir; bunların bu sitelerde geçerliliği doğrulanmadı. Resmi Google belgesi AI özellikleri için özel schema/AI dosyası gerekmediğini söylüyor. evidence-seo gözlem/hipotez ayrımını korur; Google dışındaki motorlar hakkında aynı davranış varsayılmaz.

Statik tarama: 20 script/config dosyası, 62 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### coreyhaines31/marketingskills

Kaynak: https://github.com/coreyhaines31/marketingskills · commit `e85f3cbc2e4a79bf33b2a12e9bdd9087d414735b`

**Karar: schema + programmatic-seo kısa uyarlamaları alındı.** Kullanıcının iki bağlantısı aynı repo. schema görünür içerik/doğrulama ve Google uygunluğu ayrımı güçlü. Programmatic SEO özgün değer/pilot/indeksleme için yararlı; subdomain her zaman otoriteyi böler gibi kesin kural alınmadı. Örneklerde JSON yorumları yerine yalnız geçerli JSON ve güvenli HTML serializer istendi. Büyük pazarlama kataloğu, reklam ve yayın CLI’ları eklenmedi.

Statik tarama: 139 script/config dosyası, 144 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

### AgriciDaniel/claude-blog

Kaynak: https://github.com/AgriciDaniel/claude-blog · commit `354442348815a7f0327077ad89af2c43cf4b4ab4`

**Karar: content-evidence içine seçilmiş uyarlama.** Brief, kaynak doğrulama, marka sesi ve çıktı kontrolü alındı. 32 skill dizini, beş ajan, her taslakta HTML/PDF/hero/üç viewport ve >=90/100 teslim eşiği bizim her içerik görevimiz için gereksiz. NotebookLM tarayıcı kimlikleri, ses/görsel sağlayıcıları, Google API runtime ve brain paketi kurulmadı. İç puanın sonuç garantisi olmadığı korunuyor.

Statik tarama: 297 script/config dosyası, 916 desen eşleşmesi. Bunlar manuel tam-okuma sayısı değildir.

## Popülerlik sinyali

GitHub API subscribers_count gerçek watcher aboneliği olarak kullanıldı; watchers_count yıldızla karışabildiğinden kullanılmadı. Oranlar güvenlik/kalite veya manipülasyon kanıtı değildir.

| Repo | Star | Subscriber | Star/subscriber |
|---|---:|---:|---:|
| leonxlnx/taste-skill | 101494 | 290 | 350.0 |
| addyosmani/agent-skills | 109857 | 545 | 201.6 |
| juliusbrussee/caveman | 114577 | 256 | 447.6 |
| Graphify-Labs/graphify | 133693 | 410 | 326.1 |
| nextlevelbuilder/ui-ux-pro-max-skill | 139313 | 569 | 244.8 |
| dietrichgebert/ponytail | 174559 | 412 | 423.7 |
| anthropics/skills | 183220 | 1120 | 163.6 |
| multica-ai/andrej-karpathy-skills | 222815 | 1287 | 173.1 |
| mattpocock/skills | 301585 | 1577 | 191.2 |
| obra/superpowers | 304095 | 1093 | 278.2 |
| AgricIDaniel/claude-seo | 19822 | 162 | 122.4 |
| zubair-trabzada/geo-seo-claude | 11204 | 79 | 141.8 |
| coreyhaines31/marketingskills | 56191 | 393 | 143.0 |
| AgriciDaniel/claude-blog | 2487 | 19 | 130.9 |

## Kurulum sınırı ve lisans

Yeni skill’ler Markdown ve domain-modeling için iki Markdown referansı + UI metadata içerir. Upstream runtime/script/hook/proxy kurulmaz. Paket kurucu sadece yerel dosya kopyalama, link ve iki global talimata ek yapar; ağ çağrısı veya hesap anahtarı okuması yok. Varsayılan plan modu; çakışmada durur; değiştirdiği talimatları arşivler.

Seçilmiş MIT kaynak lisansları licenses/ içinde; domain-modeling kopya+yerel kalibrasyon, diğer yeni kaynaklar kısa uyarlamalar veya yerel yazımdır. Kaynak metadata’sındaki license=null güvenli lisans varsayımı yapılmadığını gösterir.

Skillspector --no-llm schema/programmatic-seo/domain-modeling üzerinde çalıştı. Schema örneğinde dangerouslySetInnerHTML için düşük güvenli bir statik uyarı var; örnekte < kaçışı mevcut. Yeni schema skill’i güvenli serializer şartını açıkça yazar. Statik tarayıcının SAFE etiketi güvenlik garantisi değildir; LLM analizi yapılmadı.

## Mega için bir sonraki gerçek kalite denemesi

Bu görev Mega’yı değiştirmedi. İlk kullanımda tek bir bağlayıcı akışı seçilerek kaynak → eşleme → domain → upsert → ekran yolu, duplicate/timeout/sayfalama testleri ve son canlı geri okuma kanıtı incelenmeli. Aynı şekilde bir fiyat gönderme ekranında mock ve gerçek yayın doğrulaması ayrı tutulmalı. Kapsamlı tüm-repo paneli yerine bu pilotun bulgu kalitesi ve harcanan süre ölçülmeli.

## Resmi kaynaklar

- Codex skills: https://learn.chatgpt.com/docs/build-skills
- Codex AGENTS: https://learn.chatgpt.com/docs/agent-configuration/agents-md
- Claude Code skills ve Cowork sınırı: https://code.claude.com/docs/en/skills
- Claude import: https://code.claude.com/docs/en/memory
- Google AI görünürlüğü: https://developers.google.com/search/docs/appearance/ai-features
- Google ölçekli AI içerik: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content

Kurulum sonrası dosya/link kontrolü ve davranış doğrulamasının sınırları validation.md içinde.
