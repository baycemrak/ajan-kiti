---
name: e2e-test
description: Tarayıcıda uçtan uca test (Playwright; Cypress'te aynı ilkeler) yazarken, kararsız (flaky) testi teşhis ederken ya da e2e'yi CI'a bağlarken kullan — neyin e2e ile sınanacağı, rol tabanlı seçici, sabit bekleme yerine yeniden deneyen doğrulama, test verisi yalıtımı, ağ taklidi sınırı, iz (trace) ve artefakt. "e2e test yaz", "Playwright", "Cypress", "uçtan uca test", "test bazen geçiyor bazen kalıyor", "flaky" dendiğinde kullan. Birim ve entegrasyon testi için tdd. Use for browser end-to-end tests, flaky test diagnosis and Playwright CI setup.
---

# E2E test

API adları playwright.dev'den doğrulandı (26.12.2026); kurulu sürüm `npx playwright --version`, ad
tutmuyorsa `kaynaga-dayan`. Hedef adres canlı sistemse test orada veri yazmaz.

## 1. Ne e2e ile sınanır

- **Girer:** kullanıcının işi bitirdiği 3–10 kritik yol (giriş, ödeme, kayıt, veri kaybettiren işlem).
  Yol başına bir mutlu akış + en pahalı tek hata.
- **Girmez:** doğrulama kuralı kombinasyonları, hesap, biçimleme, hata metni çeşitleri → birim ya da
  entegrasyon testi (`tdd`). Ölçüt: test yalnız tarayıcıda görülen bir kablolamayı kanıtlıyor mu?
- Kanıt: `npx playwright test --list` çıktısındaki adlar kritik yol listesiyle bire bir eşleşir.

## 2. Seçici ve bekleme

| Durum | Yap |
| --- | --- |
| Öğe seçeceksin | `getByRole(…, { name })` → `getByLabel` → `getByText` → `getByTestId`. CSS/XPath yalnız gerekçeli. Rol bulunamıyorsa önce işaretlemeyi düzelt: bu bir erişilebilirlik bulgusudur |
| Locator birden çok öğe buldu | `.first()` ile susturma; üst rolle ya da `filter({ hasText })` ile daralt |
| "Biraz beklemesi lazım" | `waitForTimeout` / `sleep` yok. Beklenen durumu doğrula: `await expect(locator).toBeVisible()` / `toHaveText()` |
| Değer okuyup karşılaştıracaksın | `expect(await x.isVisible()).toBe(true)` bir kez okur; `await expect(x).toBeVisible()` yeniden dener |
| Sayfa "yüklensin" | `networkidle` ve `waitForNavigation` yok; ekranda görünen sonucu ya da `waitForURL`'i bekle |
| Tıklama tutmuyor | `force: true` yok; öğeyi örten katmanı ya da devre dışı durumu bul |

Kanıt: `python3 betik/kokular.py <test klasörü>` → `0 koku`. Bilerek kalan satır `koku-yok: <neden>` taşır.

## 3. Veri ve yalıtım

- Her test kendi verisini API ya da fikstürle kurar (arayüzden değil), benzersiz adla; başka testin
  bıraktığına ve çalışma sırasına güvenmez. `test.describe.serial` zinciri bağımsız testlere bölünür.
- Giriş her testte arayüzden yapılmaz: setup projesi `storageState`'i `playwright/.auth/` altına yazar,
  klasör `.gitignore`'dadır (dosya oturum çerezi taşır). Sunucu durumunu değiştiren testlerde işçi
  başına ayrı hesap (`test.info().parallelIndex`).
- Kanıt: `npx playwright test <dosya>:<satır>` tek başına geçer; `--repeat-each=3 --workers=4` de geçer.

## 4. Ağ taklidi sınırı

- **Taklit et** (`page.route` + `route.fulfill`): denetlemediğin üçüncü taraf (ödeme, harita, analitik)
  ve gerçekte üretilemeyen hata (500, zaman aşımı). Yanıtı gerçek kayıttan al (`routeFromHAR`), uydurma.
- **Taklit etme:** kendi API'n ve veritabanın; yoksa test kablolamayı değil taklidi kanıtlar.

## 5. Kararsız test

1. Oranı ölç: `npx playwright test <dosya>:<satır> --repeat-each=20` (işçi sayısı CI ile aynı) → "3/20 kaldı".
2. İz al: `--trace on`, sonra `npx playwright show-trace <trace.zip>`; kalan adımdaki DOM, ağ, konsol.
3. Nedeni adlandır: doğrulamasız bekleme yarışı · paylaşılan veri ya da sıra · animasyon/örtü ·
   saat/rastgelelik · üründeki gerçek yarış (hatadır → `hata-ayiklama`).
4. Düzelt, aynı komutla 20/20 gör.

`retries` artırmak, zaman aşımını büyütmek, `test.skip`/`fixme` teşhis değildir. Yeniden denemede geçen
test "flaky" raporlanır ve açık iş kalemidir; kapı: `--fail-on-flaky-tests`.

## 6. CI

- Config: `forbidOnly: !!process.env.CI`, `retries: process.env.CI ? 2 : 0` (yalnız iz toplamak için),
  `trace: 'on-first-retry'`. `playwright-report/` her koşuda artefakt (`if: ${{ !cancelled() }}`).
- Paralellik: resmî CI örneği kararlılık için `workers: process.env.CI ? 1 : undefined` kullanır; hız
  için işçi artırma, `--shard=1/3` ile makinelere böl. Paralelde kırılan test §3'ün hatasıdır.
- Tarayıcı: yalnız gerekeni kur (`npx playwright install chromium --with-deps`).
- Erişilebilirlik: `@axe-core/playwright`, `new AxeBuilder({ page }).analyze()` → `violations` boş (elle denetim ayrı).
- Cypress: aynı kurallar; `cy.wait(ms)` yerine `cy.intercept` takma adı + `cy.wait('@ad')`
  (doğrulanmadı: bu skill yazılırken Cypress belgesi açılmadı).

**Çıktı:** kritik yollar ve testleri · taklit edilen uçlar · `kokular.py` çıktısı · çalıştırılan komut ve
geçen/kalan/flaky sayısı · çalıştırılamayan (neden).
