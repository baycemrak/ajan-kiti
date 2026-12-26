#!/usr/bin/env python3
"""Commit ya da PR öncesi: sahnedeki (ya da verilen aralıktaki) değişiklikte sır, büyük dosya,
hata ayıklama artığı, üretilmiş dosya ve çok amaçlı PR işareti arar. Yalnız EKLENEN satırlara bakar.

  python3 betik/pr_on_kontrol.py                 # git diff --cached
  python3 betik/pr_on_kontrol.py main...HEAD     # dalın tamamı
  seçenekler: --siki (uyarı da başarısız sayılır) · --klasor N (üst klasör eşiği, 3) · --buyuk-mb N (1)

HATA: [sir] anahtar/parola kalıbı (tırnaklı ya da tırnaksız atama) · [sir-dosyasi] .env, *.env, *.pem, id_rsa… · [buyuk-dosya]
UYARI: [artik] console.log, debugger, .only, breakpoint(), print( (__main__'li betikte sayılmaz) · [uretilmis] dist/, *.min.js… ·
       [cok-amacli] N'den çok üst klasör
Sır değeri çıktıya yazılmaz; yalnız dosya ve satır. Çıkış: 0 temiz ya da yalnız uyarı · 1 hata · 2 git yok.
"""
import argparse, os, re, subprocess, sys

SIR = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{20,}|"
    r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|[sr]k_live_[A-Za-z0-9]{10,}")
ATAMA = re.compile(r"""(?i)(password|passwd|parola|sifre|secret|token|api[_-]?key|access[_-]?key)\w*["']?\s*[:=]\s*["']([^"'\s]{12,})["']""")
# Tırnaksız değer (YAML, kabuk, .ini): yalnız anahtar harfleri, satır sonuna kadar, en az bir rakam.
# Çağrı, öznitelik erişimi, $DEĞİŞKEN, ${…}, <…> ve dosya yolu bu kalıba girmez.
ATAMA_TIRNAKSIZ = re.compile(r"(?i)(password|passwd|parola|sifre|secret|token|api[_-]?key|access[_-]?key)\w*[\"']?\s*[:=]\s*"
                             r"(?=[A-Za-z0-9_+=/-]*\d)([A-Za-z0-9][A-Za-z0-9_+=/-]{11,})\s*(#.*)?$")
YER_TUTUCU = re.compile(r"(?i)example|ornek|xxx|changeme|placeholder|redacted|your[_-]|(?<![a-z])test(?![a-z])|<|\$\{|\{\{")
SIR_DOSYASI = re.compile(r"^(\.env(\..+)?|.*\.env|id_(rsa|ed25519|ecdsa|dsa)|credentials\.json|.*\.(pem|p12|pfx|key|keystore|tfstate))$")
SIR_DOSYASI_DEGIL = re.compile(r"^\.env\.(example|sample|template|dist)$")
URETILMIS = re.compile(r"(^|/)(dist|build|out|node_modules|\.next|__pycache__|coverage|\.venv|venv)/|"
                       r"\.min\.(js|css)$|\.map$|\.pyc$|(^|/)\.DS_Store$")
ARTIK = [
    (r"\.([cm]?[jt]sx?|vue|svelte)$", r"console\.(log|debug)\(|\bdebugger\b|\.only\(|\b(fdescribe|fit)\("),
    (r"\.py$", r"(?<![\w.])print\(|\bbreakpoint\(\)|pdb\.set_trace\("),
    (r"\.rb$", r"binding\.pry|\bbyebug\b"),
    (r"\.(php|go|java|kt|rs|[cm]?[jt]sx?|py|rb)$", r"\[DEBUG-"),
]
PY_PRINT_DISI = r"\bbreakpoint\(\)|pdb\.set_trace\(|\[DEBUG-"


def git(*a):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *a], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip())
    return r.stdout.decode("utf-8", "replace")


def degisenler(secim):
    """[(yol, blob)] — eklenen, değişen, taşınan dosyalar; alt modülde (gitlink) blob boştur."""
    parca = git("diff", "--raw", "--no-abbrev", "-z", "--diff-filter=ACMR", *secim).split("\0")
    i, sonuc = 0, []
    while i < len(parca) and parca[i].startswith(":"):
        alan = parca[i].split()
        adim = 3 if alan[4][0] in "RC" else 2
        sonuc.append((parca[i + adim - 1], "" if alan[1] == "160000" else alan[3]))  # alt modül: blob değil, commit
        i += adim
    return sonuc


def eklenen_satirlar(secim):
    """{yol: [(satır no, metin)]}"""
    sonuc, yol, no, govdede = {}, None, 0, False
    for s in git("diff", "-U0", "--no-color", "--no-ext-diff", "--diff-filter=ACMR", *secim).split("\n"):
        if s.startswith("diff --git "):
            govdede = False
        elif not govdede and s.startswith("+++ b/"):
            yol = s[6:].rstrip("\t")  # git boşluklu adın sonuna sekme koyar
        elif not govdede and s.startswith('+++ "b/'):  # tırnak, ters bölü, denetim karakteri içeren ad: C dizgisi
            yol = re.sub(r"\\([0-7]{3}|.)", lambda m: chr(int(m.group(1), 8)) if m.group(1).isdigit()
                         else {"t": "\t", "n": "\n", "r": "\r"}.get(m.group(1), m.group(1)), s.rstrip("\t")[7:-1])  # boşluk da varsa sonda sekme
        elif s.startswith("@@"):
            govdede = True
            no = int(re.match(r"@@ -\S+ \+(\d+)", s).group(1))
        elif govdede and s.startswith("+"):
            sonuc.setdefault(yol, []).append((no, s[1:]))
            no += 1
    return sonuc


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("aralik", nargs="?")
    p.add_argument("--siki", action="store_true")
    p.add_argument("--klasor", type=int, default=3)
    p.add_argument("--buyuk-mb", type=float, default=1)
    a = p.parse_args(argv)
    secim = [a.aralik] if a.aralik else ["--cached"]
    try:
        dosyalar, satirlar = degisenler(secim), eklenen_satirlar(secim)
    except (RuntimeError, OSError) as e:
        print(f"git okunamadı: {e}", file=sys.stderr)
        return 2

    hata, uyari = [], []
    for yol, blob in dosyalar:
        taban = os.path.basename(yol)
        if SIR_DOSYASI.match(taban) and not SIR_DOSYASI_DEGIL.match(taban):
            hata.append(f"[sir-dosyasi] {yol} — sahneden çıkar (git rm --cached), .gitignore'a ekle")
        if URETILMIS.search(yol):
            uyari.append(f"[uretilmis] {yol} — üretilmiş dosya; kaynağı commit'le, bunu .gitignore'a ekle")
        if blob.strip("0"):
            boyut = int(git("cat-file", "-s", blob))
            if boyut > a.buyuk_mb * 1024 * 1024:
                hata.append(f"[buyuk-dosya] {yol} — {boyut / 1048576:.1f} MB; depo dışında tut ya da LFS")
        ekler = satirlar.get(yol, [])
        sirli = [n for n, s in ekler if SIR.search(s) or
                 ((m := ATAMA.search(s) or ATAMA_TIRNAKSIZ.search(s)) and not YER_TUTUCU.search(m.group(2)))]
        if sirli:
            hata.append(f"[sir] {yol}:{','.join(map(str, sirli))} — anahtar/parola kalıbı; sil, ortam "
                        "değişkenine taşı, anahtar gerçekse döndür (rotate)")
        artik = {n for uzanti, desen in ARTIK if re.search(uzanti, yol)
                 for n, s in ekler if re.search(desen, s)}
        if artik and yol.endswith(".py") and "__main__" in git("cat-file", "-p", blob):
            artik -= {n for n, s in ekler if not re.search(PY_PRINT_DISI, s)}  # komut satırı betiğinde print( çıktıdır
        artik = sorted(artik)
        if artik:
            uyari.append(f"[artik] {yol}:{','.join(map(str, artik))} — hata ayıklama artığı; sil ya da gerekçesini PR'a yaz")
    ust = sorted({y.split("/")[0] for y, _ in dosyalar if "/" in y})
    if len(ust) > a.klasor:
        uyari.append(f"[cok-amacli] {len(ust)} üst klasör ({', '.join(ust)}) — tek amaç mı? Değilse böl")

    for h in hata:
        print("HATA", h)
    for u in uyari:
        print("UYARI", u)
    print(f"{len(dosyalar)} dosya, +{sum(len(v) for v in satirlar.values())} satır, {len(ust)} üst klasör; "
          f"{len(hata)} hata, {len(uyari)} uyarı")
    return 1 if hata or (a.siki and uyari) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
