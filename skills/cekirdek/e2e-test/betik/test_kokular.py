#!/usr/bin/env python3
"""python3 betik/test_kokular.py"""
import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
from kokular import tara

BETIK = os.path.join(os.path.dirname(__file__), "kokular.py")

KOTU = """import { test, expect } from '@playwright/test';
test.only('sepete ekler', async ({ page }) => {
  await page.goto('/urun/1');
  await page.waitForTimeout(2000);
  const dugme = await page.$('.btn-primary');
  await page.locator('//div[@id="sepet"]/span[2]').click();
  await page.locator('ul > li:nth-child(3) > a').click({ force: true });
  await page.waitForLoadState('networkidle');
  expect(await page.getByText('Sepette').isVisible()).toBe(true);
  await new Promise(r => setTimeout(r, 500));
});
"""

IYI = """import { test, expect } from '@playwright/test';
// eskiden page.waitForTimeout(2000) vardı
test('sepete ekler', async ({ page }) => {
  await page.goto('/urun/1');
  await page.getByRole('button', { name: 'Sepete ekle' }).click();
  await expect(page.getByRole('status')).toHaveText('Sepette 1 ürün');
  await page.locator('#sepet').click();
  await page.getByTestId('odeme').click();
});
"""


def kurallar(metin, ad="a.spec.ts"):
    return [(s, k) for s, k, _ in tara(metin, ad)]


class Kokular(unittest.TestCase):
    def test_kotu_dosyada_her_koku_satiriyla(self):
        self.assertEqual(kurallar(KOTU), [
            (2, "only"), (4, "sabit-bekleme"), (5, "eski-api"), (6, "kirilgan-secici"),
            (7, "kirilgan-secici"), (7, "zorla"), (8, "networkidle"),
            (9, "tek-seferlik-dogrulama"), (10, "sabit-bekleme")])

    def test_iyi_dosya_temiz_ve_yorum_sayilmaz(self):
        self.assertEqual(kurallar(IYI), [])

    def test_cypress_ve_python(self):
        self.assertEqual(kurallar("cy.wait(3000)\ncy.wait('@siparis')\nit.only('x', () => {})\n", "a.cy.js"),
                         [(1, "sabit-bekleme"), (3, "only")])
        self.assertEqual(kurallar("page.wait_for_timeout(500)\ntime.sleep(1)\nel = page.query_selector('.x')\n",
                                  "test_a.py"), [(1, "sabit-bekleme"), (2, "sabit-bekleme"), (3, "eski-api")])

    def test_metin_ve_testid_secicisi_kirilgan_degil(self):
        temiz = """await page.locator('text=Add to cart').click();
await page.locator('text=Sepete hemen ekle').click();
await page.locator('"Sepete hemen ekle"').click();
await page.locator("'Sepete hemen ekle'").click();
await page.locator('data-testid=sepete ekle dugmesi').click();
await page.locator('[data-testid="sepete ekle dugmesi"]').click();
"""
        self.assertEqual(kurallar(temiz), [])
        self.assertEqual(kurallar("await page.locator('div > ul > li:nth-child(3) a').click();\n"
                                  "await page.locator('main section ul a').click();\n"),
                         [(1, "kirilgan-secici"), (2, "kirilgan-secici")])

    def test_gerekceli_istisna(self):
        self.assertEqual(kurallar("await page.waitForTimeout(300); // koku-yok: animasyon süresi ölçülüyor\n"), [])
        self.assertEqual(kurallar("await page.waitForTimeout(300); // koku-yok:\n"), [(1, "sabit-bekleme")])

    def test_komut_satiri(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "e2e", "node_modules", "x"))
            for ad, metin in (("e2e/kotu.spec.ts", KOTU), ("e2e/iyi.spec.ts", IYI),
                              ("e2e/node_modules/x/y.spec.ts", KOTU), ("e2e/yardimci.ts", KOTU)):
                with open(os.path.join(d, ad), "w", encoding="utf-8") as f:
                    f.write(metin)
            r = subprocess.run([sys.executable, BETIK, os.path.join(d, "e2e")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("kotu.spec.ts:4: [sabit-bekleme]", r.stdout)
            self.assertNotIn("node_modules", r.stdout)
            self.assertNotIn("yardimci.ts", r.stdout)
            self.assertIn("2 dosya, 9 koku", r.stdout)
            r = subprocess.run([sys.executable, BETIK, os.path.join(d, "e2e", "iyi.spec.ts")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            r = subprocess.run([sys.executable, BETIK, os.path.join(d, "yok")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


    def test_degiskenle_sleep_sabit_beklemedir(self):
        self.assertEqual(kurallar("await sleep(ms);\nawait sleep(500);\n"), [(1, "sabit-bekleme"), (2, "sabit-bekleme")])
        self.assertEqual(kurallar("function sleep(ms) { return bekle(ms); }\nconst sleep = (ms) => bekle(ms);\n"
                                  "def sleep(sn):\n", "test_a.py"), [])

    def test_test_dosyasi_yoksa_temiz_sayilmaz(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "yardimci.ts"), "w", encoding="utf-8") as f:
                f.write(KOTU)
            r = subprocess.run([sys.executable, BETIK, d], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("test dosyası bulunamadı", r.stderr)


if __name__ == "__main__":
    unittest.main()
