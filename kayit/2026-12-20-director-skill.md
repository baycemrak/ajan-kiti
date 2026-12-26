# 2026-12-20 — "director" skill'i (kullanıcının indirdiği klasör, `~/Downloads/director`)

Tek fikirden 6–15 sn'lik, sesli, kodla kısa film yapan araç (three.js + canvas + kendi ses üreteci). 12 dosya; kaynağı ve lisansı yazmıyor
(yalnız içindeki three.js r170 MIT). Betik okundu: yerel Chrome ve ffmpeg çalıştırır, internete çıkmaz, film klasörü dışına yazmaz.
`film.js`'i Node yetkisiyle çalıştırır: yabancı birinin `film.js`'i denetlenmeden çalıştırılmaz. Örnek film `check`'ten geçti (20.12); panosunda balinanın kuyruğunda ek yeri görünüyor, yani kontrol güzelliği görmüyor.

| Ne | Karar | Nerede |
| --- | --- | --- |
| Aracın kendisi | yerelde durur, kite kopyalanmadı (lisans yok, kit herkese açık) | `~/.config/ajan-kiti/dis-depolar/director/` (git dışı); SKILL.md araç tablosunda |
| Dört iz tablosu (hareket, ışık, kamera, ses) + göz nerede | alındı | `defter-sablonu.md` |
| Hareket sayıları: geri çekilme, kademeli başlangıç, süre, gecikip savrulan parça | alındı | `oyunculuk.md`; kodu projenin 2B motorunda yeniden yazıldı (`hareket.py`, kit dışı) |
| Tek parlak nokta, ışığın göze önce gitmesi; kameranın eylemden sonra gelmesi | alındı | `goruntu-dili.md` |
| Sesin vuruş noktası, ses sayısı, doruk öncesi susma | alındı | `montaj-ses.md`, `ses-yonetmeni` |
| "En ucuz üç şey", yazıyı kapat sınaması | alındı | `denetim.md`, `kurgucu` |
| Çizelge denetimi ve tek karelik parlama | uyarlandı | `hareket.denetle`, motorun `denetle` komutunda `NOT ÇAKMA` |
| "Odak en parlak yer olmalı" otomatik denetimi | alınmadı | Düz renkli çizgi filmde yanlış alarm verir; kural olarak yazıldı. |
| Bulanıklık, parlama, gren | alınmadı | Çizgi film kanalında kullanıcı reddetti (18.12). |
| Soru sormadan bitirip teslim etme | alınmadı | Bizde pilot ve kullanıcı onayı var. |

Etkisi ekranda denenmedi: `hareket.py` henüz bir filmde kullanılmadı.
