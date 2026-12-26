---
name: ajan-yazimi
description: Ajanların okuduğu belgeleri — CLAUDE.md, AGENTS.md, skill (SKILL.md), alt ajan tanımı, ortak ilke dosyası — yazarken, düzenlerken ya da budarken kullan; kuralın nereye konacağına (proje mi, ortak kit mi, skill mi) karar verirken de. "skill yaz", "CLAUDE.md'ye ekle", "AGENTS.md güncelle", "talimatı düzelt", "ajan kitine ekle" dendiğinde kullan.
---

# Ajanlar için yazım

Ajan aynı belgeyi her seferinde aynı **süreçle** işlemeli. Bunu belirleyen kaldıraçlar:

## Nereye yazılır (tek doğru kaynak)

| Ne | Nereye |
| --- | --- |
| Bir projeye özgü değişmez kural, komut, mimari | O projenin `CLAUDE.md` (Codex için `AGENTS.md` ona bağlanır/işaret eder) |
| Tüm projelerde geçerli çalışma ilkesi | `ajan-kiti/global/AGENTS.md` |
| Belirli bir durumda tetiklenen yöntem | `ajan-kiti/skills/<paket>/<ad>/SKILL.md` |
| Taze bağlamda çalışması gereken rol | `ajan-kiti/agents/claude/<ad>.md` |
| Güncel durum, son kararlar | Projenin devir kaydı (talimat dosyasına değil) |

Aynı anlam iki yerde yazılmaz; ikinci yer birinciye işaret eder.

## İki yük

- **Bağlam yükü:** her zaman yüklenen satır (talimat dosyası, skill açıklaması) her turda token ve
  dikkat harcar. En sert budanması gereken yer burasıdır.
- **Bilişsel yük:** kullanıcının hangi belgenin ne zaman kullanılacağını bilmesi. İnsan kararının
  önemli olduğu yerde harca.

## Skill açıklaması = tetikleyici

- `name` klasör adıyla aynı; küçük harf, rakam, tire (Türkçe karakter yok).
- `description` (≤1024 karakter): önce ne yaptığı, sonra **ne zaman** — kullanıcının gerçekten
  söyleyeceği Türkçe ifadeler ve gerekiyorsa İngilizce karşılıkları. Her ayrı durum için bir
  tetikleyici; eşanlamlı yığma.
- YAML: açıklamayı tırnak işaretiyle başlatma (ya da tamamını tırnakla); `: ` dizisi içeriyorsa
  tamamını tırnağa al.
- Yalnız bazı durumlarda gereken ayrıntıyı `references/` altına taşı ve gövdeden hangi durumda
  okunacağını söyleyerek işaret et (kademeli açılım). Gövde ~200 satırı geçmesin.

## Adımlar ve bitiş ölçütü

Her adım, ajanın bittiğini anlayabileceği **denetlenebilir** bir ölçütle biter ("tüm çağıranlar
kontrol edildi" > "anlaşıldı"). Bulanık ölçüt erken bitirmeyi davet eder; önce ölçütü keskinleştir.

## Dil

- Hedef davranışı **olumlu** yaz ("tek satırlık yorum yaz"); yasak, olumlu karşılığıyla birlikte ve
  yalnız sert korkuluk olarak.
- Modelin zaten bildiği güçlü bir kavramı tek kelimeyle kullan (ör. "cerrahi değişiklik", "iz mermisi",
  "kırmızı") — üç sıfatlık açıklama yerine.
- Modelin varsayılan olarak zaten yaptığı şeyi söyleyen cümle yük boşa harcar; tümüyle sil.

## Budama

- Ortam zaten söylüyorsa (`package.json` script'leri, dizin yapısı, `--help`) tekrar etme; yalnız
  bakarak bulunamayanı yaz: yazılmamış gelenek, bir seçimin nedeni, config'in itiraf etmediği tuzak.
- Eskiyen satırı sil; "eklemek güvenli, silmek riskli" tortusuna izin verme.
- Bir talimatı değiştirdikten sonra onu gerçek bir görevde çalıştırarak dene; tartışarak değil.

## Kit değişikliği

`ajan-kiti` içinde değişiklik yaptıysan: kit kökünde `bash kur.sh --kontrol` ile doğrula, `README.md`
ve gerekiyorsa `KAYNAKLAR.md`'yi güncelle, kullanıcılara `kur` betiğini yeniden çalıştırmalarını söyle.

<!-- Kaynak: mattpocock/skills (writing-for-agents), MIT. Uyarlandı. -->
