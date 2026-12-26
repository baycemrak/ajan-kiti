---
name: denetim
description: Bir repoyu, paketi ya da modülü baştan sona denetle — hatalar, güvenlik açıkları, gerçek yükte kırılacak yerler, testsiz riskli kod, yavaş yollar, silinecek/birleşecek kod ve mimari derinleştirme fırsatları; "bunu daha iyi nasıl yapardık" sorusunun cevabı. "denetle", "audit", "tüm repoyu incele", "ne silebiliriz", "mimariyi değerlendir" dendiğinde kullan. Rapor verir, kod değiştirmez.
---

# Denetim

Repoyu yeni devralmış ve arızada aranacak kıdemli geliştirici gibi denetle.
Önem sırası: **doğru → güvenli → yükü taşır → test edilmiş → hızlı → yalın**.

## 1. Önce haritala

- Kapsam: kullanıcının adını verdiği klasör/paket; yoksa tüm repo.
- Oku: README, proje talimatı (`CLAUDE.md`/`AGENTS.md`, özellikle değişmez kurallar), ADR'ler,
  build/deploy ayarı, bağımlılık listesi, giriş noktaları (route, handler, iş/cron, CLI), testler.
- Sıcak noktaları bul: `git log --since=60.days --name-only --format= | sort | uniq -c | sort -rn | head -30`.
  Son değişen yerler hatanın ve derinleştirmenin en çok karşılığını verdiği yerlerdir.
- Ana akışları uçtan uca izle: dış entegrasyondan gelen veri, para, yetki, veri yazma, arka plan
  işleri, süreçler arası paylaşılan durum. Büyük repoda dosya dosya değil, hatanın en pahalı olduğu
  yerde derine in; okumadığın kısımları söyle.
- Beklenen yükü belirle ve yaz.

## 2. Ara

`inceleme` skill'inin 4. adımındaki yedi başlığın aynısı (kural ihlali, hata, risk, ölçek, eksik test,
hız, yalınlık). Ek olarak tüm repoya özgü:

- **Aynı kural iki yerde farklı uygulanmış** (ör. iki ayrı fiyat/KDV hesabı, iki ayrı tarih biçimi).
- **Sığ modüller:** arayüzü neredeyse uygulaması kadar karmaşık modül; bir kavramı anlamak için
  birçok küçük dosya arasında zıplamak. **Silme testi** uygula: modülü silmek karmaşıklığı tek yerde
  toplar mı, yoksa sadece taşır mı? "Toplar" ise derinleştirme adayıdır.
- **Entegrasyon sınırları:** dış sisteme yazan her yol için hız sınırı, yeniden deneme, idempotency,
  kayıt (log/audit) ve geri okuma doğrulaması var mı?

## 3. Raporlamadan önce doğrula

`inceleme` 5. adımdaki kurallar geçerli. "Kullanılmıyor" demeden önce tüm ağaçta (test, fikstür,
config, string/dinamik referans) `grep` et.

## 4. Çıktı

`Bu repo ne yapıyor:` iki-üç cümle + varsaydığın yük.

Gruplar ve bulgu biçimi `inceleme` ile aynı (Mutlaka düzelt / Düzeltilmeli / İyi olur; her bulgu
Nedir · Sorun · Düzeltme · Atlarsak). En fazla 20 bulgu; dışarıda kalan küçük bulgu sayısını yaz.

Ardından **Mimari fırsatlar** (en fazla 3): her biri için dosyalar, sürtünme, önerilen derinleştirme,
kazanç (yerellik, test edilebilirlik), güç derecesi `Güçlü` / `Denemeye değer` / `Spekülatif`.
Bir ADR'ye ya da kayıtlı kullanıcı kararına aykırıysa açıkça belirt ve neden yeniden açmaya değdiğini yaz.

Kapanış:
- `Karar:` tek satır — sağlıklı, ya da önce neyin düzeltileceği.
- `Yalınlık: -<N> satır, -<M> bağımlılık mümkün.`
- `Kontrol edilmedi:` okunmayan/çalıştırılamayan kısımlar.

Kullanıcı isterse raporu projenin inceleme klasörüne yaz (ör. `docs/inceleme-YYYY-AA-GG-<konu>.md`);
istemezse sohbette ver. Bulgulardan biri seçilirse çözüm tasarımı için `sorgula` ile ilerle.

<!-- Kaynak: dietrichgebert/ponytail (ponytail-audit), mattpocock/skills (improve-codebase-architecture), MIT. Uyarlandı. -->
