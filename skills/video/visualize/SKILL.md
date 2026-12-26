---
name: visualize
description: "Bir şeyin nasıl çalıştığını kesiti açılmış, döndürülebilen 3B etkileşimli derse çevirir (Visualize): jet motoru, kilit, saat, piyano, kara delik, algoritma; model kaynağa dayanır, sürgüyle denenir. \"nasıl çalışıyor görselleştir\", \"içini göster\", \"kesitini aç\", \"etkileşimli 3B anlatım\", \"mekanizmayı görselleştir\" dendiğinde kullan. Kısa belgesel video vox-explainer, veri grafiği veri-analizi. English: interactive cutaway model or guided lesson of how something works."
---

# Visualize (yönlendirici)

- **Depo:** `~/.config/ajan-kiti/dis-depolar/Visualize` (Aaryan1524/Visualize, commit 7acb74b, v5.0.0, sabit). MIT.
  Yoksa: kit kökünde `python3 araclar/dis_araclar.py --kur Visualize` (~340 MB).
- **Bir kez hazırlık:** o klasörde `node scripts/setup.mjs`. Node 24+ ister; sürümleri kilitli paketleri `npm ci --ignore-scripts`
  ile indirir. `--voice` İngilizce anlatıcı için ~450 MB daha indirir: Türkçe işte gerekmez, sessiz kur.
- **Nasıl:** önce deponun `SKILL.md`'sini oku ve sırasını izle; oradaki `<skill>` bu klon klasörüdür. Çıktıyı `--dir` ile
  **projenin** içine yaz, klona ders kaydetme.

## Ne zaman işe yarar

| İstek | Yol |
| --- | --- |
| "Bu nasıl çalışıyor", içini görmek, bir ayarı değiştirip sonucu izlemek | Bu skill, etkileşimli kip |
| Belgesel videoda mekanizma planı | Kesit sahnesini burada kur, ekran kaydını ya da kareleri kurguya al; anlatım ve ritim `yonetmen` + `dopamin` |
| 30–60 sn kaynaklı "neden X?" videosu | `vox-explainer` |
| Tek nesne filmi, ürün | `nesne-filmi` |
| Sayı tablosu, grafik | `veri-analizi` |

En yakın örnekten başla: motor ve akışkan `turbofan-studio`, ince mekanik `watch-everyday` ya da `lock`, ses `sound`.

## Sınırlar

- Kaynak önce: her sayı ve iddia için birincil kaynak; projenin `kaynaklar.md` kuralı deponun Evidence düzeninin yanında geçerli kalır.
  Modelin neyi basitleştirdiği söylenir; canlandırma gerçek görüntü diye sunulmaz.
- `publish.mjs` (ortak galeriye gönderme) yalnız kullanıcının açık isteğiyle. Deponun "iki kör denetçi" adımı alt ajan açar: önce kullanıcıya sor.
- Görünüş projenin stiline uydurulur; deponun kil rengi + tek vurgu görünüşü her videoda aynen kullanılırsa şablon gibi durur.
- **Durum (26.12.2026):** kuruldu (paketler 101 MB), dişli ve jet motoru örnekleri derlendi, karelerine bakıldı. Dişli örneği Türkçe içerikle
  derlenip `check-studio.mjs --fast --gpu` denetiminden geçti. Kaynağın jet motoru örneği aynı denetimde kaldı (`fanPushPct … received null`); sayfa ve
  çizim açılıyor. Sıfırdan ders, ses ve video kaydı denenmedi.

## Türkçe içerikte bilinen kusurlar

- Düğmeler sabit İngilizce: Play, Tune, Challenge, Compare, "Now you try". Sayfayı izleyiciye vereceksen bunu kullanıcıya söyle; videoda arayüzü kadraja alma.
- Süslü başlık yazı tipinde **ş** yok (başka tipten düşüyor); büyük harfe çevrilen etiketlerde "Giriş" → "GIRIŞ" oluyor. Başlığı ve etiketleri kurguda kendi yazımızla koy.
- Hazır görünümlerde birim sözleşmesi kilitli: `rpm` yerine `dev/dk` yazınca `INVALID_VISUAL` verir. Etiketi çevir, birimi bırak.
