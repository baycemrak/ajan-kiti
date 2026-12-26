#!/usr/bin/env python3
"""python3 betik/test_dagitim_denetle.py — her kural için KALAN ve GEÇEN örnek, geçici dizinde sentetik dosyalarla."""
import contextlib, io, os, shutil, subprocess, sys, tempfile, unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from dagitim_denetle import denetle, main

# Sahte anahtar parça parça kurulur: bu dosyada gerçek anahtar kalıbı durmasın.
SAHTE_AWS = "AKIA" + "ABCDEFGH" * 2
SHA = "0123456789abcdef0123456789abcdef01234567"

IYI_DOCKER = """FROM node:22.11-slim AS yapi
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:22.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends tini && rm -rf /var/lib/apt/lists/*
COPY --from=yapi /app/dist /app
USER 10001
CMD ["node", "/app/index.js"]
"""

IYI_AKIS = f"""name: yayin
on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  yayin:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: ucuncu/arac@{SHA} # v2.1.0
      - name: giriş
        env:
          KAYIT_PAROLA: ${{{{ secrets.KAYIT_PAROLA }}}}
        run: echo "$KAYIT_PAROLA" | docker login -u robot --password-stdin
"""

IYI_COMPOSE = """services:
  web:
    image: ornek/web:1.4.2
    restart: unless-stopped
    ports:
      - "8080:8080"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/saglik"]
    environment:
      DB_PASSWORD: ${DB_PASSWORD}
      LOG_LEVEL: info
    depends_on:
      db:
        condition: service_healthy
  db:
    image: postgres:17.2
    restart: unless-stopped
    environment:
      - POSTGRES_PASSWORD_FILE=/run/secrets/db_parola
"""


# Bağlantı adresi parça parça kurulur: bu dosyada gömülü parola kalıbı durmasın.
SEMA = "postgres" + "://"

class Temel(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.d = self.gecici.name

    def tearDown(self):
        self.gecici.cleanup()

    def yaz(self, goreli, metin):
        yol = os.path.join(self.d, goreli)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(metin)
        return yol

    def kodlar(self, yol=None):
        return sorted(b.kod for b in denetle(yol or self.d)[0])

    def docker(self, metin, ignore=True):
        if ignore:
            self.yaz(".dockerignore", ".git\n.env\n")
        return self.kodlar(self.yaz("Dockerfile", metin))

    def akis(self, metin):
        return self.kodlar(self.yaz(".github/workflows/is.yml", metin))

    def compose(self, metin, ad="docker-compose.yml"):
        return self.kodlar(self.yaz(ad, metin))


class Dockerfile(Temel):
    def test_gecen_iyi_dosya(self):
        self.assertEqual(self.docker(IYI_DOCKER), [])

    def test_taban(self):
        for kotu in ("FROM node\n", "FROM node:latest\n", "FROM kayit.ornek:5000/ekip/node\n"):
            self.assertEqual(self.docker(kotu + "USER 10001\n"), ["TABAN"], kotu)
        for iyi in ("FROM node:22.11\n", "FROM node@sha256:" + "a" * 64 + "\n", "FROM scratch\n",
                    "ARG SURUM=22\nFROM node:${SURUM}\n", "FROM node:22 AS a\nFROM a\n"):
            self.assertEqual(self.docker(iyi + "USER 10001\n"), [], iyi)

    def test_kok(self):
        self.assertEqual(self.docker("FROM node:22\nCMD [\"node\"]\n"), ["KOK"])
        self.assertEqual(self.docker("FROM node:22\nUSER app\nUSER root\n"), ["KOK"])
        self.assertEqual(self.docker("FROM node:22 AS a\nUSER app\nFROM node:22\nCOPY --from=a /x /x\n"), ["KOK"])
        self.assertEqual(self.docker("FROM node:22\nUSER root\nRUN chown -R app /app\nUSER app:app\n"), [])
        self.assertEqual(self.docker("FROM gcr.io/distroless/static:nonroot\n"), [])

    def test_add_uzak_url(self):
        self.assertEqual(self.docker("FROM alpine:3.21\nADD https://ornek.invalid/arac.tar.gz /tmp/\nUSER 1000\n"), ["ADD"])
        self.assertEqual(self.docker("FROM alpine:3.21\nADD --checksum=sha256:" + "b" * 64 +
                                     " https://ornek.invalid/arac.tar.gz /tmp/\nUSER 1000\n"), [])
        self.assertEqual(self.docker("FROM alpine:3.21\nADD yerel.tar.gz /opt/\nUSER 1000\n"), [])

    def test_sir_arg_env(self):
        self.assertEqual(self.docker("FROM alpine:3.21\nARG NPM_TOKEN\nENV DB_PASSWORD=x API_URL=y\nUSER 1000\n"), ["SIR", "SIR"])
        self.assertEqual(self.docker("ARG GITHUB_TOKEN\nFROM alpine:3.21\nUSER 1000\n"), ["SIR"])
        self.assertEqual(self.docker("FROM alpine:3.21\nENV DB_PASSWORD_FILE=/run/secrets/db PORT=8080\n"
                                     "RUN --mount=type=secret,id=npm_token npm ci\nUSER 1000\n"), [])

    def test_sir_turkce_adlar(self):
        for ad in ("API_ANAHTARI", "GIZLI_ANAHTAR", "ODEME_GIZLI", "ERISIM_BELIRTECI"):
            with self.subTest(ad):
                self.assertEqual(self.docker(f"FROM alpine:3.21\nARG {ad}\nUSER 1000\n"), ["SIR"])
        self.assertEqual(self.docker("FROM alpine:3.21\nENV ANAHTAR_KELIME=ekmek ANAHTAR_KELIMELER=un,su GIZLILIK_SURUMU=3 "
                                     "ANAHTAR_FILE=/run/secrets/anahtar\nUSER 1000\n"), [])

    def test_kok_takma_addan_miras(self):
        self.assertEqual(self.docker("FROM node:22 AS taban\nUSER node\nFROM taban\nCMD [\"node\"]\n"), [])
        self.assertEqual(self.docker("FROM gcr.io/distroless/static:nonroot AS taban\nFROM taban\n"), [])
        self.assertEqual(self.docker("FROM node:22 AS taban\nRUN true\nFROM taban\nCMD [\"node\"]\n"), ["KOK"])
        self.assertEqual(self.docker("FROM node:22 AS taban\nUSER node\nFROM taban\nUSER root\n"), ["KOK"])

    def test_sir_adi_ayar_ekleri_sir_degil(self):
        self.assertEqual(self.docker("FROM alpine:3.21\nENV ACCESS_TOKEN_EXPIRE_MINUTES=30 JWT_SECRET_ALGORITHM=HS256 TOKEN_TTL=60 "
                                     "API_KEY_HEADER=X-Key SECRET_NAME=uyg TOKEN_URL=https://kimlik.ornek.invalid/t "
                                     "PASSWORD_MIN_LENGTH=12 TOKEN_EXPIRY=7d SESSION_TOKEN_SECONDS=30\nUSER 1000\n"), [])

    def test_sir_baglanti_adresinde_parola(self):
        adres = SEMA + "uyg:" + "GizliParola9" + "@db:5432/uyg"
        yol = self.yaz("Dockerfile", f"FROM alpine:3.21\nENV DATABASE_URL={adres}\nENV REDIS_URL redis://:{'GizliParola9'}@onbellek:6379\n"
                                     "ENV ORTAM_URL=" + SEMA + "uyg:${DB_PAROLA}@db/uyg ACIK_URL=https://ornek.invalid:8443/yol\nUSER 1000\n")
        self.yaz(".dockerignore", "\n")
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            main([yol])
        self.assertEqual([s.split(": ")[0].rsplit(":", 1)[1] for s in cikti.getvalue().splitlines() if " SIR " in s], ["2", "3"])
        self.assertNotIn("GizliParola9", cikti.getvalue())

    def test_sir_degeri_yazdirilmaz(self):
        yol = self.yaz("Dockerfile", f"FROM alpine:3.21\nENV AWS_ANAHTAR={SAHTE_AWS}\nUSER 1000\n")
        self.yaz(".dockerignore", "\n")
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            kod = main([yol])
        self.assertEqual(kod, 1)
        self.assertIn(":2: SIR AWS erişim anahtarı", cikti.getvalue())
        self.assertNotIn(SAHTE_AWS, cikti.getvalue())

    def test_dockerignore(self):
        self.assertEqual(self.docker("FROM alpine:3.21\nUSER 1000\n", ignore=False), ["IGNORE"])
        self.yaz("Dockerfile.dockerignore", ".git\n")
        self.assertEqual(self.docker("FROM alpine:3.21\nUSER 1000\n", ignore=False), [])

    def test_dockerignore_compose_baglaminda_aranir(self):
        # Dockerfile alt klasörde, yapı bağlamı compose'da başka klasör: .dockerignore bağlamda aranır
        self.yaz("uyg/api/Dockerfile", IYI_DOCKER)
        self.yaz("altyapi/docker-compose.dev.yml", "services:\n  api:\n    build:\n      context: ..\n      dockerfile: uyg/api/Dockerfile\n")
        self.assertEqual(self.kodlar(), ["IGNORE"])
        self.yaz(".dockerignore", ".git\n.env\n")
        self.assertEqual(self.kodlar(), [])
        self.yaz("uyg/web/.dockerignore", ".git\n")  # Dockerfile'ın yanında var ama bağlam başka klasör: orada yok
        self.yaz("uyg/web/Dockerfile", IYI_DOCKER)
        self.yaz("compose.dev.yaml", "services:\n  web:\n    build:\n      context: ./kaynak\n      dockerfile: ../uyg/web/Dockerfile\n")
        self.assertEqual(self.kodlar(), ["IGNORE"])

    def test_onbellek(self):
        self.assertEqual(self.docker("FROM node:22\nCOPY . .\nRUN npm ci\nUSER 1000\n"), ["ONBELLEK"])
        self.assertEqual(self.docker("FROM python:3.13\nCOPY . /app\nRUN pip install --no-cache-dir -r requirements.txt\nUSER 1000\n"),
                         ["ONBELLEK"])
        self.assertEqual(self.docker("FROM debian:12\nRUN apt-get update\nRUN apt-get install -y curl\nUSER 1000\n"), ["ONBELLEK"])
        self.assertEqual(self.docker("FROM python:3.13\nCOPY . /app\nRUN pip install /app\nUSER 1000\n"), [])
        self.assertEqual(self.docker("FROM debian:12\nRUN apt-get update \\\n && apt-get install -y curl\nUSER 1000\n"), [])

    def test_kabul_ust_satirda(self):
        self.assertEqual(self.docker("FROM alpine:3.21\n# dagitim-kabul: bağlantı noktası 80 için kök gerekli, konteyner salt okunur\nUSER root\n"), [])
        self.assertEqual(self.docker("FROM alpine:3.21\n# dagitim-kabul:\nUSER root\n"), ["KOK"])


class Akis(Temel):
    def test_gecen_iyi_akis(self):
        self.assertEqual(self.akis(IYI_AKIS), [])

    def test_sabit(self):
        self.assertEqual(self.akis(IYI_AKIS.replace(f"ucuncu/arac@{SHA}", "ucuncu/arac@v2")), ["SABIT"])
        self.assertEqual(self.akis(IYI_AKIS.replace(f"ucuncu/arac@{SHA}", "ucuncu/arac/.github/workflows/x.yml@main")), ["SABIT"])
        self.assertEqual(self.akis(IYI_AKIS.replace(f"ucuncu/arac@{SHA}", "docker://alpine:3.21")), ["SABIT"])
        self.assertEqual(self.akis(IYI_AKIS.replace(f"ucuncu/arac@{SHA}", "./.github/actions/yerel")), [])

    def test_pull_request_target(self):
        prt = IYI_AKIS.replace("  push:\n    branches: [main]\n", "  pull_request_target:\n")
        self.assertEqual(self.akis(prt), ["PRT"])
        kotu = prt.replace("      - uses: actions/checkout@v4\n",
                           "      - uses: actions/checkout@v4\n        with:\n          ref: ${{ github.event.pull_request.head.sha }}\n")
        b = denetle(self.yaz(".github/workflows/is.yml", kotu))[0]
        self.assertEqual([x.kod for x in b], ["PRT"])
        self.assertIn("yabancı PR'ın kodu", b[0].mesaj)
        self.assertEqual(self.akis(prt.replace("      - uses: actions/checkout@v4\n", "")), [])

    def test_yetki(self):
        self.assertEqual(self.akis(IYI_AKIS.replace("permissions:\n  contents: read\n", "")), ["YETKI"])
        self.assertEqual(self.akis(IYI_AKIS.replace("permissions:\n  contents: read\n", "permissions: write-all\n")), ["YETKI"])
        is_duzeyi = IYI_AKIS.replace("permissions:\n  contents: read\n", "").replace(
            "    timeout-minutes: 15\n", "    timeout-minutes: 15\n    permissions:\n      contents: read\n")
        self.assertEqual(self.akis(is_duzeyi), [])

    def test_yanki(self):
        boru = '        run: echo "$KAYIT_PAROLA" | docker login -u robot --password-stdin\n'
        for kotu in ('        run: echo "$KAYIT_PAROLA"\n', '        run: |\n          set -e\n          echo "parola=${{ secrets.KAYIT_PAROLA }}"\n',
                     '        run: printf "%s" "${KAYIT_PAROLA}"\n'):
            self.assertEqual(self.akis(IYI_AKIS.replace(boru, kotu)), ["YANKI"], kotu)
        for iyi in ('        run: echo "::add-mask::$KAYIT_PAROLA"\n', '        run: echo "$KAYIT_PAROLA" > "$RUNNER_TEMP/parola"\n',
                    '        run: echo "giriş yapılıyor"\n'):
            self.assertEqual(self.akis(IYI_AKIS.replace(boru, iyi)), [], iyi)

    def test_yanki_boru_yalniz_tuketiciye_muaf(self):
        boru = '        run: echo "$KAYIT_PAROLA" | docker login -u robot --password-stdin\n'
        for kotu in ('        run: echo "${{ secrets.KAYIT_PAROLA }}" | base64\n', '        run: echo "$KAYIT_PAROLA" | rev\n',
                     '        run: echo "$KAYIT_PAROLA" | sed "s/./& /g"\n', '        run: echo "$KAYIT_PAROLA" | tee parola.txt\n',
                     '        run: echo "$KAYIT_PAROLA" || true\n'):
            self.assertEqual(self.akis(IYI_AKIS.replace(boru, kotu)), ["YANKI"], kotu)
        for iyi in ('        run: echo "$KAYIT_PAROLA" | gh auth login --with-token\n', '        run: echo "$KAYIT_PAROLA" | base64 -d > anahtar.p12\n',
                    '        run: echo "$KAYIT_PAROLA" | base64 -d | docker login -u robot --password-stdin\n',
                    '        run: echo "$KAYIT_PAROLA" | ssh-add -\n'):
            self.assertEqual(self.akis(IYI_AKIS.replace(boru, iyi)), [], iyi)

    def test_zaman(self):
        self.assertEqual(self.akis(IYI_AKIS.replace("    timeout-minutes: 15\n", "")), ["ZAMAN"])
        cagri = "on: push\npermissions: {}\njobs:\n  cagir:\n    uses: ./.github/workflows/ortak.yml\n"
        self.assertEqual(self.akis(cagri), [])


class Compose(Temel):
    def test_gecen_iyi_dosya(self):
        self.assertEqual(self.compose(IYI_COMPOSE), [])

    def test_taban_latest_ve_etiketsiz(self):
        for imaj in ("ornek/web:latest", "ornek/web", "kayit.ornek.test:5000/web", '"ornek/web:latest"',
                     "ornek/web:${SURUM:-latest}", "ornek/web:${SURUM-latest}", "${KAYIT}/web"):
            self.assertEqual(self.compose(IYI_COMPOSE.replace("ornek/web:1.4.2", imaj)), ["TABAN"], imaj)
        b = denetle(self.yaz("docker-compose.yml", IYI_COMPOSE.replace("ornek/web:1.4.2", "ornek/web:latest")))[0][0]
        self.assertEqual((b.satir, b.kod), (3, "TABAN"))
        self.assertIn("servis web", b.mesaj)

    def test_taban_gecen_ozet_degisken_ve_build(self):
        ozet = "ornek/web@sha256:" + "ab" * 32
        for imaj in (ozet, "ornek/web:1.4.2@sha256:" + "ab" * 32, "ornek/web:${SURUM}", "ornek/web:${SURUM:-1.4.2}",
                     "ornek/web:$SURUM", "${WEB_IMAJ}", "${WEB_IMAJ:-ornek/web:1.4.2}", "kayit.ornek.test:5000/web:1.4.2",
                     "ornek/web:${SURUM:?surum ver}"):
            self.assertEqual(self.compose(IYI_COMPOSE.replace("ornek/web:1.4.2", imaj)), [], imaj)
        # build: olan serviste image, kurulan imaja verilen addır
        self.assertEqual(self.compose(IYI_COMPOSE.replace("    image: ornek/web:1.4.2\n", "    image: ornek/web\n    build: .\n")), [])

    def test_taban_kabul_ve_gelistirme_dosyasi(self):
        kabul = IYI_COMPOSE.replace("    image: ornek/web:1.4.2\n",
                                    "    # dagitim-kabul: hazırlık ortamı her gece son imajı çeker\n    image: ornek/web:latest\n")
        kalan, kabul_edilen, _, _ = denetle(self.yaz("docker-compose.yml", kabul))
        self.assertEqual((kalan, [b.kod for b in kabul_edilen]), ([], ["TABAN"]))
        ham = IYI_COMPOSE.replace("ornek/web:1.4.2", "ornek/web:latest")
        self.assertEqual(self.compose(ham, "compose.dev.yaml"), [])
        self.assertEqual(self.compose(ham, "docker-compose.latest.yml"), ["TABAN"])

    def test_saglik(self):
        self.assertEqual(self.compose(IYI_COMPOSE.replace(
            '    healthcheck:\n      test: ["CMD", "curl", "-f", "http://localhost:8080/saglik"]\n', "")), ["SAGLIK"])
        self.assertEqual(self.compose(IYI_COMPOSE.replace(
            "    depends_on:\n      db:\n        condition: service_healthy\n", "    depends_on:\n      - db\n")), ["SAGLIK"])

    def test_yeniden(self):
        self.assertEqual(self.compose(IYI_COMPOSE.replace("    image: postgres:17.2\n    restart: unless-stopped\n",
                                                          "    image: postgres:17.2\n")), ["YENIDEN"])
        kabul = IYI_COMPOSE + "  goc:  # dagitim-kabul: tek seferlik şema işi, yeniden başlamamalı\n    image: ornek/goc:1.4.2\n"
        self.assertEqual(self.compose(kabul), [])
        yigin = IYI_COMPOSE + "  isci:\n    image: ornek/isci:1\n    deploy:\n      restart_policy:\n        condition: on-failure\n"
        self.assertEqual(self.compose(yigin), [])

    def test_sir_duz_yazi(self):
        self.assertEqual(self.compose(IYI_COMPOSE.replace("DB_PASSWORD: ${DB_PASSWORD}", "DB_PASSWORD: kedi-kopek-17")), ["SIR"])
        self.assertEqual(self.compose(IYI_COMPOSE.replace("- POSTGRES_PASSWORD_FILE=/run/secrets/db_parola",
                                                          "- POSTGRES_PASSWORD=kedi-kopek-17")), ["SIR"])
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            main([os.path.join(self.d, "docker-compose.yml")])
        self.assertIn("POSTGRES_PASSWORD düz yazı", cikti.getvalue())
        self.assertNotIn("kedi-kopek-17", cikti.getvalue())

    def test_sir_adi_ayar_eki_ve_baglanti_adresi(self):
        self.assertEqual(self.compose(IYI_COMPOSE.replace("LOG_LEVEL: info", "ACCESS_TOKEN_EXPIRE_MINUTES: 30")), [])
        adres = SEMA + "uyg:" + "GizliParola9" + "@db:5432/uyg"
        self.assertEqual(self.compose(IYI_COMPOSE.replace("LOG_LEVEL: info", "DATABASE_URL: " + adres)), ["SIR"])
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            main([os.path.join(self.d, "docker-compose.yml")])
        self.assertIn("DATABASE_URL", cikti.getvalue())
        self.assertNotIn("GizliParola9", cikti.getvalue())
        self.assertEqual(self.compose(IYI_COMPOSE.replace("LOG_LEVEL: info", "DATABASE_URL: " + SEMA + "uyg:${DB_PASSWORD}@db:5432/uyg")), [])
        self.assertEqual(self.compose(IYI_COMPOSE.replace("LOG_LEVEL: info", "SAGLIK_URL: http://web:8080/saglik")), [])

    def test_gelistirme_adi_ayracla_sinirli(self):
        ham = "services:\n  db:\n    image: postgres:17.2\n    ports: ['5432:5432']\n    environment:\n      POSTGRES_PASSWORD: yerel-parola\n"
        for ad in ("docker-compose.latest.yml", "compose.contest.yaml", "docker-compose.devops-prod.yml"):
            self.assertEqual(self.compose(ham, ad), ["SAGLIK", "SIR", "YENIDEN"], ad)
            os.remove(os.path.join(self.d, ad))
        for ad in ("compose.override.yaml", "docker-compose.local.yml", "docker-compose-test.yml", "docker-compose.development.yml",
                   "dev.compose.yml"):
            self.assertEqual(self.compose(ham, ad), [], ad)
            os.remove(os.path.join(self.d, ad))

    def test_gelistirme_dosyasi_atlanir(self):
        ham = "services:\n  db:\n    image: postgres:17.2\n    ports: ['5432:5432']\n    environment:\n      POSTGRES_PASSWORD: yerel-parola\n"
        self.assertEqual(self.compose(ham, "docker-compose.dev.yml"), [])
        self.assertEqual(self.compose(ham, "docker-compose.yml"), ["SAGLIK", "SIR", "YENIDEN"])


    def test_sinama_dosyasi_atlanir(self):
        ham = "services:\n  db:\n    image: postgres:17.2\n    ports: ['5432:5432']\n    environment:\n      POSTGRES_PASSWORD: yerel-parola\n"
        for ad in ("compose.ci.yaml", "docker-compose.e2e.yml", "docker-compose_quality.yml", "acceptance.compose.yaml", "docker-compose.qa.yml"):
            self.assertEqual(self.compose(ham, ad), [], ad)
            os.remove(os.path.join(self.d, ad))
        for ad in ("compose.circle.yaml", "docker-compose.qa2prod.yml"):
            self.assertEqual(self.compose(ham, ad), ["SAGLIK", "SIR", "YENIDEN"], ad)
            os.remove(os.path.join(self.d, ad))

    def test_katman_parcasi_tam_servis_degil(self):
        # image/build/extends taşımayan servis, başka dosyadaki tanımın üstüne binen parçadır: tek başına çalışmaz
        katman = ("services:\n  web:\n    ports: !override ['127.0.0.1:18080:8080']\n  db:\n    ports: !reset []\n"
                  "    environment:\n      LOG_LEVEL: debug\n  onbellek:\n    image: redis:7.4\n    ports: ['6379:6379']\n")
        b = denetle(self.yaz("compose.tek-sunucu.yaml", katman))[0]
        self.assertEqual(sorted((x.kod, x.satir) for x in b), [("SAGLIK", 8), ("YENIDEN", 8)])  # yalnız tam servis onbellek
        sirli = "services:\n  web:\n    environment:\n      DB_PASSWORD: kedi-kopek-17\n"
        self.assertEqual(self.compose(sirli, "compose.ek.yaml"), ["SIR"])  # parçada da düz yazı sır aranır

    def test_taban_ic_ice_varsayilan(self):
        self.assertEqual(self.compose(IYI_COMPOSE.replace("ornek/web:1.4.2", "ornek/web:${A:-${B:-latest}}")), ["TABAN"])
        for imaj in ("ornek/web:${A:-${B:-1.4.2}}", "ornek/web:${A:-${B}}"):
            self.assertEqual(self.compose(IYI_COMPOSE.replace("ornek/web:1.4.2", imaj)), [], imaj)

    def test_capa_ile_gelen_imaj_tam_servistir(self):
        # `<<: *taban` ile imajını çapadan alan servis katman parçası değildir; çapanın alanları servise sayılır
        capali = ("x-taban: &taban\n  image: ornek/app\nservices:\n  web:\n    <<: *taban\n    ports: [\"80:80\"]\n"
                  "    depends_on: [db]\n  db:\n    image: postgres:16\n    restart: always\n")
        b = denetle(self.yaz("docker-compose.yml", capali))[0]
        self.assertEqual(sorted((x.kod, x.satir) for x in b), [("SAGLIK", 4), ("SAGLIK", 7), ("TABAN", 2), ("YENIDEN", 4)])
        self.assertTrue(all("servis web" in x.mesaj for x in b))
        # çapa restart, healthcheck ve sürümlü imaj taşıyorsa bulgu yok; çapadaki düz yazı sır serviste de görünür
        tam = ("x-taban: &taban\n  image: ornek/app:1.4.2\n  restart: unless-stopped\n  healthcheck:\n"
               "    test: [\"CMD\", \"true\"]\nservices:\n  web:\n    <<: *taban\n    ports: [\"80:80\"]\n")
        self.assertEqual(self.compose(tam), [])
        self.assertEqual(self.compose(tam.replace("  restart: unless-stopped\n",
                                                  "  restart: unless-stopped\n  environment:\n    DB_PASSWORD: kedi-kopek-17\n")), ["SIR"])
        # çözülemeyen `<<` (satır içi eşleme): servis yine parça sayılmaz
        self.assertEqual(self.compose("services:\n  web:\n    <<: {image: ornek/app:1}\n    ports: ['80:80']\n"), ["SAGLIK", "YENIDEN"])

    def test_build_args_baglami_ezmez(self):
        # build.args altındaki `context` / `dockerfile` adlı argüman yapı bağlamı değildir: .dockerignore kökte aranır
        self.yaz("docker/Dockerfile", IYI_DOCKER)
        self.yaz(".dockerignore", ".git\n")
        self.yaz("docker-compose.yml", "services:\n  web:\n    build:\n      context: .\n      dockerfile: docker/Dockerfile\n"
                                       "      args:\n        context: docker\n        dockerfile: yok.Dockerfile\n    restart: always\n")
        self.assertEqual(self.kodlar(), [])
        os.remove(os.path.join(self.d, ".dockerignore"))
        self.assertEqual(self.kodlar(), ["IGNORE"])


@unittest.skipUnless(shutil.which("git"), "git yok")
class EnvIzleme(Temel):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", self.d], check=True)

    def test_kalan_env_izleniyor_ve_dosya_acilmaz(self):
        self.yaz(".env", f"ANAHTAR={SAHTE_AWS}\n")
        self.yaz("api/.env.production", "X=1\n")
        subprocess.run(["git", "-C", self.d, "add", "-f", ".env", "api/.env.production"], check=True)
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            kod = main([self.d])
        self.assertEqual(kod, 1)
        self.assertEqual(cikti.getvalue().count(" ENV "), 2)
        self.assertNotIn(SAHTE_AWS, cikti.getvalue())

    def test_kalan_env_uzantili_ve_envrc(self):
        adlar = ["prod.env", "secrets.env", ".envrc", "api/canli.env"]
        gecen = ["example.env", "ortam.env.example", "envoy.yaml", "sample.env"]
        for ad in adlar + gecen:
            self.yaz(ad, "X=1\n")
        subprocess.run(["git", "-C", self.d, "add", "-f"] + adlar + gecen, check=True)
        self.assertEqual(sorted(os.path.relpath(b.yol, self.d) for b in denetle(self.d)[0] if b.kod == "ENV"), sorted(adlar))

    def test_gecen_ornek_dosya_ve_izlenmeyen_env(self):
        self.yaz(".env", "X=1\n")
        self.yaz(".env.example", "X=\n")
        subprocess.run(["git", "-C", self.d, "add", ".env.example"], check=True)
        self.assertEqual(self.kodlar(), [])


class KomutSatiri(Temel):
    def calistir(self, *arg):
        cikti, hata = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(hata):
            kod = main(list(arg))
        return kod, cikti.getvalue(), hata.getvalue()

    def test_denetlenecek_dosya_yoksa_2(self):
        self.yaz("README.md", "x\n")
        kod, _, hata = self.calistir(self.d)
        self.assertEqual(kod, 2)
        self.assertIn("denetlenecek dosya bulunamadı", hata)

    def test_yol_yoksa_2(self):
        self.assertEqual(self.calistir(os.path.join(self.d, "yok"))[0], 2)

    def test_klasor_taramasi_ve_ozet(self):
        self.yaz("Dockerfile", IYI_DOCKER)
        self.yaz(".dockerignore", ".git\n")
        self.yaz(".github/workflows/yayin.yml", IYI_AKIS)
        self.yaz("docker-compose.yml", IYI_COMPOSE)
        self.yaz("node_modules/paket/Dockerfile", "FROM node\n")  # bağımlılık klasörü taranmaz
        kod, cikti, _ = self.calistir(self.d)
        self.assertEqual(kod, 0, cikti)
        self.assertIn("Dockerfile 1 · iş akışı 1 · compose 1", cikti)
        self.yaz("servis/Dockerfile", "FROM node\n")
        kod, cikti, _ = self.calistir(self.d)
        self.assertEqual(kod, 1)
        self.assertEqual(sorted(s.split(": ")[1].split()[0] for s in cikti.splitlines() if "servis/Dockerfile" in s),
                         ["IGNORE", "KOK", "TABAN"])


    def test_ic_calisma_agaci_atlanir(self):
        # .git'i olan alt klasör ayrı çalışma ağacıdır (worktree, alt modül): aynı dosyalar ikinci kez sayılmaz
        self.yaz("Dockerfile", IYI_DOCKER)
        self.yaz(".dockerignore", ".git\n")
        self.yaz(".ajan/agaclar/dal-1/.git", "gitdir: /baska/yer\n")
        self.yaz(".ajan/agaclar/dal-1/Dockerfile", "FROM node\n")
        self.assertEqual(self.calistir(self.d)[0], 1)  # kök depo değil (depolar klasörü): alt klasörler taranır
        self.yaz(".git/HEAD", "ref: refs/heads/main\n")
        kod, cikti, _ = self.calistir(self.d)
        self.assertEqual(kod, 0, cikti)
        self.assertIn("Dockerfile 1 ·", cikti)
        self.assertIn("BİLGİ", cikti)
        self.assertIn("1 iç çalışma ağacı atlandı", cikti)
        kod, cikti, _ = self.calistir(os.path.join(self.d, ".ajan/agaclar/dal-1"))  # kökü açıkça verilirse denetlenir
        self.assertEqual(kod, 1)

    def test_ic_agactaki_dockerfile_compose_kuruyorsa_taranir(self):
        # kökteki compose `build: ./servis` ile kendi .git'i olan klasörü kuruyorsa o Dockerfile dağıtımın parçasıdır
        self.yaz(".git/HEAD", "ref: refs/heads/main\n")
        self.yaz("servis/.git", "gitdir: /baska/yer\n")
        self.yaz("servis/Dockerfile", "FROM node\nARG DB_" + "PASSWORD\nCOPY . .\nRUN npm install\n")
        self.yaz("servis/diger/Dockerfile", "FROM node\n")  # compose'un göstermediği dosya atlanmış kalır
        self.yaz("docker-compose.yml", "services:\n  api:\n    build: ./servis\n    restart: always\n")
        kod, cikti, _ = self.calistir(self.d)
        self.assertEqual(kod, 1, cikti)
        self.assertEqual(sorted(s.split(": ")[1].split()[0] for s in cikti.splitlines() if "servis/Dockerfile" in s),
                         ["IGNORE", "KOK", "ONBELLEK", "SIR", "TABAN"])
        self.assertNotIn("diger", cikti)
        self.assertIn("Dockerfile 1 ·", cikti)
        self.assertIn("1 iç çalışma ağacı atlandı", cikti)

if __name__ == "__main__":
    unittest.main()
