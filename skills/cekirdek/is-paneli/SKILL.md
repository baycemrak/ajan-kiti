---
name: is-paneli
description: Küçük işletmenin haftalık değerlendirmesi — satış hunisi ve KPI'ı kendi hedefiyle karşılaştırır, tek darboğazı bulur, en çok üç aksiyon çıkarır. "haftalık rapor", "iş durumu", "ciro hedefi nerede", "pipeline", "bu hafta ne yapmalıyım" dendiğinde kullan.
---

# İş paneli

## Kaynaklar
İşletme klasörü (kullanıcının gösterdiği yer; belirtilmemişse sor): huni verisi `pipeline.csv`, haftalık sayılar `HAFTALIK-KPI.csv`, hedef, huni referansı, görev dağılımı, haftalık saat ve kırmızı çizgiler `KPI.md`, ürün sırası `URUNLER.md`.
Hedef ve referans oranlar yalnız bu dosyalardan gelir. Dosya yoksa ya da hücre boşsa "veri yok" yaz.

## Rapor (bir ekran)
1. **Ciro:** dönem, hedef, gerçekleşen, fark.
2. **Huni:** liste → ilk iletişim → cevap → görüşme → teklif → kazanılan; her adımın sayısı ve dönüşüm oranı, `KPI.md`'deki referansın yanında.
3. **Darboğaz:** referansın en çok altında kalan **tek** adım ve bunun ne anlattığı ("cevap oranı düşük → sorun listede değil, ilk mesajda").
4. **Bu haftanın aksiyonları:** en çok üç; her biri somut, sahibi ve süresi belli. Toplam süre haftalık saate sığar, sığmıyorsa söylenir.
5. **Uyarı:** kırmızı çizgi ihlali varsa.

Adım sayısı beşin altındaysa oranı yaz ama "örnek küçük" de; darboğaz iddiası kurma.
