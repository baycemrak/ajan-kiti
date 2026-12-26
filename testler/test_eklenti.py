"""`.claude-plugin/` dosyaları depodaki skill paketleri ve alt ajanlarla eşleşiyor mu.

Eklenti biçimi (code.claude.com/docs/en/plugins/manifest-reference): `skills` her biri `<ad>/SKILL.md`
klasörleri tutan dizinleri listeler; `agents` yalnız .md dosyası kabul eder, dizin kabul etmez. Yeni paket
ya da ajan eklenip buraya yazılmazsa eklentiyle kuran kişi onu göremez; bu test onu yakalar.
"""
import json
import pathlib
import unittest

KIT = pathlib.Path(__file__).resolve().parent.parent
EKLENTI = KIT / ".claude-plugin"


def oku(ad):
    return json.loads((EKLENTI / ad).read_text(encoding="utf-8"))


class Eklenti(unittest.TestCase):
    def test_skill_paketleri_tam(self):
        paketler = sorted(f"./skills/{p.name}/" for p in (KIT / "skills").iterdir()
                          if any(p.glob("*/SKILL.md")))
        self.assertEqual(sorted(oku("plugin.json")["skills"]), paketler)

    def test_ajanlar_tam(self):
        ajanlar = sorted(f"./agents/claude/{p.name}" for p in (KIT / "agents" / "claude").glob("*.md"))
        self.assertEqual(sorted(oku("plugin.json")["agents"]), ajanlar)

    def test_yollar_var_ve_kokten_goreli(self):
        m = oku("plugin.json")
        for yol in m["skills"] + m["agents"]:
            self.assertTrue(yol.startswith("./") and ".." not in yol, yol)
            self.assertTrue((KIT / yol).exists(), yol)

    def test_pazar_girdisi_manifestle_ayni_ad(self):
        pazar, m = oku("marketplace.json"), oku("plugin.json")
        self.assertTrue(pazar["owner"]["name"])
        self.assertEqual([g["name"] for g in pazar["plugins"]], [m["name"]])
        self.assertEqual(pazar["plugins"][0]["source"], "./")

    def test_kisisel_eposta_yok(self):
        for ad in ("plugin.json", "marketplace.json"):
            self.assertNotIn("@", (EKLENTI / ad).read_text(encoding="utf-8"), ad)


if __name__ == "__main__":
    unittest.main()
