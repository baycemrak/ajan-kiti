# PostgreSQL kilit davranışları — kaynak ve sürüm

Bir işlemin kilidini ya da sürüm sınırını bir karara dayanak yapacaksan oku. Erişim tarihi 26.12.2026;
"güncel" belge PostgreSQL 19 idi. Sunucun daha eskiyse ilgili sürümün sayfasını aç.

| İddia | Sürüm | Kaynak |
| --- | --- | --- |
| `ALTER TABLE` aksi yazılmadıkça `ACCESS EXCLUSIVE` alır; çok alt komutta en sıkısı | 19 | sql-altertable |
| Sabit (uçucu olmayan) `DEFAULT` ile `ADD COLUMN` tabloyu yeniden yazmaz | 11+ | release/11.0 ("constant" varsayılan) |
| Uçucu `DEFAULT`, stored generated, identity, kısıtlı domain tipi: tablo ve indexler yeniden yazılır | 19 | sql-altertable, Notes |
| `SET NOT NULL` tüm tabloyu tarar; null olamayacağını kanıtlayan geçerli `CHECK` varsa tarama atlanır | 12+ | release/12.0, sql-altertable |
| `NOT NULL` kısıtı `NOT VALID` eklenip sonra `VALIDATE CONSTRAINT` ile doğrulanabilir | 18+ | release/18.0 |
| `ADD FOREIGN KEY` iki tabloda `SHARE ROW EXCLUSIVE` alır | 19 | sql-altertable |
| `VALIDATE CONSTRAINT` yalnız `SHARE UPDATE EXCLUSIVE` alır (FK'de başvurulan tabloda `ROW SHARE`) | 19 | sql-altertable |
| `CHECK … NOT VALID` taramayı atlar; yeni yazılan satırlara yine uygulanır | 19 | sql-altertable |
| `ALTER COLUMN TYPE` olağan durumda tabloyu ve indexleri yeniden yazar; istisna: `USING` içeriği değiştirmiyor ve eski tip yenisine ikili uyumlu (ör. `text` ↔ `varchar`) | 19 | sql-altertable, Notes |
| `ADD CONSTRAINT … USING INDEX` hızlıdır; `PRIMARY KEY` için kolonlar `NOT NULL` değilse tam tarama yapar | 19 | sql-altertable |
| `DROP COLUMN` kolonu fiziksel silmez, görünmez yapar; hızlıdır, disk alanı hemen dönmez | 19 | sql-altertable |
| Olağan `CREATE INDEX` yazmaları engeller, okumaları engellemez | 19 | sql-createindex |
| `CREATE INDEX CONCURRENTLY` yazmaları engellemez, iki tarama yapar, işlem bloğunda çalışmaz; hata verirse `INVALID` index bırakır (`DROP INDEX` + yeniden ya da `REINDEX INDEX CONCURRENTLY`) | 19 | sql-createindex |
| Bölümlenmiş tabloda eşzamanlı index kurulamaz; her bölümde `CONCURRENTLY`, sonra üst tabloda olağan `CREATE INDEX` | 19 | sql-createindex |
| `REINDEX CONCURRENTLY` | 12+ | release/12.0 |
| `lock_timeout`, `statement_timeout`: birimsiz değer milisaniye, 0 = kapalı; `postgresql.conf`'ta ayarlamak önerilmez | 19 | runtime-config-client |

Kaynak kökü: `https://www.postgresql.org/docs/current/<ad>.html` ve
`https://www.postgresql.org/docs/release/<sürüm>/`.

## Doğrulanmadı (bu skill yazılırken belgesi açılmadı)

- Kilidi bekleyen `ALTER TABLE`'ın arkasına gelen sorguları da beklettiği (kilit kuyruğu): yaygın bilinen
  davranış, belgedeki cümlesi okunmadı. `lock_timeout` kuralı buna dayanır.
- `RENAME` ve `DROP COLUMN` için kilit düzeyi sayfada ayrıca yazmıyor; genel kural (`ACCESS EXCLUSIVE`) varsayıldı.
- ORM'e SQL yazdırma komutları — kullanmadan `--help` ile doğrula:
  Django `python manage.py sqlmigrate <uygulama> <no>` · Alembic `alembic upgrade <önceki>:<hedef> --sql` ·
  Prisma ve Drizzle migration'ı zaten `.sql` dosyası üretir · Rails ve Knex'te yerel veritabanında
  çalıştırıp sorgu logunu oku.
- İşlem sarmalını kapatma (eşzamanlı index için): Django `atomic = False`, Rails `disable_ddl_transaction!`,
  Alembic `autocommit_block()`.

## `riskli_sql.py` sınırları

Düzenli ifadeyle çalışır, SQL çözümleyici değildir. Güncel sınırlar (betiğin başlığıyla aynı):

- **ORM çağrısı** (`op.drop_column`, `remove_column`, `dropTable`…) denetlenmez, yalnız `orm-cagrisi` diye bildirilir.
  Yorum satırındaki ve geri alma gövdesindeki (`downgrade`, `down`) çağrı bildirilmez. Silme dışındaki ORM
  çağrıları (`add_column`, `alter_column`, `add_index`…) hiç görülmez: ORM'e SQL'i yazdır.
- **`DO $$ … $$`** gövdesi taranır. `EXECUTE` ile kurulan dinamik SQL, plpgsql dışı dil ve tek tırnaklı gövde
  okunamaz, `do-denetlenmedi` diye bildirilir.
- **İşlev gövdesi** (`CREATE FUNCTION`) taranmaz.
- **CTE:** `WITH … UPDATE/DELETE` deyiminin kendi `WHERE`'i denetlenir; CTE'nin parantezi içindeki veri değiştiren
  deyim (`WITH s AS (DELETE FROM t RETURNING …) …`) görülmez.
- **`DROP INDEX`** eşzamanlı değilse `drop-index-kilit` diye bildirilir.
- **Boş tablo** yalnız aynı dosyadaki `CREATE TABLE`'dan bilinir; başka dosyada kurulmuş boş tablo dolu sayılır.

Temiz çıktı "güvenli" demek değildir; §1'deki ölçümün yerini tutmaz.
