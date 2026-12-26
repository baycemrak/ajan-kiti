---
name: el-cizimi-animasyon
description: El çizimi görünümlü, fırça/suluboya dokulu 2D karakter animasyonunu p5.js + p5.brush ile kodla üretir; storyboard, kare kare çekim, contact sheet ile öz-denetim ve MP4 çıktısı. "el çizimi animasyon", "çizgi film karakteri", "karakter animasyonu", "maskot animasyonu", "suluboya animasyon", "duygulu karakter" dendiğinde kullan. Video modeli kullanmaz.
---

# El çizimi karakter animasyonu

Kaynak: JohnHeibel/ClaudeAnimationBase (0ac8bf2, MIT; lisans `ajan-kiti/lisanslar/claude-animation-base.LICENSE`).
Şablon bu klasörün `sablon/` alt klasöründe; kod değiştirilmedi.

## Önce bil
- Şablonun karakteri **Clawd**, Anthropic'in Claude Code maskotu. MIT lisansı kodu kapsar, karakteri **kapsamaz**.
  Clawd yalnız iç denemede kullanılır; yayımlanan videoda **kendi karakterimiz** olur (Clawd'ın `src/clawd.js` yapısı örnek alınır).
- Ağ ve kurulum: `npm install` (p5, p5.brush, puppeteer-core) ve yerel Chrome + ffmpeg gerekir; kurulumdan önce kullanıcıya söyle.
- Projenin `CLAUDE.md` kuralları (AI beyanı, kaynak, lisans) bu skill'den önce gelir.

## Akış
1. Şablonu video klasörüne kopyala: `cp -R <bu klasör>/sablon/. <proje>/<video>/animasyon/`, orada `npm install`.
2. `ANIMATION_GUIDE.md`'yi baştan sona oku; kurallar ve API orada (el yapımı, canlı, tek parça, ekranda yazı yok, her sahnede olay).
   Rehberdeki `docs/emotions.jpg` ve `docs/views.jpg` model sayfaları Clawd görseli olduğu için kopyalanmadı; gerekirse
   `node render.mjs --sheet=0,1,2,3,4,5 --out=out/sheet.jpg` ile kendi karakterinin sayfasını üret.
3. Önce storyboard (yazıyla), kullanıcı onayı; sonra sahneleri `src/scenes/` altına yaz.
4. Öz-denetim `yonetmen` skill'inin kapısıdır (çizgi film işi zaten onunla başlar): ardışık kare şeridi
   (`--strip=t0:t1`, 2 kare aralıklı) + yakın kırpım (`--crop=x,y,w,h` yüz, boyun, el/ayak teması), tur başına en çok 3 şerit,
   en çok 2 tur; modele `.mp4` verilmez, videoyu kullanıcı izler. Yalnız sabit contact sheet ile onay verilmez.
5. Çıktı: `node render.mjs --clip --out=out/video.mp4`. Entegre GPU'da suluboya dolguları yavaştır; gerekirse sadeleştir.
