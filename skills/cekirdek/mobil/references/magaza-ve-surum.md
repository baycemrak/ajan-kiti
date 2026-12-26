# Mağaza sayıları, sürüm alanları, eski sürüm sözleşmesi

Aşağıdaki değerler **26.12.2026**'da yazılı sayfadan okundu. Mağaza kuralı değişir: sayıyı kullanmadan
önce URL'yi yeniden aç, tarihi güncelle. "doğrulanmadı" yazan satır bu oturumda belgeden teyit edilemedi.

## 1. Sık değişen sayılar

| Konu | 26.12.2026'da okunan | Kaynak |
| --- | --- | --- |
| Play hedef API (yeni uygulama ve güncelleme) | 31.08.2026'dan beri **API 36** (Android 16). Wear OS ve Automotive: 35; TV ve XR: 34 | developer.android.com/google/play/requirements/target-sdk |
| Play hedef API (mevcut uygulama) | API 35 altı, hedefinden yeni Android sürümlü cihazlarda **yeni kullanıcılara görünmez** | aynı sayfa |
| Apple yapı araçları | 28.04.2026'dan beri **Xcode 26** ve iOS 26 SDK ile yapılmış olmalı | developer.apple.com/news/upcoming-requirements |
| Apple asgari hedef | 09.09.2026'dan beri iOS/iPadOS uygulaması **iOS 13+** hedefler | aynı sayfa |
| App Store ekran görüntüsü | Cihaz boyutu başına 1–10 adet; `.jpeg` `.jpg` `.png`; alfa kanalı yok. Zorunlu: Dynamic Island'lı iPhone (orta ekran) **1179×2556** ya da 1206×2622; iPad'de çalışıyorsa 13" **2064×2752** ya da 2048×2732. Küçük boyutlar bundan ölçeklenir | developer.apple.com/help/app-store-connect/reference/screenshot-specifications |
| Play çökme eşiği | Kullanıcının gördüğü çökme: günlük etkin kullanıcının **%1,09**'u (tek cihaz modelinde %8) | developer.android.com/google/play/vitals/crash |
| Play ANR eşiği | Kullanıcının gördüğü ANR: **%0,47** (tek cihaz modelinde %8). Yalnız "Input dispatching timed out" türü sayılır | developer.android.com/google/play/vitals/anr |
| ANR tetikleri | Girdiye 5 sn yanıt yok · ön planda yayın alıcısı 10 sn · `startForeground` 5 sn içinde çağrılmadı | developer.android.com/topic/performance/vitals/anr |
| iOS aşamalı sürüm | 7 gün: %1, 2, 5, 10, 20, 50, 100. Toplam 30 güne kadar duraklatılır. Kullanıcı elle her an güncelleyebilir | developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases |
| Play kademeli yayın | Yüzde kendiliğinden artmaz, elle artırılır. Durdurulunca yeni kullanıcı almaz; **alan kullanıcı o sürümde kalır** | support.google.com/googleplay/android-developer/answer/6346149 |
| Dokunma hedefi | Android: en az **48dp** genişlik ve yükseklik | support.google.com/accessibility/android/answer/7101858 |
| Dokunma hedefi iOS | 44×44 pt — **doğrulanmadı** (Apple arayüz yönergeleri sayfasının içeriği açılmadı) | developer.apple.com/design/human-interface-guidelines/accessibility |

Betikte bu sayıların hiçbiri sabit değildir: hedef API `--asgari-hedef-api` ile verilir.

## 2. Sürüm alanı hangi dosyada

| Çatı | Sürüm adı | Android yapı no | iOS yapı no |
| --- | --- | --- | --- |
| Expo | `version` → `versionName` ve `CFBundleShortVersionString` | `android.versionCode` | `ios.buildNumber` → `CFBundleVersion` |
| Flutter | `pubspec.yaml` `version: 1.4.0+37` → `+` öncesi | `+` sonrası → `versionCode` | `+` sonrası |
| Yerel Android | `build.gradle` `versionName` | `versionCode` | — |
| Yerel iOS | `MARKETING_VERSION` (pbxproj) / `CFBundleShortVersionString` | — | `CURRENT_PROJECT_VERSION` / `CFBundleVersion` |

- Expo: `eas.json`'da `cli.appVersionSource: "remote"` iken yapı numarasını Expo sunucusu tutar ve artırır;
  `app.json`'daki `versionCode`/`buildNumber` **yok sayılır** (denetleyici de saymaz). `autoIncrement` sürüm
  adını artırmaz; o elle değişir. Aynı yapı numarasıyla ikinci yükleme mağaza reddinin sık nedenidir.
  Kaynak: docs.expo.dev/build-reference/app-versions (26.12.2026).
- Expo `app.config.js` / `app.config.ts`: denetleyici dosyayı **çalıştırmaz**; dışa aktarılan düz nesne
  değişmezini okur (`export default {…}`, `module.exports = {…}`, `export default ({ config }) => ({ ...config, … })`,
  `export default <değişken>`; blok gövdeli işlevde gövdedeki tek ve koşulsuz `return {…}`). Dışa aktarımı
  dizgi ve yorumların içinde aramaz. Baktığı alanlar `app.json` ile aynıdır: `version`, `android.versionCode`,
  `ios.buildNumber`, `android.permissions`, `usesCleartextTraffic`, `ios.infoPlist.*UsageDescription`, `targetSdkVersion`.
  Hesaplanan alan (`process.env.X`, değişken, çağrı, şablon dizgisi, `"1." + x`) için bulgu üretmez; adını
  `BİLGİ … hesaplanan değer, denetlenemedi` satırına yazar: o alan elle doğrulanır (çözülmüş yapılandırmayı
  `npx expo config --json` basar — komut bu oturumda **doğrulanmadı**). Dizi değişmezinin ardından yöntem ya da
  işleç gelirse (`[…].filter(Boolean)`) yazılı öğeleri yine denetler, hesaplanan öğeyi `BİLGİ`'ye yazar.
  Kabul satırı: `// mobil-kabul: <neden>`; bulgunun satırında ya da hemen üstünde, üstteyse satır yalnız yorum
  olmalı (kodun sonundaki yorum alt satırı kabul ettirmez; manifest ve Gradle'da da böyle).
  `app.json` ile birlikteyse **app.config esas alınır**: nesne dışa aktarımında `app.json` okunmaz; işlev
  biçiminde `...` ile yayılan nesnenin yazılmayan alanları `app.json`'dan tamamlanır (yayılanın `config`
  olduğu varsayılır). Kaynak: docs.expo.dev/workflow/configuration — bu oturumda açılamadı, **doğrulanmadı**.
  Sınırlar: birden çok ya da koşullu `return` içeren işlev gövdesi, `defineConfig(…)` gibi sarmalayıcı, iç içe şablon dizgisi,
  düzenli ifade değişmezi ve nesne dışa aktarımında yayılan (`...ortak`) nesnenin içeriği okunmaz; dizide
  yayılan öğeler (`[...config.android.permissions, "CAMERA"]`) görülmez, yalnız yazılanlar denetlenir.
- Flutter: `flutter build appbundle --build-name=1.4.0 --build-number=37` o yapı için `pubspec`'i ezer.
  ABI başına ayrı APK'da çatı `versionCode`'a ABI × 1000 ekler. `key.properties` ve anahtar deposu kaynak
  denetimine girmez. Kaynak: docs.flutter.dev/deployment/android (26.12.2026).
- iOS ile Android yapı numarası birbirine eşit olmak zorunda değildir; denetleyici ikisini karşılaştırmaz.
- Play: yükleme anahtarı kaybında Play Console'dan sıfırlama istenir (yeni anahtar, PEM sertifika);
  uygulama imzalama anahtarını kendin tutuyorsan kaybı sıfırlanamaz.
  Kaynak: support.google.com/googleplay/android-developer/answer/9842756 (26.12.2026).

## 3. Eski sürüm sözleşmesi

Mağaza onayı ve kullanıcının güncellemesi günler alır; eski sürüm aylarca istek atar. Sunucu değişikliği
bu yüzden veritabanındaki genişlet → daralt sırasının aynısını izler (`migration-guvenligi` §2):

| Adım | Sunucu | Uygulama |
| --- | --- | --- |
| 1. Genişlet | Yeni alanı **ekler**, eskisini de döner; yeni girdiyi isteğe bağlı kabul eder | Değişmez |
| 2. Yeni sürüm | — | Yeni alanı okur/yazar; mağazaya çıkar |
| 3. Ölç | Eski alanı okuyan sürümlerin isteğini sayar (`X-App-Build`) | — |
| 4. Kapı | Asgari yapı numarasını yükseltir | Eski sürüm "güncelle" ekranını gösterir |
| 5. Daralt | Eski alanı kaldırır | — |

Somut başarısızlıklar:

- Alan silme: sunucu `indirim_orani`'nı kaldırır → eski sürüm `null * fiyat` hesaplar, sepet toplamı `NaN`.
- Zorunlu alan ekleme: sunucu `POST /siparis`'te `teslimat_tipi`'ni zorunlu yapar → eski sürümün her siparişi 400.
- Yeni enum değeri: `durum: "kismi_iade"` → eski sürümün dönüşümü istisna atar, sipariş listesi hiç açılmaz.
- Hata gövdesi biçimi: `{"hata": "..."}` → `{"hatalar": [...]}` → eski sürüm boş uyarı kutusu gösterir.
- Kimlik doğrulama: yenileme belirteci süresi kısaltılır → eski sürüm yenileme akışını bilmiyorsa herkes oturumdan düşer.

Sürüm kapısı tasarımı:

- Uygulama açılışta ve ön plana gelişte tek hafif uç çağırır; yanıt `asgari_yapi`, `onerilen_yapi`, mağaza bağlantısı.
- `yapi < asgari_yapi` → kapatılamayan ekran. `< onerilen_yapi` → kapatılabilen öneri. Android'de bunun
  yerel karşılığı Play uygulama içi güncellemedir: *esnek* (arka planda iner, uygulama kullanılır) ve
  *anında* (tam ekran, güncelleyip yeniden başlatmadan devam edilmez); Android 5.0 (API 21)+.
  Kaynak: developer.android.com/guide/playcore/in-app-updates (26.12.2026).
- Uç yanıt vermezse uygulama açılır (kapı kapalı kalırsa herkes kilitlenir). Asgari sürüm, yeni sürüm
  mağazada **her ülkede ve %100 yayında** olmadan yükseltilmez: aşamalı sürümün %5'indeyken kapıyı kaldırmak
  kullanıcının %95'ini indiremeyeceği bir güncellemeye zorlar (iOS'ta elle güncelleme açıktır; Play'de değil).
- Test: asgari değeri yerelde yükselt, eski yapıyı simülatörde aç, ekranı gör; ucu kapat, uygulamanın açıldığını gör.

## 4. OTA sınırı

- Apple, madde 2.5.2: uygulama, "özelliklerini ya da işlevini ekleyen ya da değiştiren" kod indirip
  çalıştıramaz. Kaynak: developer.apple.com/app-store/review/guidelines (26.12.2026). Yorumlanan kodla hata
  düzeltmenin hangi koşulda serbest olduğu geliştirici sözleşmesindedir: **doğrulanmadı**, sözleşmeyi aç.
- Google Play, Cihaz ve Ağ Kötüye Kullanımı: uygulama kendini Play'in güncelleme düzeneği dışında bir
  yolla değiştiremez; sanal makinede ya da yorumlayıcıda çalışan ve Android API'lerine dolaylı erişen kod
  (ör. web görünümünde JavaScript) bu kısıtın dışındadır.
  Kaynak: support.google.com/googleplay/android-developer/answer/9888379 (26.12.2026).
- Expo: bir yapı yalnız kendi `runtimeVersion`'ıyla eşleşen güncellemeyi yükler. İlkeler: `appVersion`
  (sürüm adı değişince artar), `fingerprint` (yerel katmanı etkileyen her şey değişince artar), elle yazılan
  sabit. Yerel kod değişip çalışma zamanı sürümü artmazsa eski yapı paketi uyumlu sayar, pakette çağrılan
  yerel kod yapıda yoktur; `expo-updates` hatayı yakalayıp önceki pakete dönmeyi **deneyebilir**, güvence değildir.
  Kaynak: docs.expo.dev/eas-update/runtime-versions (26.12.2026).
- OTA ile değişmeyenler: izin bildirimi, `Info.plist`/manifest, yerel modül, simge ve açılış ekranı, hedef API.

## 5. Gizlilik ve izin beyanı

- Apple 5.1.1: gizlilik politikası bağlantısı hem App Store Connect'te hem uygulama içinde; kullanım
  açıklaması (purpose string) verinin kullanımını "açık ve eksiksiz" anlatır; ücretli özellik izin vermeye
  bağlanamaz; hesap açılabiliyorsa **uygulama içinden hesap silme** sunulur. 2.1(a): giriş varsa deneme hesabı
  ve açık bir sunucu; yer tutucu metin ve boş site ret nedenidir. 2.3.3: ekran görüntüsü uygulamayı kullanımda
  gösterir, yalnız giriş ya da açılış ekranı olamaz. Kaynak: developer.apple.com/app-store/review/guidelines.
- Apple gizlilik bildirimi dosyası (`PrivacyInfo.xcprivacy`, gerekçe isteyen API'ler): **doğrulanmadı**
  (belge sayfasının içeriği açılmadı). 01.05.2024 tarihli "onaylı gerekçeler" zorunluluğu yaklaşan
  gereksinimler sayfasında listeli; anahtar adlarını Apple belgesinden oku.
- `Info.plist` kullanım açıklaması anahtarlarının tam listesi ve eksik anahtarda uygulamanın sonlandırılması:
  **doğrulanmadı** (aynı neden). Denetleyicideki `IOS_IZIN` tablosu yaygın on anahtarı kapsar, eksiksiz değildir.
- Android: çalışma zamanı ("tehlikeli") izni her erişimden önce denetlenir ve gerekirse istenir; izin,
  kullanıcının eylemine olabildiğince yakın istenir; kütüphane eklemek onun izinlerini de getirir (birleşmiş
  manifeste bak). Kaynak: developer.android.com/guide/topics/permissions/overview (26.12.2026).
- Android bildirim izni: Android 13 (API 33)+ çalışma zamanı iznidir; yeni kurulumda bildirimler **kapalı**
  gelir. Hedef API 33+ ise isteğin zamanını uygulama seçer; 32 ve altında sistem, ilk bildirim kanalı
  oluşunca (çoğunlukla açılışta) kendisi sorar ve kullanıcı bir kez "izin verme" derse yeniden sorulmaz.
  Kaynak: developer.android.com/develop/ui/views/notifications/notification-permission (26.12.2026).
- Android şifresiz HTTP: hedef API 28+ için varsayılan kapalıdır. Yerel geliştirme sunucusu için izin
  `src/debug/AndroidManifest.xml`'de ya da ağ güvenlik yapılandırmasında alan adına özel verilir; ana
  manifestte `usesCleartextTraffic="true"` bütün alan adlarını açar. Değer `"${…}"` ile Gradle yer tutucusundan
  geliyorsa betik hesaplayamaz ve `ACIK_HTTP` der: yayın yapısında `false` olduğu doğrulanıp gerekçe yazılır
  (varsayılan sunucu adresi `http://` ise yayın yapısı da açık çıkar). Değer `"@bool/ad"` ise betik
  `res/values*/` altındaki `<bool name="ad">` tanımlarını okur (debug/test kaynak kümesi hariç): biri `true`
  ise bulgu, hepsi `false` ise temiz, tanım bulunamazsa yer tutucu gibi bulgu (özniteliğin kaynak başvurusu
  kabul ettiği bu oturumda belgeden **doğrulanmadı**). Mağazalar `debuggable` işaretli
  uygulamayı kabul etmez. Kaynak: developer.android.com/privacy-and-security/security-config (26.12.2026).
- Play veri güvenliği formu ve hassas izin beyanları (SMS, arama kaydı, arka plan konumu, tüm dosyalara
  erişim): **doğrulanmadı**, Play Console yardımından oku. Gerekirse `--ek-izin` ile denetleyiciye ekle.
