---
name: tdd
description: Önce test, sonra kod (test-driven development). Özellik ya da hata düzeltmesi test önce yazılarak yapılacaksa, "TDD", "önce test yaz", "kırmızı-yeşil", "red-green-refactor", "bu hatayı testle yakala", "entegrasyon testi yaz" dendiğinde kullan. Tarayıcıda uçtan uca test için `e2e-test`.
---

# Önce test, sonra kod

TDD kırmızı → yeşil döngüsüdür. Bu skill o döngüden saklamaya değer testler çıkması için başvuru kaynağıdır:
iyi test nedir, test nereye konur, hangi kalıplar tuzaktır, döngünün kuralları. Her bölüm her turda geçerlidir.

Kod tabanını tanırken varsa `CONTEXT.md`'yi oku: test adları ve arayüz sözcükleri projenin alan diliyle aynı
olsun. Dokunduğun alandaki ADR'lere uy.

## İyi test nedir

Test, davranışı açık arayüzden doğrular; iç ayrıntıyı değil. Kod baştan yazılabilir, test değişmemelidir.
İyi test şartname gibi okunur: "geçerli sepetle ödeme tamamlanır" hangi yeteneğin var olduğunu söyler ve iç
yapıya bakmadığı için yeniden düzenlemeden sağ çıkar.

Örnekler: [tests.md](tests.md). Taklit (mock) kuralları: [mocking.md](mocking.md).

## Dikiş yeri — test nereye konur

**Dikiş yeri** (seam), içeri uzanmadan davranışı gözlediğin açık sınırdır. Testler dikiş yerinde durur,
iç parçalara karşı yazılmaz.

Test yazmadan önce sınanacak dikiş yerlerini tek satırda yaz ("açık arayüz şu, şuradan sınıyorum"). Her şeyi
sınayamazsın; dikiş yerini baştan belirlemek emeği kritik yola ve karmaşık mantığa indirir. Dikiş yeri bir iş
kuralını ya da herkese açık sözleşmeyi değiştiriyorsa kullanıcıya sor; değiştirmiyorsa varsayımını yazıp ilerle.

## Tuzak kalıplar

- **İç yapıya bağlı test** — iç yardımcıyı taklit eder, özel yöntemi sınar ya da yan kanaldan doğrular
  (arayüz yerine veritabanını sorgular). Belirtisi: davranış değişmediği hâlde yeniden düzenlemede kırılır.
- **Totolojik test** — beklenen değeri kodun hesapladığı yoldan yeniden hesaplar
  (`expect(add(a, b)).toBe(a + b)`, elle aynı yoldan türetilmiş anlık görüntü, kendine eşit sabit). Yapısı
  gereği geçer, kodla asla çelişemez. Beklenen değer bağımsız kaynaktan gelir: bilinen doğru sabit, elle
  çözülmüş örnek, şartname.
- **Yatay dilim** — önce bütün testler, sonra bütün kod. Toplu testler *hayal edilen* davranışı sınar:
  biçimi doğrular, gerçek değişikliğe duyarsız kalır ve kodu anlamadan test yapısına bağlanırsın. Bunun yerine
  **dikey dilim**: bir test → bir uygulama → yinele. Her test bir önceki turun öğrettiğine göre yazılır.

## Döngünün kuralları

- **Yeşilden önce kırmızı.** Önce başarısız olan testi yaz ve başarısız olduğunu **gör**; sonra yalnız onu
  geçirecek kadar kod. Yazıldığı anda geçen test hata bulmamıştır, kötü testtir. Gelecekteki testi öngörme.
- **Hata düzeltmesinde** test hatayı yeniden üretir: düzeltmeden önce kırmızı, sonra yeşil.
- **Her turda tek dilim.** Bir dikiş yeri, bir test, bir en küçük uygulama.
- **Yeniden düzenleme döngünün parçası değildir.** O iş inceleme aşamasına aittir (`inceleme` skill'i).
- Bitince bütün test takımını çalıştır; çıktısını görmeden "geçti" deme (`kanitla-bitir`).
