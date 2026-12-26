# Doğa kısa filmi — kamerasız, video modelsiz, yalnız Blender betiği

Kaynak fikir: godofprompt Instagram gönderisi (2026-11-22, "sincabın gözünden orman", 7 istem). Metin bizim; istemler kopyalanmadı.
Bir hayvanın gözünden 15–30 sn'lik doğa filmi: sahne, hareket, kamera, render tamamen `bpy` betiğiyle; ses ayrı.

## Akış (her adım ayrı tur, her turda tek değişiklik, betiğin tamamı yeniden verilir)
1. **Dünya.** Tek Python betiği sahneyi sıfırdan kurar: ağaçlar (gövde + kabuk dokusu), yerde yapraklar (parçacık/geometry nodes),
   alçak güneş + hafif sis (volume). Kamera hayvanın göz hizasında (yerden ~10 cm), geniş/fisheye lens. Önce **tek test karesi** render et, bak.
2. **Hareket.** Kamera hayvanın kendisi: süre ve fps baştan (ör. 20 sn, 24 fps); yol eğrisi üzerinde koşu, kütüğe sıçrama, gövdeye sarmal
   tırmanış, tepeden bakış. Küçük baş sallantısı (gürültü değiştiricisi), hareket bulanıklığı, lensin önünden geçen yaprak. Önceki her şey aynı kalır.
3. **Kanca planı.** İlk 1–2 sn kaydırmayı durdurur: gözün aşırı yakın planı (tüy parçacıkları), göz açılır → koşuya kesme. Kapanışta üst/alt siyah
   bantlar göz kapağı gibi kapanır. (Kanca için `camera-cinematography`.)
4. **Ses.** Numpy ile sentez yerine: kare zamanlarından olay listesi çıkar (adım, yaprak hışırtısı, gövdede tırnak, sıçramada kalp atışı, uzak kuş,
   rüzgâr) → `earshot` (kodlanmış foley + ortam) ya da `real-sound` (Freesound CC0 gerçek kayıt); senkronu `sfxwright avsync` ile ölç. Ajan duyamaz.
5. **Render.** İki kip: önizleme 540p Eevee, son 1080p Cycles (düşük örnek + denoise). Kareler PNG (`-o //kare_####`), böylece durdurup devam
   edilir; sonra ffmpeg ile MP4 + ses. İlk önce 1 sn'lik parça ile süreyi ölç, tüm film süresini ölçüme göre söyle (tahmin "tahmin" diye).
6. **Seri.** Bir film gönderidir, seri kanaldır: "bir günü bir hayvanın gözünden" (gece baykuş, karda tilki…) — her biri başlık, kapak fikri,
   ilk 3 sn; uzun filmden 3 Shorts (`yt-package`, `yt-shorts`).

## Sınırlar
- Projenin stil belgesi fotogerçekçi parlak 3B'yi yasaklıyorsa bu tarif ancak stil oraya uyarsa ya da ayrı bir kanalda kullanılır.
- Hayvan davranışı iddiası (ör. "sincap günde X km koşar") anlatıma girerse `kaynaklar.md`'de kaynaklı olur.
- Bilgisayar üretimi görüntü: köşe etiketi ve YouTube beyanı projenin kuralına göre. Gelir tahmini ("milyon izlenme başına $X") kaynaksız yazılmaz.
