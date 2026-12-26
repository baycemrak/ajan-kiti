---
name: schema
description: "Web sayfası için Schema.org JSON-LD eklemek, düzeltmek veya denetlemek için kullan; ürün, kurum, breadcrumb ve makale verisini görünür içerikle doğrular. Veritabanı şeması için kullanma. \"JSON-LD ekle\", \"yapısal veri\", \"Schema.org\", \"zengin sonuç\" dendiğinde kullan."
---

# Yapısal veri

Sayfa türünü, mevcut JSON-LD'yi, CMS/eklenti üretimini ve hedef tüketiciyi oku.
Önce Google'ın güncel destek ve uygunluk belgelerini kontrol et:
https://developers.google.com/search/docs/appearance/structured-data/search-gallery

Schema.org'da geçerli olmak Google rich result uygunluğu değildir. Emekli bir
arama görünümü için markup önermeden önce güncel resmi kaynağı doğrula.
Sıralama veya yıldız garantisi verme.

- Yalnız görünür ve doğrulanmış içerik: fiyat, para birimi, stok, SKU, marka,
  varyant, yazar ve tarihler gerçek kaynaklarıyla eşleşmeli. Yorum/puan uydurma.
- Mevcut eklentiyle çakışan ikinci Product/Organization üretme. @id bağlantıları
  ve canonical URL'ler tutarlı olsun. Şablon değişikliği tüm sayfalara yayılıyorsa
  eksik fiyat, stok yok, varyant ve özel karakter örneklerini kontrol et.
- JSON-LD için geçerli JSON üret; JSON içine yorum/üç nokta koyma. HTML script
  gömmesinde güvenli serializer kullan; `<` karakterini Unicode kaçışıyla ele
  alarak `</script>` kırılmasını önle. Kullanıcı metnini HTML'e ham ekleme.
- Schema.org validator sözlük doğrulaması; Rich Results Test desteklenen Google
  özellikleri içindir. İkisinin sonucunu ayrı yaz; araca erişmediysen “test
  edilmedi”. Oluşturulmuş JSON'un parse edilmesi tek başına uygunluk kanıtı değil.

Teslim: değişen markup, görünür veri eşleşmesi, test kanıtı, kalan sınırlamalar.
Kullanıcı yayın istemediyse CMS'ye otomatik yazma.

Tür bazlı JSON-LD örnekleri gerekirse: `references/schema-examples.md` (upstream; JSON içi yorumları
kopyalama).

Kaynak: coreyhaines31/marketingskills `schema` (MIT), seçilmiş kısa uyarlama.
Commit ve lisans: `ajan-kiti/KAYNAKLAR.md`.
