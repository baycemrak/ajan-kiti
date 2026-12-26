# 2026-12-20 — "AI Animation Studio Pack" (Google Drive, kullanıcı paylaştı)

Zip indirildi (66.179 bayt, SHA-256 `53ea1569…fd0da`): 17 md, çalıştırılabilir dosya, sembolik bağ ya da gizli karakter yok. 16'sı Drive'daki md'lerle birebir aynı;
17.'si (kurulum anlatımı) klasörde Google Doc olarak duruyor. START-HERE'da geçen `board-template` klasörü zip'te yok. Dosyalarda lisans yazmıyor.
Ham kopya yalnız yerelde, git dışı: `~/.config/ajan-kiti/dis-depolar/ai-animation-studio-pack/`.
Paket, Claude Projects + Midjourney / GPT Image / Seedance için 8 rollük bir istem ekibi.

| Ne | Karar | Neden |
| --- | --- | --- |
| Varlık listesi, her hâl ayrı varlık, çizim kabul listesi ("güzelleşme", yan hasar) | **alındı** → `yonetmen/references/uretken-cizim-video.md` §1–2 | Bizde yoktu; kendi karakter paketimizdeki kusurlarla örtüşüyor. |
| Tek değişiklik + koru listesi, referansa tek görev | **alındı** §2 | İlkini zaten yapıyorduk, yazılı değildi. |
| Prova mı doğrudan üretim mi kuralı; video istemi; teşhis tablosu | **alındı** §3–4 | Dağınıktı, bir kısmı yoktu. |
| Çekim kaydı, yeniden isteme notu, iki deneme planı | **alındı** §5 | Yoktu. |
| Senaryoda çizim maliyeti sayımı; tehdit tepkiden önce görünür | **alındı** (birer satır) | Yoktu. |
| 8 ayrı ajan | **birleştirildi** (kullanıcı, 20.12: "hangisi daha iyiyse birleştir, mega ajanlar") | Creative Director → `yonetmen` · Storyboard + Previz → `goruntu-yonetmeni` · Asset Manager + görünüş arama → `sanat-yonetmeni` · yeni: `yapim-amiri`, `istem-yazari`, `kurgucu`. |
| "Studio room", ortak pano (`00_board`, inbox) | **uyarlandı** → `yapim-hatti.md`, `pano.py`, `test_pano.py` | Pano `durum.md`, defter ve plan listesinin yerine geçmez; yanında `pano/` klasörüdür. Mesaj yazımı kilitli, eşzamanlı oturumlar ezmez. |
| Öykü, oyunculuk, mizansen, kurgu ayrıntıları | **alındı** (bizde olmayanlar) → `senaryo`, `oyunculuk`, `mizansen-sureklilik`, `montaj-ses`, `goruntu-dili`, `uretken-cizim-video` | Kalanı bizde daha ayrıntılıydı. |
| Deneme sınırı 10–20 | alınmadı | Bizde 3 üretim / 2 tur. |
| Midjourney sözlüğü, hareket ve etki dilleri, hazır karakterler, GPT Image/MJ istem biçimi | **uyarıyla alındı** → `uslup-sozlugu.md` | Adlar yalnız iç konuşma için; isteme tarif girer. Karakterler yazarına ait, olduğu gibi yayına girmez. `sref` bağlantıları alınmadı. |
| (bizim eklememiz) | `yaratici-yontem.md` | Doğru/ters/uzak üç yön, imza anı, çıkarma. Paketten değil. |
| Seedance reklam çözümlemeleri (plan plan) | alınmadı | İşimiz değil; ham kopyada duruyor. |
| Model sınırları tablosu (25.11.2026) | alınmadı | Çabuk eskir; üretim ekranından okunur. |

**Deneme (20.12):** bir komedi filminin kapı sahnesi, yalnız kâğıt üstünde, `oyunculuk-yonetmeni` ve `goruntu-yonetmeni` ile. İkisi rol metinlerinde toplam sekiz kadar belirsizlik buldu, kitte olanlar düzeltildi;
`perde2.py`'de iki hatası kodda doğrulandı (tepki söz bitmeden başlıyor; tek göz seğirmesi iki gözü oynatıyor). Öbür roller denenmedi. Yeni yöntemle henüz çizim ya da klip üretilmedi; ekrandaki etkisi bilinmiyor.
