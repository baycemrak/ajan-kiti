#!/usr/bin/env python3
"""python3 betik/test_veri_tani.py

Sayısal beklentiler elle hesaplandı (hesap her testin yorumunda); kodun formülü burada yinelenmez.
"""
import contextlib, datetime, io, os, sys, tempfile, unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from veri_tani import main, oku, oran_farki, tani, wilson


class Taban(unittest.TestCase):
    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        self.addCleanup(self._d.cleanup)

    def dosya(self, icerik, ad="veri.csv"):
        yol = os.path.join(self._d.name, ad)
        with open(yol, "wb") as f:
            f.write(icerik if isinstance(icerik, bytes) else icerik.encode("utf-8"))
        return yol

    def sutun(self, degerler, ad="x", **kw):
        """`id;x` tablosu kurar (id satırları tekil kılar), x sütununun özetini ve bütün uyarıları döner."""
        metin = "id;%s\n" % ad + "".join("%d;%s\n" % (i, d) for i, d in enumerate(degerler, 1))
        sutunlar, uyarilar = tani(oku(self.dosya(metin)), **kw)
        return sutunlar[1], uyarilar

    def kodlar(self, uyarilar):
        return sorted({u.kod for u in uyarilar})

    def calistir(self, *arg):
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(cikti):
            kod = main([str(a) for a in arg])
        return kod, cikti.getvalue()


class Okuma(Taban):
    def test_noktali_virgul_ve_ondalik_virgul(self):
        t = oku(self.dosya("urun;tutar\nkalem;12,50\ndefter;7,25\n"))
        self.assertEqual(t.ayrac, ";")
        self.assertEqual(t.basliklar, ["urun", "tutar"])
        s, u = tani(t)
        self.assertEqual(s[1]["tip"], "sayı")
        self.assertEqual(s[1]["ort"], 9.875)  # (12,5 + 7,25) / 2
        self.assertEqual(u, [])

    def test_virgul_ayrac_ve_tirnak(self):
        t = oku(self.dosya('urun,not\nkalem,"kirmizi, ince"\ndefter,cizgili\n'))
        self.assertEqual(t.ayrac, ",")
        self.assertEqual(t.satirlar[0][1], ["kalem", "kirmizi, ince"])

    def test_sekme_ayrac(self):
        self.assertEqual(oku(self.dosya("a\tb\n1\t2\n3\t4\n")).ayrac, "\t")

    def test_bom(self):
        t = oku(self.dosya(b"\xef\xbb\xbfsehir;adet\n\xc4\xb0zmir;3\n"))
        self.assertEqual(t.basliklar[0], "sehir")
        self.assertEqual(t.kodlama, "utf-8-sig")
        self.assertEqual(t.satirlar[0][1][0], "İzmir")

    def test_utf16_bom(self):
        for kodlama in ("utf-16-le", "utf-16-be"):
            bom = "\ufeff".encode(kodlama)
            t = oku(self.dosya(bom + "şehir;adet\nİzmir;3\n".encode(kodlama)))
            self.assertEqual((t.kodlama, t.basliklar, t.satirlar[0][1]), ("utf-16", ["şehir", "adet"], ["İzmir", "3"]))
            self.assertEqual(t.uyarilar, [])

    def test_windows_1254(self):
        # "Şişli;İğde" UTF-8 olarak geçersiz baytlardır; 1254'te Ş=0xDE ş=0xFE İ=0xDD ğ=0xF0
        t = oku(self.dosya(b"ilce;urun\n\xdei\xfeli;\xdd\xf0de\n"))
        self.assertEqual(t.kodlama, "cp1254")
        self.assertEqual(t.satirlar[0][1], ["Şişli", "İğde"])

    def test_kodlama_ve_ayrac_elle(self):
        t = oku(self.dosya(b"a|b\n\xe7|2\n"), ayrac="|", kodlama="latin-1")
        self.assertEqual((t.ayrac, t.kodlama, t.satirlar[0][1]), ("|", "latin-1", ["ç", "2"]))

    def test_satir_uzunlugu(self):
        # ondalık virgül tırnaksız, ayraç da virgül: 12,5 iki hücreye bölünür
        s, u = tani(oku(self.dosya("urun,fiyat\nkalem,3\ndefter,12,5\nsilgi,2\n")))
        self.assertEqual(self.kodlar(u), ["SATIR-UZUNLUGU"])
        self.assertIn("satır 3", u[0].mesaj)

    def test_baslik(self):
        _, u = tani(oku(self.dosya("ad;ad;\na;b;c\nd;e;f\n")))
        self.assertEqual(self.kodlar(u), ["BASLIK"])


class Sayilar(Taban):
    def test_ozet_ve_aykiri(self):
        # 1,2,3,4,100 → ort 110/5 = 22; medyan 3; Q1 = 2, Q3 = 4 (dahil yöntem: sıra 1+4·p)
        # çit: 2 − 1,5·2 = −1 ve 4 + 1,5·2 = 7 → yalnız 100 dışarıda; ort 22 > Q3 4 → CARPIK
        s, u = self.sutun([1, 2, 3, 4, 100])
        self.assertEqual((s["tip"], s["n"], s["ort"], s["medyan"], s["min"], s["max"]), ("sayı", 5, 22, 3, 1, 100))
        self.assertEqual((s["q1"], s["q3"], s["aykiri"]), (2, 4, 1))
        self.assertEqual(self.kodlar(u), ["AYKIRI", "CARPIK"])

    def test_simetrik_veride_uyari_yok(self):
        s, u = self.sutun(range(1, 10))
        self.assertEqual((s["ort"], s["medyan"], s["aykiri"]), (5, 5, 0))
        self.assertEqual(u, [])

    def test_aykiri_var_carpik_yok(self):
        # 1..9 ve 30: Q1 = 3,25 (sıra 3,25), Q3 = 7,75 (sıra 7,75), üst çit 7,75 + 1,5·4,5 = 14,5 → 30 dışarıda
        # ort 75/10 = 7,5 ≤ Q3 → ortalama çeyrekler içinde, CARPIK yok
        s, u = self.sutun(list(range(1, 10)) + [30])
        self.assertEqual((s["q1"], s["q3"], s["aykiri"], s["ort"]), (3.25, 7.75, 1, 7.5))
        self.assertEqual(self.kodlar(u), ["AYKIRI"])
        # aynı çeyrekler (onuncu değer en büyük kaldıkça değişmez): 16 > 14,5 dışarıda, 14 < 14,5 içeride
        self.assertEqual(self.sutun(list(range(1, 10)) + [16])[0]["aykiri"], 1)
        self.assertEqual(self.sutun(list(range(1, 10)) + [14])[0]["aykiri"], 0)

    def test_tek_buyuk_deger_ortalamayi_tasir(self):
        # dokuz 100 ve bir 10 000: ort 10 900/10 = 1 090, medyan 100; satırların %90'ı ortalamanın altında
        s, u = self.sutun([100] * 9 + [10000])
        self.assertEqual((s["ort"], s["medyan"]), (1090, 100))
        self.assertIn("CARPIK", self.kodlar(u))

    def test_kimlik_sutununda_dagilim_uyarisi_yok(self):
        # 1001..1009 ve 98765: Q1 = 1003,25, Q3 = 1007,75, üst çit 1014,5 → 98765 dışarıda; ort 107 810/10 = 10 781 > Q3
        degerler = list(range(1001, 1010)) + [98765]
        self.assertEqual(self.kodlar(self.sutun(degerler, ad="tutar")[1]), ["AYKIRI", "CARPIK"])
        for ad in ("siparis_id", "kayitId", "fatura_no", "stok_kodu", "ID"):  # numaranın ortalaması anlam taşımaz
            s, u = self.sutun(degerler, ad=ad)
            self.assertEqual((u, s["tip"], s["min"], s["max"]), ([], "sayı", 1001, 98765), ad)
        # ad kimlik gibi ama değerler ondalık: ölçüdür, uyarı kalır; adın ortasındaki "no" kimlik saymaz
        self.assertIn("CARPIK", self.kodlar(self.sutun([d + 0.5 for d in degerler], ad="siparis_id")[1]))
        self.assertIn("CARPIK", self.kodlar(self.sutun(degerler, ad="no_tutar")[1]))
        kod, cikti = self.calistir("tani", self.dosya("siparis_id;x\n" + "".join("%d;a\n" % d for d in degerler)))
        self.assertIn("kimlik", cikti)
        self.assertNotIn("ort ", cikti)

    def test_sira_sutunu_kimlik_degil(self):
        # taksit_no 1..12 beş kez (60 satır) ve bir 1200: 13 tekil değer / 61 satır → sıra numarasıdır, kimlik değil.
        # Q1 = 4, Q3 = 10 (61 değer, sıra 16 ve 46), üst çit 19 → 1200 dışarıda
        s, u = self.sutun(list(range(1, 13)) * 5 + [1200], ad="taksit_no")
        self.assertFalse(s["kimlik"])
        self.assertEqual((s["q1"], s["q3"], s["aykiri"]), (4, 10, 1))
        self.assertIn("AYKIRI", self.kodlar(u))
        # yolcu_no 1..4 beş kez ve bir 9000: ort (50 + 9000)/21 ≈ 430,95 > Q3 = 4 → CARPIK da çıkar
        self.assertEqual(self.kodlar(self.sutun([1, 2, 3, 4] * 5 + [9000], ad="yolcu_no")[1]), ["AYKIRI", "CARPIK"])
        # çoğu tekil (yarıdan çok): kimliktir, muaf kalır — 1001..1009, 98765 ve iki yinelenen
        s, u = self.sutun(list(range(1001, 1010)) + [98765, 1001, 1002], ad="siparis_no")
        self.assertEqual((s["kimlik"], u), (True, []))

    def test_turkce_ve_ingilizce_yazim(self):
        self.assertEqual(self.sutun(["1.234,56", "10,5", "3"])[0]["max"], 1234.56)
        self.assertEqual(self.sutun(["1,234.56", "10.5", "3"])[0]["max"], 1234.56)
        self.assertEqual(self.sutun(["1.234.567", "2"])[0]["max"], 1234567)
        self.assertEqual(self.sutun(["-5,5", "−2", "+1"])[0]["min"], -5.5)

    def test_tek_ayrac_sutundaki_kanita_gore_okunur(self):
        # "1.234" tek başına belirsiz; aynı sütunda "10,5" varsa nokta binliktir → 1234
        s, u = self.sutun(["1.234", "10,5", "7"])
        self.assertEqual(s["max"], 1234)
        self.assertEqual(u, [])
        # aynı sütunda "10.5" varsa virgül binliktir
        self.assertEqual(self.sutun(["1,234", "10.5", "7"])[0]["max"], 1234)

    def test_belirsiz_ondalik(self):
        # kanıt yok: 1.234 bin iki yüz otuz dört mü, 1 tam binde 234 mü? Varsayım ondalık, uyarı şart.
        s, u = self.sutun(["1.234", "2.500", "950"])
        self.assertEqual(self.kodlar(u), ["BELIRSIZ"])
        self.assertEqual(s["max"], 950)

    def test_karisik_ondalik(self):
        s, u = self.sutun(["1.234,56", "1,234.56", "10,5", "7"])
        self.assertIn("ONDALIK", self.kodlar(u))
        self.assertEqual((s["min"], s["max"]), (7, 1234.56))

    def test_para_birimi(self):
        s, u = self.sutun(["100 TL", "₺250,50", "40 TL"])
        self.assertEqual((s["tip"], s["max"]), ("sayı", 250.5))
        self.assertEqual(u, [])
        _, u = self.sutun(["100 TL", "20 USD", "40 TL"])
        self.assertEqual(self.kodlar(u), ["BIRIM"])

    def test_sayi_sutununda_metin(self):
        s, u = self.sutun([5] * 19 + ["bilinmiyor"])
        self.assertEqual(s["tip"], "sayı")
        self.assertEqual(self.kodlar(u), ["TIP"])
        self.assertIn("satır 21", u[0].mesaj)

    def test_eksik(self):
        # 10 satırdan 1'i boş: %10 ≥ %5 → uyarı; 40'tan 1'i: %2,5 → yalnız özet
        s, u = self.sutun([5] * 9 + ["NA"])
        self.assertEqual((s["eksik"], s["n"]), (1, 9))
        self.assertEqual(self.kodlar(u), ["EKSIK"])
        s, u = self.sutun([5] * 39 + [""])
        self.assertEqual(s["eksik"], 1)
        self.assertEqual(u, [])


class Anahtar(Taban):
    METIN = "siparis;kalem;tutar\nA1;1;10\nA1;2;20\nA2;1;30\nA1;1;10\n"

    def test_tam_yinelenen(self):
        _, u = tani(oku(self.dosya(self.METIN)))
        self.assertEqual(self.kodlar(u), ["TAM-YINELENEN"])
        self.assertIn("satır 5", u[0].mesaj)

    def test_tek_anahtar(self):
        # A1 üç satırda: 1 anahtar değeri yineleniyor, fazladan 2 satır
        _, u = tani(oku(self.dosya(self.METIN)), anahtar=["siparis"])
        mesaj = [x.mesaj for x in u if x.kod == "ANAHTAR"][0]
        self.assertIn("1 anahtar", mesaj)
        self.assertIn("2 satır", mesaj)

    def test_bilesik_anahtar(self):
        # (A1,1) iki satırda; (A1,2) ve (A2,1) tek → fazladan 1 satır
        _, u = tani(oku(self.dosya(self.METIN)), anahtar=["siparis", "kalem"])
        self.assertIn("1 satır", [x.mesaj for x in u if x.kod == "ANAHTAR"][0])

    def test_tekil_anahtar_temiz(self):
        _, u = tani(oku(self.dosya("id;ad\n1;a\n2;b\n3;c\n")), anahtar=["id"])
        self.assertEqual(u, [])

    def test_bos_anahtar(self):
        _, u = tani(oku(self.dosya("id;ad\n1;a\n;b\n3;c\n" + "".join("%d;z%d\n" % (i, i) for i in range(4, 40)))),
                    anahtar=["id"])
        self.assertEqual(self.kodlar(u), ["ANAHTAR-BOS"])

    def test_olmayan_anahtar_sutunu(self):
        self.assertEqual(self.calistir("tani", self.dosya(self.METIN), "--anahtar", "yok")[0], 2)


class Tarihler(Taban):
    def gunler(self, bas, adet, atla=()):
        g0 = datetime.date.fromisoformat(bas)
        return [(g0 + datetime.timedelta(days=i)).isoformat() for i in range(adet) if i not in atla]

    def test_aralik_ve_bos_gun(self):
        # 01–10 Aralık, 5 Aralık yok: 10 günlük aralıkta 9 dolu gün
        s, u = self.sutun(self.gunler("2026-12-01", 10, atla=(4,)))
        self.assertEqual((s["tip"], s["ilk"], s["son"]), ("tarih", datetime.date(2026, 12, 1), datetime.date(2026, 12, 10)))
        self.assertEqual(s["bos_gun"], [datetime.date(2026, 12, 5)])
        self.assertEqual(self.kodlar(u), ["BOS-GUN"])

    def test_kesintisiz_gunler_temiz(self):
        s, u = self.sutun(self.gunler("2026-12-01", 10))
        self.assertEqual((s["bos_gun"], u), ([], []))

    def test_aylik_veri_bos_gun_uyarisi_vermez(self):
        s, u = self.sutun(["2026-%02d-01" % ay for ay in range(1, 13)])
        self.assertEqual(s["tip"], "tarih")
        self.assertEqual(u, [])

    def test_yarim_son_gun(self):
        # 8 gün × 10 satır, 9. gün 2 satır: 2 < 10/2
        degerler = [g for g in self.gunler("2026-12-01", 8) for _ in range(10)] + ["2026-12-09"] * 2
        _, u = self.sutun(degerler)
        self.assertEqual(self.kodlar(u), ["SON-GUN"])
        # 9. gün 6 satırsa (≥ yarı) uyarı yok
        _, u = self.sutun(degerler + ["2026-12-09"] * 4)
        self.assertEqual(u, [])

    def test_turkce_tarih_ve_saat(self):
        s, _ = self.sutun(["31.12.2026", "01.12.2026 14:30", "15.12.2026"])
        self.assertEqual((s["tip"], s["ilk"], s["son"]), ("tarih", datetime.date(2026, 12, 1), datetime.date(2026, 12, 31)))
        s, _ = self.sutun(["2026-12-01T10:00:00Z", "2026-12-03 08:15:00+03:00"])
        self.assertEqual(s["son"], datetime.date(2026, 12, 3))

    def test_gun_ay_sirasi(self):
        # 25/12 yalnız gün/ay olabilir → sütun gün/ay okunur, 03/04 = 3 Nisan
        s, u = self.sutun(["03/04/2026", "25/12/2026"])
        self.assertEqual((s["ilk"], u), (datetime.date(2026, 4, 3), []))
        # 12/25 yalnız ay/gün olabilir → 03/04 = 4 Mart
        s, u = self.sutun(["03/04/2026", "12/25/2026"])
        self.assertEqual((s["ilk"], u), (datetime.date(2026, 3, 4), []))

    def test_gun_ay_sirasi_belirsiz(self):
        s, u = self.sutun(["03/04/2026", "05/06/2026", "01/02/2026"])
        self.assertEqual(self.kodlar(u), ["TARIH-BELIRSIZ"])
        self.assertEqual(s["ilk"], datetime.date(2026, 2, 1))  # varsayım gün/ay

    def test_karisik_tarih_bicimi(self):
        _, u = self.sutun(["2026-12-01", "02.12.2026", "2026-12-03"])
        self.assertEqual(self.kodlar(u), ["TARIH-BICIM"])
        _, u = self.sutun(["25/12/2026", "12/26/2026"])
        self.assertEqual(self.kodlar(u), ["TARIH-BICIM"])

    def test_gecersiz_tarih_tarih_degildir(self):
        self.assertEqual(self.sutun(["31.02.2026", "30.02.2026"])[0]["tip"], "metin")


class Kategoriler(Taban):
    def test_ayri_gorunen_ayni_kategori(self):
        s, u = self.sutun(["İstanbul", "istanbul", " İstanbul", "ISTANBUL", "Ankara"])
        self.assertEqual((s["tip"], s["tekil"]), ("metin", 5))
        self.assertEqual(self.kodlar(u), ["BOSLUK", "KATEGORI"])
        mesaj = [x.mesaj for x in u if x.kod == "KATEGORI"][0]
        self.assertIn("1 grup", mesaj)
        self.assertIn("' İstanbul'", mesaj)
        self.assertNotIn("Ankara", mesaj)

    def test_noktasiz_i(self):
        # Türkçe küçültmede I → ı, İngilizce küçültmede I → i: ikisi de aynı gruba düşmeli
        _, u = self.sutun(["Isparta", "ısparta", "Konya"])
        self.assertEqual(self.kodlar(u), ["KATEGORI"])

    def test_temiz_kategori(self):
        s, u = self.sutun(["kargo", "elden", "kargo", "posta"])
        self.assertEqual((s["tekil"], u), (3, []))

    def test_cift_bosluk_ve_bolunmez_bosluk(self):
        _, u = self.sutun(["Ali Veli", "Ali  Veli", "Ali\u00a0Veli"])
        self.assertEqual(self.kodlar(u), ["KATEGORI"])


class Oran(Taban):
    def test_wilson(self):
        # 20/100, z = 1,959964, z² = 3,841459
        # merkez (0,2 + 0,0192073)/1,0384146 = 0,211098; yarı genişlik 1,959964·√(0,0016 + 0,000096036)/1,0384146 = 0,077731
        alt, ust = wilson(20, 100)
        self.assertAlmostEqual(alt, 0.1334, places=4)
        self.assertAlmostEqual(ust, 0.2888, places=4)
        # 0/10: alt 0, üst z²/(n + z²) = 3,841459/13,841459 = 0,2775
        alt, ust = wilson(0, 10)
        self.assertEqual(alt, 0)
        self.assertAlmostEqual(ust, 0.2775, places=4)
        self.assertEqual(wilson(10, 10)[1], 1)
        self.assertEqual(wilson(0, 7, 0.99)[0], 0)

    def test_fark_ayirt_edilemiyor(self):
        # 20/100 → (0,133367 – 0,288829); 30/100 → (0,218950 – 0,395849); fark 0,10
        # alt 0,10 − √(0,081050² + 0,088829²) = 0,10 − 0,120248 = −0,0202
        # üst 0,10 + √(0,095849² + 0,066633²) = 0,10 + 0,116735 = 0,2167
        r = oran_farki(20, 100, 30, 100)
        self.assertAlmostEqual(r["fark"], 0.10, places=9)
        self.assertAlmostEqual(r["alt"], -0.0202, places=4)
        self.assertAlmostEqual(r["ust"], 0.2167, places=4)
        self.assertFalse(r["ayirt"])

    def test_fark_ayirt_ediliyor(self):
        # aynı oranlar, on kat örneklem: 200/1000 → (0,176377 – 0,225919); 300/1000 → (0,272406 – 0,329124)
        # alt 0,10 − √(0,027594² + 0,025919²) = 0,0621; üst 0,10 + √(0,029124² + 0,023623²) = 0,1375
        r = oran_farki(200, 1000, 300, 1000)
        self.assertAlmostEqual(r["alt"], 0.0621, places=4)
        self.assertAlmostEqual(r["ust"], 0.1375, places=4)
        self.assertTrue(r["ayirt"])

    def test_makaledeki_ornek(self):
        # Newcombe 1998, yöntem 10, 56/70 − 48/80: +0,0524 … +0,3339 (makale açılamadı; sayı hafızadan, doğrulanmadı)
        r = oran_farki(48, 80, 56, 70)
        self.assertAlmostEqual(r["alt"], 0.0524, places=4)
        self.assertAlmostEqual(r["ust"], 0.3339, places=4)

    def test_guven_duzeyi(self):
        # %90'da aralık daralır: z = 1,644854, z² = 2,705543; merkez 0,213528/1,027055 = 0,207903,
        # yarı genişlik 1,644854·√(0,0016 + 0,0000676)/1,027055 = 0,065401 → alt uç 0,1425
        self.assertAlmostEqual(wilson(20, 100, 0.90)[0], 0.1425, places=4)

    def test_komut(self):
        kod, cikti = self.calistir("oran", 20, 100, 30, 100)
        self.assertEqual(kod, 0)
        self.assertIn("ayırt edilemiyor", cikti)
        kod, cikti = self.calistir("oran", 200, 1000, 300, 1000)
        self.assertEqual(kod, 0)
        self.assertNotIn("ayırt edilemiyor", cikti)
        self.assertIn("6,2", cikti)

    def test_gecersiz_girdi(self):
        self.assertEqual(self.calistir("oran", 5, 0, 1, 10)[0], 2)
        self.assertEqual(self.calistir("oran", 11, 10, 1, 10)[0], 2)


class Komut(Taban):
    def test_kati(self):
        kirli = self.dosya("id;sehir\n1;Bursa\n2;bursa\n", "kirli.csv")
        temiz = self.dosya("id;sehir\n1;Bursa\n2;Konya\n", "temiz.csv")
        kod, cikti = self.calistir("tani", kirli)
        self.assertEqual(kod, 0)
        self.assertIn("KATEGORI", cikti)
        self.assertEqual(self.calistir("tani", kirli, "--kati")[0], 1)
        self.assertEqual(self.calistir("tani", temiz, "--kati")[0], 0)

    def test_ozet_satirlari(self):
        kod, cikti = self.calistir("tani", self.dosya("id;tutar\n1;10,5\n2;20\n3;30\n"))
        self.assertIn("3 satır", cikti)
        self.assertIn("2 sütun", cikti)
        self.assertIn("tutar", cikti)

    def test_olmayan_dosya(self):
        self.assertEqual(self.calistir("tani", os.path.join(self._d.name, "yok.csv"))[0], 2)

    def test_bos_dosya(self):
        self.assertEqual(self.calistir("tani", self.dosya(""))[0], 2)

    def test_cok_uzun_hucre_okunur(self):
        # csv modülünün varsayılan alan sınırı 131.072 karakter: uzun not/JSON hücresi iz dökümüyle bitiyordu
        kod, cikti = self.calistir("tani", self.dosya("id;aciklama\n1;%s\n2;kisa\n" % ("a" * 200000)))
        self.assertEqual(kod, 0, cikti[-300:])
        self.assertIn("2 satır", cikti)

    def test_gecersiz_ayrac(self):
        kod, cikti = self.calistir("tani", self.dosya("a;b\n1;2\n"), "--ayrac", ";;")
        self.assertEqual(kod, 2)
        self.assertIn("HATA", cikti)


class IncelemeIkinciTur(Taban):
    """Bağımsız incelemenin yeniden ürettiği kaçaklar; her biri düzeltmeden önce kırmızıydı."""

    def test_ondeki_yuzde(self):
        s, u = self.sutun(["%12,5", "%7", "% 100"])
        self.assertEqual((s["tip"], s["min"], s["max"]), ("sayı", 7, 100))
        self.assertEqual(u, [])

    def test_tek_ayrac_dosyanin_yazimina_gore_okunur(self):
        # tutar sütunu açıkça TR yazımında → adet sütunundaki 1.234 bin iki yüz otuz dörttür
        t = oku(self.dosya("urun;tutar;adet\na;1.234,56;1.234\nb;99,90;2.500\nc;450,00;10.000\n"))
        s, u = tani(t)
        self.assertEqual((s[2]["min"], s[2]["max"]), (1234, 10000))
        belirsiz = [x for x in u if x.kod == "BELIRSIZ"]
        self.assertEqual(len(belirsiz), 1)
        self.assertIn("dosyadaki öbür sütunlara göre binlik sayıldı", belirsiz[0].mesaj)
        # dosya US yazımındaysa aynı değer ondalıktır, virgüllüsü binlik
        s, u = tani(oku(self.dosya("urun;tutar;adet;stok\na;1,234.56;1.234;1,234\nb;99.90;2.500;2,500\n")))
        self.assertEqual((s[2]["max"], s[3]["max"]), (2.5, 2500))
        self.assertIn("ondalık sayıldı", [x for x in u if x.sutun == "adet"][0].mesaj)
        self.assertIn("binlik sayıldı", [x for x in u if x.sutun == "stok"][0].mesaj)

    def test_tek_sutun_ondalik_virgul(self):
        t = oku(self.dosya("tutar\n1,5\n2,5\n3,25\n"))
        self.assertEqual(t.basliklar, ["tutar"])
        s, u = tani(t)
        self.assertEqual((s[0]["tip"], s[0]["max"]), ("sayı", 3.25))
        self.assertEqual(u, [])
        kod, cikti = self.calistir("tani", self.dosya("tutar\n1,5\n2,5\n"))
        self.assertIn("tek sütun", cikti)
        # başlığı tek hücre ama satırları gerçekten ayraçlı dosya tek sütun sayılmaz (başlık üstü satır)
        _, u = tani(oku(self.dosya("Rapor\nBursa,Kalem\nKonya,Defter\n")))
        self.assertIn("SATIR-UZUNLUGU", self.kodlar(u))

    def test_yari_sayi_sutunu_uyarir(self):
        # 70 değerin 60'ı sayı (%85,7 < %90): sütun metin kalır ama sessiz kalmaz
        s, u = self.sutun(["%d,50" % i for i in range(60)] + ["iptal"] * 10)
        self.assertEqual(s["tip"], "metin")
        tip = [x for x in u if x.kod == "TIP"]
        self.assertEqual(len(tip), 1)
        self.assertIn("%85,7", tip[0].mesaj)
        self.assertIn("satır 62", tip[0].mesaj)
        # çoğu metin olan sütunda birkaç sayı uyarı değildir
        _, u = self.sutun(["a%d" % i for i in range(8)] + ["5", "6"])
        self.assertEqual(u, [])

    def test_muhasebe_eksileri(self):
        s, u = self.sutun(["1.234,56-", "(120,00)", "12,00-", "45,00", "(7,50 TL)"])
        self.assertEqual((s["tip"], s["min"], s["max"]), ("sayı", -1234.56, 45))
        self.assertEqual(s["medyan"], -12)


if __name__ == "__main__":
    unittest.main()
