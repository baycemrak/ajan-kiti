---
name: openmontage
description: OpenMontage açık kaynak video yapım sistemini (13 üretim hattı - belgesel montaj, animasyonlu açıklayıcı, sinematik, dublaj, podcast kesiti, ekran demosu...) ne zaman ve nasıl kullanacağını söyler; sistem kendi deposunda, kendi 141 skill'iyle çalışır. "OpenMontage", "arşiv görüntüsünden belgesel montaj", "hazır video hattı", "stok/arşiv klibinden kurgu" dendiğinde kullan. Kendi stilimizle kodla üretilen videolarda (HyperFrames, lemo-opuscar, Saha Defteri) gerekmez.
---

# OpenMontage (yönlendirici)

- **Depo:** `~/.config/ajan-kiti/dis-depolar/OpenMontage` (OpenMontageInc/OpenMontage, commit ba0f204, sabit; kendi kendine
  güncellenmez). Lisans **AGPL-3.0** (`ajan-kiti/lisanslar/openmontage.LICENSE`): yerelde kullanmak ve çıktıyı yayımlamak serbest; değiştirip ağ
  üzerinden **hizmet olarak** sunarsak kaynak açma yükümlülüğü doğar.
- **Nasıl:** sistem kendi deposunun içinden çalışır (`AGENTS.md`, `.claude/skills/` 141 skill, `pipeline_defs/*.yaml`). Kullanmak için o klasörde
  ayrı bir oturum aç; skill'lerini bu kite bağlama (her oturumu şişirir). Kurulum: `requirements.txt` + `remotion-composer` (Remotion: ≤3 kişilik
  ekipte ücretsiz). Kurulum ve ilk çalıştırma henüz **yapılmadı**.
- **Ne zaman işe yarar:** `documentary-montage` hattı — Archive.org (Prelinger), NASA, Wikimedia Commons, Pexels, Unsplash'tan gerçek görüntüyü
  anlamsal aramayla bulup ritimli montaj yapar (Adam Curtis tarzı). Belgeselde **ARŞİV** planları için aday. `localization-dub` dublaj için aday.
- **Sınırlar (para kazanan kanal kuralları):**
  - Ücretli üretim servisleri (Veo, Kling, fal, Seedance, Pika, ElevenLabs, Google TTS kredisi…) **kapalı**; anahtar girilmez, harcama yalnız
    kullanıcının açık onayıyla. `.env` doldurulmaz.
  - Her arşiv klibinin lisansı tek tek kayda geçer (Pexels/Unsplash kendi lisansı; Wikimedia dosya bazında; Prelinger çoğu kamu malı ama dosya
    bazında doğrula). Doğrulanmayan klip yayına girmez.
  - Üretilen AI görüntü/ses varsa YouTube "altered or synthetic content" beyanı.
  - Projenin görsel kuralları önce gelir (stil belgesi, şablon görünümü yasakları).
