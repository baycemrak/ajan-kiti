# Zamanlayıcılar

Aşağıdaki davranışlar 26.12.2026'da kaynağından okundu; her bölümün sonunda kaynak yazılı.
"doğrulanmadı" yazan satır belgeden teyit edilmedi: kullanmadan önce kendi sürümünde dene.
Araç sürümü değiştiyse belgeyi yeniden aç (`kaynaga-dayan`).

## Hangisi

| Zamanlayıcı | Makine kapalı/uykudayken kaçan çalışma | Saat dilimi | Üst üste binme |
| --- | --- | --- | --- |
| cron | Atlanır, telafi yok | Makinenin yerel saati | Engellemez; kilit senin işin |
| launchd `StartCalendarInterval` | Uyanınca çalışır; birden çok kaçan çalışma **tek** çalışmada birleşir | Makinenin yerel saati | Aynı iş çalışırken yeniden başlatmaz (`StartInterval` için belgeli; takvim için doğrulanmadı) |
| systemd timer | `Persistent=true` ise açılışta telafi eder; yoksa atlanır | `OnCalendar=` duvar saati (dilim ayrıntısı doğrulanmadı) | Birim etkinse yeniden başlatılmaz |
| GitHub Actions `schedule` | Yoğunlukta gecikir, çok yoğunsa **düşürülür** | UTC; `timezone:` ile IANA dilimi | `concurrency` yoksa engellemez |
| Claude Code bulut görevi | Makineden bağımsız | Hazır seçenekte yerel; çıplak cron ifadesinde UTC | — |
| Claude Code Desktop görevi | Uygulama açılınca/uyanınca son 7 günün kaçanları için **tek** telafi çalışması | Yerel | Önceki sürüyorsa atlar (geçmişte görünür) |
| Claude Code `/loop` | Telafi yok; oturum kapanınca durur | Makinenin yerel saati | — |

Kural: kaçan çalışma her zamanlayıcıda olur. İş "son başarılıdan beri"yi işleyecek biçimde yazılır;
zamanlayıcının telafisine güvenilmez.

## cron

```
PATH=/usr/local/bin:/usr/bin:/bin
MAILTO=""
5 7 * * *  /Users/KULLANICI/otomasyon/calistir.sh -- /Users/KULLANICI/otomasyon/is.sh
```

- Komut `/bin/sh` ile çalışır, etkileşimli kabuğun PATH'i ve profili yüklenmez: her komut mutlak yolla
  yazılır ya da crontab'ın başında `PATH=` tanımlanır.
- Komuttaki `%` satır sonuna çevrilir, ilk `%`'den sonrası komuta standart girdi olur: `date +\%F`
  biçiminde kaçır.
- Gün-ay ve haftanın günü birlikte kısıtlanırsa **biri** tutunca çalışır.
- Yaz saati: macOS cron'unun `-s` seçeneği geçişte yok olan/yinelenen saatteki işi özel ele alır
  (`man 8 cron`); varsayılanın açık olup olmadığı doğrulanmadı. İşi 01:00–03:00 arasına koyma.
- Çıktı yönlendirilmezse posta olarak gönderilmeye çalışılır; sarmalayıcı zaten loga yazar.
- macOS'ta cron'un Belgeler/Masaüstü gibi korumalı klasörlere erişimi için Tam Disk Erişimi
  gerekebilir: doğrulanmadı, zamanlayıcının kendi tetiklediği ilk çalışmada logdan kontrol et.

Kaynak: yerel `man 5 crontab`, `man 8 cron` (macOS 27.3).

## launchd (macOS)

İskelet: `sablon/com.ornek.otomasyon.ornek-is.plist`. Kullanıcı ajanı `~/Library/LaunchAgents/` altında durur.

```
plutil -lint ~/Library/LaunchAgents/com.ornek.otomasyon.ornek-is.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.ornek.otomasyon.ornek-is.plist   # yükle
launchctl kickstart gui/$(id -u)/com.ornek.otomasyon.ornek-is                                 # şimdi çalıştır
launchctl print gui/$(id -u)/com.ornek.otomasyon.ornek-is                                     # durum, son çıkış kodu
launchctl bootout gui/$(id -u)/com.ornek.otomasyon.ornek-is                                   # kaldır (durdurma düğmesi)
```

- `Label` zorunlu ve tekil. `Program` mutlak yol olmalı; `ProgramArguments`'ın ilk öğesi göreliyse
  yalnız standart sistem PATH'inde aranır. Kabuk yoktur: `~`, `$HOME`, `>` yönlendirmesi, `&&` çalışmaz;
  hepsi mutlak yolla ve betiğin içinde yazılır.
- `StartCalendarInterval`: verilmeyen alan joker sayılır; birden çok zaman için sözlük dizisi.
  Uykuda kaçan çalışmalar uyanınca tek çalışmada birleşir.
- `StartInterval` (her N saniye): uykuda kaçan tetik **kaybolur**; iş çalışırken gelen tetik de kaybolur.
- `RunAtLoad`: belge kaçınılmasını söyler; yükleme anında istenmeyen bir çalışma doğurur.
- `TimeOut` anahtarı **uygulanmıyor** (belgede "no longer implemented"): launchd işi süreyle
  sınırlamaz, zaman aşımı sarmalayıcının işidir. `ExitTimeOut` yalnız durdururken TERM ile KILL arası süredir.
- `KeepAlive` zamanlanmış iş için kullanılmaz (sürekli ayakta tutar, hızlı çıkan işi kısar).
- `StandardOutPath` / `StandardErrorPath`: dosya yoksa oluşturulur; üst klasörün oluşturulup
  oluşturulmadığı doğrulanmadı, klasörü önceden aç.
- `EnvironmentVariables` yalnız dize alır. Sır buraya yazılmaz: dosya düz metindir.
- `ProcessType` verilmezse hafif kaynak sınırı uygulanır; `Background` arka plan işi içindir.

Kaynak: yerel `man launchd.plist`, `man launchctl` (macOS 27.3).

## systemd timer (Linux)

`ornek-is.service`:
```
[Service]
Type=oneshot
ExecStart=/opt/otomasyon/calistir.sh -- /opt/otomasyon/is.sh
```
`ornek-is.timer`:
```
[Timer]
OnCalendar=*-*-* 07:05:00
Persistent=true
RandomizedDelaySec=120
[Install]
WantedBy=timers.target
```

- `Persistent=true`: son tetiklenme diske yazılır; makine kapalıyken kaçan çalışma açılışta telafi edilir.
- `AccuracySec=` varsayılanı 1 dakikadır; saniye hassasiyeti gerekiyorsa küçült.
- Zamanlayıcı dolduğunda birim zaten etkinse yeniden başlatılmaz, çalışmaya bırakılır.
- `systemctl --user enable --now ornek-is.timer`, `systemctl --user list-timers`, `journalctl --user -u
  ornek-is.service`: komut adları ezberden, doğrulanmadı. Servise süre sınırı (`TimeoutStartSec=`,
  `RuntimeMaxSec=`) da doğrulanmadı; sarmalayıcının zaman aşımı zaten var.

Kaynak: https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html

## GitHub Actions `schedule`

```yaml
on:
  schedule:
    - cron: '7 4 * * *'
      timezone: "Europe/Istanbul"
  workflow_dispatch:
concurrency:
  group: ornek-is
permissions:
  contents: read
jobs:
  is:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<SABIT-COMMIT-SHA>
      - run: ./is.sh
```

- POSIX cron sözdizimi; en kısa aralık 5 dakika. Varsayılan UTC; `timezone:` ile IANA dilimi verilebilir.
- Yoğun saatte gecikir, çok yoğunsa kuyruktaki iş **düşürülebilir**: tam saat başına koyma (ör. `7 4`),
  dakikası önemli işte kullanma.
- Yalnız varsayılan daldaki son commit'te çalışır. Herkese açık depoda 60 gün etkinlik olmazsa
  zamanlanmış iş akışı **kendiliğinden devre dışı kalır**: nabız denetimi bunu yakalamak içindir.
- `timeout-minutes` varsayılanı 360: asılı iş altı saat dakika yakar; her işe açık sınır yaz.
- `concurrency`: aynı gruptan en çok bir çalışma bekler; yeni gelen, bekleyeni iptal edip yerine geçer.
  `cancel-in-progress: true` çalışanı da iptal eder (yarıda kesilmeye dayanıklı değilse kullanma).
- `permissions:` ile `GITHUB_TOKEN` en dar yetkiye indirilir; sırlar `secrets.` üzerinden okunur.
- `workflow_dispatch` elle tetikleme düğmesidir; eylemler etiketle değil commit SHA'sıyla sabitlenir
  (bu ikisi kitin güvenlik kuralı, belgeden doğrulanmadı).

Kaynak: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows ·
https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax

## Claude Code'un kendi zamanlayıcıları

| | Bulut görevi (eski adı routine) | Desktop görevi | `/loop` |
| --- | --- | --- | --- |
| Çalıştığı yer | Anthropic bulutu, taze klon | Senin makinen | Senin makinen, açık oturum |
| Makine açık olmalı | Hayır | Evet (uygulama açık, bilgisayar uyanık) | Evet |
| Yerel dosya | Yok | Var | Var |
| En kısa aralık | 1 saat | Formda 1 saat | 1 dakika |
| İzin | Varsayılan auto kipi | Görev başına ayarlanır | Oturumdan |

- Bulut görevi: araştırma önizlemesi, davranışı ve sınırları değişebilir. Değişikliklerini `claude/`
  önekli dala iter; hangi dallara itebileceği GitHub dal koruma kurallarıyla sınırlanır. Aboneliğin
  kullanım sınırından düşer. Tam saat başına konan iş birkaç dakika geç başlayabilir.
- Desktop görevi: uykuda geçen saat atlanır; açılışta son 7 gün için en yenisine tek telafi çalışması
  yapılır, yani 09:00 işi 23:00'te çalışabilir: saat önemliyse istemin içine korkuluk yaz. İzin
  isteminde takılan çalışma bekler; kurduktan sonra **Run now** ile bir kez izleyip izinleri sabitle.
  İstem `~/.claude/scheduled-tasks/<görev>/SKILL.md` dosyasındadır.
- `/loop` ve oturum içi görevler: yinelenen görev 30 gün sonra kendiliğinden biter, kaçan tetik telafi
  edilmez, tetikler bilerek birkaç dakika kaydırılır (jitter). Kalıcı otomasyon için değildir.
- Bu üçünde de `references/bassiz-ajan.md` kuralları geçerlidir.

Kaynak: https://code.claude.com/docs/en/scheduled-tasks · https://code.claude.com/docs/en/desktop-scheduled-tasks ·
https://code.claude.com/docs/en/routines

## n8n / Make / Zapier mi, kod mu

Akış aracı: iş hazır bağlayıcılar arasında veri taşımaktan ibaretse (form → tablo → mesaj), 3–5 adımsa
ve bakımını kod yazmayan biri yapacaksa. Koda taşı: dallanma ve döngü çoğaldığında, test gerektiğinde,
aynı akış sürüm denetimine girmesi gerektiğinde, hacim işlem başı ücreti anlamlı kıldığında ya da veri
üçüncü tarafın sunucusundan geçmemesi gerektiğinde. Bu ölçütler yargıdır; fiyat ve kota için aracın
güncel sayfası açılır (Make ve Zapier için hiçbir fiyat/kota burada doğrulanmadı).

Akış aracında da §4 kuralları sorulur: aynı tetik iki kez gelirse ne olur, hata kime gider, akışın
kapatma düğmesi nerede, kimlik bilgisi kimin hesabına bağlı, son başarılı çalışma nerede görünür.

**n8n lisansı** (kendi sunucunda barındırırken): açık kaynak değil, "fair-code". Sustainable Use License:
yalnız kendi iç iş amaçların ya da ticari olmayan/kişisel kullanım için kullanılır ve değiştirilir;
ücretsiz ve ticari olmayan amaçla dağıtılabilir. Müşterilerine kendi hesaplarını bağlayıp akış
kursunlar diye sunmak bu lisansın dışındadır, ayrı ticari anlaşma ister. `.ee.` içeren dosyalar
n8n Enterprise License altındadır. Müşteriye hizmet olarak kuracaksan lisans SSS'sini oku.

Kaynak: https://docs.n8n.io/n8n-community-license/community-license.md (SSS:
https://docs.n8n.io/n8n-community-license/community-license/license-faq.md, okunmadı).

## Nabız denetimi (dead man's switch)

Sarmalayıcı yalnız gerçek ve başarılı çalışmada `son-basari` dosyasını yeniler. Onu izleyen şey işin
kendisi olamaz: ayrı bir zamanlanmış denetim, başka bir makine ya da dışarıdan bir nabız servisi
(iş bitince bir adrese istek atar; istek gecikince servis haber verir). Yerel en küçük denetim:

```
find "$DURUM/son-basari" -mmin -1560 | grep -q . || /Users/KULLANICI/otomasyon/bildir.sh "ornek-is 26 saattir başarılı çalışmadı"
```

Eşik = aralık + en uzun olağan süre + pay (günlük iş için 26 saat). Bildirimin gerçek alıcıya ulaştığı
bir kez bilerek bozarak denenir. Aynı makinedeki denetim makine kapalıyken susar: işin önemi
gerektiriyorsa denetim başka yerde durur.
