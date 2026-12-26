---
name: migration-guvenligi
description: Veritabanı şema ya da veri değişikliği (migration) yazarken, incelerken ya da canlıya çıkmadan önce kullan — genişlet → doldur → daralt, kilit alan ALTER ve CREATE INDEX, NOT NULL ve yabancı anahtar doğrulaması, lock_timeout, parçalı veri doldurma (backfill), geri alma planı, eski ve yeni kodun birlikte çalıştığı dağıtım penceresi. PostgreSQL ağırlıklı. "migration yaz", "kolon ekle", "kolon sil", "yeniden adlandır", "index ekle", "şema değişikliği", "backfill", "tablo kilitlendi" dendiğinde kullan. Use for database schema and data migrations: locks, expand/contract, backfills, rollback.
---

# Migration güvenliği

Bu skill migration'ı canlıda çalıştırma izni vermez; o ayrı, açık onaydır. Kilit davranışları
PostgreSQL 19 belgesinden doğrulandı (26.12.2026); sürüm sınırları ve kaynaklar
`references/postgres-kilitler.md`. MySQL'de DDL örtük commit yapar, işlemle geri alınmaz; SQLite'ta
`ALTER TABLE` sınırlıdır (ikisi de doğrulanmadı: belgesi açılmadı, kullanmadan `kaynaga-dayan`).

## 1. Önce ölç, SQL'i oku

- Sunucu sürümü ve tablo boyutu ölçülür, tahmin edilmez: `SELECT version();` ve
  `SELECT reltuples::bigint, pg_size_pretty(pg_total_relation_size('tablo')) FROM pg_class WHERE relname = 'tablo';`
- ORM'in ürettiği SQL yazdırılır ve okunur; ORM çağrısının adına güvenilmez (komutlar referansta).
- Kanıt: `python3 betik/riskli_sql.py <dosya.sql>` (ya da SQL'i `-` ile boruya ver) → her bulgu ya
  düzeltildi ya `-- risk-kabul: <neden>` ile gerekçelendi.

## 2. Genişlet → doldur → daralt

Dağıtım sırasında eski ve yeni kod aynı anda çalışır. Her şema adımı hem bir önceki hem bir sonraki
kod sürümüyle çalışmalı; bu yüzden `RENAME`, `DROP` ve tip değişimi tek adımda yapılmaz.

1. **Genişlet** — yeni kolon/tablo, nullable ya da sabit varsayılanlı. Eski kod etkilenmez.
2. **Kod: çift yaz** — eskiye ve yeniye yaz, eskiden oku.
3. **Doldur** — eski satırlar parçalı (§4). Sayımla doğrula.
4. **Kod: yeniden oku**, sonra **eskiye yazmayı bırak** (iki ayrı dağıtım).
5. **Daralt** — eski kolonu sil. Ayrı dağıtım, `GERİ ALINAMAZ` etiketli (§5).

Kanıt: adım N'in şeması yüklüyken kod N-1'in testleri geçer.

## 3. Kilit alan işlemler (PostgreSQL)

| Yazacağın | Sorun | Güvenli yol |
| --- | --- | --- |
| `CREATE INDEX` | Yazmalar index bitene kadar bekler | `CREATE INDEX CONCURRENTLY`, işlem bloğu dışında. Hata verirse `INVALID` index kalır: `DROP INDEX`, yeniden dene |
| `ADD COLUMN … NOT NULL` | Varsayılansız: dolu tabloda hata. Uçucu varsayılan (`gen_random_uuid()`, `clock_timestamp()`), serial, identity: tablo yeniden yazılır | Sabit `DEFAULT` (PG 11+ yeniden yazmaz) ya da nullable ekle → doldur → alt satır |
| `SET NOT NULL` | Tüm tablo `ACCESS EXCLUSIVE` altında taranır | `ADD CONSTRAINT … CHECK (k IS NOT NULL) NOT VALID` → `VALIDATE CONSTRAINT` → `SET NOT NULL` (PG 12+ taramayı atlar). PG 18+: `NOT NULL … NOT VALID` |
| `ADD FOREIGN KEY` / `CHECK` | Tüm satırlar kilit altında doğrulanır; FK iki tabloyu kilitler | `NOT VALID` ile ekle, ayrı deyimde `VALIDATE CONSTRAINT` (yazmayı engellemez) |
| `ADD UNIQUE` / `PRIMARY KEY` | Index kilit altında kurulur | `CREATE UNIQUE INDEX CONCURRENTLY` → `ADD CONSTRAINT … USING INDEX` |
| `ALTER COLUMN … TYPE` | Çoğu dönüşümde tablo ve indexler yeniden yazılır | §2: yeni kolon + doldurma + geçiş |
| `RENAME` | Eski kod eski adı okur | §2; yeniden adlandırma bir kod kararıdır, şema adımı değil |

## 4. Zaman aşımı ve doldurma

- Her DDL'den önce `SET lock_timeout = '5s'` (oturumda; `postgresql.conf`'ta değil). Aşılırsa migration
  durur ve yeniden denenir: kilidi bekleyen `ALTER`, arkasına gelen bütün sorguları da bekletir.
- Tek `UPDATE` ile doldurma yok. Anahtar aralığıyla 1–10 bin satırlık parçalar, her parça ayrı commit,
  koşul yeniden çalıştırılabilir (`WHERE yeni IS NULL`); yarıda kesilirse kaldığı yerden sürer.
  Doldurma, şema migration'ının işlem bloğunda değil ayrı betik ya da işte çalışır.
- Kanıt: doldurma sonrası `SELECT count(*) FROM tablo WHERE yeni IS NULL` → 0; önce/sonra satır sayısı eşit.

## 5. Geri alma

- Her migration'a yaz: geri alma komutu ve denendi mi. Yerelde `ileri → geri → ileri` çalıştır.
- Veri silen ya da dönüştüren adım (`DROP`, `TRUNCATE`, tip daraltma, `WHERE`'siz `UPDATE`) `GERİ ALINAMAZ`
  diye etiketlenir; onun geri alması yedekten yüklemedir. "Yedek var" kanıt değildir: yedeği ayrı bir
  veritabanına geri yükle, satır sayısını karşılaştır, tarihini yaz.
- Geri alma yeni kolona yazılmış veriyi siliyorsa bunu açıkça yaz.

## Çıktı

Sürüm ve tablo boyutu · adım adım plan (hangi dağıtımda hangi adım) · `riskli_sql.py` çıktısı ·
kabul edilen riskler ve nedenleri · geri alma komutu ve denenme durumu · `GERİ ALINAMAZ` adımlar ve
yedek geri okuma kanıtı · çalıştırılmayanlar.
