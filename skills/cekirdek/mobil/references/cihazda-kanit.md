# Cihazda kanıt: simülatör ve emülatör

"Derlendi" kanıt değildir. Aşağıdaki her satırın çıktısı (ekran görüntüsü, log satırı) rapora girer.
Komutların durumu (26.12.2026): `pm revoke`, `pm clear-permission-flags`, `adb root`, `/data/anr` ve
`emulator -netdelay/-netspeed` Android belgesinden; `install -r` yerel `adb help` çıktısından doğrulandı.
`am start`, `screencap` ve aşağıda işaretli satırlar belgeden okunmadı. `xcrun simctl` alt komutları
**doğrulanamadı** (makinede Xcode komut satırı araçları yoktu) — kullanmadan `xcrun simctl help <alt-komut>`.
Araç kurulu değilse kurma; raporda "cihazda görülmedi" yaz.

## Sıra

1. Yayın yapısını kur (hata ayıklama yapısı değil): küçültme, imza ve izin farkları yalnız orada görünür.
2. Temiz kurulum (önce kaldır): ilk açılış, izin akışı ve boş durum yalnız temiz kurulumda görünür.
3. Bir önceki mağaza sürümünü kur, veri oluştur, üstüne yeni yapıyı kur: yerel veritabanı ve saklanan
   oturum göçü çalıştı mı. Bu adım atlanırsa en sık görülen hata: güncelleme sonrası açılışta çökme.
4. `SKILL.md` §6 tablosunu satır satır geç.

## Android (adb)

```
adb install -r uygulama.apk                                   # üstüne kur (veri kalır)
adb shell am start -a android.intent.action.VIEW -d "ornek://siparis/42" <paket>   # derin bağlantı
adb shell pm revoke <paket> android.permission.POST_NOTIFICATIONS                   # izni geri al
adb shell pm clear-permission-flags <paket> android.permission.POST_NOTIFICATIONS user-set user-fixed
adb shell settings put system font_scale 2.0                  # en büyük yazı; bitince 1.0
adb shell cmd connectivity airplane-mode enable               # çevrimdışı; bitince disable
adb exec-out screencap -p > ekran.png
adb logcat -d -b crash                                        # çökme arabelleği
adb shell ls /data/anr                                        # ANR izleri (kök gerekir: adb root)
emulator -avd <ad> -netdelay 20000 -netspeed gsm              # 20 sn gecikme, 14,4 kbps
```

- `pm revoke` + `clear-permission-flags` çifti "yeni kurulum, hiç sorulmamış" durumunu kurar; yalnız
  `revoke` "kullanıcı reddetti" durumunu bırakır. İkisini ayrı ayrı dene.
- `font_scale 2.0`, `airplane-mode` ve `-b crash` bu oturumda belgeden okunmadı: **doğrulanmadı**, hata
  verirse `adb shell cmd connectivity help` ve `adb logcat --help`.
- Derlenmiş çıktının gerçek hedef API'si: `aapt2 dump badging uygulama.apk | grep -i sdk` (**doğrulanmadı**).
  Çatı varsayılanı kullanılıyorsa (Flutter `flutter.targetSdkVersion`) dosyalarda sayı yoktur; tek kaynak budur.
- Birleşmiş manifest (kütüphanelerin getirdiği izinler dahil): Android Studio "Merged Manifest" ya da
  `build/intermediates/merged_manifests/` altı. Denetleyici yalnız kaynak manifesti okur.

## iOS (xcrun simctl — doğrulanmadı)

```
xcrun simctl install booted Uygulama.app
xcrun simctl openurl booted "ornek://siparis/42"              # derin bağlantı
xcrun simctl privacy booted reset all <paket-kimliği>         # izinleri sıfırla
xcrun simctl ui booted content_size extra-extra-extra-large   # en büyük yazı
xcrun simctl io booted screenshot ekran.png
xcrun simctl push booted <paket-kimliği> bildirim.json        # uzak bildirim taklidi
```

- Yavaş ağ: simülatör ana makinenin ağını kullanır; macOS "Network Link Conditioner" ile yavaşlatılır.
- Simülatörde görülmeyenler: gerçek bildirim belirteci, kamera, arka planda sonlandırma, düşük bellek.
  Bunlar için gerçek cihazda bir tur gerekir; yapılmadıysa raporda "gerçek cihazda görülmedi" yazar.

## Ne kanıt sayılır

| İddia | Kanıt |
| --- | --- |
| "İzin akışı çalışıyor" | Üç görüntü: istek anı, ret sonrası ekran, "bir daha sorma" sonrası ayara yönlendirme |
| "Çevrimdışı çalışıyor" | Uçak modunda liste ekranı + yeniden bağlanınca bekleyen yazmanın **bir kez** gittiğini gösteren sunucu logu |
| "Derin bağlantı çalışıyor" | Uygulama kapalıyken ve oturum yokken çalıştırılmış iki komutun görüntüsü |
| "Büyük yazıda bozulmuyor" | En büyük yazı boyunda en yoğun ekranın görüntüsü; kesilen metin ve üst üste binen düğme yok |
| "Güncelleme veriyi bozmuyor" | Eski sürümde oluşturulan kaydın yeni yapıda göründüğü görüntü |
| "Çökmüyor" | Temiz kurulumdan ana akışın sonuna kadar çökme arabelleği boş; simge dosyaları yüklendi |
