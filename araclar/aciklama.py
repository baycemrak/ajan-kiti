#!/usr/bin/env python3
"""Bir skill'in description alanını değiştirir ya da bütün kitin açıklama bütçesini raporlar.

  python3 araclar/aciklama.py rapor                 # paket ve skill başına karakter
  python3 araclar/aciklama.py kontrol               # her açıklama 1–1024 karakter mi
  python3 araclar/aciklama.py yaz <skill-yolu> "…"  # description'ı tek satır, YAML güvenli yazar
"""
import glob, json, pathlib, re, sys

DESEN = re.compile(r"^description:.*?(?=^[A-Za-z_][\w-]*:|\Z)", re.S | re.M)


def oku(yol):
    metin = pathlib.Path(yol).read_text(encoding="utf-8")
    _, fm, govde = metin.split("---", 2)
    return fm, govde


def aciklama(fm):
    """description değerini PyYAML olmadan okur: düz, tırnaklı ve katlanmış (> |) biçimler."""
    m = DESEN.search(fm)
    if not m:
        return ""
    ham = m.group(0)[len("description:"):].strip()
    if ham[:1] in ">|":
        ham = ham.split("\n", 1)[1] if "\n" in ham else ""
    elif ham[:1] == '"' and ham.endswith('"'):
        ham = json.loads(" ".join(ham.split()))
    elif ham[:1] == "'" and ham.endswith("'"):
        ham = ham[1:-1].replace("''", "'")
    return " ".join(ham.split())


def kontrol():
    hata = 0
    for y in sorted(glob.glob("skills/*/*/SKILL.md")):
        try:
            n = len(aciklama(oku(y)[0]))
            assert 0 < n <= 1024, f"description {n} karakter (1–1024 olmalı)"
        except Exception as e:  # bozuk frontmatter da burada görünür
            print("HATA", y.split("/")[2] + ":", e, file=sys.stderr)
            hata = 1
    return hata


def yaz(skill, yeni):
    yol = skill.rstrip("/") + "/SKILL.md"
    fm, govde = oku(yol)
    assert DESEN.search(fm), "description alanı yok"
    assert 0 < len(yeni) <= 1024, "1–1024 karakter olmalı"
    fm = DESEN.sub(lambda _: "description: " + json.dumps(yeni, ensure_ascii=False) + "\n", fm, count=1)
    pathlib.Path(yol).write_text("---" + fm + "---" + govde, encoding="utf-8")
    assert aciklama(oku(yol)[0]) == " ".join(yeni.split())


def rapor():
    satir = sorted(((len(aciklama(oku(y)[0])), y.split("/")[1], y.split("/")[2])
                    for y in glob.glob("skills/*/*/SKILL.md")), reverse=True)
    paket = {}
    for n, p, _ in satir:
        paket[p] = paket.get(p, 0) + n
    print("toplam", sum(paket.values()), "karakter,", len(satir), "skill;", paket)
    for n, p, s in satir[:15]:
        print(f"{n:5d}  {p}/{s}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["rapor"]:
        rapor()
    elif sys.argv[1:2] == ["kontrol"]:
        sys.exit(kontrol())
    elif sys.argv[1:2] == ["yaz"] and len(sys.argv) == 4:
        yaz(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
