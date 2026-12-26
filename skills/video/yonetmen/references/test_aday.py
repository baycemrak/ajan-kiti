import json
import os
import tempfile
import unittest

from aday import ayir, cesit, sonuc, tur

AYNI = """Abi bugün gelemiyorum, dayım ölecek.
Abi bugün gelemiyorum, halam ölecek.
Abi bugün gelemiyorum, amcam ölecek.
Kapıcı asansöre fatura kesmiş: kat başı yirmi lira."""

FARKLI = """Abi bugün gelemiyorum, dayım ölecek.
Kapıcı asansöre fatura kesmiş: kat başı yirmi lira.
Berber aynayı çevirdi, "arkadan bakınca iyi" dedi.
Terzi pantolonu kısalttı ama bacağımı ölçmeyi unuttu."""


class Test(unittest.TestCase):
    def test_ayir(self):
        self.assertEqual(len(ayir(AYNI)), 4)
        self.assertEqual(ayir('bir\niki satır\n---\nüç\n---\n'), ['bir\niki satır', 'üç'])
        self.assertEqual(ayir('1. ilk\n2) ikinci'), ['ilk', 'ikinci'])

    def test_ayni_kalip_yakalanir(self):
        r = cesit(ayir(AYNI))
        self.assertEqual(r['kumeler'], [[1, 2, 3]])
        self.assertEqual(r['ozgun'], 2)
        self.assertEqual(cesit(ayir(FARKLI))['kumeler'], [])
        self.assertEqual(cesit(ayir(FARKLI))['ozgun'], 4)

    def test_tur_kor_ve_tohumlu(self):
        a = ayir(FARKLI)
        t1, t2 = tur(a, 7), tur(a, 7)
        self.assertEqual(t1, t2)
        self.assertEqual(len(t1['ikililer']), 6)
        self.assertNotEqual(t1['ikililer'], tur(a, 8)['ikililer'])
        self.assertEqual({frozenset(i) for i in t1['ikililer']}, {frozenset((x, y)) for x in range(4) for y in range(x + 1, 4)})

    def test_sonuc_siralar_ve_donguyu_soyler(self):
        t = {'adaylar': ['a', 'b', 'c'], 'ikililer': [[0, 1], [1, 2], [2, 0]]}
        r = sonuc(t, 'AAB')  # a>b, b>c, a>c
        self.assertEqual([i for i, _ in r['sira']], [0, 1, 2])
        self.assertFalse(r['dongu'])
        self.assertTrue(sonuc(t, 'AAA')['dongu'])  # a>b, b>c, c>a
        with self.assertRaises(ValueError):
            sonuc(t, 'AA')

    def test_komut_satiri(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as d:
            f, j = os.path.join(d, 'a.md'), os.path.join(d, 't.json')
            with open(f, 'w', encoding='utf-8') as d2:
                d2.write(AYNI)
            yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aday.py')
            self.assertEqual(subprocess.run([sys.executable, yol, 'cesit', f, '--kontrol'], capture_output=True).returncode, 1)
            c = subprocess.run([sys.executable, yol, 'tur', f, '--tohum', '3', '--cikti', j], capture_output=True, text=True)
            self.assertEqual(c.returncode, 0)
            self.assertNotIn('aday 1', c.stdout)  # kör: aday numarası görünmez
            with open(j, encoding='utf-8') as d2:
                self.assertEqual(len(json.load(d2)['ikililer']), 6)
            c = subprocess.run([sys.executable, yol, 'sonuc', j, 'ABABAB'], capture_output=True, text=True)
            self.assertIn('1.', c.stdout)

    def test_bozuk_girdi_cikis_2(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as d:
            f, bozuk = os.path.join(d, 'a.md'), os.path.join(d, 'bozuk.json')
            with open(f, 'w', encoding='utf-8') as d2:
                d2.write(FARKLI)
            with open(bozuk, 'w', encoding='utf-8') as d2:
                d2.write('{"adaylar": ["a", "b"]')
            yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aday.py')
            yok = os.path.join(d, 'yok.md')
            for arg in (['tur', f, '--tohum', 'x'], ['tur', f, '--tohum'], ['cesit', yok], ['tur', yok], ['sonuc', yok, 'AB'],
                        ['sonuc', bozuk, 'A'], ['tur', f, '--cikti', os.path.join(d, 'yok', 't.json')]):
                with self.subTest(arg[:1] + arg[2:]):
                    c = subprocess.run([sys.executable, yol, *arg], capture_output=True, text=True)
                    self.assertEqual((c.returncode, 'Traceback' in c.stderr), (2, False), c.stderr)
                    self.assertIn('HATA', c.stderr)


if __name__ == '__main__':
    unittest.main()
