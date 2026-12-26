#!/usr/bin/env python3
"""Migration SQL'inde kilit, yeniden yazım ve veri kaybı riski taşıyan deyimleri satır numarasıyla bildirir.

  python3 betik/riskli_sql.py migrations/0042_kanal.sql
  python manage.py sqlmigrate siparis 0042 | python3 betik/riskli_sql.py -

`.sql` ve stdin SQL olarak okunur. Başka dosyada (Alembic, Knex, Rails…) yalnız dizgi içindeki SQL
denetlenir; ORM çağrısının (`op.drop_column`, `remove_column`, `dropTable`…) kendisi denetlenemez, yalnız
`orm-cagrisi` diye bildirilir — önce ORM'e SQL'i yazdır. Yorum satırındaki (`#`, `//`, `--`) ve geri alma
gövdesindeki (`def downgrade`, `def down`, `exports.down`, `down(`) ORM çağrısı bulgu değildir; satır sonu
yorumu ayıklanmaz, geri alma gövdesindeki SQL dizgisi yine denetlenir.
`DO $$ … $$` bloğunun gövdesi SQL olarak taranır; EXECUTE ile kurulan dinamik SQL, plpgsql dışı dil ve
tek tırnaklı gövde okunamaz, `do-denetlenmedi` diye bildirilir. İşlev gövdesi (CREATE FUNCTION) taranmaz.
Aynı dosyada `CREATE TABLE` ile kurulan tablo boş sayılır ve muaf tutulur. Bilerek alınan risk,
deyimin satırında ya da bir üst yorum satırında `risk-kabul: <neden>` ile geçer.
Kurallar PostgreSQL içindir. Çıkış: 0 temiz · 1 bulgu var · 2 kullanım hatası.
"""
import re, sys

ACIKLAMA = {
    "index-kilit": "CREATE INDEX yazmayı index bitene kadar kilitler; CONCURRENTLY kullan (işlem bloğu dışında)",
    "concurrently-islemde": "CREATE INDEX CONCURRENTLY işlem bloğunda çalışmaz; migration'ın işlem sarmalını kapat",
    "drop-index-kilit": "DROP INDEX tabloyu ACCESS EXCLUSIVE ile kilitler; DROP INDEX CONCURRENTLY kullan (işlem bloğu dışında)",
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
    "do-denetlenmedi": "DO bloğunun içi denetlenmedi (dinamik EXECUTE, plpgsql dışı dil ya da tek tırnaklı gövde); çalışacak SQL'i elle oku",
    "orm-cagrisi": "ORM çağrısı kolon/tablo siliyor ama SQL'i burada görünmüyor; ORM'in ürettiği SQL'i yazdırıp bu betiğe ver",
    "sql-bulunamadi": "dosyada SQL dizgisi yok; ORM'in ürettiği SQL'i yazdırıp bu betiğe ver",
}
UCUCU = r"\b(CLOCK_TIMESTAMP|RANDOM|GEN_RANDOM_UUID|UUID_GENERATE_V\w+|UUIDV\d|NEXTVAL|TIMEOFDAY)\s*\("
YENIDEN_YAZAN = r"\b(SMALL|BIG)?SERIAL\b|\bGENERATED\b.*\b(STORED|IDENTITY)\b"
DIZGI = re.compile(r'"""(.*?)"""|\'\'\'(.*?)\'\'\'|`([^`]*)`|"((?:\\.|[^"\\\n])*)"|\'((?:\\.|[^\'\\\n])*)\'', re.S)
SQL_FIILI = re.compile(r"\b(ALTER\s+TABLE|CREATE\s+(UNIQUE\s+)?(INDEX|TABLE)|DROP\s+(TABLE|INDEX|COLUMN|SCHEMA|DATABASE)|"
                       r"UPDATE\s+\S+\s+SET|DELETE\s+FROM|TRUNCATE|SET\s+(LOCAL\s+)?LOCK_TIMEOUT)\b", re.I)
ORM_SILME = re.compile(r"\b(drop_column|remove_column|drop_table|dropColumn|dropTable)\b")
# Bölüm başı: adı down/downgrade ise geri alma gövdesi başlar, başka her bölüm başı (iç içe def dahil) onu bitirir.
BOLUM = re.compile(r"^\s*(?:(?:module\.)?exports\.(\w+)|(?:export\s+)?(?:async\s+)?(?:def|function)\s+(\w+)|"
                   r"(?:export\s+)?(?:const|let|var)\s+(up|down)\b|(?:async\s+)?(up|down)\s*[(:])")
DO_ONCESI = re.compile(r"\bDO\s*(LANGUAGE\s+PLPGSQL\s*)?$", re.I)
CTE = r"(WITH (RECURSIVE )?([\w\"]+ +AS +((NOT )?MATERIALIZED +)?,? *)+)?"  # ust_duzey() çıktısında: parantezler atılmış
KABUL = re.compile(r"risk-kabul:\s*\S")


def bosalt(s):
    return re.sub(r"[^\n]", " ", s)


def maskele(s):
    """Yorumları ve dizgi içeriklerini boşlukla değiştirir; uzunluk ve satır sonları aynı kalır.
    DO bloğunun dolar tırnaklı gövdesi silinmez: açılışı \x01, kapanışı \x02 ile işaretlenir, içi maskelenir."""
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
            j, e = s.find(m.group(0), i + m.end()), m.end()
            if j >= 0 and DO_ONCESI.search("".join(cikti)):
                cikti.append("\x01" + " " * (e - 1) + maskele(s[i + e:j]) + " " * (e - 1) + "\x02")
                i = j + e
                continue
            j = n if j < 0 else j + e
        else:
            cikti.append(s[i])
            i += 1
            continue
        cikti.append(bosalt(s[i:j]))
        i = j
    return "".join(cikti)


def deyimler(sql, taban):
    """(satır, son satır, tek satıra indirilmiş büyük harfli deyim, DO gövdesinde mi)"""
    konum, do = 0, False
    for parca in maskele(sql).split(";"):
        do = do or "\x01" in parca
        duz = parca.replace("\x01", " ").replace("\x02", " ")
        bas = len(duz) - len(duz.lstrip())
        if do and (m := SQL_FIILI.search(duz)):  # plpgsql sarmalını at: DO, DECLARE, BEGIN, IF … THEN, LOOP
            bas = m.start()
        govde = duz[bas:].strip()
        if govde:
            satir = taban + sql.count("\n", 0, konum + bas)
            yield satir, satir + govde.count("\n"), " ".join(govde.split()).upper(), do
        do = do and "\x02" not in parca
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

    def kabul(bas, son):
        if any(KABUL.search(s) for s in satirlar[bas - 1:son]):
            return True
        ust = satirlar[bas - 2].strip() if bas >= 2 else ""
        return ust.startswith(("--", "#", "//")) and KABUL.search(ust) is not None

    bulgular, kurulan, islemde, ilk_alter = [], set(), False, None
    if not sql:
        geri = False
        for no, s in enumerate(satirlar, 1):
            if m := BOLUM.match(s):
                geri = next(g for g in m.groups() if g) in ("down", "downgrade")
            if not geri and not s.lstrip().startswith(("#", "//", "--")) and ORM_SILME.search(s) and not kabul(no, no):
                bulgular.append((no, "orm-cagrisi", ACIKLAMA["orm-cagrisi"]))
        if not parcalar:
            return bulgular or [(1, "sql-bulunamadi", ACIKLAMA["sql-bulunamadi"])]
    zaman_asimi = any("LOCK_TIMEOUT" in maskele(p).upper() for _, p in parcalar)
    for taban, parca in parcalar:
        for satir, son, d, do in deyimler(parca, taban):
            vuran = []
            if do and not SQL_FIILI.match(d):  # gövdedeki BEGIN/END işlem bloğu değildir
                vuran += ["do-denetlenmedi"] * bool(re.search(r"\bEXECUTE\b", d))
            elif re.match(r"DO\b", d):  # gövdesi açılamadı
                vuran.append("do-denetlenmedi")
            elif re.match(r"(BEGIN|START TRANSACTION)\b", d):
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
            elif re.match(r"DROP INDEX\b", d):
                vuran += ["drop-index-kilit"] * ("CONCURRENTLY" not in d)
            elif re.match(CTE + r"(UPDATE\b.*\bSET\b|DELETE FROM\b)", ust := ust_duzey(d)) and not re.search(r"\bWHERE\b", ust):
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
            metin = metin.lstrip("\ufeff")  # BOM ilk deyimi gizlemesin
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
