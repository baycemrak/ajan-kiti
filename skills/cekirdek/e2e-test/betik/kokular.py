#!/usr/bin/env python3
"""E2E test dosyalarında kararsızlık kokularını satır numarasıyla sayar (Playwright, Cypress).

  python3 betik/kokular.py e2e/ tests/sepet.spec.ts

Klasörde yalnız test dosyalarına bakar (*.spec|test|cy|e2e.{js,ts,jsx,tsx,mjs,cjs}, test_*.py,
*_test.py); adı verilen dosyaya her zaman bakar. Yorum satırı sayılmaz. Bilerek bırakılan satır
`koku-yok: <neden>` yorumuyla geçer; nedensiz istisna sayılmaz.
Çıkış: 0 temiz · 1 koku var · 2 yol yok ya da hiç test dosyası bulunamadı.
"""
import os, re, sys

TEST_DOSYASI = re.compile(r"\.(spec|test|cy|e2e)\.[cm]?[jt]sx?$|(^|/)test_[^/]*\.py$|_test\.py$")
ATLA = {"node_modules", ".git", "dist", "build", ".next", "playwright-report", "test-results"}

KURALLAR = [  # (ad, desen, ne yapılır)
    ("only", r"\b(test|it|describe|context)(\.describe)?\.only\(|\b(fdescribe|fit)\(",
     "tek teste odak kalmış; sil, CI'da forbidOnly aç"),
    ("sabit-bekleme", r"waitForTimeout\(|wait_for_timeout\(|cy\.wait\(\s*\d|time\.sleep\(|"
                      r"new Promise\(.*setTimeout|(?<!function )(?<!def )\bsleep\(",
     "sabit süre bekleme; beklenen durumu doğrula (expect(...).toBeVisible / toHaveText)"),
    ("eski-api", r"\.\$\$?\(|\$\$?eval\(|waitForSelector\(|waitForNavigation\(|"
                 r"query_selector(_all)?\(|wait_for_selector\(",
     "otomatik beklemeyen eski API; locator + web-first doğrulama (gezinmede waitForURL)"),
    ("kirilgan-secici", None, "DOM yapısına bağlı seçici; getByRole/getByLabel, olmazsa getByTestId"),
    ("zorla", r"force:\s*true", "tıklanabilirlik denetimi kapatılmış; öğeyi örteni bul"),
    ("networkidle", r"networkidle", "ağ sessizliği hazır olma kanıtı değil; görünen durumu doğrula"),
    ("tek-seferlik-dogrulama",
     r"expect\(\s*await\b.*?\.(isVisible|isHidden|isEnabled|isDisabled|isChecked|textContent|innerText|"
     r"inputValue|getAttribute|count)\(",
     "değer bir kez okunup karşılaştırılıyor; await expect(locator).toBeVisible() gibi yeniden deneyen doğrulama"),
]
SECICI = re.compile(r"""(?:locator|cy\.get|cy\.find|\.find)\(\s*(['"`])(.*?)\1""")
ISTISNA = re.compile(r"koku-yok:\s*\S")


def kirilgan(secici):
    s = secici.strip()
    if re.match(r"""(text|data-test-?id|data-test)\s*=|["']""", s):
        return False  # metin ve test kimliği motoru: içindeki boşluk DOM basamağı değildir
    if s.startswith(("//", "(//", "xpath=")) or re.search(r"nth-(child|of-type)|\.(css|sc|jss)-?[\w-]*\d", s):
        return True
    yalin = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", s)  # öznitelik ve işlev içi boşluk basamak sayılmaz
    return len([p for p in re.split(r"\s*[>+~]\s*|\s+", yalin) if p]) >= 3


def tara(metin, ad="a.spec.ts"):
    """[(satır, kural, satır metni)] — satır ve kural sırasına göre."""
    bulgular = []
    for no, satir in enumerate(metin.splitlines(), 1):
        yalin = satir.strip()
        if not yalin or yalin.startswith(("//", "/*", "*", "#")) or ISTISNA.search(satir):
            continue
        for kural, desen, _ in KURALLAR:
            if desen is None:
                vurdu = any(kirilgan(m.group(2)) for m in SECICI.finditer(satir))
            else:
                vurdu = re.search(desen, satir) is not None
            if vurdu:
                bulgular.append((no, kural, yalin))
    return bulgular


def dosyalar(yol):
    if os.path.isfile(yol):
        yield yol
        return
    for kok, dizinler, adlar in os.walk(yol):
        dizinler[:] = sorted(d for d in dizinler if d not in ATLA)
        for a in sorted(adlar):
            tam = os.path.join(kok, a)
            if TEST_DOSYASI.search(tam.replace(os.sep, "/")):
                yield tam


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    eksik = [y for y in argv if not os.path.exists(y)]
    if eksik:
        print("yol yok:", ", ".join(eksik), file=sys.stderr)
        return 2
    sayac, dosya_sayisi = {}, 0
    for yol in argv:
        for d in dosyalar(yol):
            dosya_sayisi += 1
            with open(d, encoding="utf-8", errors="replace") as f:
                for no, kural, satir in tara(f.read(), d):
                    sayac[kural] = sayac.get(kural, 0) + 1
                    print(f"{d}:{no}: [{kural}] {satir[:140]}")
    if not dosya_sayisi:
        print("hiç test dosyası bulunamadı (bakılan adlar için --help):", ", ".join(argv), file=sys.stderr)
        return 2
    toplam = sum(sayac.values())
    print(f"{dosya_sayisi} dosya, {toplam} koku" + (": " + ", ".join(f"{k} {n}" for k, n in sayac.items()) if toplam else ""))
    for kural, _, ne in KURALLAR:
        if kural in sayac:
            print(f"  {kural}: {ne}")
    return 1 if toplam else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
