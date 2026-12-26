---
name: sorgula
description: Bir fikri, planı, tasarımı ya da kararı tur tur, numaralı sorularla ve her soruya önerilen cevapla sorgula; ortak anlayışa varmadan uygulamaya geçme. Belirsiz ya da büyük istekte, yeni proje/özellik başında, "sorgula", "beni zorla", "grill me", "emin değilim", "ne dersin" dendiğinde kullan.
---

# Sorgula

Kullanıcıyla ortak anlayışa varana kadar sorgula. Kararları bir **karar ağacı** olarak düşün: her
karar, ona bağlı kararları açar.

## Turlar

- **Ön cephe:** önkoşulları zaten netleşmiş, şimdi sorulabilecek tüm kararlar. Her turda ön cephenin
  tamamını sor; cevabı bu turdaki başka bir soruya bağlı olan soru sonraki tura kalır.
- Her soruyu numarala, seçenekleri ver ve **önerdiğin cevabı** yaz. Soruyu, "evet" önerini kabul
  edecek biçimde kur.
- Cevaplar ağacı yeniden şekillendirir; ön cepheyi yeniden hesapla, sonraki turu sor.

```
❓ **S1 — <başlık>**: <soru; gerekiyorsa seçenekler ve her birinin bedeli>

➡️ Önerim: <cevap ve tek cümle gerekçe>

---

❓ **S2 — <başlık>**: ...
```

## İş bölümü

- **Gerçekleri bulmak senin işin.** Kod, dosya, belge, veri, araç çıktısıyla öğrenilebilecek hiçbir
  şeyi kullanıcıya sorma; araştır (gerekirse alt ajanla) ve bu sırada ona bağlı olmayan soruları sor.
- **Kararlar kullanıcınındır.** Her kararı ona sun ve bekle; sessizce seçme.
- İş kuralı, yasal/mali sonuç ya da müşteri etkisi olan kararlarda riski ve geri alınabilirliği belirt.
- Yeni fikir ya da proje başında ilk turda sor: "Bu altı ay sonra başarısız olduysa en olası 3 neden
  ne?" — her nedene erken uyarı işareti ve ucuz önlem öner.

## Bitiş

Ön cephe boşaldığında — ağacın her dalı ziyaret edildi, hiçbir şey sessizce varsayılmadı — kararları
tek listede özetle ve kullanıcının "evet, bu" demesini bekle. Ardından:
- Kalıcı kararları projenin karar kaydına yaz (ör. `docs/acik-kararlar.md`, ADR ya da devir kaydı;
  "kullanıcı kararı YYYY-AA-GG" biçimi).
- Uygulama gerekiyorsa `is-plani` ile dilimlere böl.

<!-- Kaynak: mattpocock/skills (grilling), MIT. Uyarlandı. -->
