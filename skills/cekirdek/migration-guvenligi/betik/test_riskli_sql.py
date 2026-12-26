#!/usr/bin/env python3
"""python3 betik/test_riskli_sql.py"""
import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
from riskli_sql import tara

BETIK = os.path.join(os.path.dirname(__file__), "riskli_sql.py")


def kurallar(metin, sql=True):
    return [(s, k) for s, k, _ in tara(metin, sql=sql)]


class RiskliSql(unittest.TestCase):
    def test_her_riskli_desen_satiriyla(self):
        sql = """SET lock_timeout = '5s';
CREATE INDEX idx_siparis_musteri ON siparis (musteri_id);
ALTER TABLE siparis DROP COLUMN eski_not;
DROP TABLE gecici_rapor;
ALTER TABLE siparis
  ALTER COLUMN tutar TYPE numeric(14,2);
ALTER TABLE siparis ALTER COLUMN durum SET NOT NULL;
ALTER TABLE siparis ADD COLUMN kanal text NOT NULL;
ALTER TABLE siparis ADD COLUMN iz uuid DEFAULT gen_random_uuid();
ALTER TABLE siparis ADD CONSTRAINT fk_m FOREIGN KEY (musteri_id) REFERENCES musteri (id);
ALTER TABLE siparis ADD CONSTRAINT tutar_poz CHECK (tutar >= 0);
ALTER TABLE siparis ADD CONSTRAINT uq_no UNIQUE (no);
UPDATE siparis SET durum = 'yeni';
DELETE FROM siparis_log;
ALTER TABLE siparis RENAME COLUMN no TO siparis_no;
TRUNCATE siparis_log;
"""
        self.assertEqual(kurallar(sql), [
            (2, "index-kilit"), (3, "drop"), (4, "drop"), (5, "tip-degisimi"), (7, "set-not-null"),
            (8, "not-null-varsayilansiz"), (9, "ucucu-varsayilan"), (10, "fk-dogrulama"),
            (11, "check-dogrulama"), (12, "unique-kilit"), (13, "where-yok"), (14, "where-yok"),
            (15, "rename"), (16, "drop")])

    def test_guvenli_yazim_temiz(self):
        sql = """SET lock_timeout = '5s';
-- DROP TABLE eski; yorumdaki SQL sayılmaz
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_a ON siparis (musteri_id);
ALTER TABLE siparis ADD COLUMN kanal text;
ALTER TABLE siparis ADD COLUMN adet int NOT NULL DEFAULT 0;
ALTER TABLE siparis ADD CONSTRAINT fk_m FOREIGN KEY (musteri_id) REFERENCES musteri (id) NOT VALID;
ALTER TABLE siparis VALIDATE CONSTRAINT fk_m;
ALTER TABLE siparis ADD CONSTRAINT tutar_poz CHECK (tutar >= 0) NOT VALID;
ALTER TABLE siparis ADD CONSTRAINT uq_no UNIQUE USING INDEX idx_no;
UPDATE siparis SET kanal = 'web' WHERE id BETWEEN 1 AND 10000 AND kanal IS NULL;
INSERT INTO ayar (ad, deger) VALUES ('not', 'DROP TABLE x; DELETE FROM y');
"""
        self.assertEqual(kurallar(sql), [])

    def test_ayni_dosyada_kurulan_tablo_muaf(self):
        sql = """CREATE TABLE yeni (id bigint PRIMARY KEY, ad text);
CREATE INDEX idx_yeni_ad ON yeni (ad);
ALTER TABLE yeni ADD CONSTRAINT ad_dolu CHECK (ad <> '');
"""
        self.assertEqual(kurallar(sql), [])

    def test_islem_icinde_concurrently_ve_zaman_asimi(self):
        sql = "BEGIN;\nCREATE INDEX CONCURRENTLY idx_a ON siparis (a);\nCOMMIT;\n"
        self.assertEqual(kurallar(sql), [(2, "concurrently-islemde")])
        self.assertEqual(kurallar("ALTER TABLE siparis ADD COLUMN x int;\n"), [(1, "lock-timeout-yok")])

    def test_gerekceli_kabul(self):
        sql = "SET lock_timeout='3s';\n-- risk-kabul: tablo 40 satır, bakım penceresi\nDROP TABLE kucuk;\nDROP TABLE buyuk; -- risk-kabul:\n"
        self.assertEqual(kurallar(sql), [(4, "drop")])

    def test_migration_dosyasindaki_sql_dizgileri(self):
        py = '''from alembic import op
def upgrade():
    op.execute("SET lock_timeout = '5s'")
    op.execute("""
        CREATE INDEX idx_a ON siparis (a)
    """)
'''
        self.assertEqual(kurallar(py, sql=False), [(5, "index-kilit")])
        self.assertEqual(kurallar("def upgrade():\n    op.add_column('siparis', sa.Column('x', sa.Text))\n", sql=False),
                         [(1, "sql-bulunamadi")])

    def test_column_sozcugu_olmadan_drop(self):
        on = "SET lock_timeout='5s';\n"
        self.assertEqual(kurallar(on + "ALTER TABLE t DROP eski_kolon;\n"), [(2, "drop")])
        self.assertEqual(kurallar(on + "ALTER TABLE t DROP IF EXISTS eski_kolon CASCADE;\n"), [(2, "drop")])
        self.assertEqual(kurallar(on + "ALTER TABLE t DROP CONSTRAINT fk_m;\n"
                                       "ALTER TABLE t ALTER COLUMN a DROP DEFAULT;\n"
                                       "ALTER TABLE t ALTER COLUMN a DROP NOT NULL;\n"), [])

    def test_yer_tutuculu_tablo_adi(self):
        py = 'def upgrade():\n    op.execute("SET lock_timeout = \'5s\'")\n' \
             '    op.execute(f"ALTER TABLE {tablo} DROP COLUMN x")\n' \
             '    db.run(`ALTER TABLE ${tablo} DROP COLUMN y`)\n'
        self.assertEqual(kurallar(py, sql=False), [(3, "drop"), (4, "drop")])

    def test_where_yalniz_alt_sorgudaysa_tum_tablo(self):
        self.assertEqual(kurallar("UPDATE siparis SET durum = (SELECT d FROM esleme WHERE esleme.id = 1);\n"),
                         [(1, "where-yok")])
        self.assertEqual(kurallar("DELETE FROM a USING (SELECT id FROM b WHERE b.x = 1) s;\n"), [(1, "where-yok")])
        self.assertEqual(kurallar("UPDATE siparis SET durum = (SELECT d FROM esleme WHERE esleme.id = 1) WHERE id < 100;\n"
                                  "DELETE FROM a WHERE id IN (SELECT id FROM b);\n"), [])

    def test_komut_satiri(self):
        with tempfile.TemporaryDirectory() as d:
            kotu, iyi = os.path.join(d, "001.sql"), os.path.join(d, "002.sql")
            for yol, sql in ((kotu, "DROP TABLE a;"), (iyi, "ALTER TABLE a ADD COLUMN b int;")):
                with open(yol, "w") as f:
                    f.write("SET lock_timeout='5s';\n" + sql + "\n")
            r = subprocess.run([sys.executable, BETIK, kotu, iyi], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("001.sql:2: [drop]", r.stdout)
            self.assertNotIn("002.sql:", r.stdout)
            r = subprocess.run([sys.executable, BETIK, iyi], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            r = subprocess.run([sys.executable, BETIK, "-"], input="DELETE FROM a;", capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("<stdin>:1: [where-yok]", r.stdout)


    def test_bom_ilk_deyimi_gizlemez(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "001.sql")
            with open(yol, "wb") as f:
                f.write(b"\xef\xbb\xbfDROP TABLE musteri;\n")
            r = subprocess.run([sys.executable, BETIK, yol], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("001.sql:1: [drop]", r.stdout)
        r = subprocess.run([sys.executable, BETIK, "-"], input=b"\xef\xbb\xbfDROP TABLE musteri;\n", capture_output=True)
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_do_blogunun_govdesi_taranir(self):
        self.assertEqual(kurallar("DO $$ BEGIN ALTER TABLE siparis DROP COLUMN tutar; DELETE FROM siparis; END $$;\n"),
                         [(1, "drop"), (1, "where-yok"), (1, "lock-timeout-yok")])
        sql = """SET lock_timeout = '5s';
BEGIN;
DO $govde$
DECLARE r record;
BEGIN
  IF NOT EXISTS (SELECT 1 FROM ayar WHERE ad = 'x') THEN
    TRUNCATE siparis_log;
  END IF;
  UPDATE siparis SET kanal = 'web' WHERE kanal IS NULL;
END
$govde$ LANGUAGE plpgsql;
CREATE INDEX CONCURRENTLY idx_a ON siparis (kanal);
COMMIT;
"""
        # DO gövdesindeki BEGIN/END işlem bloğu değildir: dıştaki BEGIN açık kalır
        self.assertEqual(kurallar(sql), [(7, "drop"), (12, "concurrently-islemde")])

    def test_do_blogu_okunamiyorsa_bulgudur(self):
        self.assertEqual(kurallar("DO $$ BEGIN EXECUTE 'DROP TABLE ' || ad; END $$;\n"), [(1, "do-denetlenmedi")])
        self.assertEqual(kurallar("DO LANGUAGE plpython3u $$ plpy.execute('DROP TABLE a') $$;\n"), [(1, "do-denetlenmedi")])
        self.assertEqual(kurallar("DO 'BEGIN DELETE FROM a; END';\n"), [(1, "do-denetlenmedi")])
        self.assertEqual(kurallar("DO $$ BEGIN PERFORM 1; END $$;\n"), [])

    def test_orm_cagrisi_sql_dizgisi_olsa_da_bulgudur(self):
        py = 'def upgrade():\n    op.drop_column("siparis", "tutar")\n    op.execute("SET lock_timeout = \'5s\'")\n'
        self.assertEqual(kurallar(py, sql=False), [(2, "orm-cagrisi")])
        self.assertEqual(kurallar("exports.up = (knex) => knex.schema.dropTable('eski')\n", sql=False), [(1, "orm-cagrisi")])
        self.assertEqual(kurallar("    remove_column :siparis, :tutar  # risk-kabul: kolon iki sürümdür okunmuyor\n", sql=False),
                         [(1, "sql-bulunamadi")])
        self.assertEqual(kurallar("op.drop_column('a', 'b')\n"), [])  # .sql dosyasında ORM aranmaz

    def test_orm_cagrisi_yorumda_ve_geri_alma_govdesinde_bulgu_degil(self):
        guvenli = 'op.execute("UPDATE siparis SET kanal = \'web\' WHERE kanal IS NULL")\n'
        for yorum in ("# eski: op.drop_column('siparis', 'eski_not')", "    // knex.schema.dropTable('eski')",
                      "-- remove_column :siparis, :eski_not"):
            self.assertEqual(kurallar(guvenli + yorum + "\n", sql=False), [], yorum)
        alembic = ("def upgrade():\n    op.add_column('siparis', sa.Column('kanal', sa.Text()))\n    " + guvenli +
                   "\ndef downgrade():\n    op.drop_column('siparis', 'kanal')\n")
        self.assertEqual(kurallar(alembic, sql=False), [])
        # downgrade'den sonraki işlev yine denetlenir; upgrade'deki silme bulgudur.
        self.assertEqual(kurallar(alembic + "\ndef yardimci():\n    op.drop_table('eski')\n", sql=False), [(9, "orm-cagrisi")])
        self.assertEqual(kurallar(alembic.replace("op.add_column('siparis', sa.Column('kanal', sa.Text()))", "op.drop_column('siparis', 'eski')"),
                                  sql=False), [(2, "orm-cagrisi")])
        rails = ("class Kanal < ActiveRecord::Migration[7.1]\n  def up\n    add_column :siparis, :kanal, :text\n"
                 "    execute \"UPDATE siparis SET kanal = 'web' WHERE kanal IS NULL\"\n  end\n\n"
                 "  def down\n    remove_column :siparis, :kanal\n  end\nend\n")
        self.assertEqual(kurallar(rails, sql=False), [])
        knex = ("exports.up = (knex) => knex.raw(\"UPDATE siparis SET kanal = 'web' WHERE kanal IS NULL\")\n"
                "exports.down = (knex) =>\n  knex.schema.table('siparis', (t) => { t.dropColumn('kanal') })\n")
        self.assertEqual(kurallar(knex, sql=False), [])
        ters = ("export async function down(knex) {\n  await knex.schema.dropTable('yeni')\n}\n"
                "export async function up(knex) {\n  await knex.schema.dropTable('eski')\n"
                "  await knex.raw(\"UPDATE siparis SET kanal = 'web' WHERE kanal IS NULL\")\n}\n")
        self.assertEqual(kurallar(ters, sql=False), [(5, "orm-cagrisi")])

    def test_drop_index_ve_cte_ile_silme(self):
        self.assertEqual(kurallar("DROP INDEX idx_a;\nDROP INDEX CONCURRENTLY IF EXISTS idx_b;\n"), [(1, "drop-index-kilit")])
        self.assertEqual(kurallar("WITH x AS (SELECT id FROM eski WHERE t < now()) DELETE FROM siparis;\n"
                                  "WITH x AS (SELECT 1), y (a) AS MATERIALIZED (SELECT 2) UPDATE siparis SET durum = 'x';\n"),
                         [(1, "where-yok"), (2, "where-yok")])
        self.assertEqual(kurallar("WITH x AS (SELECT id FROM eski) DELETE FROM siparis WHERE id IN (SELECT id FROM x);\n"
                                  "WITH x AS (SELECT 1 AS id) INSERT INTO a SELECT id FROM x ON CONFLICT (id) DO UPDATE SET n = 1;\n"), [])


if __name__ == "__main__":
    unittest.main()
