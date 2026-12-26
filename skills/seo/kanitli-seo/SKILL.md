---
name: kanitli-seo
description: "E-ticaret veya kurumsal site için teknik SEO, içerik, yerel arama ve AI arama görünürlüğünü kanıtlarla incelemek için kullan. Trafik/sıralama ve GEO puanlarını uydurmaz; iç iş uygulamalarında otomatik tetiklenmez. \"SEO denetimi\", \"teknik SEO\", \"Google'da çıkmıyoruz\", \"XML sitemap\" dendiğinde kullan."
---

# Kanıtlı SEO

Hedef site, kullanıcı, ülke/dil ve dönüşüm amacını mevcut proje bilgilerinden
çıkar. Kullanıcının istediği denetim kapsamını koru. İzin verilen public URL'ler
veya sağlanan HTML/GSC/GA4 çıktılarıyla başla. MCP/API yoksa varmış gibi davranma.

1. Temsilci ana, kategori, ürün, içerik ve gerekiyorsa yerel sayfa seç; tüm
   siteyi taramadıysan örneklem sayısını yaz. Önce indekslenebilirlik, HTTP
   durumları, robots/noindex, canonical, sitemap ve iç bağlantıları incele.
2. Sunucu HTML'i ile render edilmiş DOM'u ayır. JavaScript, varyant, filtre ve
   sayfalama URL'lerinde yinelenen içerik ve boşa tarama riskine bak. Render
   etmediysen bunu açıkça yaz.
3. Ürün/kategori başlıkları, gerçek ürün bilgileri, görseller, fiyat/stok,
   güven/teslimat bilgisi ve arama niyetini karşılaştır. Yapısal veride `schema`
   skill'i kullan. Merchant Center/GBP verisi sağlanmadıysa bilinmiyor de.
4. Performansta laboratuvar ölçümünü gerçek kullanıcı verisinden ayır; CWV
   sonuçlarına tarih, cihaz ve veri kaynağı ekle. Ölçmeden puan üretme.
5. GEO'da crawler erişimi, açık cevap, kaynaklı gerçek bilgi ve kurum tutarlılığı
   değerlendir. Google AI özellikleri için özel schema/llms.txt zorunlu değildir.
   llms.txt veya bir “citability” puanı sıralama/alıntı garantisi değildir.
   ChatGPT/Perplexity görünürlüğü ancak kaydedilmiş sorgu, tarih ve gerçek çıktı
   ile gözlem sayılır; az sayıda sorgu genellenmez. Site dışı profil, yorum ve
   kimlik tutarlılığı işi: `isletme-gorunurlugu`.
6. GSC/GA4 verisi varsa benzer dönem, marka/markasız sorgu, cihaz, ülke ve
   dönüşüm bağlamıyla karşılaştır. Erişim yoksa trafik kaybı veya kazanımı
   hesaplanmış gibi sunma; gereken veri listesini kısa tut.

Çıktı: kanıt → etki → öncelik → öneri → doğrulama ölçütü. Yerel kontrol
puanları kullanılırsa yöntemini açıkla ve bunların arama motoru puanı olmadığını
yaz. Google Search Central'ın güncel belgeleri özellik uygunluğunda kazanır:
https://developers.google.com/search/docs/appearance/ai-features
https://developers.google.com/search/docs/fundamentals/using-gen-ai-content

Tarama, analiz ve taslak; CMS yayını, IndexNow bildirimi, toplu sayfa üretimi,
robots değişikliği veya reklam harcaması yetkisi değildir. Mevcut yetkiyi kontrol
et; ücretli araçları kendiliğinden bağlama. Otomatik çoklu ajan, reklam footer'ı,
puan garantisi ve üçüncü parti script kurulumu yok.

Ayrıntılı kontrol listeleri gerektiğinde: `references/denetim/` (başlık etiketleri, yerel SEO,
uluslararası SEO…) ve `references/yapay-zeka-aramasi/` (AI arama platformları, alıntı desenleri).
Bunlar upstream notlarıdır; içlerindeki oran ve sıralama iddiaları doğrulanmamış hipotez sayılır.
Notlarda anılan `public-relations`, `video`, `competitors`, `link-building`, `analytics` skill'leri ve
`marketing-loops` kitte yoktur; bu göndermeler yok sayılır.

Kaynak: AgriciDaniel/claude-seo yaklaşımı, coreyhaines31/marketingskills `seo-audit` ve `ai-seo`
notları; güncel resmi Google belgeleri. Commit ve lisans: `ajan-kiti/KAYNAKLAR.md`.
