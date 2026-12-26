import contextlib
import io
import json
import os
import tempfile
import unittest

import bicim


def v(kanal, izlenme, icerik, gorsel, grup="ana"):
    return {"channel": kanal, "title": f"{icerik}/{gorsel}", "views": izlenme, "icerik": icerik, "gorsel": gorsel, "grup": grup}


def cikar(videolar):
    return bicim.tablo(bicim.katla(videolar)[0])


# İki kanal: A büyük, B küçük; ikisinde de hikâye×çizim ve liste×arşiv kendi ortancasını aşıyor.
def iki_kanal():
    liste = []
    for ad, taban in (("A", 1000000), ("B", 1000)):
        liste += [v(ad, 3 * taban, "hikâye", "çizim")] * 5 + [v(ad, 3 * taban, "liste", "arşiv")] * 5
        liste += [v(ad, taban, "görüş", "konuşan kişi")] * 40
    return liste


class Bicim(unittest.TestCase):
    def test_kucuk_kanal_buyukle_ayni_sayilir(self):
        h = cikar(iki_kanal())["hucreler"]["hikâye", "çizim"]
        self.assertEqual((h["orta"], h["n"], h["kanal"]), (3.0, 10, 2))

    def test_acik_bosluk_satiri_ve_sutunu_tutan_bos_hucredir(self):
        t = cikar(iki_kanal())
        self.assertEqual(sorted(t["acik"]), [("hikâye", "arşiv"), ("liste", "çizim")])
        self.assertNotIn(("görüş", "çizim"), t["acik"])

    def test_tek_kanal_kalip_sayilmaz(self):
        t = cikar([v("A", 9000, "hikâye", "çizim")] * 4 + [v("A", 1000, "liste", "arşiv")] * 6)
        self.assertEqual(t["tutan"], [])
        self.assertTrue(bicim.yaz_hucre(t["hucreler"]["hikâye", "çizim"]).endswith("?"))

    def test_komsudan_odunc_ana_tabloya_karismaz(self):
        komsu = [v("K", 5000, "deney", "çizim", "komsu")] * 8 + [v("K", 1000, "görüş", "çizim", "komsu")] * 20
        t = cikar(iki_kanal() + komsu)
        self.assertEqual(t["odunc"], [("deney", "çizim")])
        self.assertIsNone(t["hucreler"]["deney", "çizim"])

    def test_rastlantidan_ayrilmayan_hucre_tutan_sayilmaz(self):
        # Hücrenin ortancası 1.5×, ama 1.5× bu kanallarda zaten sık: eşiği aşar, kalıp sayılmaz.
        liste = [v(k, x, "hikâye", "çizim") for k in "AB" for x in (500, 1500, 1500)]
        liste += [v(k, x, "liste", "arşiv") for k in "AB" for x in (500, 500, 500, 1000, 1500, 1500)]
        t = cikar(liste)
        h = t["hucreler"]["hikâye", "çizim"]
        self.assertEqual((h["orta"], bicim.kanitli(h)), (1.5, True))
        self.assertGreater(h["sans"], bicim.SANS)
        self.assertEqual(t["tutan"], [])

    def test_kalabalik_ve_dusuk(self):
        t = cikar([v("A", 500, "liste", "arşiv")] * 8 + [v("A", 1000, "hikâye", "çizim")] * 20)
        self.assertEqual(t["kalabalik"], [("liste", "arşiv")])

    def test_tek_gorunuslu_kanal_isaretlenir(self):
        t = cikar([v("A", 1000, "liste", "çizim")] * 9 + [v("A", 1000, "liste", "arşiv")])
        self.assertEqual(t["tek_bicim"], [("A", "çizim")])

    def test_izlenmesi_olmayan_sayilmaz_az_videolu_kanal_atlanir(self):
        satirlar, atlanan = bicim.katla([v("A", None, "liste", "çizim")] * 5 + [v("A", 10, "liste", "çizim")] * 3)
        self.assertEqual((satirlar, atlanan), ([], [("A", 3)]))

    def kos(self, icerik):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "v.json")
            with open(yol, "w", encoding="utf-8") as f:
                f.write(icerik)
            with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()) as e:
                return bicim.main([yol]), o.getvalue(), e.getvalue()

    def test_cikis_kodlari(self):
        self.assertEqual(self.kos(json.dumps(iki_kanal()))[0], 0)
        eksik = iki_kanal()
        eksik[0]["gorsel"] = ""
        kod, _, hata = self.kos(json.dumps(eksik))
        self.assertEqual(kod, 2)
        self.assertIn("etiketi yok", hata)
        self.assertEqual(self.kos("[bozuk")[0], 2)
        self.assertEqual(self.kos('{"baska": 1}')[0], 2)

    def test_bos_baslik_ve_bom(self):
        eksik = iki_kanal()
        eksik[0] = dict(eksik[0], title=None, gorsel="")
        kod, _, hata = self.kos(json.dumps(eksik))
        self.assertEqual(kod, 2)
        self.assertIn("etiketi yok", hata)
        bos = [dict(x, title=None) for x in iki_kanal()]
        self.assertEqual(self.kos("\ufeff" + json.dumps(bos))[0], 0)


if __name__ == "__main__":
    unittest.main()
