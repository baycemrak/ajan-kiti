# Dockerfile, GitHub Actions ve compose kokuları

`dagitim_denetle.py`'nin her kuralı: ne arar · neden · düzeltme · kaynak. Kaynaklar **26.12.2026**'da okundu.
"doğrulanmadı" yazan satır bu oturumda belgeden teyit edilemedi. Betik kalıp eşler: imajı kurmaz, iş akışını
çalıştırmaz, YAML'ı girintiyle okur (satır içi `{}` eşlemesi ve `extends` görünmez; çapa yalnız compose
servisindeki tek düzey `<<: *ad` için çözülür).

## Dockerfile

| Kod | Kalan örnek → sonuç | Düzeltme |
| --- | --- | --- |
| `TABAN` | `FROM node` ya da `FROM node:latest` → etiket taşınır, dün geçen yapı bugün başka imajla kurulur | `FROM node:22.11-slim`; tekrar üretilebilirlik için `@sha256:…` özeti (özet elle ya da bağımlılık botuyla güncellenir) |
| `KOK` | Son aşamada `USER` yok → uygulamadaki dosya yazma açığı konteynerde kök yetkisiyle çalışır | Sabit UID'li kullanıcı oluştur, son satırlarda `USER 10001` |
| `ADD` | `ADD https://…/arac.tar.gz /tmp/` → uzak dosya değişirse yapı sessizce başka içerik alır | `ADD --checksum=sha256:… <url> <hedef>` ya da dosyayı yapı bağlamına al |
| `SIR` | `ARG NPM_TOKEN` / `ENV DB_PASSWORD=…` → değer imajda kalır, imajı çeken herkes okur | Yapıda `RUN --mount=type=secret,id=npm_token …` + `docker buildx build --secret id=npm_token,env=NPM_TOKEN`; çalışırken ortamdan |
| `IGNORE` | `.dockerignore` yok + `COPY . .` → `.git`, `.env`, `node_modules` imaja girer | Dockerfile'ın yanına `.dockerignore` (`.git`, `.env*`, yapı çıktıları) |
| `ONBELLEK` | `COPY . .` sonra `RUN npm ci` → tek satır kod değişikliği bütün bağımlılıkları yeniden kurar | Önce `COPY package.json package-lock.json ./`, `RUN npm ci`, sonra `COPY . .` |
| `ONBELLEK` | `RUN apt-get update` ayrı satırda → önbellekteki eski paket listesiyle `install` | `RUN apt-get update && apt-get install -y --no-install-recommends … && rm -rf /var/lib/apt/lists/*` |

Kaynaklar ve sınırlar:

- Etiket değişkendir, özet sabitler; `USER` ile yetkisiz kullanıcı ve açık UID/GID; `ADD --checksum`;
  `.dockerignore`; `apt-get update` ile `install`'ın aynı `RUN`'da olması; çok aşamalı yapı:
  docs.docker.com/build/building/best-practices
- Etiket yazılmazsa `latest` varsayılır; `ADD --checksum` yalnız SHA-256 destekler: docs.docker.com/reference/dockerfile
- `ARG`/`ENV` ile verilen sır son imajda kalır; `--mount=type=secret` kalmaz (yapı denetimi
  `SecretsUsedInArgOrEnv`): docs.docker.com/reference/build-checks/secrets-used-in-arg-or-env
- Bildirim dosyasını kaynaktan önce kopyalama, `.dockerignore`, önbellek bağlama: docs.docker.com/build/cache/optimize
- `USER` yazılmayınca sürecin kök çalışması: **doğrulanmadı** (başvurunun okunan bölümünde geçmiyor). Taban
  imaj kendi `USER`'ını tanımlıyorsa o geçerlidir; betik yalnız etiketi `nonroot` içeren tabanı tanır,
  ötekinde gerekçe satırı yazılır. `FROM <takma ad>` önceki aşamanın `USER`'ını devralır.
- `IGNORE`: taranan bir compose dosyası bu Dockerfile'ı `build:` altında `context` + `dockerfile` ile gösteriyorsa
  `.dockerignore` o yapı bağlamında aranır (bağlam birden çoksa hepsinde). Göstermiyorsa bağlam Dockerfile'ın
  klasörü sayılır; bağlam başka yerde tanımlıysa (`docker build -f docker/Dockerfile .`, CI betiği, barındırma
  yapılandırması) ve orada `.dockerignore` varsa ilk satıra `# dagitim-kabul: bağlam depo kökü, .dockerignore orada`.
  `$` içeren ve satır içi (`build: { … }`) bağlam okunmaz.
- `SIR` ad kalıbına bakar (`PASSWORD`, `SECRET`, `TOKEN`, `API_KEY`, `PRIVATE_KEY`, `ACCESS_KEY`, `CREDENTIAL`);
  `PUBLIC` içeren ya da `_FILE`, `_PATH`, `_URL`, `_EXPIRE…`, `_EXPIRY`, `_TTL`, `_MINUTES`, `_SECONDS`, `_LENGTH`,
  `_ALGORITHM`, `_HEADER`, `_NAME` ile biten adlar hariçtir (ayar, sır değil). Ad ne olursa olsun değerdeki
  `://kullanıcı:parola@` bildirilir (parola `$…` ise değil). Adı masum, değeri başka biçimde sır olan satırı görmez.
- Betiğin bakmadıkları: `HEALTHCHECK` (seçenek varsayılanları **doğrulanmadı**), imaj boyutu, açık bilinen
  paketler, `latest` olmayan ama taşınan etiketler (`:22`), heredoc içindeki komutlar.

## GitHub Actions

| Kod | Kalan örnek → sonuç | Düzeltme |
| --- | --- | --- |
| `SABIT` | `uses: ucuncu/arac@v2` → etiket başka commit'e taşınırsa o kod senin sırlarınla çalışır | `uses: ucuncu/arac@<40 haneli SHA> # v2.1.0` |
| `PRT` | `on: pull_request_target` + `actions/checkout` `ref: ${{ github.event.pull_request.head.sha }}` → çatallanmış deponun PR'ı, depo sırları ve yazma yetkili belirteçle kod çalıştırır | `pull_request` kullan; `pull_request_target` gerekiyorsa PR kodunu çekme ve çalıştırma |
| `YETKI` | `permissions` hiç yok ya da `write-all` → ele geçen adım depoya yazar, sürüm yayınlar | Üstte `permissions: contents: read`; yazma gereken işte yalnız o kapsam |
| `YANKI` | `run: echo "${{ secrets.API_KEY }}"` ya da `env` ile gelen sırrın `echo`'su → sır logda | Satırı sil. Sızdıysa logu sil, anahtarı yenile |
| `ZAMAN` | İşte `timeout-minutes` yok → asılı kalan adım saatlerce çalışır, dakika ve sıra tüketir | İşe `timeout-minutes: <olağan sürenin 2–3 katı>` |

Kaynaklar ve sınırlar:

- Action'ı commit SHA'sına sabitleme; `pull_request_target` altında güvenilmeyen kodu çekmeme; belirtece
  en az yetki; düz yazı sır koymama; sırrı JSON/XML/YAML yığını olarak saklamama (maskeleme tutmaz);
  maskesiz sır loga düştüyse logu silip anahtarı yenileme: docs.github.com/en/actions/reference/security/secure-use
- "Yayınlanmış sürümün commit SHA'sı kararlılık ve güvenlik için en güvenlisidir"; bir kapsam yazılınca
  yazılmayanlar `none` olur; `read-all`, `write-all`, `{}`; adım `timeout-minutes` üst sınırı 360 dk:
  docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- İş düzeyinde `timeout-minutes` varsayılanı: **doğrulanmadı** (sayfanın o bölümü okunamadı).
- `SABIT`, `actions/*` ve `github/*` sahiplerini atlar (birinci taraf). Onları da sabitlemek daha sıkı bir
  tercihtir; kitin kendi iş akışı öyle yapar.
- `PRT`, `pull_request_target` altındaki **her** `actions/checkout`'u bildirir: PR dalını çekiyorsa kesin
  açık, taban dalını çekiyorsa uyarı (ileride eklenecek bir adım açığı doğurur). Etiketleme gibi meşru
  kullanımda gerekçe satırı yazılır.
- `YANKI`, dosyaya (`>`) giden, `::add-mask::` içeren ve boru ucu değeri tüketen satırı atlar
  (`echo "$PAROLA" | docker login --password-stdin`, `| gh auth login --with-token` meşrudur). Boru ucu
  `base64`, `xxd`, `rev`, `tr`, `sed`, `cat`, `tee`, `od`, `hexdump` ise bulgudur: dönüştürülmüş değer loga
  maskesiz düşer. Listede olmayan boru ucu tüketici sayılır. `set -x`, hata ayıklama çıktısı ve sırrı
  argüman olarak alan komut görünmez.
- `YETKI` "permissions tanımsız" bulgusu deponun varsayılan belirteç ayarına bağlıdır: ayar salt okuma ise
  risk düşüktür; yine de dosyada yazılı olması ayar değişince korur.

## docker-compose

| Kod | Kalan örnek → sonuç | Düzeltme |
| --- | --- | --- |
| `SAGLIK` | `ports:` var, `healthcheck:` yok → süreç ayakta ama istek yanıtlamıyor; kimse fark etmez | `healthcheck: test: ["CMD", "curl", "-f", "http://localhost:8080/saglik"]` |
| `SAGLIK` | `depends_on: [db]` → web, veritabanı bağlantı kabul etmeden açılır ve ilk isteklerde düşer | `depends_on: db: condition: service_healthy` + `db`'de `healthcheck` |
| `YENIDEN` | `restart:` yok → çöken servis ve yeniden başlayan makine sonrası servis kapalı kalır | `restart: unless-stopped`; tek seferlik işte gerekçe satırı |
| `SIR` | `environment: DB_PASSWORD: gercek-deger` → parola depoda ve `docker inspect` çıktısında | `DB_PASSWORD: ${DB_PASSWORD}` (ortamdan) ya da `secrets:` + `*_FILE` |
| `TABAN` | `image: ornek/web`, `image: ornek/web:latest`, `image: ornek/web:${SURUM:-latest}` → her çekişte başka imaj gelebilir; "önceki sürüme dön" hangi imaj demek, belli değil | `image: ornek/web:1.4.2` ya da `@sha256:…`; sürüm dağıtımda veriliyorsa varsayılansız `${SURUM}` |

Kaynaklar ve sınırlar:

- "Compose konteynerin hazır olmasını değil yalnız çalışmasını bekler"; `service_started`,
  `service_healthy`, `service_completed_successfully`: docs.docker.com/compose/how-tos/startup-order
- `restart` varsayılanı `no`; `always`, `on-failure[:n]`, `unless-stopped`: docs.docker.com/reference/compose-file/services
- `healthcheck` alanlarının varsayılanları ve `secrets:`'in `/run/secrets` altına bağlanması: **doğrulanmadı**.
- Adında `.`, `-`, `_` ile ayrılmış `dev`, `development`, `test`, `local`, `override`, `ci`, `e2e`, `qa`,
  `quality`, `acceptance` geçen compose dosyasında (`compose.override.yaml`; `docker-compose.latest.yml` değil)
  `SAGLIK`, `YENIDEN`, `TABAN` ve ortam değişkeni `SIR` kuralı çalışmaz (yerel geliştirme ve sınama dosyası). Bilinen
  anahtar kalıpları (özel anahtar bloğu, bulut ve depo belirteçleri) her dosyada aranır. Adı düz olan
  (`docker-compose.yml`) yerel geliştirme dosyası canlı sayılır: adına `.dev.` koy ya da gerekçe satırı yaz.
- Katman dosyası (`-f taban.yml -f ek.yml`): `image`/`build`/`extends`/`<<` taşımayan servis başka dosyadaki
  tanımın üstüne binen parçadır; onda `SAGLIK` ve `YENIDEN` aranmaz, `SIR` aranır. Dosyalar birleştirilmez: katmanda
  `image:` de yazan servis tam servis sayılır, eksik alanı taban dosyadan gelse bile bulgu çıkar (gerekçe satırı).
- Çapa: serviste `<<: *taban` (ya da `<<: [*a, *b]`) varsa aynı dosyadaki `x-taban: &taban` eşlemesinin doğrudan
  anahtarları (`image`, `restart`, `healthcheck`, `ports`, `depends_on`, `environment`…) servise sayılır; servisin
  kendi anahtarı kazanır, bulgu satırı anahtarın yazıldığı satırdır (çapadaki `image` → çapanın satırı). Tek düzey:
  çapanın içindeki `<<`, satır içi `<<: {…}`, anahtar altındaki çapa (`environment: *ortam`) ve servisin tamamı
  olan takma ad (`web: *taban`) çözülmez. `<<` taşıyan servis çözülemese de tam servis sayılır (katman dosyasında
  çapa kullanan parça da): eksik alan bulgu çıkar, bilinçliyse gerekçe satırı.
- Git deposunun içindeki, kendi `.git`'i olan alt klasör (worktree, alt modül) atlanır ve `BİLGİ` satırında
  sayılır: aynı dosyalar her çalışma ağacı için yeniden sayılmasın. Denetlemek için o klasörü argüman ver.
  Ayrıcalık: taranan bir compose dosyası o klasördeki Dockerfile'ı `build:` ile kuruyorsa yalnız o Dockerfile yine
  denetlenir. `build.args` altındaki `context` / `dockerfile` adlı argüman yapı bağlamı sayılmaz.
- `TABAN` (compose) bulgu saymaz: `@sha256:` özeti; varsayılanı olmayan ya da varsayılanı sürümlü değişken
  (`x:${SURUM}`, `x:${SURUM:-1.4.2}`, `${IMAJ}`: değer betikte bilinmez); `build:` de olan servis (`image`
  orada kurulan imaja verilen addır). Geliştirme/sınama adlı dosyada çalışmaz. Görmediği: `.env` dosyasında
  `SURUM=latest` (betik `.env` açmaz), varsayılansız iç değişken (`${A:-${B}}`), taşınan etiketler (`:22`, `:stable`).
  İç içe varsayılan içten dışa açılır: `x:${A:-${B:-latest}}` bulgudur.
- `SAGLIK` yalnız `ports:`/`expose:` açan servise bakar; imajın kendi `HEALTHCHECK`'i varsa gerekçe satırı yazılır.

## .env

`ENV`: adı `.env`, `.env.<ek>`, `<ad>.env` ya da `.envrc` olan ve git'te izlenen dosya (`.example`, `.sample`,
`.template`, `.dist`, `.defaults`, `.tpl` ile biten ve `example.env` gibi örnek adları hariç). Betik dosyayı **açmaz**. Düzeltme sırası: anahtarları yenile (geçmişte
kalır) → `git rm --cached <dosya>` → `.gitignore` → `.env.example` bırak. Yalnız `.gitignore`'a eklemek,
zaten izlenen dosyayı izlemeden çıkarmaz.
