---
name: is-plani
description: Yeni bir proje, modül, entegrasyon ya da çok dosyalı özelliği koda başlamadan önce gözlemlenebilir başarı ölçütü, kapsam dışı listesi, riskler ve her biri doğrulanabilir ince dikey dilimlerden oluşan bir plana dönüştür. "planla", "yol haritası", "nasıl yapalım", "yeni modül/entegrasyon", "spec yaz" dendiğinde ya da iş tek oturuma sığmayacak kadar büyük olduğunda kullan.
---

# İş Planı

## 1. Hedef
- Tek cümle hedef ve **gözlemlenebilir kabul ölçütleri** ("şu ekranda şu veri görünür", "şu komut
  şunu döndürür"; "çalışsın" değil).
- **Kapsam dışı** listesi: bu turda bilerek yapılmayanlar.
- İstek belirsizse ya da birden çok yorumu varsa önce `sorgula`.

## 2. Zemin
- Projenin değişmez kurallarını ve ilgili ADR/karar kayıtlarını oku; plan bunlara aykırıysa söyle.
- Var olanı ara: aynı işi yapan modül, yardımcı, kurulu kütüphane, eski bir plan/inceleme belgesi.
  Yeni kod ancak bunlar yetmezse.
- Dış sistem varsa (pazaryeri, ERP, ödeme, harita, e-fatura): resmî belge ve projedeki API notları,
  hız sınırı, kimlik doğrulama, sandbox imkânı → `kaynaga-dayan`.

## 3. Dilimler
İşi **ince dikey dilimlere** böl: her dilim veriyi uçtan uca (şema → servis → API → ekran) taşıyan,
tek başına çalışır, test edilir ve geri alınabilir bir parçadır. Katman katman (önce tüm DB, sonra tüm
API) bölme. Her dilim için:

```
### Dilim N — <ad>
- Sonuç: <kullanıcı/sistem ne görür>
- Dokunulacak yerler: <dosya/paket listesi>
- Doğrulama: <çalıştırılacak komut/test ve beklenen sonuç>
- Geri alma: <migration down, feature flag, revert>
- Bağımlılık: <önceki dilim(ler)>
```

İlk dilim en riskli varsayımı en ucuz yoldan sınayan "iz mermisi" olsun.

## 4. Riskler
Veri kaybı, kiracılar arası sızıntı, PII, para/stok tutarlılığı, dış API kotası, geri alınamaz
yazma, deploy/migration sırası. Her riske bir önlem ya da "kabul edildi, çünkü ..." yaz.

## 5. Kayıt ve onay
- Planı projenin plan klasörüne yaz (ör. `docs/<konu>-plan-YYYY-AA-GG.md`); devir kaydına tek satır
  bağlantı ekle.
- Birden fazla dilim ya da geri alınamaz adım varsa uygulamaya geçmeden kullanıcı onayı al.
- Uygularken her dilimi `kanitla-bitir` ile kapat; plan değişirse plan dosyasını güncelle.

<!-- Kaynak: obra/superpowers (brainstorming, writing-plans), addyosmani/agent-skills (spec-driven-development, planning-and-task-breakdown), mattpocock/skills (to-tickets), MIT. Uyarlandı. -->
