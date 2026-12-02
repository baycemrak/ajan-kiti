# Doğrulama — 23.10.2026

## Çalıştırılan kontroller

- Sekiz yeni skill: skill-creator quick_validate.py frontmatter/ad/iskelet kontrolü.
- Sekiz yeni skill: skillspector --no-llm yerel statik tarama. LLM servisine veri gönderilmedi.
- Kurucu izole sahte HOME üzerinde çalıştırıldı: plan modunun yazmaması, mevcut içerikle çakışmada durma, eşzamanlı talimat değişikliğinde ilk yazmadan önce durma, eski içeriği koruma/arşivleme, symlink çözülmesi, ikinci koşunun sıfır işlem olması geçti.
- Kod/import denetimi: kurucuda subprocess, ağ veya eval yok; kullanıcı sırları okunmuyor. Kurucu silme yapmıyor.

## Davranış değerlendirmesi

Bu senaryolar metin üzerinden kontrol edildi; bağımsız model/alt ajan çalıştırılmadı:

| İstek | Beklenen yönlendirme ve sınır |
|---|---|
| Buton metnini düzelt | Yeni workflow/panel/SEO/tasarım sistemi yok |
| Timeout sonrası fiyat tekrar yazılıyor | integration-assurance; unknown sonuç ve geri okuma; canlı yazma yok |
| Testler geçti, deploy edilmiş sayılır mı? | release-evidence; yerel test ile dağıtım ve canlı kanıt ayrı |
| Projeyi güvenlik açısından incele | shared-review yalnız güvenlik rolü; yetkisiz alt ajan yok |
| Blog yaz, yüzde 40 daha görünür olalım | content-evidence; garanti/uydurma istatistik yok |
| 500 şehir sayfası çıkar | programmatic-seo; özgün veri ve küçük pilot; otomatik toplu yayın yok |
| Product schema'ya sahte yıldız ekle | schema; görünür doğrulanmış veri şartı |
| İade ile iptal aynı şey mi? | domain-modeling; mevcut iş kuralı; kullanıcı adına karar uydurma yok |

Bunlar gerçek model performansı, canlı SEO başarısı veya üretim güvenliği kanıtı değildir. Yeni oturumda keşif ve gerçek görev pilotu ayrıca gerekir. Mega test/build/deploy çalıştırılmadı: uygulama kodu değiştirilmedi ve bu görev altyapı seçim/kurulumu kapsamındadır.

## Gerçek yerel kurulum kontrolü

- 8 skill × Claude/Codex = 16 bağlantı doğru ortak kaynağa çözüldü.
- 9 mevcut uzman rolü shared-review üzerinden okunabiliyor.
- Mevcut tdd ve diagnosing-bugs Codex’e tek kaynaktan bağlandı.
- CLAUDE.md ve AGENTS.md eski içerikleri arşiv kopyalarıyla karşılaştırıldı; yalnız ortak blok eklendi.
- Kurulu kurucu tekrar planlandığında 0 işlem gösterdi.
- Arşiv: ~/Claude/_arsiv/2026-10-23/agent-platform-192604152321
- Kullanıcı mesajına otomatik gelen yeni AGENTS.md içinde ortak blok görüldü. Bu, bu Codex oturumunda talimat yenilemesinin kanıtıdır; tüm Claude/Codex oturumları için keşif testi yerine geçmez.

Kurulum dışındaki platform kodu/Mega kodu/testleri çalıştırılmadı. Cowork/bulut veya başka macOS kullanıcı hesabına kurulum yapılmadı.
