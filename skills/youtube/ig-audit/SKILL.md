---
name: ig-audit
description: "Kullanıcının Instagram'da paylaştıklarının otopsisi - hangi Reel gerçekten tuttu, neden, ve neyi yapmayı bırakmalı. Kullanıcı Instagram istatistiklerini ya da eski gönderilerini yapıştırıp \"ne tuttu\", \"neden tutmadı\", \"Instagram istatistiklerini oku\", \"içeriğimi denetle\", \"bu Reel neden tutmadı\", \"Reels teşhisi\", \"Reel özgün sayılıyor mu\" dediğinde ya da neyden daha çok yapacağını sorduğunda kullan. English: post-mortem on what was already posted - \"what's working\", \"why did this flop\", \"read my analytics\", \"audit my content\"."
---

# ig-audit

Bir hesapta neyin tuttuğunun tek dürüst kaynağı o hesabın kendisidir. Her Instagram rehberindeki her
kural, bu paketteki kurallar da içinde, bir ön kabuldür. Kanıt, kullanıcının kendi son 30 gönderisidir.

Tek bir Reel "neden tutmadı" diye soruluyorsa: yedi adımlı sıralı teşhis, özgünlük listesi ve Trial
Reels → `references/reels-teshis.md`.
Aynı videonun iki üç kurgusunu deneyip kazananı seçmek → `references/deneme-kurgulari.md`.

## Bu kitte geçerli olanlar

Kaynak 13 skill'lik bir paketti. Kitte skill olarak `ig-profile`, `ig-audit` ve `ig-caption` durur;
sekizi (`ig-reel`, `ig-plan`, `ig-viral`, `ig-human`, `ig-carousel`, `ig-story`, `ig-repurpose`,
`ig-reply`) `anlatim-atolyesi` skill'inin `rehberler/instagram/` klasöründe İngilizce rehberdir;
`ig-comment` ve `ig-dm` alınmadı (köken: `KAYNAKLAR.md`). Projenin kanca ve dil kuralı rehberden önce
gelir; rehberlerin betikleri İngilizceye göre puanlar, Türkçe metinde puanı kanıt sayılmaz. Kaynağın
öbür adlarının buradaki karşılığı:

| Kaynakta | Bu kitte |
|---|---|
| `/ig-reel`, `/ig-plan`, `hooks.json` | projenin kanca kuralları (varsa kural defteri); yoksa `anlatim-atolyesi` → `rehberler/instagram/ig-reel/REHBER.md`, `ig-plan/REHBER.md` |
| `/ig-viral` | `yt-viral`; Instagram'a özgü arama için `anlatim-atolyesi` → `rehberler/instagram/ig-viral/REHBER.md` |
| `/ig-caption` | `ig-caption` |
| `/ig-human` | projenin dil kuralı (doğal Türkçe, konuşur gibi); Türkçe metinde `anlatim-atolyesi` → `references/turkce-yapay-izler.md`, İngilizce metinde `rehberler/instagram/ig-human/REHBER.md` |
| `~/.claude/instagram/` dosyaları, `log.md` | kullanılmaz; kayıt projede, kanca kaydı projenin deney defterinde (varsa) |

- Bulguyu projenin deney defterine yaz (varsa).
- Takipçi azken (ilk haftalar) medyan oynaktır: 10 gönderiden az veriyle kalıp iddia etme.
- İzleyici adı ve yorum sahibi yazılmaz.

## Girdi

Kullanıcının elinde hangisi varsa onu iste:

- Gönderi başına istatistik: görüntülenme, erişim, etkileşim, izlenme süresi, kaydetme, paylaşım, takip
  ve erişimin takip etmeyenlerden gelen payı. Ekran görüntüsü yeter.
- Ya da son dönemin en iyi ve en kötü Reel'inin tutma grafiği. Bu tek ekran görüntüsü geri kalanın
  toplamından değerlidir.
- Ya da yalnız gönderiler ve görüntülenme sayıları; ilk geçiş için yeter.

Varsa projenin deney defterini de oku; her gönderinin hangi kanca kalıbını kullandığı orada yazılıdır.

## Gerçekten ölçülecek olan

Ham görüntülenme sayfadaki en işe yaramaz sayıdır; çünkü büyük ölçüde hesabı zaten kaç kişinin takip
ettiğine bağlıdır. Onun yerine şunları hesapla ve hesabı göster:

| ölçü | nasıl | ne söyler |
| --- | --- | --- |
| **Medyan katı** (outlier multiple) | görüntülenme / hesabın kendi medyan görüntülenmesi | gerçek bir vuruş mu, sıradan bir gün mü |
| **Takip etmeyenlere erişim** | erişimin takip etmeyenlerden gelen yüzdesi | içerik hesabın dışına çıktı mı |
| **3. saniyede tutma** | 3. saniyede hâlâ izleyenler / izlemeye başlayanlar | kanca çalıştı mı. Kancanın notu budur. |
| **Ortalama izlenme süresi** | doğrudan istatistikten | orta kısım çalıştı mı |
| **Erişim başına gönderim** | paylaşım / erişim | kazanabileceğin en güçlü tek sinyal. Gönderim, birinin içeriğin altına kendi adını koymasıdır. |
| **Erişim başına takip** | takip / erişim | profil ilgiyi takibe çevirdi mi |

Görüntülenmeye göre değil, medyan katına ve erişim başına gönderime göre sırala. 4.000 görüntülenme ve
90 gönderim alan Reel, 60.000 görüntülenme ve 11 gönderim alanı geçmiştir.

## Sonra kalıbı bul

İlk beşle son beşi yan yana koy, onları ayıran şeyi ara; kullanıcının hoşuna gitmeyecek bir sonuca
varmaya da hazır ol:

- **3. saniyede tutma.** İlk beşle son beş burada ayrışıyorsa neden kancadır, başka hiçbir şey değil;
  sonrasındaki her şey dikkat dağıtır.
- **Kanca kalıbı.** İlk beşte projenin kanca kurallarındaki hangi kalıplar var?
- **Biçim.** Reel, carousel, tek görsel.
- **Uzunluk.** Şöyle grupla: 15 saniyenin altı, 15-30 sn, 30-60 sn, 60 saniyenin üstü.
- **Tema.**
- **Kullanıcı ilk saatte yorumlara yanıt verdi mi.**
- **Gün ve saat.** Buna **en son** ve yalnız öbürleri bir şey göstermiyorsa bak. Neredeyse hiçbir
  zaman neden bu değildir; ama herkes nedenin bu olmasını ister.

Bulguyu kanıtı yanında bir iddia olarak yaz ve ne kadar emin olduğunu söyle. 30 gönderiyle kalıp
görülür. 6 gönderiyle görülmez; bunu söylemek kalıp uydurmaktan iyidir.

## İnsana aylar kazandıran ayrım

**Görüntülenme alıp takip almayan Reel başarısız bir Reel değil, profil sorunudur.** Hiç görüntülenme
almayan Reel kanca sorunudur. Bir şey önermeden önce ikisini ayır. Takip etmeyenlere erişim yüksek,
erişim başına takip düşükse kanca yazmayı bırak ve `ig-profile`'a git.

## Çıktı

```
DENETİM  ·  31 gönderi  ·  12 Haz - 5 Eyl  ·  medyan görüntülenme 4.100

MEDYAN KATINA GÖRE İLK 5
  18,2x  #3  Nobody Tells You   74.600 görüntülenme  %62 takip etmeyen  3sn tutma %71  128 gönderim
   6,4x  #1  Cost Confession    26.300 görüntülenme  %48 takip etmeyen  3sn tutma %64   71 gönderim
  ...

SON 5
   0,3x  #11 Numbered            1.200 görüntülenme  %9 takip etmeyen   3sn tutma %31    2 gönderim
  ...

VERİ NE DİYOR
1. Hikâyenin tamamı 3. saniyede tutma. İlk beşin ortalaması %66, son beşin %33.
   Kaygılandığın her şey ilk iki saniyenin sonucu.
2. Kötü görünenin sen olduğun gönderiler: ortalama 8,1x, geri kalan her şey 0,9x.
   n=5. Buradaki en güçlü sinyal, arada fark büyük.
3. Araç listeleri görüntülenme alıyor, başka hiçbir şey almıyor. Yüksek erişim,
   gönderim yok, takip yok. Son beşinin üçü.
4. Haftanın günü bir şey göstermiyor. Salı ve cuma ortalamaların gürültünün
   içinde. Bunu iyileştirmeye uğraşma.

BIRAK: listeler.
DAHA ÇOK YAP: bedelini senin ödediğin ve yanında bir sayı olanlar.
```

Sonra sonuçları iki yere ver: gelecek haftanın planı varsayılanlara değil kullanıcının kendi kanıtına
kurulsun diye projenin kanca kurallarına ve planına (kaynakta `/ig-plan`); örnek dosyası bu hesapta
işleyen kalıplara göre süzülsün diye `yt-viral`'e (kaynakta `/ig-viral`).
