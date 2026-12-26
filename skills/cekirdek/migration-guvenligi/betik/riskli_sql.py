#!/usr/bin/env python3
"""Migration SQL'inde kilit, yeniden yazım ve veri kaybı riski taşıyan deyimleri satır numarasıyla bildirir.

  python3 betik/riskli_sql.py migrations/0042_kanal.sql
  python manage.py sqlmigrate siparis 0042 | python3 betik/riskli_sql.py -

`.sql` ve stdin SQL olarak okunur. Başka dosyada (Alembic, Knex, Rails…) yalnız dizgi içindeki SQL
görülür; ORM çağrısı (`op.drop_column`, `remove_column`) görülmez — önce ORM'e SQL'i yazdır.
Aynı dosyada `CREATE TABLE` ile kurulan tablo boş sayılır ve muaf tutulur. Bilerek alınan risk,
deyimin satırında ya da bir üst yorum satırında `risk-kabul: <neden>` ile geçer.
Kurallar PostgreSQL içindir. Çıkış: 0 temiz · 1 bulgu var · 2 kullanım hatası.
"""
import re, sys

ACIKLAMA = {
    "index-kilit": "CREATE INDEX yazmayı index bitene kadar kilitler; CONCURRENTLY kullan (işlem bloğu dışında)",
    "concurrently-islemde": "CREATE INDEX CONCURRENTLY işlem bloğunda çalışmaz; migration'ın işlem sarmalını kapat",
    "drop": "geri alınamaz veri kaybı; önce kodun okumadığını kanıtla, yedeği geri okuyarak doğrula, ayrı dağıtımda çalıştır",
    "tip-degisimi": "tip değişimi tabloyu ve indexleri ACCESS EXCLUSIVE altında yeniden yazabilir; yeni kolon + doldurma + geçiş",
    "set-not-null": "tüm tablo ACCESS EXCLUSIVE altında taranır; önce CHECK (kolon IS NOT NULL) NOT VALID + VALIDATE (PG 12+)",
    "not-null-varsayilansiz": "dolu tabloda hata verir; DEFAULT ver ya da nullable ekle → doldur → NOT NULL",
    "ucucu-varsayilan": "uçucu varsayılan / serial / identity / stored generated tabloyu yeniden yazar; nullable ekle, parçalı doldur",
    "fk-dogrulama": "iki tabloda SHARE ROW EXCLUSIVE altında tüm satırlar doğrulanır; NOT VALID ekle, ayrı deyimde VALIDATE CONSTRAINT",
    "check-dogrulama": "ACCESS EXCLUSIVE altında tüm tablo taranır; NOT VALID ekle, ayrı deyimde VALIDATE CONSTRAINT",
    "unique-kilit": "index kilit altında kurulur; önce CREATE UNIQUE INDEX CONCURRENTLY, sonra ADD CONSTRAINT … USING INDEX",
    "where-yok": "WHERE yok, tablonun tamamı etkilenir; anahtar aralığıyla parçala",
    "rename": "eski kod eski adı okur, dağıtım penceresinde kırılır; yeni kolon + çift yazma + geçiş (genişlet/daralt)",
    "lock-timeout-yok": "ALTER TABLE kilidi beklerken arkasındaki bütün sorguları bekletir; önce SET lock_timeout",
    "sql-bulunamadi": "dosyada SQL dizgisi yok; ORM'in ürettiği SQL'i yazdırıp bu betiğe ver",
}
UCUCU = r"\b(CLOCK_TIMESTAMP|RANDOM|GEN_RANDOM_UUID|UUID_GENERATE_V\w+|UUIDV\d|NEXTVAL|TIMEOFDAY)\s*\("
YENIDEN_YAZAN = r"\b(SMALL|BIG)?SERIAL\b|\bGENERATED\b.*\b(STORED|IDENTITY)\b"
DIZGI = re.compile(r'"""(.*?)"""|\'\'\'(.*?)\'\'\'|`([^`]*)`|"((?:\\.|[^"\\\n])*)"|\'((?:\\.|[^\'\\\n])*)\'', re.S)
SQL_FIILI = re.compile(r"\b(ALTER\s+TABLE|CREATE\s+(UNIQUE\s+)?(INDEX|TABLE)|DROP\s+(TABLE|INDEX|COLUMN)|"
                       r"UPDATE\s+\S+\s+SET|DELETE\s+FROM|TRUNCATE|SET\s+(LOCAL\s+)?LOCK_TIMEOUT)\b", re.I)
KABUL = re.compile(r"risk-kabul:\s*\S")


def bosalt(s):
    return re.sub(r"[^\n]", " ", s)


def maskele(s):
    """Yorumları ve dizgi içeriklerini boşlukla değiştirir; uzunluk ve satır sonları aynı kalır."""
    cikti, i, n = [], 0, len(s)
    while i < n:
        if s.startswith("--", i):
            j = s.find("\n", i)
            j = n if j < 0 else j
        elif s.startswith("/*", i):
            j = s.find("*/", i + 2)
            j = n if j < 0 else j + 2
        elif s[i] == "'":
            j = i + 1
            while j < n and not (s[j] == "'" and s[j + 1:j + 2] != "'"):
                j += 2 if s[j] == "'" else 1
            cikti.append("'" + bosalt(s[i + 1:j]) + "'"[:n - j])
            i = j + 1
            continue
        elif s[i] == "$" and (m := re.match(r"\$[A-Za-z_]*\$", s[i:])):
            j = s.find(m.group(0), i + m.end())
            j = n if j < 0 else j + m.end()
        else:
            cikti.append(s[i])
            i += 1
            continue
        cikti.append(bosalt(s[i:j]))
        i = j
    return "".join(cikti)


def deyimler(sql, taban):
    """(satır, son satır, tek satıra indirilmiş büyük harfli deyim)"""
    konum = 0
    for parca in maskele(sql).split(";"):
        govde = parca.strip()
        if govde:
            bas = konum + len(parca) - len(parca.lstrip())
            satir = taban + sql.count("\n", 0, bas)
            yield satir, satir + govde.count("\n"), " ".join(govde.split()).upper()
        konum += len(parca) + 1


def eylemler(d):
    """ALTER TABLE gövdesini parantez dışındaki virgüllerden böler."""
    derinlik, bas = 0, 0
    for i, c in enumerate(d):
        derinlik += (c == "(") - (c == ")")
        if c == "," and derinlik == 0:
            yield d[bas:i].strip()
            bas = i + 1
    yield d[bas:].strip()


def ust_duzey(d):
    """Parantez içini atar: alt sorgudaki WHERE deyimin kendi WHERE'i değildir."""
    cikti, derinlik = [], 0
    for c in d:
        derinlik += c == "("
        if derinlik == 0:
            cikti.append(c)
        derinlik -= c == ")"
    return "".join(cikti)


def ad(ham):
    return ham.replace('"', "").lower()


def tara(metin, sql=True):
    """[(satır, kural, açıklama)]"""
    satirlar = metin.splitlines()
    if sql:
        parcalar = [(1, metin)]
    else:
        parcalar = []
        for m in DIZGI.finditer(metin):
            g = next(i for i in range(1, 6) if m.group(i) is not None)
            if SQL_FIILI.search(m.group(g)):
                parcalar.append((1 + metin.count("\n", 0, m.start(g)), m.group(g)))
        if not parcalar:
            return [(1, "sql-bulunamadi", ACIKLAMA["sql-bulunamadi"])]

    def kabul(bas, son):
        if any(KABUL.search(s) for s in satirlar[bas - 1:son]):
            return True
        ust = satirlar[bas - 2].strip() if bas >= 2 else ""
        return ust.startswith(("--", "#", "//")) and KABUL.search(ust) is not None

    bulgular, kurulan, islemde, ilk_alter = [], set(), False, None
    zaman_asimi = any("LOCK_TIMEOUT" in maskele(p).upper() for _, p in parcalar)
    for taban, parca in parcalar:
        for satir, son, d in deyimler(parca, taban):
            vuran = []
            if re.match(r"(BEGIN|START TRANSACTION)\b", d):
                islemde = True
            elif re.match(r"(COMMIT|ROLLBACK|END)\b", d):
                islemde = False
            elif m := re.match(r"CREATE TABLE (IF NOT EXISTS )?([\w.\"]+)", d):
                kurulan.add(ad(m.group(2)))
            elif re.match(r"CREATE (UNIQUE )?INDEX\b", d):
                tablo = re.search(r"\bON (ONLY )?([\w.\"]+)", d)
                if "CONCURRENTLY" in d:
                    vuran += ["concurrently-islemde"] * islemde
                elif not (tablo and ad(tablo.group(2)) in kurulan):
                    vuran.append("index-kilit")
            elif re.match(r"(DROP (TABLE|SCHEMA|DATABASE)|TRUNCATE)\b", d):
                vuran.append("drop")
            elif re.match(r"(UPDATE\b.*\bSET\b|DELETE FROM\b)", d) and not re.search(r"\bWHERE\b", ust_duzey(d)):
                vuran.append("where-yok")
            elif m := re.match(r"ALTER TABLE (IF EXISTS )?(ONLY )?([\w.\"{}$]+) (.*)", d):  # {tablo}, ${tablo}: yer tutuculu ad
                if ad(m.group(3)) in kurulan:
                    continue
                ilk_alter = ilk_alter or (satir, son)
                for e in eylemler(m.group(4)):
                    gecersiz = "NOT VALID" in e or "NOT ENFORCED" in e
                    if re.match(r"DROP (?!CONSTRAINT\b)", e):  # DROP [COLUMN] [IF EXISTS] kolon
                        vuran.append("drop")
                    elif re.match(r"RENAME\b", e):
                        vuran.append("rename")
                    elif re.match(r"ALTER (COLUMN )?\S+ (SET DATA )?TYPE\b", e):
                        vuran.append("tip-degisimi")
                    elif re.search(r"\bSET NOT NULL\b", e) or (re.match(r"ADD CONSTRAINT \S+ NOT NULL\b", e) and not gecersiz):
                        vuran.append("set-not-null")
                    elif re.match(r"ADD (CONSTRAINT \S+ )?FOREIGN KEY\b", e):
                        vuran += ["fk-dogrulama"] * (not gecersiz)
                    elif re.match(r"ADD (CONSTRAINT \S+ )?CHECK\b", e):
                        vuran += ["check-dogrulama"] * (not gecersiz)
                    elif re.match(r"ADD (CONSTRAINT \S+ )?(UNIQUE|PRIMARY KEY)\b", e):
                        vuran += ["unique-kilit"] * ("USING INDEX" not in e)
                    elif re.match(r"ADD\b", e):  # kolon ekleme
                        if re.search(UCUCU, e) or re.search(YENIDEN_YAZAN, e):
                            vuran.append("ucucu-varsayilan")
                        elif "NOT NULL" in e and "DEFAULT" not in e:
                            vuran.append("not-null-varsayilansiz")
                        if "REFERENCES" in e:
                            vuran.append("fk-dogrulama")
            if vuran and not kabul(satir, son):
                bulgular += [(satir, k, ACIKLAMA[k]) for k in vuran]
    if ilk_alter and not zaman_asimi and not kabul(*ilk_alter):
        bulgular.append((ilk_alter[0], "lock-timeout-yok", ACIKLAMA["lock-timeout-yok"]))
    return sorted(bulgular, key=lambda b: b[0])


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    toplam = 0
    for yol in argv:
        try:
            metin = sys.stdin.read() if yol == "-" else open(yol, encoding="utf-8", errors="replace").read()
        except OSError as e:
            print(f"okunamadı: {e}", file=sys.stderr)
            return 2
        gorunen = "<stdin>" if yol == "-" else yol
        for satir, kural, aciklama in tara(metin, sql=yol == "-" or yol.lower().endswith(".sql")):
            toplam += 1
            print(f"{gorunen}:{satir}: [{kural}] {aciklama}")
    print(f"{len(argv)} dosya, {toplam} bulgu")
    return 1 if toplam else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
