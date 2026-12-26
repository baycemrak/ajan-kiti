#!/usr/bin/env python3
"""python3 betik/test_log_denetle.py"""
import contextlib, io, json, os, sys, tempfile, unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from log_denetle import hassas_ad, kod_tara, log_tara, main, tckn_gecerli, iban_gecerli

# Uydurma değerler parça parça kurulur; dosyada gerçek kalıp durmasın.
GIZLI = "COK" + "GIZLI" + "-9f3a"
EPOSTA = "birisi" + "@" + "ornek.invalid"
TCKN = "1000000" + "0146"            # sağlama basamakları elle: aşağıdaki teste bak
IBAN = "TR33" + "0006100519786457841326"  # IBAN belgelerinde geçen örnek numara


def kodlar(bulgular):
    return sorted({b.kod for b in bulgular})


def py(metin):
    return kod_tara(metin, "ornek.py")


def js(metin):
    return kod_tara(metin, "ornek.ts")


class HassasAd(unittest.TestCase):
    def test_hassas(self):
        for ad in ("password", "userPassword", "api_key", "apiKey", "access_token", "Authorization",
                   "tckn", "tc_kimlik_no", "iban", "musteri_eposta", "email", "client_secret", "sifre"):
            self.assertTrue(hassas_ad(ad), ad)

    def test_zararsiz(self):
        for ad in ("token_count", "max_tokens", "password_length", "email_sent", "has_token", "tokenId",
                   "catalog", "author", "secretary", "key", "sifreleme_turu", "is_password_valid"):
            self.assertFalse(hassas_ad(ad), ad)


class PythonKod(unittest.TestCase):
    def test_yutulan_genis_except(self):
        for govde in ("pass", "...", "continue"):
            kaynak = "for x in y:\n    try:\n        f()\n    except Exception:\n        %s\n" % govde
            self.assertEqual(kodlar(py(kaynak)), ["YUT"], govde)
        self.assertEqual(kodlar(py("try:\n    f()\nexcept:\n    pass\n")), ["YUT"])
        self.assertEqual(py("try:\n    f()\nexcept:\n    pass\n")[0].satir, 3)

    def test_yutulan_suppress(self):
        self.assertEqual(kodlar(py("import contextlib\nwith contextlib.suppress(Exception):\n    f()\n")), ["YUT"])

    def test_yutulmayan(self):
        # dar istisna bilinçli karardır; genişi işleyen ya da yeniden fırlatan da temiz
        self.assertEqual(py("try:\n    f()\nexcept FileNotFoundError:\n    pass\n"), [])
        self.assertEqual(py("try:\n    f()\nexcept Exception:\n    log.exception('olay')\n    raise\n"), [])
        self.assertEqual(py("import contextlib\nwith contextlib.suppress(KeyError):\n    f()\n"), [])

    def test_yutulan_muafiyet(self):
        self.assertEqual(py("try:\n    f()\nexcept Exception:  # log-denetle: yoksay kapanışta zaten ölüyoruz\n    pass\n"), [])
        self.assertEqual(py("try:\n    f()\nexcept Exception:\n    pass  # log-denetle: yoksay temizlik\n"), [])

    def test_sir_loga_gidiyor(self):
        ornekler = [
            "logger.info('giris %s', password)",
            "logger.info(f'giris {user.password}')",
            "logging.error('istek', extra={'authorization': h})",
            "log.info('giris', api_key=k)",
            "print('anahtar', os.environ['API_TOKEN'])",
            "self.logger.warning('musteri %s', musteri.tckn)",
            "logger.debug('odeme', extra={'iban': hesap, 'tutar': 5})",
            "logger.info('kayit ' + eposta)",
        ]
        for satir in ornekler:
            self.assertIn("SIR", kodlar(py(satir + "\n")), satir)

    def test_sir_degil(self):
        ornekler = [
            "logger.info('parola sıfırlama e-postası gönderildi', extra={'kullanici_id': kid})",
            "logger.info('token var mi', extra={'var': token is not None})",
            "logger.info('token', extra={'uzunluk': len(token)})",
            "logger.info('giris', extra={'parola': maskele(parola)})",
            "logger.info('kullanim', extra={'max_tokens': max_tokens, 'token_count': n})",
            "logger.info('durum', extra={'token': 'var' if token else 'yok'})",
            "math.log(password_strength)",
            "catalog.info(token)",
            "token = oku()",
        ]
        for satir in ornekler:
            self.assertEqual(py(satir + "\n"), [], satir)

    def test_sir_muafiyet(self):
        self.assertEqual(py("print(token)  # log-denetle: yoksay CLI kullanıcıya kendi anahtarını gösterir\n"), [])
        self.assertEqual(py("logger.info(\n    'x', extra={'email': e},  # log-denetle: yoksay hash'li\n)\n"), [])

    def test_sir_degeri_yazilmaz(self):
        kaynak = "token = '%s'\nlogger.info('t', extra={'token': token})\nprint('%s', token)\n" % (GIZLI, GIZLI)
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "a.py")
            with open(yol, "w", encoding="utf-8") as f:
                f.write(kaynak)
            cikti = io.StringIO()
            with contextlib.redirect_stdout(cikti):
                kod = main(["kod", yol])
        self.assertEqual(kod, 1)
        self.assertIn("token", cikti.getvalue())
        self.assertNotIn(GIZLI, cikti.getvalue())

    def test_duz_metin_log(self):
        for satir in ("logger.info(f'siparis {sid} alindi')", "logger.error('hata: ' + str(e))",
                      "logger.info('siparis %s' % sid)", "logger.info('siparis {}'.format(sid))"):
            self.assertEqual(kodlar(py(satir + "\n")), ["DUZ"], satir)

    def test_duz_degil(self):
        for satir in ("logger.info('siparis_alindi', extra={'siparis_id': sid})", "logger.info('siparis %s', sid)",
                      "logger.info(f'sabit metin')", "print(f'toplam {n} dosya')",
                      "logger.info(f'siparis {sid}')  # log-denetle: yoksay eski biçim, 2027'de taşınacak"):
            self.assertEqual(py(satir + "\n"), [], satir)

    def test_print_ile_hata(self):
        kaynak = "try:\n    f()\nexcept ValueError as e:\n    print('olmadi', e)\n"
        b = py(kaynak)
        self.assertEqual(kodlar(b), ["PRINT"])
        self.assertEqual(b[0].satir, 4)
        for donus in ("return 0", "return None", "return True", "return sayi"):  # çıkış kodu değil: hata sürüp gidiyor
            self.assertEqual(kodlar(py(kaynak + "    %s\n" % donus)), ["PRINT"], donus)

    def test_print_ile_hata_degil(self):
        for govde in ("print('olmadi', e, file=sys.stderr)", "print('olmadi', e)\n    raise",
                      "print('olmadi', e)\n    sys.exit(1)", "logger.exception('islem_basarisiz')",
                      "print('olmadi', e)  # log-denetle: yoksay etkileşimli araç"):
            self.assertEqual(py("try:\n    f()\nexcept ValueError as e:\n    %s\n" % govde), [], govde)
        self.assertEqual(py("print('tamam')\n"), [])

    def test_print_cikis_kodu_yalniz_giris_fonksiyonunda(self):
        govde = "    try:\n        f()\n    except ValueError as e:\n        print('HATA:', e)\n        return %s\n"
        for ad in ("main", "_main", "cli"):  # komut satırı aracı: iletiyi basıp sıfır olmayan çıkış koduyla dönüyor
            for donus in ("2", "1", "-1"):
                self.assertEqual(py("def %s(argv=None):\n" % ad + govde % donus), [], (ad, donus))
        self.assertEqual(kodlar(py("def main():\n" + govde % "0")), ["PRINT"])
        for donus in ("1", "2", "-1"):  # iş fonksiyonunda sayı çıkış kodu değil değerdir: hata sürüp gidiyor
            self.assertEqual(kodlar(py("def stok_sayisi(urun):\n" + govde % donus)), ["PRINT"], donus)
        ic = "def main():\n    def oku(yol):\n" + "".join("    " + s + "\n" for s in (govde % "1").splitlines())
        self.assertEqual(kodlar(py(ic)), ["PRINT"])  # en içteki fonksiyon sayılır

    def test_bozuk_python(self):
        self.assertEqual(kodlar(py("def f(:\n")), ["OKUNAMADI"])


class JsKod(unittest.TestCase):
    def test_bos_catch(self):
        for satir in ("try { f() } catch (e) {}", "try { f() } catch {\n}", "try { f() } catch (e) {\n  // sonra bakarız\n}",
                      "f().catch(() => {})", "f().catch((e) => null)", "f().catch(function (e) {})"):
            self.assertEqual(kodlar(js(satir + "\n")), ["YUT"], satir)

    def test_bos_olmayan_catch(self):
        for satir in ("try { f() } catch (e) { logger.error({ err: e }, 'f_basarisiz'); throw e }",
                      "f().catch((e) => bildir(e))",
                      "try { f() } catch (e) {\n  // log-denetle: yoksay dosya yoksa varsayılan kullanılır\n}",
                      "const s = 'catch (e) {}'", "// try { f() } catch (e) {}"):
            self.assertEqual(js(satir + "\n"), [], satir)

    def test_sir(self):
        for satir in ("console.log('giris', password)", "logger.info({ token }, 'giris')",
                      "logger.info(`istek ${req.headers.authorization}`)", "log.debug({ email: user.email })",
                      "console.error('kart', kartNo)"):
            self.assertIn("SIR", kodlar(js(satir + "\n")), satir)

    def test_sir_degil(self):
        for satir in ("logger.info('password reset sent', { userId })", "logger.info({ hasToken: !!token })",
                      "logger.info({ password: '***' }, 'giris')", "logger.info({ token: mask(token) })",
                      "logger.info({ tokenCount, maxTokens })", "console.log(token) // log-denetle: yoksay yerel hata ayıklama",
                      "logger.info({ uzunluk: password.length })", "const token = oku()"):
            self.assertEqual(js(satir + "\n"), [], satir)

    def test_duz_metin_log(self):
        for satir in ("logger.info(`siparis ${id} alindi`)", "logger.error('hata: ' + err.message)"):
            self.assertEqual(kodlar(js(satir + "\n")), ["DUZ"], satir)
        for satir in ("logger.info({ siparisId: id }, 'siparis_alindi')", "logger.info(`sabit`)",
                      "console.log(`toplam ${n}`)"):
            self.assertEqual(js(satir + "\n"), [], satir)

    def test_console_log_ile_hata(self):
        b = js("try {\n  f()\n} catch (err) {\n  console.log('olmadi', err)\n}\n")
        self.assertEqual(kodlar(b), ["PRINT"])
        self.assertEqual(b[0].satir, 4)
        for govde in ("console.error('olmadi', err)", "console.log('olmadi', err); throw err",
                      "console.log('olmadi', err) // log-denetle: yoksay demo betiği"):
            self.assertEqual(js("try {\n  f()\n} catch (err) {\n  %s\n}\n" % govde), [], govde)


def satir(**alan):
    return json.dumps(alan, ensure_ascii=False)


IYI = dict(ts="2026-12-01T10:00:00Z", level="info", event="siparis_alindi", request_id="r-1")


class LogDosyasi(unittest.TestCase):
    def test_temiz(self):
        bulgular, ozet = log_tara([satir(**IYI), "", satir(**dict(IYI, level="warn"))])
        self.assertEqual(bulgular, [])
        self.assertEqual(ozet["satir"], 2)
        self.assertEqual(ozet["duzeyler"], {"info": 1, "warn": 1})

    def test_turkce_alan_adlari(self):
        self.assertEqual(log_tara([satir(zaman="2026-12-01T10:00:00+03:00", duzey="bilgi", olay="x")])[0], [])

    def test_ayristirilamayan_oran(self):
        # 3 satırdan 1'i bozuk: %33 > %1 eşiği
        bulgular, ozet = log_tara([satir(**IYI), "Traceback (most recent call last):", satir(**IYI)])
        self.assertEqual(kodlar(bulgular), ["BICIM"])
        self.assertEqual(ozet["bozuk"], 1)
        # 200 satırdan 1'i: %0,5 ≤ %1 → bulgu değil ama sayılır
        bulgular, ozet = log_tara([satir(**IYI)] * 199 + ["yarım satı"])
        self.assertEqual(bulgular, [])
        self.assertEqual(ozet["bozuk"], 1)
        # JSON ama nesne değil
        self.assertEqual(kodlar(log_tara(["[1, 2]"])[0]), ["BICIM"])

    def test_zorunlu_alan(self):
        bulgular, _ = log_tara([satir(ts=IYI["ts"], level="info"), satir(**IYI), satir(level="info", event="x")])
        self.assertEqual(kodlar(bulgular), ["EKSIK"])
        metin = " ".join(b.mesaj for b in bulgular)
        self.assertIn("olay", metin)
        self.assertIn("zaman", metin)
        self.assertNotIn("düzey", metin)

    def test_ek_zorunlu_alan(self):
        self.assertEqual(log_tara([satir(**IYI)], ek_alanlar=["request_id"])[0], [])
        self.assertEqual(kodlar(log_tara([satir(**IYI)], ek_alanlar=["sure_ms"])[0]), ["EKSIK"])

    def test_saat_dilimsiz_zaman(self):
        self.assertEqual(kodlar(log_tara([satir(**dict(IYI, ts="2026-12-01 10:00:00"))])[0]), ["ZAMAN"])
        for iyi in ("2026-12-01T10:00:00.123Z", "2026-12-01T13:00:00+03:00", 1796119200, 1796119200.5):
            self.assertEqual(log_tara([satir(**dict(IYI, ts=iyi))])[0], [], iyi)

    def test_taninmayan_duzey(self):
        self.assertEqual(kodlar(log_tara([satir(**dict(IYI, level="onemli"))])[0]), ["DUZEY"])
        _, ozet = log_tara([satir(**dict(IYI, level=50)), satir(**dict(IYI, level="ERROR"))])
        self.assertEqual(ozet["duzeyler"], {"error": 2})

    def test_izsiz_hata(self):
        hata = dict(ts=IYI["ts"], level="error", event="odeme_basarisiz")
        bulgular, _ = log_tara([satir(**hata), satir(**dict(hata, trace_id="t-9")), satir(**IYI)])
        self.assertEqual(kodlar(bulgular), ["IZSIZ"])
        self.assertIn("1/2", bulgular[0].mesaj)
        # iz kimliği olmayan bilgi satırı bulgu değildir
        self.assertEqual(log_tara([satir(ts=IYI["ts"], level="info", event="basladi")])[0], [])

    def test_tekrar_eden_hata(self):
        hata = dict(IYI, level="error", event="stok_servisi_zaman_asimi")
        self.assertEqual(log_tara([satir(**hata)] * 9)[0], [])
        bulgular, ozet = log_tara([satir(**hata)] * 10 + [satir(**dict(hata, event="baska"))])
        self.assertEqual(kodlar(bulgular), ["TEKRAR"])
        self.assertEqual(ozet["tekrar"][0], ("stok_servisi_zaman_asimi", 10))
        self.assertEqual(kodlar(log_tara([satir(**hata)] * 3, tekrar_esik=3)[0]), ["TEKRAR"])

    def test_tekrar_ilk_gectigi_satiri_gosterir(self):
        hata = dict(IYI, level="error", event="stok_servisi_zaman_asimi")
        bulgular, _ = log_tara([satir(**IYI), "", satir(**IYI)] + [satir(**hata)] * 3, tekrar_esik=3)
        self.assertEqual([(x.kod, x.satir) for x in bulgular], [("TEKRAR", 4)])

    def test_tekrar_degisken_kisim_gruplanir(self):
        # mesaja gömülü kimlik farklı olsa da aynı hata sayılır
        satirlar = [satir(**dict(IYI, level="error", event="kullanici %d bulunamadi" % (100000 + i))) for i in range(10)]
        bulgular, ozet = log_tara(satirlar)
        self.assertEqual(kodlar(bulgular), ["TEKRAR"])
        self.assertEqual(ozet["tekrar"][0][1], 10)

    def test_hassas_alan_adi(self):
        bulgular, _ = log_tara([satir(**dict(IYI, password=GIZLI)), satir(**dict(IYI, istek={"authorization": GIZLI}))])
        self.assertEqual(kodlar(bulgular), ["SIR"])
        metin = " ".join(b.mesaj for b in bulgular)
        self.assertIn("password", metin)
        self.assertIn("authorization", metin)
        self.assertNotIn(GIZLI, metin)
        # maskelenmiş ya da boş değer bulgu değildir
        self.assertEqual(log_tara([satir(**dict(IYI, password="***", token=None, email="<REDACTED>"))])[0], [])

    def test_degerde_kisisel_veri(self):
        for deger, tur in ((EPOSTA, "e-posta"), ("Bearer " + "a1B2c3D4" * 3, "taşıyıcı"), (TCKN, "TCKN"), (IBAN, "IBAN")):
            bulgular, _ = log_tara([satir(**dict(IYI, event="kayit %s icin" % deger))])
            self.assertEqual(kodlar(bulgular), ["PII"], tur)
            self.assertIn(tur, bulgular[0].mesaj)
            self.assertNotIn(deger, bulgular[0].mesaj)

    def test_degerde_kisisel_veri_degil(self):
        # sağlaması tutmayan 11 hane, kısa sayı, ms zaman damgası, sürüm
        for deger in ("12345678901", "siparis 4821", "1796119200123", "v2.3.1@uretim"):
            self.assertEqual(log_tara([satir(**dict(IYI, not_=deger))])[0], [], deger)

    def test_saglama(self):
        # TCKN 1000000014?: tekler(1,3,5,7,9. hane)=1+0+0+0+1=2 → 2*7=14; çiftler=0 → 10. hane 14%10=4;
        # ilk on hanenin toplamı 1+1+4=6 → 11. hane 6
        self.assertTrue(tckn_gecerli("10000000146"))
        self.assertFalse(tckn_gecerli("10000000147"))
        self.assertFalse(tckn_gecerli("00000000000"))
        self.assertTrue(iban_gecerli(IBAN))
        self.assertFalse(iban_gecerli(IBAN[:-1] + "7"))


class Komut(unittest.TestCase):
    def calistir(self, *arg):
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(cikti):
            kod = main(list(arg))
        return kod, cikti.getvalue()

    def test_cikis_kodlari(self):
        with tempfile.TemporaryDirectory() as d:
            iyi, kotu, log = (os.path.join(d, a) for a in ("iyi.py", "kotu.py", "uyg.log"))
            with open(iyi, "w", encoding="utf-8") as f:
                f.write("logger.info('basladi')\n")
            with open(kotu, "w", encoding="utf-8") as f:
                f.write("try:\n    f()\nexcept:\n    pass\n")
            with open(log, "w", encoding="utf-8") as f:
                f.write(satir(**dict(IYI, email=EPOSTA)) + "\n")
            self.assertEqual(self.calistir("kod", iyi)[0], 0)
            self.assertEqual(self.calistir("kod", kotu)[0], 1)
            self.assertEqual(self.calistir("kod", os.path.join(d, "yok.py"))[0], 2)
            kod, cikti = self.calistir("log", log)
            self.assertEqual(kod, 1)
            self.assertNotIn(EPOSTA, cikti)
            self.assertEqual(self.calistir("log", os.path.join(d, "yok.log"))[0], 2)

    def test_klasor_taramasi_testleri_ve_bagimliliklari_atlar(self):
        kotu = "try:\n    f()\nexcept:\n    pass\n"
        with tempfile.TemporaryDirectory() as d:
            for alt in ("node_modules/x", ".venv/lib", "src"):
                os.makedirs(os.path.join(d, alt))
            for ad in ("node_modules/x/a.py", ".venv/lib/a.py", "src/test_a.py"):
                with open(os.path.join(d, ad), "w", encoding="utf-8") as f:
                    f.write(kotu)
            self.assertEqual(self.calistir("kod", d)[0], 0)
            with open(os.path.join(d, "src/a.py"), "w", encoding="utf-8") as f:
                f.write(kotu)
            kod, cikti = self.calistir("kod", d)
            self.assertEqual(kod, 1)
            self.assertIn("src/a.py:3", cikti)

    def test_bos_log_hata(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "bos.jsonl")
            with open(yol, "w", encoding="utf-8") as f:
                f.write("\n  \n")
            kod, cikti = self.calistir("log", yol)
        self.assertEqual(kod, 2)
        self.assertIn("HATA: log boş", cikti)

    def test_ileti_ozeti_sizdirmaz_ve_uyarir(self):
        parola, ad, tel = "Hunter" + "2!", "Ayse" + " Yilmaz", "0532 111 22 33"
        ileti = "giris basarisiz tel %s parola=%s token=%s sonra kullanici %s %s" % (tel, parola, GIZLI, ad, "x" * 40)
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "uyg.jsonl")
            with open(yol, "w", encoding="utf-8") as f:
                f.write((satir(**dict(IYI, level="error", event=ileti)) + "\n") * 12)
            kod, cikti = self.calistir("log", yol)
        self.assertEqual(kod, 1)
        for gizli in (parola, GIZLI, "111 22 33", "0532", ad):  # ad 60 karakterlik kesmenin ötesinde
            self.assertNotIn(gizli, cikti)
        self.assertIn("SIR", cikti)
        self.assertIn("kişisel veri içerebilir", cikti.strip().splitlines()[-1])

    def test_duzey_olcegi_secenegi(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "uyg.jsonl")
            with open(yol, "w", encoding="utf-8") as f:
                f.write(satir(**dict(IYI, level=40)) + "\n")
            self.assertIn("warn 1", self.calistir("log", yol)[1])
            self.assertIn("error 1", self.calistir("log", yol, "--duzey-olcegi", "python")[1])


class IncelemeIkinciTur(unittest.TestCase):
    """Bağımsız incelemenin yeniden ürettiği kaçaklar; her biri düzeltmeden önce kırmızıydı."""

    def test_id_yalniz_sonda_zararsiz(self):
        for ad in ("id_token", "idToken"):
            self.assertTrue(hassas_ad(ad), ad)
        for ad in ("token_id", "tokenId", "password_id"):
            self.assertFalse(hassas_ad(ad), ad)
        self.assertIn("SIR", kodlar(py("logger.info('oidc', extra={'id_token': id_token})\n")))
        self.assertEqual(kodlar(log_tara([satir(**dict(IYI, id_token=GIZLI))])[0]), ["SIR"])

    def test_sabit_donduren_genis_except_yutar(self):
        for govde in ("return None", "return", "return False", "return []", "return {}", "return ''"):
            kaynak = "def f():\n    try:\n        g()\n    except Exception:\n        %s\n" % govde
            self.assertEqual(kodlar(py(kaynak)), ["YUT"], govde)
        # dar istisna, loglayan ya da anlamlı değer döndüren gövde yutma değildir
        for kaynak in ("def f():\n    try:\n        g()\n    except KeyError:\n        return None\n",
                       "def f():\n    try:\n        g()\n    except Exception:\n        logger.exception('x')\n        return None\n",
                       "def f():\n    try:\n        g()\n    except Exception as e:\n        return Hata(e)\n"):
            self.assertEqual(py(kaynak), [], kaynak)
        for kaynak in ("try { await g(); } catch (_) { return null; }", "try { g(); } catch { return false }",
                       "try { g(); } catch (e) {\n  return;\n}", "try { g(); } catch (e) { return []; }"):
            self.assertEqual(kodlar(js(kaynak + "\n")), ["YUT"], kaynak)
        self.assertEqual(js("try { g(); } catch (e) { return yedek(e); }\n"), [])

    def test_yut_iletisi_muafiyet_bicimini_yazar(self):
        self.assertIn("# log-denetle: yoksay <neden>", py("try:\n    f()\nexcept:\n    pass\n")[0].mesaj)
        self.assertIn("// log-denetle: yoksay <neden>", js("try { f(); } catch (e) {}\n")[0].mesaj)

    def test_bind_child_ve_headers(self):
        self.assertEqual(kodlar(py("logger.bind(password=password).info('x')\n")), ["SIR"])
        self.assertEqual(kodlar(py("logger.info('istek %s', req.headers)\n")), ["SIR"])
        self.assertEqual(kodlar(js("logger.child({ token }).info('x');\n")), ["SIR"])
        b = js("logger.info({ headers: req.headers, body: req.body }, 'istek');\n")
        self.assertEqual([(x.kod, "headers" in x.mesaj) for x in b], [("SIR", True)])
        # tek bir başlığı okumak bütün başlıkları loglamak değildir
        for temiz in ("logger.info('x', extra={'iz': req.headers.get('traceparent')})\n",
                      "logger.info('x', extra={'iz': req.headers['traceparent']})\n",
                      "logger.bind(istek_id=rid).info('x')\n"):
            self.assertEqual(py(temiz), [], temiz)
        self.assertEqual(js("logger.info({ iz: req.headers['traceparent'], h: req.headers.host }, 'x');\n"), [])

    def test_js_uclu_kosulla_sabit_sir_degil(self):
        self.assertEqual(js("logger.info({ token: token ? 'var' : 'yok' }, 'x');\n"), [])
        self.assertEqual(js("logger.info({ t: token ? 1 : 0 }, 'x');\n"), [])
        self.assertEqual(kodlar(js("logger.info({ token: token ? token : 'yok' }, 'x');\n")), ["SIR"])

    def test_python_duzey_olcegi(self):
        s = [satir(**dict(IYI, level=40)), satir(**dict(IYI, level=20))]
        self.assertEqual(log_tara(s)[1]["duzeyler"], {"warn": 1, "debug": 1})  # pino
        self.assertEqual(log_tara(s, duzey_olcegi="python")[1]["duzeyler"], {"error": 1, "info": 1})

    def test_sayi_tipinde_tckn(self):
        bulgular, _ = log_tara([satir(**dict(IYI, musteri=int(TCKN)))])
        self.assertEqual(kodlar(bulgular), ["PII"])
        self.assertEqual(log_tara([satir(**dict(IYI, sayac=12345678901, ms=1796119200123))])[0], [])

    def test_iletideki_hassas_ad(self):
        bulgular, _ = log_tara([satir(**dict(IYI, event="giris parola=%s token: %s" % (GIZLI, GIZLI)))])
        self.assertEqual(kodlar(bulgular), ["SIR"])
        metin = " ".join(b.mesaj for b in bulgular)
        self.assertIn("parola", metin)
        self.assertIn("token", metin)
        self.assertNotIn(GIZLI, metin)
        for temiz in ("parola=*** ile giris", "token_count=5", "parola sifirlandi"):
            self.assertEqual(log_tara([satir(**dict(IYI, event=temiz))])[0], [], temiz)

    def test_ozet_anahtari(self):
        hata = dict(IYI, level="error")
        # boşluklar tek boşluk, her rakam dizisi <n>, ad=değer ve kişi/sır adlı "ad: değer" çiftlerinde değer <…>
        _, ozet = log_tara([satir(**dict(hata, event="Hata:\n  x\n\tsatir   3  k=ayse musteri: Veli sure: 12 ms"))])
        self.assertEqual(ozet["tekrar"][0][0], "Hata: x satir <n> k=<…> musteri: <…> sure: <n> ms")
        _, ozet = log_tara([satir(**dict(hata, event="giris basarisiz: kullanici Ayse Yilmaz tel 0532 111"))])
        self.assertEqual(ozet["tekrar"][0][0], "giris basarisiz: kullanici <…> tel <n> <n>")
        _, ozet = log_tara([satir(**dict(hata, event="a " * 100))])
        self.assertLessEqual(len(ozet["tekrar"][0][0]), 60)


class GurultuAzaltma(unittest.TestCase):
    """Gerçek projede 322 bulgunun 278'i tek kararın tekrarıydı: özet ve tek deyimlik ayrıştırma/temizlik ayrımı."""

    def calistir(self, kaynak, *bayrak, ad="a.py"):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, ad)
            with open(yol, "w", encoding="utf-8") as f:
                f.write(kaynak)
            cikti = io.StringIO()
            with contextlib.redirect_stdout(cikti):
                kod = main(["kod", yol] + list(bayrak))
        return kod, cikti.getvalue().splitlines()

    @staticmethod
    def say(satirlar, kod):  # bulgu satırları; sondaki özet satırı sayılmaz
        return sum(("  %s " % kod) in s for s in satirlar)

    def test_js_tek_deyim_ayristirma_temizlik_bilgi(self):
        for kaynak in ("let o = {}; try { o = JSON.parse(s); } catch {}",
                       "try { return new URL(u).hostname; } catch { return null; }",
                       "try { unlinkSync(dosya); } catch {}",
                       "try {\n  fs.rmSync(d, { recursive: true });\n} catch (e) {\n  // yoksa sorun değil\n}",
                       "try { process.kill(pid, 'SIGTERM') } catch {}",
                       "try { n = parseInt(s, 10); } catch { return 0 }",
                       "try { const v = Number(x); } catch (_) {}"):
            b = js(kaynak + "\n")
            self.assertEqual(kodlar(b), ["BILGI"], kaynak)
        self.assertIn("JSON.parse", js("try { o = JSON.parse(s); } catch {}\n")[0].mesaj)
        self.assertEqual(js("try { o = JSON.parse(s); } catch {} // log-denetle: yoksay ayar yoksa boş\n"), [])

    def test_js_govdede_baska_is_varsa_yut_kalir(self):
        for kaynak in ("try { const r = await fetch(u); return JSON.parse(await r.text()); } catch { return null; }",
                       "try { return JSON.parse(await oku(u)); } catch { return null; }",
                       "try { return JSON.parse(await govde); } catch { return null; }",
                       "try { return JSON.parse(readFileSync(p, 'utf8')); } catch { return []; }",
                       "try { db.kaydet(JSON.parse(s)); } catch {}",
                       "try { JSON.parse(s); gonder(); } catch {}",
                       "try { gonder(); JSON.parse(s); } catch {}",
                       "try { unlinkSync(a); unlinkSync(b); } catch {}",
                       "try { if (x) { JSON.parse(s) } } catch {}",
                       "try { o = JSON.parse(`${await cek()}`); } catch {}",
                       "try { await fetch(new URL(u)); } catch {}",
                       "try { myJSON.parse(s); } catch {}",
                       "try { JSON.parse(s).kaydet(); } catch {}",
                       "p.then(JSON.parse).catch(() => {})",
                       "function f() { JSON.parse(s) }\ntry { g() } catch {}"):
            self.assertEqual(kodlar(js(kaynak + "\n")), ["YUT"], kaynak)

    def test_py_tek_deyim_ayristirma_temizlik_bilgi(self):
        for deyim in ("n = int(s)", "return float(s)", "veri = json.loads(metin)", "os.remove(yol)", "os.unlink(yol)",
                      "shutil.rmtree(klasor, ignore_errors=True)"):
            for istisna, govde in (("Exception", "pass"), ("", "return None"), ("Exception", "return []")):
                kaynak = "def f():\n    try:\n        %s\n    except %s:\n        %s\n" % (deyim, istisna, govde)
                kaynak = kaynak.replace("except :", "except:")
                self.assertEqual(kodlar(py(kaynak)), ["BILGI"], kaynak)
        self.assertEqual(py("try:\n    n = int(s)\nexcept Exception:  # log-denetle: yoksay boşsa 0\n    pass\n"), [])

    def test_py_govdede_baska_is_varsa_yut_kalir(self):
        for govde in ("r = requests.get(u)\n        veri = json.loads(r.text)",
                      "veri = json.loads(requests.get(u).text)",
                      "veri = json.loads(await cek(u))",
                      "veri = json.loads(yol.read_text())",
                      "os.remove(a)\n        os.remove(b)",
                      "db.yaz(int(s))",
                      "n = int(s)\n        db.yaz(n)",
                      "n = kendi.int(s)",
                      "kuyruk.remove(x)",
                      "if s:\n            n = int(s)"):
            kaynak = "async def f():\n    try:\n        %s\n    except Exception:\n        pass\n" % govde
            self.assertEqual(kodlar(py(kaynak)), ["YUT"], govde)

    def test_bilgi_cikis_kodunu_etkilemez_ve_ozet_satirinda_sayilir(self):
        kaynak = "try:\n    n = int(s)\nexcept Exception:\n    pass\n"
        kod, satirlar = self.calistir(kaynak)
        self.assertEqual(kod, 0)
        self.assertEqual(len(satirlar), 1)  # BILGI satırı varsayılan çıktıda yok, yalnız sayısı
        self.assertIn("BILGI 1", satirlar[-1])
        self.assertIn("1 satır özetlendi", satirlar[-1])
        kod, satirlar = self.calistir(kaynak, "--hepsi")
        self.assertEqual(kod, 0)
        self.assertEqual(len(satirlar), 2)
        self.assertIn("a.py:3  BILGI", satirlar[0])
        # gerçek bulgu varsa çıkış yine 1
        self.assertEqual(self.calistir(kaynak + "try:\n    f()\nexcept:\n    pass\n")[0], 1)

    def test_cok_tekrarlayan_kural_ozetlenir(self):
        kaynak = "".join("logger.info(f'siparis {s%d}')\n" % i for i in range(14))
        kaynak += "try:\n    f()\nexcept:\n    pass\n"
        kod, satirlar = self.calistir(kaynak)
        self.assertEqual(kod, 1)
        self.assertEqual([s.split()[0] for s in satirlar if "  DUZ " in s],
                         [satirlar[0].split(":")[0] + ":%d" % n for n in (1, 2, 3)])
        self.assertEqual(self.say(satirlar, "YUT"), 1)  # asıl bulgu gürültüde kaybolmaz
        ozet = [s for s in satirlar if "yerde daha" in s]
        self.assertEqual(len(ozet), 1)
        self.assertIn("DUZ", ozet[0])
        self.assertIn("11 yerde daha", ozet[0])
        self.assertIn("1 dosya", ozet[0])
        self.assertIn("logger", ozet[0])  # kök neden cümlesi
        self.assertIn("DUZ 14", satirlar[-1])
        self.assertIn("YUT 1", satirlar[-1])
        self.assertIn("11 satır özetlendi", satirlar[-1])
        self.assertIn("--hepsi", satirlar[-1])
        kod, hepsi = self.calistir(kaynak, "--hepsi")
        self.assertEqual(kod, 1)
        self.assertEqual(self.say(hepsi, "DUZ"), 14)
        self.assertFalse([s for s in hepsi if "yerde daha" in s or "özetlendi" in s])

    def test_esigin_altindaki_tekrar_ozetlenmez(self):
        kaynak = "".join("logger.info(f'siparis {s%d}')\n" % i for i in range(10))
        kod, satirlar = self.calistir(kaynak)
        self.assertEqual(kod, 1)
        self.assertEqual(self.say(satirlar, "DUZ"), 10)
        self.assertNotIn("özetlendi", satirlar[-1])

    def test_sir_hic_ozetlenmez(self):
        kaynak = "".join("print('a', token%d)\n" % i for i in range(14))
        kod, satirlar = self.calistir(kaynak)
        self.assertEqual(kod, 1)
        self.assertEqual(self.say(satirlar, "SIR"), 14)
        self.assertNotIn("özetlendi", satirlar[-1])


if __name__ == "__main__":
    unittest.main()
