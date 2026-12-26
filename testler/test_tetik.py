"""araclar/tetik.py puanlayıcısının ve testler/tetik.tsv'nin birim testi.

  python3 -m unittest discover -s testler -v
"""
import pathlib
import sys
import unittest

KIT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "araclar"))

import tetik  # noqa: E402

OYUNCAK = {
    "inceleme": 'Bir değişikliği incele. "PR\'a bak", "doğru mu yapılmış" dendiğinde kullan.',
    "denetim": 'Bir repoyu baştan sona denetle. "audit", "ne silebiliriz" dendiğinde kullan.',
    "kapak": 'Video kapağını tasarlar. "kapak yap", "thumbnail" dendiğinde kullan. Başlık yt-package işidir.',
    "yt-package": 'Write the title for a YouTube video. Türkçe: "başlık öner", "kapak yazısı".',
}


class Normalize(unittest.TestCase):
    def test_turkce_kucuk_harf(self):
        # str.lower() "I"yı "i", "İ"yi "i̇" yapar; Türkçede I→ı, İ→i olmalı.
        self.assertEqual(tetik.kucult("IŞIK İNCELE"), "ışık incele")

    def test_kok_ilk_bes_harf(self):
        self.assertEqual(tetik.kok("incelemesini"), "incel")
        self.assertEqual(tetik.kok("pr"), "pr")

    def test_durak_sozcukler_atilir(self):
        self.assertEqual(tetik.kokler("bu bir ve için the of"), [])

    def test_ek_kirpma_eslestirir(self):
        self.assertEqual(tetik.kokler("kapakları"), tetik.kokler("kapak"))


class Puan(unittest.TestCase):
    def setUp(self):
        self.d = tetik.Dizin(OYUNCAK)

    def test_tetik_sozu_dogru_skilli_one_cikarir(self):
        self.assertEqual(self.d.sirala("şu PR'a bak lütfen")[0][0], "inceleme")
        self.assertEqual(self.d.sirala("tüm repoyu denetle")[0][0], "denetim")

    def test_tirnak_ici_duz_metinden_agir(self):
        # "başlık" kapak'ta düz metin, yt-package'da tırnak içinde tetik sözü.
        sira = dict(self.d.sirala("başlık"))
        self.assertGreater(sira["yt-package"], sira["kapak"])
        self.assertGreater(sira["kapak"], 0)

    def test_eslesme_yoksa_sifir(self):
        self.assertTrue(all(p == 0 for _, p in self.d.sirala("saat kaç")))

    def test_sira_belirleyici(self):
        self.assertEqual(self.d.sirala("kapak yap"), self.d.sirala("kapak yap"))

    def test_essiz_tetik(self):
        # kapak'ın tetik kökleri: kapak (yt-package'da da var), yap, thumb → eşsiz var.
        self.assertIn("thumb", self.d.essiz_tetik("kapak"))
        self.assertNotIn("kapak", self.d.essiz_tetik("kapak"))

    def test_degerlendir_hicbiri(self):
        s = tetik.degerlendir(self.d, [("saat kaç", "-", ""), ("şu PR'a bak", "inceleme", "")])
        self.assertEqual((s["hicbiri_dogru"], s["hicbiri"]), (1, 1))
        self.assertEqual((s["ilk1"], s["ilk3"], s["skill_sorgu"]), (1, 1, 1))


class Tetiklenme(unittest.TestCase):
    """Tek ortak sözcük, yalnız yazarın tek başına tetik saydığı sözcükse skill'i tetikler."""

    def setUp(self):
        # Gerçek kitteki gibi çok skill: az geçen kökün idf'i yüksek, tek kök eşiği tek başına aşabiliyor.
        self.d = tetik.Dizin({**OYUNCAK, **{f"dolgu{i}": f"Dolgu{i} işini görür." for i in range(40)}})

    def test_cok_sozcuklu_sozun_tek_koku_tetiklemez(self):
        # "doğru" yalnız "doğru mu yapılmış" sözünün parçası; tek başına inceleme isteği değil.
        self.assertEqual(self.d.sirala("şu cümleyi doğru çevir")[0][0], "inceleme")
        self.assertIsNone(self.d.tetiklenen("şu cümleyi doğru çevir"))
        s = tetik.degerlendir(self.d, [("şu cümleyi doğru çevir", "-", "")])
        self.assertEqual((s["hicbiri_dogru"], s["yanlis_tetik"]), (1, []))

    def test_tek_sozcuklu_tetik_sozu_tek_basina_tetikler(self):
        self.assertEqual(self.d.tetiklenen("audit istiyorum")[0], "denetim")
        self.assertEqual(self.d.tetiklenen("thumbnail lazım")[0], "kapak")

    def test_iki_kok_tetikler(self):
        self.assertEqual(self.d.tetiklenen("bunu doğru mu yapılmış diye kontrol et")[0], "inceleme")

    def test_soz_agirligi_koklerine_bolunur(self):
        a = self.d.agirlik
        self.assertEqual(a["denetim"]["audit"], tetik.AGIRLIK_TETIK)          # tek sözcüklü söz: tam ağırlık
        self.assertEqual(a["yt-package"]["packa"], 2)                         # iki köklü ad: 1 + 2/2
        self.assertEqual(a["inceleme"]["doğru"], 2)                           # "doğru mu yapılmış": mu durak, iki kök
        self.assertEqual(a["kapak"]["kapak"], tetik.AGIRLIK_TETIK)            # "kapak yap" + tek köklü ad: büyüğü

    def test_kesme_isaretinden_sonraki_ek_kok_degil(self):
        self.assertEqual(tetik.kokler("CLAUDE.md'ye ekle"), ["claud", "md", "ekle"])
        self.assertEqual(tetik.kokler("README'deki sabiti 20'ye çıkar"), ["readm", "sabit", "20", "çikar"])
        self.assertEqual(tetik.kokler("what's Playwright’ın 'tek plan' ayarı"), ["playw", "tek", "plan", "ayari"])


class Tsv(unittest.TestCase):
    def test_bilinmeyen_skill_reddedilir(self):
        with self.assertRaises(ValueError):
            tetik.tsv_coz("soru\tyok-boyle-skill\n", {"inceleme"})

    def test_yorum_ve_bos_satir(self):
        self.assertEqual(tetik.tsv_coz("# not\n\nsoru\t-\nbak\tinceleme\tkomsu\n", {"inceleme"}),
                         [("soru", "-", ""), ("bak", "inceleme", "komsu")])

    def test_depodaki_dosya_kapsami(self):
        aciklamalar = tetik.aciklamalari_oku()
        satirlar = tetik.tsv_coz((KIT / "testler" / "tetik.tsv").read_text(encoding="utf-8"), set(aciklamalar))
        say = {}
        for _, beklenen, _ in satirlar:
            say[beklenen] = say.get(beklenen, 0) + 1
        eksik = sorted(a for a in aciklamalar if say.get(a, 0) < 2)
        self.assertEqual(eksik, [], "skill başına en az 2 sorgu olmalı")
        self.assertGreaterEqual(say.get("-", 0), 10)
        self.assertGreaterEqual(sum(1 for s in satirlar if s[2] == "komsu"), 25)
        self.assertEqual(len({s[0] for s in satirlar}), len(satirlar), "yinelenen sorgu")


class ModelKipi(unittest.TestCase):
    def test_anahtar_yoksa_atlanir(self):
        self.assertIsNone(tetik.model_kipi(OYUNCAK, [("x", "-", "")], "herhangi", ortam={}))

    def test_istek_govdesi(self):
        g = tetik.model_istegi(OYUNCAK, "şu PR'a bak", "model-x")
        self.assertEqual(g["model"], "model-x")
        self.assertEqual(g["messages"][-1]["role"], "user")
        self.assertIn("- inceleme: ", g["system"][0]["text"])
        self.assertNotIn("temperature", g)  # 2026-10-21 sürümünde kaldırıldı

    def test_yanit_cozme(self):
        y = {"content": [{"type": "thinking", "thinking": "…"}, {"type": "text", "text": " `inceleme`\n"}]}
        self.assertEqual(tetik.model_yaniti(y, set(OYUNCAK)), "inceleme")
        self.assertEqual(tetik.model_yaniti({"content": [{"type": "text", "text": "-"}]}, set(OYUNCAK)), "-")
        self.assertEqual(tetik.model_yaniti({"content": [{"type": "text", "text": "bilmem"}]}, set(OYUNCAK)), "?")

    def test_istem_bekleneni_sizdirmaz(self):
        m = tetik.istem_metni(OYUNCAK, [("şu PR'a bak", "inceleme", ""), ("hava nasıl", "-", "")])
        self.assertIn("1\tşu PR'a bak", m)
        self.assertIn("2\thava nasıl", m)
        self.assertNotIn("\tinceleme", m)  # beklenen yanıt isteme girmez

    def test_puanla(self):
        satirlar = [("a", "inceleme", ""), ("b", "-", ""), ("c", "kapak", ""), ("d", "denetim", "")]
        dogru, toplam, yanlis, eksik = tetik.puanla(satirlar, "1\tinceleme\n2\t-\n3. `yt-package`\nbos satir\n", set(OYUNCAK))
        self.assertEqual((dogru, toplam), (2, 4))
        self.assertEqual(yanlis, [("c", "kapak", "yt-package")])
        self.assertEqual(eksik, [4])
        self.assertEqual(tetik.puanla(satirlar[:1], "1\tuydurma-skill", set(OYUNCAK))[2], [("a", "inceleme", "?")])

    def test_puanla_esnek_bicim(self):
        satirlar = [("a", "inceleme", ""), ("b", "-", ""), ("c", "kapak", ""), ("d", "denetim", ""), ("e", "yt-package", "")]
        metin = ("\ufeff1\tinceleme\tçünkü PR diyor\n"
                 "2: -\n"
                 "3) kapak\n"
                 "| # | skill |\n|---|---|\n"
                 "| 4 | `denetim` | repo |\n"
                 "5 - yt-package\n")
        self.assertEqual(tetik.puanla(satirlar, metin, set(OYUNCAK)), (5, 5, [], []))
        # üçüncü sütundaki gerekçe skill adı sayılmaz; tanınmayan ad yine "?"
        self.assertEqual(tetik.puanla(satirlar[:1], "1\t-\tinceleme değil", set(OYUNCAK))[2], [("a", "inceleme", "-")])
        self.assertEqual(tetik.puanla(satirlar[:1], "1: bilmem inceleme", set(OYUNCAK))[2], [("a", "inceleme", "?")])

    def test_puanla_komutu_cikis_kodlari(self):
        import subprocess
        import tempfile
        n = len(tetik.tsv_coz((KIT / "testler" / "tetik.tsv").read_text(encoding="utf-8"), set(tetik.aciklamalari_oku())))

        def calistir(icerik):
            with tempfile.TemporaryDirectory() as d:
                yol = pathlib.Path(d) / "secim.txt"
                if icerik is not None:
                    yol.write_bytes(icerik.encode("utf-8"))
                s = subprocess.run([sys.executable, str(KIT / "araclar" / "tetik.py"), "puanla", "--secim", str(yol)],
                                   capture_output=True, text=True)
            return s.returncode, s.stdout + s.stderr

        kod, cikti = calistir(None)
        self.assertEqual(kod, 2, cikti)
        self.assertIn("HATA", cikti)
        self.assertNotIn("Traceback", cikti)
        kod, cikti = calistir("işte seçimlerim:\ninceleme, denetim\n")
        self.assertEqual(kod, 2, cikti)
        self.assertIn("HATA: biçim okunamadı", cikti)
        kod, cikti = calistir("1\t-\n")
        self.assertEqual(kod, 1, cikti)
        self.assertIn(f"{n - 1} sorgu yanıtsız", cikti)
        kod, cikti = calistir("\ufeff" + "".join(f"| {i} | - |\n" for i in range(1, n + 1)))
        self.assertEqual(kod, 0, cikti)
        self.assertIn("0 sorgu yanıtsız", cikti)


class Kontrol(unittest.TestCase):
    """`kontrol` iki tabanı da korur; ölçülecek sorgu yoksa iz dökmeden çıkış 2."""

    def calistir(self, tsv):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            yol = pathlib.Path(d) / "t.tsv"
            yol.write_text(tsv, encoding="utf-8")
            s = subprocess.run([sys.executable, str(KIT / "araclar" / "tetik.py"), "kontrol", "--tsv", str(yol)],
                               capture_output=True, text=True)
        return s.returncode, s.stdout + s.stderr

    def gercek(self):
        return tetik.tsv_coz((KIT / "testler" / "tetik.tsv").read_text(encoding="utf-8"), set(tetik.aciklamalari_oku()))

    def test_olculecek_sorgu_yoksa_cikis_2(self):
        for ad, tsv in (("boş", "# yalnız yorum\n"), ("yalnız hiçbiri", "hava nasıl\t-\nsaat kaç\t-\n"),
                        ("hiçbiri yok", "".join(f"{q}\t{b}\n" for q, b, _ in self.gercek() if b != "-"))):
            with self.subTest(ad):
                kod, cikti = self.calistir(tsv)
                self.assertEqual(kod, 2, cikti)
                self.assertIn("HATA", cikti)
                self.assertNotIn("Traceback", cikti)

    def test_yanlis_tetik_orani_tabanin_altindaysa_cikis_1(self):
        # skill sorgularının yarısı `-` diye de sorulur: ilk-üç oranı değişmez, hepsi yanlış tetiktir
        satirlar = [(q, b) for q, b, _ in self.gercek() if b != "-"]
        tsv = "".join(f"{q}\t{b}\n" for q, b in satirlar) + "".join(f"{q} lütfen\t-\n" for q, _ in satirlar[::2])
        kod, cikti = self.calistir(tsv)
        self.assertEqual(kod, 1, cikti)
        self.assertIn("HATA: hiçbiri oranı", cikti)
        self.assertNotIn("HATA: ilk-üç", cikti)

    def test_tabanlar(self):
        def s(ilk3, hicbiri_dogru):
            return {"ilk3": ilk3, "skill_sorgu": 100, "hicbiri_dogru": hicbiri_dogru, "hicbiri": 100}
        self.assertEqual(tetik.kontrol(s(95, 80)), (0, []))
        kod, hatalar = tetik.kontrol(s(94, 80))
        self.assertEqual((kod, len(hatalar)), (1, 1))
        self.assertIn("ilk-üç", hatalar[0])
        kod, hatalar = tetik.kontrol(s(95, 79))
        self.assertEqual((kod, len(hatalar)), (1, 1))
        self.assertIn("hiçbiri", hatalar[0])
        self.assertEqual(tetik.kontrol(s(94, 79))[0], 1)
        self.assertEqual(len(tetik.kontrol(s(94, 79))[1]), 2)

    def test_depodaki_olcum_tabanlarin_ustunde(self):
        s = tetik.degerlendir(tetik.Dizin(tetik.aciklamalari_oku()), self.gercek())
        self.assertEqual(tetik.kontrol(s), (0, []))


if __name__ == "__main__":
    unittest.main()
