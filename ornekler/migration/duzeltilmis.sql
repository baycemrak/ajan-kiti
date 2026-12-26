-- 1. dağıtım (genişlet): kolon boş eklenir, tablo yeniden yazılmaz.
SET lock_timeout = '3s';
ALTER TABLE siparis ADD COLUMN kanal text;
CREATE INDEX CONCURRENTLY siparis_kanal_idx ON siparis (kanal);

-- 2. adım (doldur): anahtar aralığıyla, parça parça; betik aralığı ilerletir.
UPDATE siparis SET kanal = 'magaza' WHERE id BETWEEN 1 AND 10000 AND kanal IS NULL;

-- 3. dağıtım (daralt) ayrı dosyada: eski_kaynak kolonu, kod onu okumayı bıraktıktan
-- ve yedek geri okunarak doğrulandıktan sonra kaldırılır. Tutar tipi yeni kolonla değişir.
