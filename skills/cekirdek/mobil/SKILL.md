---
name: mobil
description: "Mobil uygulama işi (React Native/Expo, Flutter, yerel iOS/Android; projedeki çatıya uyar, çatı önermez) yazarken, sürüm çıkarırken ya da mağazaya çıkmadan önce kullan — sürüm ve yapı numarası, imzalama ve sırlar, izin metinleri ve gizlilik beyanı, hedef API düzeyi, sahadaki eski sürümle uyumlu API ve zorunlu güncelleme, çökme/ANR eşiği, OTA güncelleme sınırı, kademeli yayın, simülatör/emülatörde kanıt; proje denetleyicisi. \"mobil uygulama\", \"App Store incelemesi\", \"Play'e yükle\", \"TestFlight\", \"mağaza reddetti\", \"yapı numarası\", \"zorunlu güncelleme\", \"OTA güncelleme\", \"uygulama çöküyor\", \"ANR\" dendiğinde kullan. Sunucu ve altyapı dağıtımı için dagitim, tarayıcıda uçtan uca test için e2e-test. Use for mobile app release work: versioning, signing, store submission checks, backward-compatible APIs, crash/ANR, OTA limits."
---

# Mobil

Mobil sürüm geri alınmaz: mağaza eski ikiliyi geri yüklemez, kullanıcı güncellemeyi günlerce almaz,
bir kısmı hiç almaz. Bu yüzden hata, yayından önce cihazda yakalanır; sunucu eski sürümü taşımaya devam eder.
Bu skill mağazaya gönderme ya da yayın yüzdesini açma izni vermez; o ayrı, açık onaydır.
Mağaza sayıları (hedef API, Xcode sürümü, ekran görüntüsü boyutu) yılda en az bir kez değişir:
`references/magaza-ve-surum.md`'deki tarihli değeri kullanmadan önce yazılı URL'den yeniden oku (`kaynaga-dayan`).

## 1. Önce ölç

- Çatıyı dosyadan oku (`app.json`/`eas.json`, `pubspec.yaml`, `android/`, `ios/`); kurulu sürüm komutla
  (`npx expo --version`, `flutter --version`, `xcodebuild -version`). Projede olmayan çatıyı önerme.
- `python3 betik/mobil_denetle.py <proje> --asgari-hedef-api <N>` — N'yi Play'in sayfasından oku (26.12.2026: 36).
  Çıkış 1 = bulgu; her bulgu ya düzeltilir ya `mobil-kabul: <neden>` ile gerekçelenir. Temiz çıkması kanıt değildir.
  Yönetimli Expo'da (`android/`, `ios/` yok) izin, şifresiz HTTP ve kullanım açıklaması `app.json`'dan okunur;
  `app.config.js`/`.ts` çalıştırılmaz, düz nesnesi okunur, hesaplanan alan `BİLGİ … denetlenemedi` satırına düşer (elle doğrula; ayrıntı `references/magaza-ve-surum.md`);
  JSON'a kabul satırı yazılamaz; gerekli izin `--kabul-izin CAMERA="barkod okuma"` ile gerekçesiyle kabul edilir. `expo prebuild` sonrası yeniden çalıştır.

## 2. Sürüm ve yapı numarası

- İki ayrı sayı: kullanıcının gördüğü **sürüm adı** (`1.4.0`) ve mağazanın sıraladığı **yapı numarası**
  (Android `versionCode`, iOS `CFBundleVersion`). Hangi dosyanın hangisini taşıdığı referansta.
- Yapı numarası her yüklemede artar, hiç geri gitmez. Tek kaynak seç (Expo `appVersionSource`, Flutter
  `pubspec.yaml`); elle iki yerde tutulan sayı kayar: `app.json` 1.4.0, `build.gradle` 1.3.0 → mağaza
  1.3.0 gösterir, çökme raporları yanlış sürüme yazılır. Kanıt: denetleyicide `SURUM` yok.
- Sürüm etiketi (`git tag`) ile mağazadaki yapı aynı commit'ten çıkar; yapı numarası sürüm notuna yazılır.

## 3. İmzalama ve sırlar

- Anahtar deposu, `.p8`, `.mobileprovision`, `key.properties` depoya girmez; CI'da sır deposundan dosyaya
  yazılır, iş bitince silinir. Play'de yükleme anahtarı kaybolursa sıfırlama istenir; **uygulama imzalama
  anahtarını** kendin tutuyorsan kaybı sıfırlanamaz (yedeği iki ayrı yerde, parolası ayrı).
- Uygulama ikilisine gömülen her değer herkese açıktır (ikili açılıp okunur). Gizli kalması gereken anahtar
  sunucuda durur; uygulama kendi sunucuna gider. Kanıt: denetleyicide `IMZA`/`SIR` yok, `git log --all -- '*.jks'` boş.

## 4. Sahadaki eski sürüm (API sözleşmesi)

Sunucu, yayındaki **en eski desteklenen** uygulama sürümüyle çalışmak zorundadır.

1. Her istek sürümünü taşır (`X-App-Build`, platform). Sunucu sürüm başına istek sayısını ölçer.
2. Değişiklik yalnız ekler: alan silme, yeniden adlandırma, tip değiştirme, zorunlu alan ekleme yok.
   `fiyat` → `tutar` yeniden adlandırması → eski sürüm 0 TL gösterir. Yeni enum değeri (`kismi_iade`)
   → eski sürümün `switch`'i çöker: istemci bilinmeyen değeri varsayılan dala düşürür, bunun testi vardır.
3. **Sürüm kapısı ilk sürümde olur**; sonradan eklenemez (eski sürümde kod yok). Sunucu asgari yapı numarasını
   döner (ör. `426` + mağaza bağlantısı), uygulama engelleyen ekranı gösterir. Kapı yanıtı alınamazsa
   uygulama açılır (kapalı kalan sunucu herkesi kilitlemesin).
4. Eski alan, onu okuyan sürümlerin trafiği ölçülerek sıfıra yaklaşınca ve asgari sürüm yükseltildikten sonra
   kalkar. Şema tarafı `migration-guvenligi`; bildirim, ödeme ve senkronun tekrar teslimi `entegrasyon-guvencesi`.

## 5. OTA güncelleme sınırı

OTA (EAS Update, CodePush benzeri) yalnız yorumlanan katmanı (JS, varlıklar) değiştirir. Yerel kod, izin,
yerel bağımlılık sürümü değiştiyse mağaza sürümü şarttır ve çalışma zamanı sürümü (`runtimeVersion`) artar;
artmazsa eski ikili, içinde olmayan yerel kodu çağıran paketi yükler ve açılışta çöker. Mağaza kuralı:
OTA uygulamanın amacını ve özelliklerini değiştiremez (madde ve kaynak referansta). OTA da kademeli açılır,
geri alma komutu önceden denenir.

## 6. Gönderim öncesi (her satır cihazda görülür; komutlar `references/cihazda-kanit.md`)

| Ne | Geçme ölçütü |
| --- | --- |
| İzin | İzin, gerektiği eylemde istenir (açılışta değil); **ret** ve "bir daha sorma" sonrası ekran çalışır, ayara yönlendirir |
| İzin metni | iOS kullanım açıklaması ne için istendiğini söyler; Android tehlikeli izinlerin her biri gerekçeli (`IZIN`) |
| Bildirim | Android 13+ yeni kurulumda kapalı gelir: izin, değeri anlatıldıktan sonra istenir; ret sonrası uygulama çalışır |
| Gizlilik | Mağaza gizlilik beyanı = uygulamanın ve SDK'ların gerçekten topladığı; hesap açılıyorsa uygulama içinden hesap silme |
| Ağ | Uçak modu ve yavaş ağda: boş ekran yok, yeniden dene var, yarım kalan yazma iki kez gitmez |
| Derin bağlantı | Uygulama kapalıyken, açıkken ve oturum yokken doğru ekrana düşer; bilinmeyen yol ana ekrana |
| Ekran | En küçük ve en büyük telefon, varsa tablet, yatay; çentik ve klavye altında kalan düğme yok |
| Erişilebilirlik | Dokunma hedefi ≥ 48dp (Android) / 44pt (iOS, doğrulanmadı); en büyük yazı boyunda metin kesilmez; ekran okuyucu etiketleri |
| İnceleme | Giriş gerekiyorsa çalışan deneme hesabı; yer tutucu metin ve ölü bağlantı yok; ekran görüntüleri uygulamayı kullanımda gösterir |

Tarayıcıdaki web arayüzünün uçtan uca testi `e2e-test`'tedir; bu tablo cihaza özgü olanı kapsar.

## 7. Yayın ve izleme

- Kademeli aç (iOS aşamalı sürüm, Play kademeli yayın); yüzdeyi artırmadan önce yeni sürümün çökme ve ANR
  oranına bak. Play'in görünürlüğü düşürdüğü eşikler: kullanıcının gördüğü çökme %1,09, ANR %0,47 (günlük
  etkin kullanıcı; tek cihaz modelinde %8). Durdurmak, güncellemeyi alanlardan geri almaz: düzeltme yeni sürümdür.
- Çökme raporu sürüm adı + yapı numarasıyla etiketlenir, simge dosyaları (dSYM, mapping) yüklenir; yoksa yığın okunmaz.

## Çıktı

Çatı ve sürümler · sürüm adı / yapı numarası ve kaynağı · denetleyici çıktısı ve kabul edilen bulgular ·
§6 tablosu satır satır (görüldü / görülmedi, hangi cihaz ve OS) · asgari desteklenen sürüm ve sürüm kapısı ·
yayın yüzdesi ve geri dönüş yolu · doğrulanamayan mağaza sayıları · çalıştırılmayanlar. Genel "bitti" kapısı `kanitla-bitir`.
