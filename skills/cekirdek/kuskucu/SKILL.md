---
name: kuskucu
description: Yüksek riskli bir kararı, iddiayı ya da kodu, ayakta kalmadan önce taze bağlamlı ve çürütmeye odaklı bir ikinci göze sına; gerekirse çapraz model (Claude ↔ Codex) ikinci görüş al. Para/stok/fatura mantığı, yetki ve kiracı izolasyonu, veri göçü, dış sisteme yazma, geri alınamaz işlem, "bu güvenli/ölçeklenir/spec'e uyar" iddiası ya da "ikinci görüş al", "emin misin", "çapraz kontrol" dendiğinde kullan. Mekanik işlerde kullanma.
---

# Kuşkucu

Kendinden emin bir cevap doğru cevap değildir. Uzun oturumlarda varsayımlar fark edilmeden "gerçeğe"
dönüşür. Bu skill, önemli bir karar yerleşmeden önce onu **onaylamak değil çürütmek** için kurulmuş
taze bir gözden geçirmeye sokar.

Önemsiz değil sayılan karar: yeni dallanma mantığı; modül/servis sınırını geçen değişiklik; tip
sisteminin kanıtlayamadığı özellik (idempotency, sıra, eşzamanlılık, değişmez); etkisi geri alınamaz
(deploy, veri göçü, canlı sisteme yazma, herkese açık API).

## Döngü (en fazla 3 tur)

1. **İDDİA** — Kararı iki-üç satırda yaz: ne iddia ediliyor, yanlışsa ne olur. Bu kadar kısa
   yazamıyorsan elinde karar değil his var; önce onu netleştir.
2. **AYIKLA** — İnceleyiciye yalnız **eser** (diff, fonksiyon ya da 3-5 cümlelik öneri) ve
   **sözleşme** (uyması gereken kurallar: proje değişmezleri, spec, kabul ölçütü) verilir.
   Gerekçeni ve iddiayı verme; sonucu verirsen onayını geri alırsın. Eser bir okumada akılda
   tutulamayacak kadar büyükse önce böl.
3. **KUŞKU** — Taze bağlamlı inceleyiciyi aşağıdaki istemle çalıştır:
   - Claude: `kuskucu` alt ajanı (yoksa genel amaçlı bir alt ajan).
   - Codex: yeni bir oturum/`codex exec` (taze bağlam).
   - **Çapraz model** (yüksek risk için önerilir; kullanıcıya sor): öteki araç kuruluysa onunla
     çalıştır — Claude'dan `codex exec`, Codex'ten `claude -p`, her ikisi de yalnız okuma
     izniyle (bayrakları `--help` ile doğrula). Kurulu değilse istemi geçici bir dosyaya yaz ve
     kullanıcıdan öteki araca yapıştırmasını iste. Aynı model yazarla aynı kör noktaları paylaşır.

   ```
   Çürütmeye yönelik inceleme. Bu eserde neyin yanlış olduğunu bul.
   Yazarın aşırı emin olduğunu varsay. Ara:
   - söylenmemiş varsayımlar; ele alınmamış kenar durumlar
   - gizli bağımlılık ya da paylaşılan durum; eşzamanlılık
   - sözleşmenin çiğnenebileceği yollar; bozulan proje kuralları
   - beklenmeyen girdi, dış sistem hatası, yeniden deneme altında davranış
   Onaylama, özetleme. Sorun bul ya da dikkatli incelemeden sonra bulamadığını açıkça söyle.
   ESER: <...>
   SÖZLEŞME: <...>
   ```
4. **UZLAŞTIR** — Her bulguyu eserin metnine karşı sınıflandır: **gerçek** (düzelt) · **yanlış alarm**
   (nedenini yaz) · **belirsiz** (kanıt topla ya da kullanıcıya sor). İnceleyicinin otoritesine değil,
   esere bak.
5. **DUR** — Bulgular önemsizleşince, 3 turdan sonra ya da kullanıcı yeter deyince dur.

## Çıktı

Kısa tablo: bulgu · sınıf · ne yapıldı. Sonunda tek satır: `Karar ayakta mı: evet / değişti / kullanıcı kararı gerekiyor`
ve kullanılan inceleyici (aynı model / çapraz model).

Alt ajanın içindeysen (iç içe alt ajan açamıyorsan) bunu söyle ve ana oturuma bırak; kendi kendini
sorgulaman taze bağlam sayılmaz.

<!-- Kaynak: addyosmani/agent-skills (doubt-driven-development), MIT. Uyarlandı. -->
