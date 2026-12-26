"""Örnek sahnenin sınaması: python3 test_ornek.py (numpy, Pillow, scipy, Cairo ve C++ derleyicisi gerekir; ffmpeg gerekmez)."""
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sahne  # noqa: E402
from cizgifilm import Tuval  # noqa: E402


class Ornek(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gecici = tempfile.TemporaryDirectory()
        cls.klasor = Path(cls.gecici.name)
        cls.film, cls.olcum = sahne.kur(cls.klasor)

    @classmethod
    def tearDownClass(cls):
        cls.gecici.cleanup()

    def test_iz_cizimi_sayfaya_sadik(self):
        """Hücre kendi pikselinde yeniden çizilince sayfadaki çizimle örtüşür."""
        import json
        from cizgifilm import Hucre
        v = json.loads((self.klasor / 'hucre' / 'konus.json').read_text())
        h = Hucre(v)
        w, hh = v['boy']
        t = Tuval(w, hh)
        t.temizle('#9CCBEA')
        h.ciz(t, x=v['ayak'][0], y=v['ayak'][1], boy=h.birim)
        sayfa = np.asarray(Image.open(self.klasor / 'sayfa' / 'poz.png').convert('RGB')).astype(int)
        # konus ikinci çizim: kutusunu hücrenin çapasından geri bul
        import iz
        K = iz.karakterler(sayfa.astype(float), en_kucuk=300, taban=False)
        x0, y0, x1, y1 = K[1][1]
        fark = np.abs(t.rgb().astype(int) - sayfa[y0:y1, x0:x1]).sum(2) > 90
        self.assertLess(fark.mean(), .03)

    def test_basan_ayak_kaymaz(self):
        """Aynı çizimin iki karesinde ve ortak yer noktasında dünya konumu değişmez."""
        for i in range(0, sahne.T_DUR, 2):
            self.film.kare(i), self.film.kare(i + 1)
            self.assertEqual(self.olcum[i]['basan'], self.olcum[i + 1]['basan'])
        x = [self.olcum[i]['basan'][0] for i in range(0, sahne.T_DUR, 2)]
        self.assertTrue(all(b >= a - 1e-6 for a, b in zip(x, x[1:])), 'karakter geri kaydı')

    def test_el_sapa_gelir(self):
        self.film.kare(sahne.T_UZAN + 4)
        o = self.olcum[sahne.T_UZAN + 4]
        self.assertLess(math.dist(o['el'], o['sap']), 8)

    def test_kareler_degisir_ve_siyah_degil(self):
        a, b = (self.film.kare(i).rgb().astype(int) for i in (10, 60))
        self.assertGreater(a.mean(), 60)
        self.assertGreater(np.abs(a - b).mean(), 1.)

    def test_agiz_konusurken_degisir(self):
        K = {i: self.film.kare(i).rgb().astype(int) for i in range(sahne.T_SOZ, sahne.T_SOZ + 40, 2)}
        d = [np.abs(K[i] - K[i + 2]).mean() for i in list(K)[:-1]]
        self.assertGreater(sum(v > 0 for v in d), 6)


class Kopya(unittest.TestCase):
    """SKILL.md "kopyala ve değiştir" der: sahne.py başka klasöre kopyalanınca da çalışmalı."""

    def kos(self, **ortam):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        shutil.copy(Path(sahne.__file__), d.name)
        env = {k: v for k, v in os.environ.items() if k != 'CIZGIFILM_BETIK'} | ortam
        return Path(d.name), subprocess.run([sys.executable, 'sahne.py', 'cikti', 'pano'], cwd=d.name, env=env, capture_output=True, text=True)

    def test_kopya_degiskenle_calisir(self):
        d, r = self.kos(CIZGIFILM_BETIK=str(Path(sahne.__file__).resolve().parents[1] / 'betik'))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / 'cikti' / 'pano.jpg').exists())

    def test_kopya_motoru_bulamazsa_yolunu_ister(self):
        for ortam in ({}, {'CIZGIFILM_BETIK': '/boyle/bir/klasor/yok'}):
            d, r = self.kos(**ortam)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn('CIZGIFILM_BETIK=', r.stderr)
            self.assertNotIn('Traceback', r.stderr)
            self.assertFalse((d / 'cikti').exists())


if __name__ == '__main__':
    unittest.main()
