---
name: anlatim-atolyesi
description: "Hikâye, kanca, metin ve kanal işlerinin yabancı ustalardan alınmış 33 rehberlik arşivi ve yönlendiricisi — hikâye yapısı, 100 kanca kalıbı, yapay zekâ kokusu temizleme, sadeleştirme, ses kimliği (voice DNA), içerik sütunları ve fikir takip tablosu, YouTube fikir/kapak/kanal denetimi/bitiş ekranı/yorum madenciliği, Instagram reel/carousel/story/haftalık plan, reklam ve sayfa metni, izleyici psikolojisi. \"Metin yapay duruyor\", \"yapay zekâ yazmış gibi\", \"sadeleştir\", \"kanca kalıbı\", \"carousel\", \"story\", \"video fikri\", \"fikir kalmadı\", \"fikri puanla\", \"kanal denetimi\", \"bitiş ekranı\", \"izleyici araştırması\", \"satış metni\", \"ses kimliği çıkar\" dendiğinde kullan. Video anlatım sınavı ve film senaryosu ayrı skill'lerdedir."
---

# Anlatım atölyesi

Rehberler olduğu gibi (İngilizce) `rehberler/` altındadır. **İşe uyan 1–2 dosyayı oku, hepsini değil.** Her birini ayrı skill yapmak
her oturumun skill listesini şişirirdi.

## Kim kazanır
1. Projenin `CLAUDE.md`'si ve kural kitabı (varsa kural defteri ve kanal kuralları).
2. Kitin Türkçe skill'leri ve alt ajanı: `dopamin` (anlatım), `senarist` alt ajanı (metin), `yt-*` (paket, tutma, Shorts), `ig-profile` · `ig-audit` · `ig-caption`.
3. Buradaki rehberler: fikir, ikinci bakış ve kitte karşılığı olmayan işler.

Rehberdeki şunlar **uygulanmaz**: "yoruma X yaz" tuzağı (yorum tetikli çağrı ve otomatik DM kuralı `kisa-video` skill'inde) · "kimse bunu konuşmuyor", "çoğu kişi bilmiyor" kalıpları · yaşanmamış kişisel deneyim
("bunu işimde denedim") · kaynaksız sayı · her videoya aynı iskelet · İngilizce klişeyi kelimesi kelimesine çevirme.
Rehber `.agents/youtube-context.md`, `voice.md` ya da `product-marketing.md` isterse projenin `CLAUDE.md`'si ve kanal kural kitabı onun yerine geçer; yeni dosya açılmaz.
**Ev dizinine ve `.agents/` altına yazılmaz:** rehber `~/.claude/...` (ör. `~/.claude/instagram/{voice,swipe,log,plan}.md`, `~/.claude/skills/voice-dna/SKILL.md`) ya da `.agents/...` altına dosya ya da skill yazdırırsa oraya yazılmaz; kayıt projede, kullanıcının gösterdiği yere yazılır. Betiğin `--out` yolu da projeden verilir.
Rehberlerdeki `/ig-reel`, `/ig-human`, `/ig-viral`, `/ig-plan` gibi çağrılar skill değildir: `rehberler/instagram/` altında aynı addaki klasörün `REHBER.md` dosyası okunur. `ig-comment` ve `ig-dm` kitte yoktur; onlara gönderme yok sayılır.
`ig-viral` rehberindeki `python3 -m yt_dlp` adımı yalnız yt-dlp kuruluysa çalışır; kurulu değilse kurulmaz, kullanıcıya söylenir.
Betikler (`hookscore.py`, `beats.py`, `detect.py`, `humanize.py`) İngilizceye göre yazılmıştır; Türkçe metinde puanı kanıt sayılmaz.

## Hangi rehber
| İş | Oku |
|---|---|
| Türkçe metin yapay, çeviri gibi, boş duruyor | [`references/turkce-yapay-izler.md`](references/turkce-yapay-izler.md) (önce bu) → `rehberler/icerik/anti-ai-writing.md` |
| Hikâye düz akıyor; "ama / bu yüzden", ritim, bakış açısı, son cümle | `rehberler/icerik/storytelling.md` + `dopamin` |
| Kanca adayı | `rehberler/icerik/viral-hooks.md` (teşhis) · `rehberler/icerik/100-kanca.md` (kalıp; yalnız mekanizması alınır) |
| Anlatım zor, terimli | `rehberler/icerik/dumbify.md` |
| Kanalın ya da kişinin ses kimliğini çıkarmak | `rehberler/icerik/voice-dna.md` |
| Fikir hattı: içerik sütunları, sütun × biçim matrisi, haftalık maden, üç kanca sınaması, fikir takip tablosu | [`references/fikir-hatti.md`](references/fikir-hatti.md) · tabloyu `python3 betik/fikir.py` denetler |
| Fikir üretme ve puanlama · kanal konumu · takvim | `rehberler/youtube/idea-generation.md` · `channel-strategy.md` · `content-calendar.md` |
| Kanal sağlığı · tek video neden tuttu/tutmadı | `rehberler/youtube/channel-audit.md` · `video-analysis.md` (veri `yt-retention`) |
| İzleyiciyi tanımak, yorumlardan konu çıkarmak | `rehberler/youtube/audience-research.md` · `rehberler/metin/customer-research/REHBER.md` (kişi adı kaydedilmez) |
| Senaryo iskeleti · ilk 30 sn · tutma kurgusu | `rehberler/youtube/script-structure.md` · `hook-writing.md` · `retention-editing.md` |
| Kapak · başlık · açıklama · bitiş ekranı | `rehberler/youtube/thumbnail-design.md` · `title-craft.md` · `description-seo.md` · `end-screen-cta.md` |
| İş birliği | `rehberler/youtube/collab-outreach.md` (gönderim kullanıcı onayıyla) |
| Reel · carousel · story · haftalık plan | `rehberler/instagram/ig-{reel,carousel,story,plan}/REHBER.md` |
| Uzun videoyu gönderilere bölmek · nişte tutan reel'leri bulmak | `rehberler/instagram/ig-{repurpose,viral}/REHBER.md` |
| Yorum yanıtı taslağı | `rehberler/instagram/ig-reply/REHBER.md` (gönderim kullanıcı onayıyla) |
| Satış sayfası, reklam, ürün metni · var olan metni düzeltmek | `rehberler/metin/copywriting/REHBER.md` · `copy-editing/REHBER.md` |
| İnsan neden tıklar, neden güvenir | `rehberler/metin/marketing-psychology/REHBER.md` |

## Bitti ölçütü
Metin işinde: değişen her cümlenin eski hâli, kusurun adı ve yeni hâli yazılı; olgular ve sayılar değişmemiş; kullanıcının beğendiği cümlelere dokunulmamış.
Kaynak ve lisans: `ajan-kiti/KAYNAKLAR.md`.
