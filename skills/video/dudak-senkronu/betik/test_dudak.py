#!/usr/bin/env python3
"""dudak.py testleri. Çalıştır: python3 betik/test_dudak.py"""
import json, math, os, struct, subprocess, sys, tempfile, unittest, wave

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import dudak  # noqa: E402


def sekiller(sonuc):
    return [s["sekil"] for s in sonuc["cizelge"]]


def konusma(sonuc, bos=("IDLE", "X")):
    return [s["sekil"] for s in sonuc["cizelge"] if s["sekil"] not in bos]


def wav_yaz(yol, parcalar, hiz=16000, kanal=1):
    """parcalar: [(süre_sn, genlik 0..1)]; 220 Hz sinüs."""
    with wave.open(yol, "wb") as w:
        w.setnchannels(kanal)
        w.setsampwidth(2)
        w.setframerate(hiz)
        n = 0
        for sure, genlik in parcalar:
            kare = bytearray()
            for _ in range(int(sure * hiz)):
                v = int(32000 * genlik * math.sin(2 * math.pi * 220 * n / hiz))
                kare += struct.pack("<h", v) * kanal
                n += 1
            w.writeframes(bytes(kare))


class Okunus(unittest.TestCase):
    def oku(self, metin, **kw):
        uyari = []
        b = dudak.birimle(metin, kw.get("sozluk"), uyari)
        return " ".join(x["okunus"] for x in b), uyari

    def test_sayilar(self):
        self.assertEqual(self.oku("3 elma")[0], "üç elma")
        self.assertEqual(self.oku("1923")[0], "bin dokuz yüz yirmi üç")
        self.assertEqual(self.oku("1.250 lira")[0], "bin iki yüz elli lira")
        self.assertEqual(self.oku("3,5")[0], "üç virgül beş")
        self.assertEqual(self.oku("%50")[0], "yüzde elli")
        self.assertEqual(self.oku("007")[0], "sıfır sıfır yedi")
        self.assertEqual(self.oku("2000000")[0], "iki milyon")
        self.assertEqual(self.oku("101")[0], "yüz bir")

    def test_cumle_sonu_noktasi_sayiya_yapismaz(self):
        b = dudak.birimle("Saat 5. Geldi.", None, [])
        self.assertEqual([x["okunus"] for x in b], ["saat", "beş", "geldi"])
        self.assertEqual(b[1]["duraklama"], 2)

    def test_kisaltma(self):
        self.assertEqual(self.oku("TBMM")[0], "te be me me")  # ünlüsüz: harf harf
        self.assertEqual(self.oku("ABD'de")[0], "a be de de")  # yerleşik sözlük + ek
        self.assertEqual(self.oku("Dr. Ali")[0], "doktor ali")
        ok, uyari = self.oku("Ona DUR dedi")
        self.assertEqual(ok, "ona dur dedi")
        self.assertTrue(any("DUR" in u for u in uyari), uyari)  # belirsiz: sözlük ister

    def test_sozluk_one_gecer(self):
        ok, uyari = self.oku("Shakespeare ve NASA", sozluk={"shakespeare": "şekspir", "nasa": "nasa"})
        self.assertEqual(ok, "şekspir ve nasa")
        self.assertEqual(uyari, [])

    def test_buyuk_i_ve_yabanci_harf(self):
        self.assertEqual(self.oku("IŞIK İnce")[0], "ışık ince")
        self.assertEqual("".join(dudak.harflestir("taxi")), "taksi")
        self.assertEqual("".join(dudak.harflestir("qwerty")), "kverty")
        self.assertEqual("".join(dudak.harflestir("kâğıt café")), "kağıtcafe")
        self.assertTrue(any("taxi" in u for u in self.oku("taxi")[1]))


class Sekil(unittest.TestCase):
    def cevir(self, metin, sure, **kw):
        return dudak.cevir(metin=metin, sure=sure, one_al=0, **kw)

    def test_temel_tr_ve_rhubarb(self):
        self.assertEqual(sekiller(self.cevir("baba", 1.0)), ["MBP", "A", "MBP", "A"])
        self.assertEqual(sekiller(self.cevir("pam", 0.9)), ["MBP", "A", "MBP"])
        r = self.cevir("baba", 1.0, kume="rhubarb")
        self.assertEqual(sekiller(r), ["A", "D", "A", "D"])
        self.assertEqual([c["value"] for c in r["mouthCues"]], ["A", "D", "A", "D"])
        # Rhubarb'da e ile i ayrı çizim: e -> C, i -> B; tr9'da ikisi de E
        self.assertEqual(sekiller(self.cevir("fesi", 1.2, kume="rhubarb")), ["G", "C", "B"])
        self.assertEqual(sekiller(self.cevir("fesi", 1.2)), ["FV", "E", "S", "E"])

    def test_saydam_unsuz_komsu_unluyu_alir(self):
        self.assertEqual(sekiller(self.cevir("kaya", 1.2)), ["A"])  # k, y dudakta görünmez
        self.assertEqual(sekiller(self.cevir("hiç", 0.9)), ["E", "S"])  # h, A (tam açık) olmaz

    def test_yumusak_g_uzatir(self):
        dag = self.cevir("dağ", 0.66)["cizelge"]
        das = self.cevir("daş", 0.66)["cizelge"]
        self.assertEqual([s["sekil"] for s in dag], ["S", "A"])
        a_dag = [s for s in dag if s["sekil"] == "A"][0]["sure"]
        a_das = [s for s in das if s["sekil"] == "A"][0]["sure"]
        self.assertGreater(a_dag, a_das * 1.3)

    def test_on_yuvarlama(self):
        self.assertEqual(sekiller(self.cevir("su", 0.6)), ["U"])  # s, u'dan önce yuvarlanır
        self.assertEqual(sekiller(self.cevir("sa", 0.6)), ["S", "A"])
        self.assertEqual(sekiller(self.cevir("söz", 0.9)), ["U", "O", "S"])
        self.assertEqual(sekiller(self.cevir("bu", 0.6)), ["MBP", "U"])  # kapanış yuvarlanmaz

    def test_v_yuvarlak_unlu_yaninda_dis_dudak_olmaz(self):
        self.assertNotIn("FV", sekiller(self.cevir("tavuk", 1.5)))
        self.assertIn("FV", sekiller(self.cevir("ev", 0.6)))

    def test_cizim_setleri(self):
        self.assertEqual(sekiller(self.cevir("bal", 0.9, cizim=7)), ["MBP", "A", "S"])
        self.assertEqual(sekiller(self.cevir("fil", 0.9, cizim=4)), ["S"])
        self.assertEqual(sekiller(self.cevir("bel", 0.9, cizim=4)), ["MBP", "A", "S"])
        d4 = dudak.cevir(metin="bu, o", sure=2.0, cizim=4)
        self.assertLessEqual(set(sekiller(d4)), {"MBP", "S", "A", "O"})


class Zamanlama(unittest.TestCase):
    def test_en_kisa_tutma_12_ve_24_fps(self):
        metin = "sabah erkenden kalkıp pazara gittim, bir kilo biber aldım"
        for fps, kare in ((24, 2), (12, 1)):
            r = dudak.cevir(metin=metin, sure=4.0, fps=fps, one_al=0)
            enk = kare / fps
            self.assertEqual(r["en_kisa_kare"], kare)
            kisa = [s for s in r["cizelge"][1:-1] if s["sure"] < enk - 5e-4]  # çıktı 0,1 ms'ye yuvarlı
            self.assertEqual(kisa, [], "fps=%d" % fps)
            self.assertEqual(len(r["kareler"]), math.ceil(4.0 * fps))

    def test_hizli_konusmada_unluler_arasi_zayif_unsuz_duser(self):
        self.assertEqual(sekiller(dudak.cevir(metin="arı", sure=0.3, fps=24, one_al=0)), ["A", "E"])
        self.assertEqual(sekiller(dudak.cevir(metin="arı", sure=0.7, fps=24, one_al=0)), ["A", "L", "E"])

    def test_ayni_iki_unlu_arasindaki_unsuz_agzi_dondurmaz(self):
        # r 50 ms (< 83): düşerse "ara" tek donuk A olur; ünlülerin fazlasıyla 2 kareye büyür
        c = dudak.cevir(metin="ara", sure=0.3, fps=24, one_al=0)["cizelge"]
        self.assertEqual([s["sekil"] for s in c], ["A", "L", "A"])
        self.assertTrue(all(s["sure"] >= 2 / 24 - 5e-4 for s in c), c)
        self.assertEqual(sekiller(dudak.cevir(metin="ara", sure=0.2, fps=24, one_al=0)), ["A"])  # fazla yok

    def test_kapanisin_kisalttigi_unlu_komsu_unluye_karismaz(self):
        # "Bu ka…": b 1 kareye ulaşmak için u'dan süre alır; kısalan u, saydam k ile gelen uzun A'ya karışıp düşmemeli.
        r = dudak.cevir(metin="Bu kavanozun kapağını sabah yerde buldum.", sure=2.6, fps=24)
        ilk = [(s["sekil"], s["harf"], round(s["sure"] * 24)) for s in r["cizelge"][:3]]
        self.assertEqual(ilk, [("MBP", "b", 1), ("U", "u", 2), ("A", "ka", 3)])
        self.assertEqual(dudak.denetle(r, metin="Bu kavanozun kapağını sabah yerde buldum.")[0], [])

    def test_kapanis_asla_dusmez(self):
        # 16 ses 1 sn: b 51 ms, a 74 ms; 24 fps'te en kısa tutma 83 ms
        r = dudak.cevir(metin="abababababababab", sure=1.0, fps=24, one_al=0)
        self.assertEqual(sekiller(r).count("MBP"), 8)
        kapali_kosu = sum(1 for i, k in enumerate(r["kareler"])
                          if k == "MBP" and (i == 0 or r["kareler"][i - 1] != "MBP"))
        self.assertEqual(kapali_kosu, 8)
        r = dudak.cevir(metin="ama", sure=0.12, fps=12, one_al=0)
        self.assertIn("MBP", r["kareler"])

    def test_kelime_zamanli_json(self):
        duz = [{"word": " baba", "start": 0.5, "end": 1.0}, {"word": " dede", "start": 1.4, "end": 1.9}]
        for veri in (duz, {"segments": [{"words": duz}]},
                     {"words": [{"text": "baba", "start": 0.5, "end": 1.0, "type": "word"},
                                {"text": " ", "start": 1.0, "end": 1.4, "type": "spacing"},
                                {"text": "dede", "start": 1.4, "end": 1.9, "type": "word"}]}):
            r = dudak.cevir(zaman=veri, one_al=0)
            c = r["cizelge"]
            self.assertEqual([s["sekil"] for s in c], ["IDLE", "MBP", "A", "MBP", "A", "IDLE", "S", "E", "S", "E"])
            self.assertAlmostEqual(c[1]["t"], 0.5, places=3)
            self.assertAlmostEqual(c[5]["t"], 1.0, places=3)
            self.assertAlmostEqual(c[6]["t"], 1.4, places=3)

    def test_kisa_bosluk_agzi_kapatmaz(self):
        veri = [{"word": "ne", "start": 0.0, "end": 0.3}, {"word": "var", "start": 0.4, "end": 0.8}]
        self.assertNotIn("IDLE", sekiller(dudak.cevir(zaman=veri, one_al=0)))

    def test_karakter_hizali_json(self):
        veri = {"alignment": {"characters": list("ma 3"),
                              "character_start_times_seconds": [0.50, 0.60, 0.90, 1.50],
                              "character_end_times_seconds": [0.60, 0.90, 1.50, 2.00]}}
        c = dudak.cevir(zaman=veri, one_al=0)["cizelge"]
        self.assertEqual([s["sekil"] for s in c], ["IDLE", "MBP", "A", "IDLE", "U", "S"])  # 3 -> üç
        self.assertAlmostEqual(c[1]["t"], 0.5, places=3)
        self.assertAlmostEqual(c[2]["t"], 0.6, places=3)  # harf zamanı kelimeye yayılmadı
        self.assertAlmostEqual(c[4]["t"], 1.5, places=3)

    def test_one_alma(self):
        veri = [{"word": "ma", "start": 0.5, "end": 0.9}]
        c = dudak.cevir(zaman=veri, one_al=0.04)["cizelge"]
        self.assertAlmostEqual(c[1]["t"], 0.46, places=3)

    def test_taninmayan_bicim(self):
        with self.assertRaises(dudak.GirdiHatasi):
            dudak.cevir(zaman={"transcription": []})
        with self.assertRaises(dudak.GirdiHatasi):
            dudak.cevir(metin="baba")  # zamanlama kaynağı yok


class Wav(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.yol = os.path.join(self.d.name, "s.wav")
        wav_yaz(self.yol, [(0.3, 0), (0.5, 0.8), (0.4, 0), (0.5, 0.8), (0.3, 0)])

    def tearDown(self):
        self.d.cleanup()

    def test_ses_adalari(self):
        adalar, sure = dudak.ses_adalari(self.yol)
        self.assertAlmostEqual(sure, 2.0, places=2)
        self.assertEqual(len(adalar), 2)
        for (a, b), (ba, bb) in zip(adalar, [(0.3, 0.8), (1.2, 1.7)]):
            self.assertAlmostEqual(a, ba, delta=0.02)
            self.assertAlmostEqual(b, bb, delta=0.02)

    def test_stereo_ve_kisa_sessizlik(self):
        yol = os.path.join(self.d.name, "st.wav")
        wav_yaz(yol, [(0.2, 0), (0.3, 0.8), (0.1, 0), (0.3, 0.8), (0.2, 0)], hiz=44100, kanal=2)
        adalar, _ = dudak.ses_adalari(yol)
        self.assertEqual(len(adalar), 1)  # 0,1 sn sessizlik (< 0,2) adayı bölmez

    def test_metin_wav_heceye_gore_dagitir(self):
        r = dudak.cevir(metin="baba, dede", wav=self.yol, one_al=0)
        c = r["cizelge"]
        self.assertEqual([s["sekil"] for s in c],
                         ["IDLE", "MBP", "A", "MBP", "A", "IDLE", "S", "E", "S", "E", "IDLE"])
        self.assertAlmostEqual(c[1]["t"], 0.3, delta=0.02)
        self.assertAlmostEqual(c[6]["t"], 1.2, delta=0.02)
        # eşit adalar, eşit olmayan hece: uzun kelime kendi adasını alır
        r = dudak.cevir(metin="ben anlamadım", wav=self.yol, one_al=0)
        ilk_ada = [s for s in r["cizelge"] if 0.3 <= s["t"] < 0.8]
        self.assertEqual("".join(s["harf"] for s in ilk_ada), "ben")

    def test_kendi_ciktisi_denetimden_gecer(self):
        r = dudak.cevir(metin="baba, dede", wav=self.yol, fps=24)
        bulgu, atlanan = dudak.denetle(r, metin="baba, dede", wav=self.yol)
        self.assertEqual(bulgu, [])
        self.assertEqual(atlanan, [])

    def test_sessizlikte_acik_agiz(self):
        c = [{"t": 0, "sure": 0.3, "sekil": "IDLE"}, {"t": 0.3, "sure": 0.5, "sekil": "A"},
             {"t": 0.8, "sure": 0.4, "sekil": "E"}, {"t": 1.2, "sure": 0.5, "sekil": "A"},
             {"t": 1.7, "sure": 0.3, "sekil": "IDLE"}]
        kodlar = [b[0] for b in dudak.denetle(c, wav=self.yol, donuk=1.0)[0]]
        self.assertEqual(kodlar, ["SESSIZ-ACIK"])

    def test_kayma(self):
        r = dudak.cevir(metin="baba, dede", wav=self.yol, fps=24)
        gec = [dict(s, t=s["t"] + 0.25) for s in r["cizelge"]]
        gec.insert(0, {"t": 0, "sure": 0.25, "sekil": "IDLE"})
        kodlar = {b[0] for b in dudak.denetle(gec, wav=self.yol)[0]}
        self.assertIn("KAYMA", kodlar)


class KisaAda(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.yol = os.path.join(self.d.name, "s.wav")

    def tearDown(self):
        self.d.cleanup()

    def test_tek_unlu_ada_iki_kareyi_sagdaki_sessizlikten_alir(self):
        # 70 ms'lik "O!": soldaki sessizlikten almak ağzı erken açar, sağdakinden almak yalnız geç kapatır
        wav_yaz(self.yol, [(0.5, 0), (0.07, 0.8), (0.6, 0), (0.9, 0.8)])
        metin = "O! Baba geldi."
        r = dudak.cevir(metin=metin, wav=self.yol, fps=25)
        o = r["cizelge"][1]
        self.assertEqual((o["sekil"], round(o["sure"] * 25)), ("O", 2))
        self.assertGreaterEqual(o["t"], 0.5 - 0.04 - 1 / 25 - 1e-6)  # öne alma + kare yuvarlaması; daha erken açılmaz
        self.assertEqual([u for u in r["uyarilar"] if u.startswith("HIZLI")], [])
        self.assertEqual(dudak.denetle(r, metin=metin, wav=self.yol), ([], []))

    def test_sessizlige_tasan_hizli_konusmayi_cevir_de_soyler(self):
        wav_yaz(self.yol, [(0.4, 0), (0.51, 0.8), (0.6, 0)])  # 0,51 sn'lik adada "baba baba", 12 fps: 8 tutuş sığmaz
        r = dudak.cevir(metin="baba baba", wav=self.yol, fps=12)
        self.assertIn("SESSIZ-ACIK", {b[0] for b in dudak.denetle(r, metin="baba baba", wav=self.yol)[0]})
        self.assertEqual(len([u for u in r["uyarilar"] if u.startswith("SESSIZ-ACIK")]), 1, r["uyarilar"])
        wav_yaz(self.yol, [(0.4, 0), (1.0, 0.8), (0.6, 0)])  # sığınca uyarı yok
        self.assertEqual(dudak.cevir(metin="baba baba", wav=self.yol, fps=12)["uyarilar"], [])


class Sozlesme(unittest.TestCase):
    """--fps ile üretilen çizelge, olağan hızda, aynı fps'le denetimden bulgusuz geçer."""
    METIN = "Babam bana mavi bir balon aldı. Okula gidiyorum."

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.yol = os.path.join(self.d.name, "s.wav")
        # gerçek bir okumanın ses adaları: 0,01–1,94 ve 2,18–3,22 sn (13 ses/sn), toplam 3,44 sn
        wav_yaz(self.yol, [(0.01, 0), (1.93, 0.8), (0.24, 0), (1.04, 0.8), (0.22, 0)])

    def tearDown(self):
        self.d.cleanup()

    def test_wav_kipi_12_ve_24_fps(self):
        for fps in (12, 24):
            r = dudak.cevir(metin=self.METIN, wav=self.yol, fps=fps)
            bulgu, atlanan = dudak.denetle(r, metin=self.METIN, wav=self.yol)
            self.assertEqual(bulgu, [], "fps=%d" % fps)
            self.assertEqual(atlanan, [])
            self.assertEqual([u for u in r["uyarilar"] if u.startswith("HIZLI")], [])
            for s in r["cizelge"][:-1]:  # tutuşlar kare ızgarasında
                self.assertAlmostEqual(s["t"] * fps, round(s["t"] * fps), delta=0.01)

    def test_zamanli_json_12_ve_24_fps(self):
        # art arda kapanış: "babam" 0,38 sn (b 62, a 88 ms), 13 ses/sn
        veri = [{"word": "babam", "start": 0.00, "end": 0.38}, {"word": "bana", "start": 0.38, "end": 0.70},
                {"word": "mavi", "start": 0.70, "end": 1.05}, {"word": "balon", "start": 1.05, "end": 1.45}]
        for fps in (12, 24):
            r = dudak.cevir(zaman=veri, fps=fps)
            self.assertEqual(dudak.denetle(r, metin="babam bana mavi balon")[0], [], "fps=%d" % fps)

    def test_kisa_unlu_iki_kareyi_kapanistan_alir(self):
        # a 55 ms: yuvarlamada 1 kare kalırdı; kapanışlar 1 kareye kadar verir
        veri = {"characters": list("bab"), "character_start_times_seconds": [0.0, 0.11, 0.165],
                "character_end_times_seconds": [0.11, 0.165, 0.27]}
        r = dudak.cevir(zaman=veri, fps=24, one_al=0)
        self.assertEqual([(s["sekil"], round(s["sure"] * 24)) for s in r["cizelge"][:2]], [("MBP", 2), ("A", 2)])
        self.assertEqual(r["uyarilar"], [])

    def test_asiri_hizda_uyari_verir(self):
        r = dudak.cevir(metin="abababababababab", sure=0.7, fps=24)  # 23 ses/sn: 16 tutuşa 17 kare
        self.assertTrue(any(u.startswith("HIZLI") for u in r["uyarilar"]), r["uyarilar"])
        self.assertIn("HIZLI", {b[0] for b in dudak.denetle(r)[0]})

    def test_dosya_sozle_baslarsa_ilk_ses_ezilmez(self):
        r = dudak.cevir(zaman=[{"word": "baba", "start": 0.0, "end": 0.5}], fps=24)
        self.assertEqual([(s["sekil"], round(s["sure"] * 24)) for s in r["cizelge"][:2]], [("MBP", 2), ("A", 3)])


class WhisperCpp(unittest.TestCase):
    def test_kelime_duzeyi(self):  # whisper-cli -ml 1 -sow -oj
        veri = {"result": {"language": "tr"}, "transcription": [
            {"timestamps": {"from": "00:00:00,500", "to": "00:00:01,000"}, "offsets": {"from": 500, "to": 1000}, "text": " Baba"},
            {"timestamps": {"from": "00:00:01,400", "to": "00:00:01,900"}, "offsets": {"from": 1400, "to": 1900}, "text": " dede."}]}
        r = dudak.cevir(zaman=veri, one_al=0)
        c = r["cizelge"]
        self.assertEqual([s["sekil"] for s in c], ["IDLE", "MBP", "A", "MBP", "A", "IDLE", "S", "E", "S", "E"])
        self.assertAlmostEqual(c[1]["t"], 0.5, places=3)
        self.assertAlmostEqual(c[6]["t"], 1.4, places=3)
        self.assertEqual(len(r["uyarilar"]), 1)  # wav yok: duraklama uyarısı
        self.assertIn("--wav", r["uyarilar"][0])

    def test_tam_json_tokenlardan_kelime(self):  # -ojf: bölüm çok kelimeli, tokenlar parça parça
        def tok(metin, a, b):
            return {"text": metin, "offsets": {"from": a, "to": b}, "id": 1, "p": 0.9}
        veri = {"transcription": [{"offsets": {"from": 0, "to": 2000}, "text": " Baba dede", "tokens": [
            {"text": "[_BEG_]", "offsets": {"from": 0, "to": 0}, "id": 50364, "p": 0.9},
            tok(" Bab", 500, 800), tok("a", 800, 1000), tok(" de", 1400, 1650), tok("de", 1650, 1900),
            {"text": "[_TT_100]", "id": 50464, "p": 0.1}]}]}
        c = dudak.cevir(zaman=veri, one_al=0)["cizelge"]
        self.assertEqual([s["sekil"] for s in c], ["IDLE", "MBP", "A", "MBP", "A", "IDLE", "S", "E", "S", "E"])
        self.assertAlmostEqual(c[6]["t"], 1.4, places=3)

    def test_cok_kelimeli_bolum_uyarir(self):  # -ml'siz -oj: kelime zamanı yok, bölüme yayılır
        veri = {"transcription": [{"offsets": {"from": 0, "to": 1000}, "text": " Baba dede"}]}
        r = dudak.cevir(zaman=veri, one_al=0)
        self.assertEqual(sekiller(r), ["MBP", "A", "MBP", "A", "S", "E", "S", "E"])
        self.assertTrue(any("WHISPER" in u for u in r["uyarilar"]), r["uyarilar"])


class WhisperWav(unittest.TestCase):
    """whisper.cpp kelime bitişini sonraki kelimeye kadar uzatır; --wav ile kelime sese kırpılır."""
    METIN = "Baba geldi. Dede gitti."

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.yol = os.path.join(self.d.name, "s.wav")
        wav_yaz(self.yol, [(0.02, 0), (0.98, 0.8), (0.6, 0), (0.9, 0.8), (0.3, 0)])  # ses 0,02–1,00 ve 1,60–2,50

    def tearDown(self):
        self.d.cleanup()

    @staticmethod
    def bolum(metin, a, b):
        return {"text": metin, "offsets": {"from": a, "to": b}}

    def kelimeler(self):  # -ml 1 -sow: duraklama ve kuyruk son kelimede; sınır sonraki adaya 40 ms taşıyor
        return {"transcription": [self.bolum(" Baba", 20, 500), self.bolum(" geldi.", 500, 1640),
                                  self.bolum(" Dede", 1640, 2000), self.bolum(" gitti.", 2000, 2800)]}

    def test_wav_yokken_duraklama_acik_kalir_ve_uyarir(self):
        r = dudak.cevir(zaman=self.kelimeler(), fps=24)
        self.assertIn("SESSIZ-ACIK", {b[0] for b in dudak.denetle(r, metin=self.METIN, wav=self.yol)[0]})
        self.assertEqual(len([u for u in r["uyarilar"] if "--wav" in u]), 1, r["uyarilar"])

    def test_sifir_sureli_kelime_cokertmez(self):
        # Gerçek anlatım kaydında görüldü: whisper bir kelimeye 0–10 ms verebiliyor (' bu' 7970–7980).
        z = {"transcription": [self.bolum(" Baba", 20, 500), self.bolum(" bu", 500, 500), self.bolum(" geldi.", 500, 1640),
                               self.bolum(" Dede", 1640, 2000), self.bolum(" gitti.", 2000, 2800)]}
        for wav in (self.yol, None):
            r = dudak.cevir(zaman=z, wav=wav, fps=24)
            self.assertGreater(len(r["cizelge"]), 5)
            self.assertTrue(all(s["sure"] > 0 for s in r["cizelge"]), r["cizelge"])

    def test_wav_ile_kelime_sese_kirpilir(self):
        for fps in (12, 24):
            r = dudak.cevir(zaman=self.kelimeler(), wav=self.yol, fps=fps)
            self.assertEqual(dudak.denetle(r, metin=self.METIN, wav=self.yol), ([], []), "fps=%d" % fps)
            self.assertEqual(r["uyarilar"], [])
            self.assertEqual(r["cizelge"][-1]["sekil"], "IDLE")  # kuyruk sessizliği
            self.assertAlmostEqual(r["sure"], 2.8, places=2)
            orta = [s for s in r["cizelge"] if s["sekil"] == "IDLE" and 1.0 < s["t"] + s["sure"] / 2 < 1.6]
            self.assertEqual(len(orta), 1)
            self.assertGreater(orta[0]["sure"], 0.4)

    def test_cumle_duzeyi_bolum_wav_ile_adalara_dagilir(self):  # tokensız -oj: bölüm başına bir cümle
        veri = {"transcription": [self.bolum(" Baba geldi. Dede gitti.", 0, 2800)]}
        r = dudak.cevir(zaman=veri, wav=self.yol, fps=24, one_al=0)
        self.assertEqual(dudak.denetle(r, metin=self.METIN, wav=self.yol), ([], []))
        ilk_d = next(s for s in r["cizelge"] if s["harf"].startswith("d") and s["t"] > 1.0)
        self.assertAlmostEqual(ilk_d["t"], 1.6, delta=0.03)  # "dede" ikinci adanın başında

    def test_sessizlige_dusen_kelime_en_yakin_adaya_tasinir(self):
        # Gerçek anlatım kaydında görüldü: whisper kelimenin tamamını duraklamaya yazabiliyor; ağız sessizlikte oynamaz.
        veri = {"transcription": [self.bolum(" Baba", 20, 500), self.bolum(" geldi.", 500, 1150),
                                  self.bolum(" Dede", 1250, 1550), self.bolum(" gitti.", 1550, 2800)]}
        for fps in (12, 24):
            r = dudak.cevir(zaman=veri, wav=self.yol, fps=fps)
            self.assertEqual(dudak.denetle(r, metin=self.METIN, wav=self.yol), ([], []), "fps=%d" % fps)
            acilis = next(s for s in r["cizelge"] if s["sekil"] != "IDLE" and s["t"] > 1.0)
            self.assertAlmostEqual(acilis["t"], 1.56, delta=0.045)  # ada 1,60'ta başlar, ağız 40 ms önce
            self.assertEqual(len([u for u in r["uyarilar"] if u.startswith("KELIME")]), 1, r["uyarilar"])

    def test_kaymis_kelime_zamani_adaya_oturur(self):
        # Whisper zamanları sese göre 150 ms erken; adanın ilk kelimesine 0 ms, ikincisine 100 ms yazılmış.
        metin = "Baba geldi. Bu dede gitti."
        veri = {"transcription": [self.bolum(" Baba", 0, 350), self.bolum(" geldi.", 350, 850), self.bolum(" Bu", 1450, 1450),
                                  self.bolum(" dede", 1450, 1550), self.bolum(" gitti.", 1550, 2350)]}
        for fps in (12, 24):
            r = dudak.cevir(zaman=veri, wav=self.yol, fps=fps)
            self.assertEqual(dudak.denetle(r, metin=metin, wav=self.yol), ([], []), "fps=%d" % fps)
            acik = [s for s in r["cizelge"] if s["sekil"] != "IDLE"]
            self.assertAlmostEqual(acik[0]["t"], 0.0, delta=0.045)
            son = max(s["t"] + s["sure"] for s in acik)
            self.assertAlmostEqual(son, 2.5, delta=0.09)  # son kelime adanın sonuna kadar sürer
            ikinci = [s for s in acik if s["t"] > 1.0]
            self.assertAlmostEqual(ikinci[0]["t"], 1.56, delta=0.045)  # ada 1,60'ta başlar, ağız 40 ms önce
            self.assertEqual([s["sekil"] for s in ikinci[:2]], ["MBP", "U"])  # "bu" 0 ms'de ezilmedi

    def test_kelimesiz_ada_kapali_kalir_ve_uyarir(self):
        yol = os.path.join(self.d.name, "u.wav")
        wav_yaz(yol, [(0.02, 0), (0.98, 0.8), (0.6, 0), (0.9, 0.8), (0.6, 0), (0.4, 0.8), (0.3, 0)])  # üçüncü ada 3,10–3,50
        r = dudak.cevir(zaman=self.kelimeler(), wav=yol, fps=24)
        self.assertEqual(len([u for u in r["uyarilar"] if u.startswith("ADA")]), 1, r["uyarilar"])
        self.assertEqual(r["cizelge"][-1]["sekil"], "IDLE")
        self.assertLess(r["cizelge"][-1]["t"], 2.6)

    def test_kelime_listesi_bicimi_uyarmaz(self):
        r = dudak.cevir(zaman=[{"word": "baba", "start": 0.02, "end": 0.5}])
        self.assertEqual(r["uyarilar"], [])

    def test_bos_metinli_bolum_atlanir(self):  # gerçek çıktının ilk girdisi: '' 0–20 ms, yalnız [_BEG_]
        bos = {"text": "", "offsets": {"from": 0, "to": 600},
               "tokens": [{"text": "[_BEG_]", "offsets": {"from": 0, "to": 0}, "id": 50364, "p": 0.9}]}
        kelime = self.bolum(" Baba", 600, 1000)
        for wav in (None, self.yol):
            dolu = dudak.cevir(zaman={"transcription": [bos, kelime]}, wav=wav, one_al=0)
            self.assertEqual(dolu["cizelge"], dudak.cevir(zaman={"transcription": [kelime]}, wav=wav, one_al=0)["cizelge"])
            if wav is None:  # wav varken kelime ses adasının (0,02–1,00) tamamına yayılır
                self.assertEqual(dolu["cizelge"][0]["sekil"], "IDLE")
                self.assertAlmostEqual(dolu["cizelge"][0]["sure"], 0.6, delta=0.01)


class Denetim(unittest.TestCase):
    def test_kacan_kapanis(self):
        c = [{"t": 0, "sure": 0.3, "sekil": "A"}, {"t": 0.3, "sure": 0.3, "sekil": "S"},
             {"t": 0.6, "sure": 0.3, "sekil": "A"}]
        bulgu, atlanan = dudak.denetle(c, metin="baba")
        self.assertEqual([b[0] for b in bulgu], ["KAPANIS"])
        self.assertEqual(sorted(a[0] for a in atlanan), ["KAYMA", "SESSIZ-ACIK"])  # wav yok: sessizce geçmez
        self.assertEqual(dudak.denetle(c, metin="tata")[0], [])

    def test_kelime_sinirindaki_kapanis_tek_sayilir(self):
        r = dudak.cevir(metin="kitap bul", sure=1.2, fps=24)
        self.assertEqual(dudak.denetle(r, metin="kitap bul")[0], [])

    def test_hizli_degisim(self):
        c = [{"t": 0, "sure": 0.3, "sekil": "IDLE"}, {"t": 0.3, "sure": 0.03, "sekil": "A"},
             {"t": 0.33, "sure": 0.3, "sekil": "E"}, {"t": 0.63, "sure": 0.2, "sekil": "IDLE"}]
        self.assertEqual([b[0] for b in dudak.denetle(c, fps=24)[0]], ["HIZLI"])
        c[1]["sure"], c[2]["t"], c[2]["sure"] = 0.09, 0.39, 0.24
        self.assertEqual(dudak.denetle(c, fps=24)[0], [])

    def test_dudak_sesi_tek_kare_olabilir_unlu_olamaz(self):
        def c(orta):
            return [{"t": 0, "sure": 0.25, "sekil": "A"}, {"t": 0.25, "sure": 1 / 24, "sekil": orta},
                    {"t": 0.25 + 1 / 24, "sure": 0.25, "sekil": "A"}]
        self.assertEqual(dudak.denetle(c("MBP"), fps=24)[0], [])
        self.assertEqual(dudak.denetle(c("FV"), fps=24)[0], [])
        self.assertEqual([b[0] for b in dudak.denetle(c("E"), fps=24)[0]], ["HIZLI"])

    def test_donuk_agiz(self):
        c = [{"t": 0, "sure": 0.2, "sekil": "IDLE"}, {"t": 0.2, "sure": 0.8, "sekil": "A"},
             {"t": 1.0, "sure": 1.5, "sekil": "IDLE"}]
        self.assertEqual([b[0] for b in dudak.denetle(c)[0]], ["DONUK"])  # kapalı uzun durabilir, açık duramaz
        self.assertEqual(dudak.denetle(c, donuk=1.0)[0], [])

    def test_her_kumenin_kendi_ciktisi_denetimden_gecer(self):
        # Çizim sayısı azalınca f/v başka şekle (S) eşlenir; denetimin 2 kare istediği şekil 1 kareye inmemeli.
        metinler = [("fıstık ve vefa", 0.75), ("Merhaba, 3 elma aldım.", 2.4), ("fesleğenli pilav ve fava", 1.6),
                    ("vefasız sıfat ve sofra", 1.5)]
        for kume, cizim in (("tr", 4), ("tr", 7), ("tr", 9), ("rhubarb", 9)):
            for metin, sure in metinler:
                for fps in (24, 30):
                    with self.subTest(kume=kume, cizim=cizim, metin=metin, fps=fps):
                        c = dudak.cevir(metin=metin, sure=sure, fps=fps, kume=kume, cizim=cizim)
                        self.assertEqual(c["uyarilar"], [])
                        self.assertEqual(dudak.denetle(c, metin=metin)[0], [])

    def test_yalniz_mouthcues_yuvarlamasi_hizli_sayilmaz(self):
        # Rhubarb biçimi 0,01 sn'ye yuvarlıdır: tam 2 karelik tutuş (83,3 ms) 80 ms görünür.
        for metin, sure in (("Merhaba, 3 elma aldım.", 2.4), ("fıstık ve vefa", 0.75), ("babam sana elma verdi", 1.7)):
            for fps in (24, 30):
                with self.subTest(metin=metin, fps=fps):
                    c = dudak.cevir(metin=metin, sure=sure, fps=fps, kume="rhubarb")
                    self.assertEqual(c["uyarilar"], [])
                    self.assertEqual(dudak.denetle({"mouthCues": c["mouthCues"]}, metin=metin, fps=fps)[0], [])
        # Yuvarlama payı gerçek hızlı değişimi örtmez: ünlü 1 karede kalırsa yine bulgu.
        hizli = [{"start": 0.0, "end": 0.5, "value": "X"}, {"start": 0.5, "end": 0.54, "value": "D"},
                 {"start": 0.54, "end": 1.0, "value": "X"}]
        self.assertEqual([b[0] for b in dudak.denetle({"mouthCues": hizli})[0]], ["HIZLI"])

    def test_rhubarb_ciktisi_denetlenir(self):
        veri = {"metadata": {"duration": 1.0},
                "mouthCues": [{"start": 0.0, "end": 0.2, "value": "X"}, {"start": 0.2, "end": 0.5, "value": "D"},
                              {"start": 0.5, "end": 0.8, "value": "B"}, {"start": 0.8, "end": 1.0, "value": "X"}]}
        self.assertEqual([b[0] for b in dudak.denetle(veri, metin="baba")[0]], ["KAPANIS"])
        veri["mouthCues"][2]["value"] = "A"
        veri["mouthCues"].insert(1, {"start": 0.1, "end": 0.2, "value": "A"})
        veri["mouthCues"][0]["end"] = 0.1
        self.assertEqual(dudak.denetle(veri, metin="baba")[0], [])


class KomutSatiri(unittest.TestCase):
    def calistir(self, *arg):
        return subprocess.run([sys.executable, os.path.join(BURASI, "dudak.py"), *arg],
                              capture_output=True, text=True)

    def test_cevir_ve_denetle_cikis_kodlari(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "c.json")
            p = self.calistir("cevir", "--metin", "Merhaba, 3 elma aldım.", "--sure", "2.4", "--fps", "24", "-o", yol)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(yol, encoding="utf-8") as f:
                veri = json.load(f)
            self.assertEqual(set(veri["cizelge"][0]), {"t", "sure", "sekil", "harf"})
            self.assertEqual(len(veri["kareler"]), 58)
            p = self.calistir("denetle", yol, "--metin", "Merhaba, 3 elma aldım.")
            self.assertEqual(p.returncode, 0, p.stdout)
            self.assertIn("ATLANDI", p.stdout)
            bozuk = os.path.join(d, "b.json")
            with open(bozuk, "w", encoding="utf-8") as f:
                json.dump([s for s in veri["cizelge"] if s["sekil"] != "MBP"], f)
            p = self.calistir("denetle", bozuk, "--metin", "Merhaba, 3 elma aldım.")
            self.assertEqual(p.returncode, 1, p.stdout)
            self.assertIn("KAPANIS", p.stdout)
            self.assertEqual(self.calistir("cevir", "--metin", "baba").returncode, 2)
            p = self.calistir("cevir", "--metin", "baba", "--sure", "1", "-o", os.path.join(d, "yok", "c.json"))
            self.assertEqual((p.returncode, "Traceback" in p.stderr), (2, False))
            self.assertEqual(self.calistir("denetle", os.path.join(d, "yok.json")).returncode, 2)

    def test_bozuk_girdi_iz_dokmez_cikis_2(self):
        with tempfile.TemporaryDirectory() as d:
            def dosya(ad, veri):
                yol = os.path.join(d, ad)
                with open(yol, "w", encoding="utf-8") as f:
                    json.dump(veri, f)
                return yol
            hiza = {"characters": list("baba"), "character_start_times_seconds": [0, None, 0.2, 0.3],
                    "character_end_times_seconds": [0.1, 0.2, 0.3, 0.4]}
            whisper = {"transcription": [{"text": " baba geldi", "offsets": {"from": 0, "to": 900},
                                          "tokens": [{"text": " baba", "offsets": {"from": 0}}]}]}
            ses = os.path.join(d, "s.wav")
            wav_yaz(ses, [(0.2, 0), (0.5, 0.8), (0.2, 0)])
            sonsuz = dosya("inf.json", [{"word": "baba", "start": 0.2, "end": float("inf")}])
            sayi_degil = dosya("nan.json", [{"word": "baba", "start": float("nan"), "end": 0.7}])
            hiza_sonsuz = dosya("hinf.json", {"characters": list("ba"), "character_start_times_seconds": [0.2, 0.3],
                                              "character_end_times_seconds": [0.3, float("inf")]})
            denemeler = {
                "sure eksi": ["cevir", "--metin", "baba", "--sure", "-1"],
                "sure sifir": ["cevir", "--metin", "baba", "--sure", "0"],
                "sure inf": ["cevir", "--metin", "baba", "--sure", "inf"],
                "sure nan": ["cevir", "--metin", "baba", "--sure", "nan"],
                "fps eksi": ["cevir", "--metin", "baba", "--sure", "1", "--fps", "-5"],
                "fps nan": ["cevir", "--metin", "baba", "--sure", "1", "--fps", "nan"],
                "zaman inf": ["cevir", "--zaman", sonsuz],
                "zaman inf wav": ["cevir", "--zaman", sonsuz, "--wav", ses],
                "zaman nan": ["cevir", "--zaman", sayi_degil],
                "zaman nan wav": ["cevir", "--zaman", sayi_degil, "--wav", ses],
                "hiza inf": ["cevir", "--zaman", hiza_sonsuz],
                "segments sayi": ["cevir", "--zaman", dosya("s.json", {"segments": [1, 2]})],
                "hiza null": ["cevir", "--zaman", dosya("h.json", hiza)],
                "whisper to yok": ["cevir", "--zaman", dosya("w.json", whisper)],
                "sozluk liste": ["cevir", "--metin", "nasa", "--sure", "1", "--sozluk", dosya("l.json", {"nasa": ["na", "sa"]})],
                "sozluk sayi": ["cevir", "--metin", "nasa", "--sure", "1", "--sozluk", dosya("n.json", 5)],
                "kume bilinmiyor": ["denetle", dosya("k.json", {"kume": "xyz", "cizelge": [{"t": 0, "sure": 1, "sekil": "A"}]})],
                "denetle fps eksi": ["denetle", dosya("c.json", [{"t": 0, "sure": 1, "sekil": "A"}]), "--fps", "-5"],
            }
            for ad, arg in denemeler.items():
                with self.subTest(ad):
                    p = self.calistir(*arg)
                    self.assertEqual((p.returncode, "Traceback" in p.stderr, p.stdout), (2, False, ""), p.stderr)
                    self.assertTrue(p.stderr.startswith("HATA "), p.stderr)


if __name__ == "__main__":
    unittest.main()
