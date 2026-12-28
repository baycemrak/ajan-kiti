# 2026-12-29 — Instagram Reel'i: "en çok kurulan 5 Claude skill'i"

Kaynak: Instagram `reel/DhdIA_uT3hw` (27.12.2026, 43 sn). 20 kareye ve açıklamaya bakıldı; ses dinlenmedi. Kurulum sayıları videonun iddiası (skills.sh), doğrulanmadı.

| # | Skill | Karar | Neden |
| --- | --- | --- | --- |
| 5 | Frontend Design (anthropics/skills) | **yenilendi** (41bbe19) | Kitte vardı ama eskiydi. Yeni sürüm yapay zekâ işi görünen kalıpları daha açık sayıyor: tek kelimesi renkli başlık, her başlığın üstünde büyük harfli etiket, birörnek yuvarlak kartlar, her bölümde aşağıdan beliren hareket. |
| 4 | Grill Me (mattpocock/skills, `grilling`) | zaten var | `sorgula`; güncel kaynakla karşılaştırıldı, eksik kural yok. |
| 3 | HyperFrames (heygen-com/hyperframes) | **yükseltildi** (0.10.2 → 0.10.80, 8913247) | Ayrıntı aşağıda. |
| 2 | Agent Browser (vercel-labs/agent-browser 0.45.1) | alınmadı | Uygulamanın tarayıcısı, Claude in Chrome ve `e2e-test` (Playwright) aynı işi görüyor. Skill kendini yerleşik tarayıcının önüne koyuyor; npm kurulumunda betik çalışıyor. |
| 1 | Find Skills (vercel-labs/skills) | alınmadı | `npx skills add` ile kuruyor; kit kuralı kaynağı okuyup elle almak. |
| — | PlugKit (plugkit.co) | alınmadı | Reklamı yapılan ürün, skill değil; Instagram'a yazma yetkisi ister. Kaynağı incelenmedi. |

## HyperFrames 0.10.2 → 0.10.80 (aynı gün, kullanıcı isteğiyle)

- Dokuz skill `v0.10.80` etiketinden (8913247) yenilendi; Türkçe açıklama ve kit notları korundu, CLI sabiti 0.10.80 oldu. Bizim eklerimiz dışında kitte sapma yoktu.
- **Karşılaştırma:** 5 sn'lik dikey deneme filmi (Türkçe yazı, GSAP, SVG çizgi, video klip, ses) iki sürümle çizildi: 150/150 kare, SSIM 0,9996, ses seviyesi aynı. Projede HyperFrames filmi bulunmadığı için gerçek filmle denenmedi. 3B, altyazı, HDR, blok kurma ve ses üretimi denenmedi.
- **Bilinecek değişiklikler:** varsayılan render adı rastgele ek taşır (betikte `--output` ver) · `--background` ile arkada render · `diff` kareleri `worst-cells/` altına yazar · macOS'ta `--gpu` çıktıları büyüyebilir · bilinen kusur: kesim sessiz boşlukta başlarsa sonraki ses erken çalabilir.
- Eski projeler kendi `package.json`'larındaki sürümle çalışmayı sürdürür.
- **Testler:** kit testleri geçti (1 atlandı). Kaynağın kendi testleri 570/577, 2 atlandı, 5 kaldı: üçü kitte olmayan `packages/` klasörünü arıyor; MusicGen testi tek başına geçti; `carve` bağlantılı klasör testi 0.10.2'de de kalıyor.
- `doctor`: render için eksik yok. Yerel ses (`kokoro-onnx`) ve müzik (MusicGen) paketleri bu makinede kurulu değil.
