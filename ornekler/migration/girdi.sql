-- Sipariş tablosuna kanal bilgisi ekleniyor, eski kolon kaldırılıyor.
ALTER TABLE siparis ADD COLUMN kanal text NOT NULL DEFAULT 'web';
CREATE INDEX siparis_kanal_idx ON siparis (kanal);
ALTER TABLE siparis DROP COLUMN eski_kaynak;
UPDATE siparis SET kanal = 'magaza';
ALTER TABLE siparis ALTER COLUMN tutar TYPE numeric(12,2);
