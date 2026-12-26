# Yönetmen ekibi (Referans)

Çok sahneli ya da görüntüsü zayıf bulunan işte yönetmen departmanlara böler. **Altı kısa sahneye kadar iş tek elde yapılır;**
ekip ancak sahne sayısı ya da kusur türü (güldürmeyen ya da merak ettirmeyen metin, düz kadraj, okunmayan oyun, dağınık renk, zayıf ses) bunu gerektirince kurulur.

## Roller: herkes yalnız kendi alanını yazar

| Rol (Claude alt ajanı) | Yazdığı alan | Ne zaman uyanır | Geri verdiği |
|---|---|---|---|
| **Yönetmen** (ana oturum; son söz) | fikir, imza anı, vuruş, niyet kartı, onay | her sahne | karar + dokunulmayacaklar listesi |
| **Yapımcı** (`yapimci`) | yeşil ışık kararı, paket vaadi, yayına değer mi | fikir seçimi; bitmiş iş | puan tablosu + tek karar |
| **Yapım amiri** (`yapim-amiri`) | hat planı, plan tablosu, yol değişikliği ([`yapim-hatti.md`](yapim-hatti.md)) | yeni film; takılan plan; "nerede kaldık" | hat planı + sıradaki rolün görevi |
| **Senarist** (`senarist`) | plan listesinden önce: öncül, vuruş kartları, sahne metni, replik, tirat ([`senaryo.md`](senaryo.md)) | yeni film, bölüm ya da dizi; metin güldürmüyor ya da merak ettirmiyorsa | kart + metin + öz-denetim tablosu; kullanıcının okuyacağı tek karar |
| **Olgu denetçisi** (`olgu-denetcisi`) | iddia tablosu, `kaynaklar.md` | gerçek olaya dayanan her metin, seslendirmeden önce | uygun / düzeltmeyle / dur |
| **Görüntü yönetmeni** (`goruntu-yonetmeni`) | storyboard ve kamera: plan bölme, yer, yükseklik, objektif, katman, hareket; zor planın kaba provası | her sahne; kilit planda üç aday | plan satırları + adaylar ve gerekçe |
| **Sanat yönetmeni** (`sanat-yonetmeni`) | görünüş, mekân, karakter tasarımı, renk, ışık; varlık listesi ve kabulü | yeni görünüş, mekân, karakter ya da ışık; gelen her çizim | eskiz, renk anahtarı, ışık şeması, kabul kararı |
| **Oyunculuk yönetmeni** (`oyunculuk-yonetmeni`) | poz çizelgesi, bakış, zamanlama, tepki | her sahne | kilit pozlar + sessiz okunurluk notu |
| **İstem yazarı** (`istem-yazari`) | görsel ve video istemi, bozuk sonucun teşhisi ([`uretken-cizim-video.md`](uretken-cizim-video.md)) | bir model çizim ya da klip üretecekse | istem + referans görevleri + bakılacaklar |
| **Canlandırıcı** (`canlandirici`) | projenin motorunda sahne kodu | plan, stil karesi ve ses onaylanınca | sahne + şerit + ölçüm |
| **Kurgucu** (`kurgucu`) | çekim seçimi, kesme listesi, yeniden çekim notu | ilk çekimler gelince | kesme listesi + çekim kaydı |
| **Ses yönetmeni** (`ses-yonetmeni`) | ses fikri, sessizlik, müzik, efekt, miks | film başı ve ses değişimi | tempo ızgarası, efekt listesi, ölçüm |
| **İzleyici** (`izleyici`) | hiçbir şey yazmaz; kör sınar | metin, kaba kurgu, başlık ve kapak | ilgi puanları, sıkıldığı ve şaşırdığı yer |
| **Savcı** (`yonetmen` alt ajanı, denetim görevi) | hiçbir şey yazmaz | pilot ve teslim | kare numaralı sorun → ölçülebilir düzeltme |

Kilit anlarda herkes [`yaratici-yontem.md`](yaratici-yontem.md) ile çalışır; görünüş ve hareket dili için [`uslup-sozlugu.md`](uslup-sozlugu.md).
Uzun işte roller [`yapim-hatti.md`](yapim-hatti.md) §5'teki panodan haberleşir.

Codex ve Antigravity'de alt ajan yoksa aynı roller sırayla, her biri kendi referans dosyası okunarak oynanır.

## Derinlik önce
"Sinematik" isteğinin karşılığı önce **kamera ve sahnelemedir**: kameranın yeri ve yüksekliği, objektif, ön plan / özne / fon
katmanları, öznenin fondan ayrılması, kameranın gerekçeli hareketi. Gölge ve ışık efekti bunun bir parçasıdır; gölgesiz sahne de
sinematik olabilir. Görüntü yönetmeni işe [`goruntu-dili.md`](goruntu-dili.md) ile başlar ve her planda şu dördünü yazar:
1. Kamera nerede, hangi yükseklikte, neye bakıyor; bu seçim sahnedeki güç dengesi hakkında ne söylüyor.
2. Objektif (geniş: mekân ve yalnızlık · normal: tanıklık · dar: yüz ve baskı).
3. En az üç derinlik katmanı ve hangisinin karanlık, hangisinin aydınlık kaldığı.
4. Kamera hareketi varsa nedeni (yaklaşma: fark ediş · yana kayma: gizlenen şeyin açılması · sabit: bekleyiş).

## Brief: alt ajana giden paket
Sohbet geçmişi gitmez. Giden: sahnenin plan listesi satırları · niyet kartı (seyirci bu sahnede ne hissedecek, tek cümle) ·
kilitli stil referansı · varsa son pano (en çok bir tane) · dokunulmayacaklar · geri istenen çıktı ve biçimi.
Senariste giden: görev cümlesi ve modu (öncül / bölüm / sezon / doktor) · dizi incili, sezon planı ve karakter dosyasının yolu ·
projenin komedi kuralının ve varsa ölçü metninin (kullanıcının güldüğü örnek) yolu · kilitli (kullanıcının güldüğü ya da onayladığı) satırlar · süre ve biçim · yazacağı klasör.

## Amaç: işin sonunda herkesin göstereceği tek kanıt
Her rol projenin kanal amacını ve kural kitabını (`CLAUDE.md` gösterir) işten önce okur, raporunu şu satırla bitirir:
`Amaç: <zaman ya da dosya> — <seyircinin göreceği, duyacağı şey>`. Boş kalıyorsa iş geri döner; sıfat yazmak boş bırakmaktır.

| Rol | Satırın cevapladığı soru |
|---|---|
| Senarist | Seyirci hangi cümleyi ya da anı akşam birine anlatacak? Sonunu neden tahmin edemez? |
| Görüntü yönetmeni | Hangi kadraj sözsüz anlatıyor ve düz karşıdan çekilse ne kaybolurdu? |
| Sanat yönetmeni | Hangi kare durdurulup bakılır; hangi ayrıntı onu yalnız bu filme ait yapıyor? |
| Oyunculuk yönetmeni | Hangi poz ya da tepki, sesi ve yazısı kapalıyken güldürüyor ya da dokunuyor? |
| Ses yönetmeni | Hangi sessizlik ya da ses, bir görüntüyü olduğundan büyük yapıyor? |
| Kurgucu | Seyirci nerede sıkılıp çıkardı ve orada ne değişti? |
| İstem yazarı | İstemdeki hangi karar (yer, katman, ışık, eylem) sonucu sıradan görselden ayırıyor? |
| Yapımcı | Bunu konuyu bilmeyen biri neden tıklar ve neden yalnız bizde bulur? |
| Olgu denetçisi | Hangi cümle yanlış çıksaydı kanal güven kaybederdi ve onu hangi belge tutuyor? |
| Canlandırıcı | Hangi hareketin ağırlığı ve nedeni sessiz karede görülüyor? |
| Yapım amiri | Emeğin en çoğu hangi 10 saniyede ve neden orası? |

## Kurallar
- **İzleyici kördür:** ona plan, önceki puan ve gerekçe gitmez; yalnız sınanacak dosya, canlandıracağı kişi ve mod gider. En az iki farklı kişi, her biri ayrı çağrıda; uzun metin bölüm bölüm dosyalanır. Puanı kanalın tutan bir videosunun aynı testteki puanıyla kıyasla.
- **Olağan sıra:** yapımcı → senarist → olgu denetçisi (gerçek olayda) → izleyici → kullanıcı → görüntü, sanat, oyun, ses → canlandırıcı → kurgucu → izleyici → savcı → kullanıcı. Küçük işte yalnız gereken durak çalışır.
- Roller birbirinin alanına yazmaz ama itiraz eder: gerekçeli tek not, sahibi düzeltir, anlaşamazlarsa yönetmen karar verir.
- Yapan onaylamaz: üreten rol kendi işini geçiremez; onay yönetmenin, kusur avı savcının.
- Metin önce gelir: senaristin metnini kullanıcı okuyup onaylamadan öbür departmanlar o sahnede çalışmaz; komedide ölçü kullanıcının gülmesidir.
- Aynı anda en çok 3 alt ajan. Varsayılan 1 eleştiri turu, en çok 2; sonra kullanıcıya gösterilir (proje metin aşamasında fazlasını istiyorsa o sayı).
- İki aday + yönetmen hükmü yalnız kilit planlarda (çağrıyı ikiye katlar).
- Temel bozukluk (eksen, sıçrama, okunmayan poz) sormadan düzeltilir; zevk kararı kullanıcıya gider.
- Teslimden önce sessiz yeniden anlatma: taze bir ajan yalnız sessiz panoya bakıp filmi tek cümleyle anlatır; anlatı tutmuyorsa film bitmemiştir.
- Projenin kendi motoru varsa alanların kodda nereye yazıldığı o motorun kılavuzundadır; plan listesi oradaki denetim komutundan geçmeden çizime başlanmaz.

Ekibin tek ele göre token ve süre farkı ölçülmedi (18.12.2026). İlk gerçek filmde aynı sahne iki yolla yapılıp sonuç buraya yazılır.
