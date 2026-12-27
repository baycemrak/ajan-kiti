"""Motor sınamaları: python -m unittest test_motor (numpy, Pillow, scipy ve Cairo gerekir)."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import cizgifilm as cf
import iz


def sayfa():
    """Düz mavi zemin üstünde iki figür: koyu konturlu sarı gövde, içinde kırmızı kare ve zemin renginde delik."""
    im = np.full((240, 420, 3), (156, 203, 234), float)
    for x0 in (40, 250):
        im[30:210, x0:x0 + 130] = (30, 20, 16)
        im[38:202, x0 + 8:x0 + 122] = (236, 190, 60)
        im[60:100, x0 + 30:x0 + 70] = (200, 50, 45)
        im[130:170, x0 + 60:x0 + 100] = (156, 203, 234)
    return im


class Iz(unittest.TestCase):
    def test_sinir_ince_cikintida_erken_durmaz(self):
        m = np.zeros((40, 40), bool)
        m[10:30, 10:30] = True
        m[5:10, 20] = True                                   # tek piksel eninde çıkıntı: iz buradan başlar
        p = iz.sinir(m)
        self.assertAlmostEqual(abs(iz._alan(p)), 19 * 19, delta=2)

    def test_sinir_rastgele_sekillerde_alan(self):
        R = np.random.default_rng(3)
        for _ in range(60):
            m = nd.binary_dilation(R.random((40, 40)) > .93, iterations=int(R.integers(1, 4)))
            m[[0, -1]] = False
            m[:, [0, -1]] = False
            lab, n = nd.label(m)
            for q in range(1, n + 1):
                r = lab == q
                p = iz.sinir(r)
                dolu = nd.binary_fill_holes(r).sum()
                self.assertLess(abs(abs(iz._alan(p)) - (dolu - len(p) / 2 - 1)), max(3, .08 * dolu))

    def test_cokgen_cok_adada_en_buyugunu_izler(self):
        m = np.zeros((60, 60), bool)
        m[2:4, 2:4] = True                                   # küçük ada önce gelir
        m[20:50, 20:50] = True
        self.assertGreater(abs(iz._alan(iz.cokgen(m))), 600)

    def test_sayfadan_iki_hucre(self):
        H = [iz.hucre(sayfa()[y0:y1, x0:x1], m) for m, (x0, y0, x1, y1) in iz.karakterler(sayfa(), taban=False)]
        self.assertEqual(len(H), 2)
        for v in H:
            self.assertEqual(v['boy'], [130, 180])
            renkler = {p['renk'] for p in v['parcalar']}
            self.assertTrue(any(int(r[1:3], 16) > 220 and int(r[5:7], 16) < 90 for r in renkler), renkler)      # sarı
            self.assertTrue(any(int(r[1:3], 16) > 180 and int(r[3:5], 16) < 80 for r in renkler), renkler)      # kırmızı
            self.assertLess(int(v['murekkep'][1:3], 16), 60)

    def test_sil_cizimi_komsu_boyayla_doldurur(self):
        im = sayfa()
        m, (x0, y0, x1, y1) = iz.karakterler(im, taban=False)[0]
        c = im[y0:y1, x0:x1]
        sil = np.zeros_like(m)
        sil[26:74, 26:74] = True                             # kırmızı kare ve çevresi
        v = iz.hucre(c, m, sil=sil)
        self.assertFalse(any(int(p['renk'][1:3], 16) > 180 and int(p['renk'][3:5], 16) < 80 for p in v['parcalar']))

    def test_komut_capayi_hucre_pikseline_cevirir(self):
        import subprocess, sys
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            Image.fromarray(sayfa().astype(np.uint8)).save(d / 's.png')
            (d / 'c.json').write_text(json.dumps({'b': {'el': [300, 60]}}))
            subprocess.run([sys.executable, str(Path(iz.__file__)), str(d / 's.png'), str(d / 'h'), '--ad=-,b', '--capa', str(d / 'c.json'),
                            '--izgara', '--birim', '200'], check=True, capture_output=True)
            self.assertFalse((d / 'h' / '-.json').exists())
            v = json.loads((d / 'h' / 'b.json').read_text())
            self.assertEqual(v['capa']['el'], [300 - v['kaynak'][0], 60 - v['kaynak'][1]])
            self.assertEqual(v['birim'], 200)
            self.assertTrue((d / 'h' / 's-izgara.jpg').exists())

    def test_komut_yanlis_capa_adinda_durur(self):
        import subprocess, sys
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            Image.fromarray(sayfa().astype(np.uint8)).save(d / 's.png')
            (d / 'c.json').write_text(json.dumps({'bb': {'el': [300, 60]}}))
            r = subprocess.run([sys.executable, str(Path(iz.__file__)), str(d / 's.png'), str(d / 'h'), '--ad=a,b', '--capa', str(d / 'c.json')],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('bb', r.stderr)

    def test_komut_klasor_disina_cikan_adi_reddeder(self):
        import subprocess, sys
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            Image.fromarray(sayfa().astype(np.uint8)).save(d / 's.png')
            for ad in ('../kacak', 'alt/b', 'alt\\b', '..', ''):
                r = subprocess.run([sys.executable, str(Path(iz.__file__)), str(d / 's.png'), str(d / 'h' / 'ic'), '--ad=a,' + ad],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (ad, r.stderr))
                self.assertIn('--ad', r.stderr)
                self.assertNotIn('Traceback', r.stderr)
            self.assertEqual([y.name for y in d.rglob('*.json')], [])        # hiçbir hücre yazılmadı, klasörün dışına da

    def test_komut_bos_sayfada_durur(self):
        import subprocess, sys
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            Image.new('RGB', (300, 200), (156, 203, 234)).save(d / 's.png')
            r = subprocess.run([sys.executable, str(Path(iz.__file__)), str(d / 's.png'), str(d / 'h')], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('çizim bulunamadı', r.stderr)


class Motor(unittest.TestCase):
    def hucre(self, **ek):
        return cf.Hucre({'boy': [100, 200], 'ayak': [50, 199], 'murekkep': '#000000', 'birim': 200,
                         'siluet': [[0, 0], [100, 0], [100, 200], [0, 200]],
                         'parcalar': [{'renk': '#FF0000', 'dis': [[10, 10], [90, 10], [90, 190], [10, 190]]}]} | ek)

    def test_kalem_dolgu_ve_donusum(self):
        t = cf.Tuval(400, 300)
        t.temizle('#FFFFFF')
        h = self.hucre()
        h.ciz(t, x=200, y=280, boy=200)
        self.assertEqual(tuple(t.rgb()[150, 200]), (255, 0, 0))
        self.assertEqual(tuple(t.rgb()[83, 153]), (0, 0, 0))             # kontur payı
        self.assertEqual(tuple(t.rgb()[150, 320]), (255, 255, 255))
        np.testing.assert_allclose(h.nokta('ayak', x=200, y=280, boy=200), (200, 280))

    def test_cizgi_delik_birakmaz(self):
        for uclar in ([(20, 30), (80, 30)], [(80, 30), (20, 30)], [(20, 10), (50, 50), (80, 10)]):   # iki yön ve dönüş
            t = cf.Tuval(100, 60)
            t.temizle('#ffffff')
            t.cizgi(np.array(uclar, float), np.full(len(uclar), 8.), '#000000')
            for x, y in uclar:                               # uç dairesi ile gövdenin örtüştüğü yer dolu olmalı
                self.assertLess(t.px[y - 3:y + 4, x - 3:x + 4, :3].max(), 10, (uclar, x, y))

    def test_ezme_hacmi_korur_ve_ayak_yerinde_kalir(self):
        h = self.hucre()
        for ez in (.8, 1., 1.25):
            M = h.matris(x=0, y=0, boy=200, ez=ez)
            self.assertAlmostEqual(M[1, 1] * M[0, 0] ** 2, 1., places=6)      # boy × en² sabit
            np.testing.assert_allclose(cf.uygula(M, h.capa['ayak']), (0, 0), atol=1e-9)

    def test_ayna_yatay_cevirir(self):
        h = self.hucre(capa={'el': [90, 50]})
        self.assertGreater(h.nokta('el', x=0, y=0, boy=200)[0], 0)
        self.assertLess(h.nokta('el', x=0, y=0, boy=200, ayna=True)[0], 0)

    def test_yuruyus_ortak_nokta_kipirdamaz(self):
        a = self.hucre(capa={'giris': [20, 199], 'cikis': [80, 199]})
        b = self.hucre(capa={'giris': [30, 199], 'cikis': [30, 199]})
        c = self.hucre(capa={'giris': [40, 199], 'cikis': [70, 199]})
        Y = cf.Yuruyus([a, b, c])
        for n in range(7):
            h1, x1 = Y.yer(n, 100., 200)
            h2, x2 = Y.yer(n + 1, 100., 200)
            cikis = h1.nokta('cikis', x=x1, y=0, boy=200, capa='giris')
            np.testing.assert_allclose(cikis, (x2, 0), atol=1e-9)        # bu çizimin çıkış noktası = sonrakinin giriş noktası
        self.assertAlmostEqual(Y.adim(200), 90.)

    def test_uste_ev_capasina_oturur(self):
        ev = self.hucre(capa={'agiz': [50, 60]})
        ek = cf.Hucre({'boy': [10, 10], 'ayak': [5, 9], 'murekkep': '#00FF00', 'capa': {'merkez': [5, 5]},
                       'siluet': [[0, 0], [10, 0], [10, 10], [0, 10]], 'parcalar': []})
        t = cf.Tuval(400, 300)
        t.temizle('#FFFFFF')
        yer = dict(x=200, y=280, boy=200)
        ev.ciz(t, **yer)
        ek.uste(t, ev, 'agiz', yer, kat=2.)
        x, y = ev.nokta('agiz', **yer)
        self.assertEqual(tuple(t.rgb()[int(y), int(x)]), (0, 255, 0))
        self.assertEqual(tuple(t.rgb()[int(y) + 14, int(x)]), (255, 0, 0))

    def test_eksik_capa_hucreyi_ve_capayi_soyler(self):
        agiz = {'boy': [10, 10], 'ayak': [5, 9], 'murekkep': '#00FF00', 'siluet': [[0, 0], [10, 0], [10, 10], [0, 10]], 'parcalar': []}
        t, yer = cf.Tuval(40, 40), dict(x=20, y=38, boy=30)
        for ev, ek, hucre, capa in ((self.hucre(), cf.Hucre(agiz | {'capa': {'merkez': [5, 5]}}, 'agiz-A'), 'konus', 'agiz'),      # evde ağız çapası yok
                                    (self.hucre(capa={'agiz': [50, 60]}), cf.Hucre(agiz, 'agiz-A'), 'agiz-A', 'merkez')):       # ağız hücresinde merkez yok
            ev.ad = 'konus'
            with self.assertRaises(KeyError) as h:
                ek.uste(t, ev, 'agiz', yer)
            for parca in (f"'{hucre}'", f"'{capa}'", 'ayak', '--capa', f'{{"{hucre}": {{"{capa}": [x, y]}}}}'):
                self.assertIn(parca, str(h.exception))
        with self.assertRaises(KeyError) as h:
            self.hucre().nokta('el', **yer)
        self.assertIn("'el' çapası yok", str(h.exception))
        with self.assertRaises(KeyError) as h:
            cf.Yuruyus([cf.Hucre(agiz | {'capa': {'giris': [1, 9]}}, 'y1')]).adim(100)
        self.assertIn("'y1' hücresinde 'cikis' çapası yok", str(h.exception))

    def test_kamera_paralaks(self):
        k = cf.Kamera(1000, 500)
        a = cf.uygula(k.matris(600, 250), (500, 250))[0]
        b = cf.uygula(k.matris(600, 250, derinlik=1.6), (500, 250))[0]
        self.assertAlmostEqual(a, 400.)
        self.assertAlmostEqual(b, 340.)                                   # yakın katman daha çok kayar

    def test_cizelge_ve_zamanlama(self):
        c = cf.Cizelge([(10, 'b'), (0, 'a'), (20, 'c')])
        self.assertEqual(c.al(9), ('a', 9, 0))
        self.assertEqual(c.al(10), ('b', 0, 1))
        self.assertEqual(c.al(99)[0], 'c')
        self.assertEqual((cf.yumusa(0), cf.yumusa(1), cf.asim(1)), (0, 1, 1))
        self.assertGreater(cf.asim(.8), 1)

    def test_agiz_cizelgesi(self):
        with tempfile.TemporaryDirectory() as d:
            y = Path(d) / 'a.json'
            y.write_text(json.dumps({'fps': 24, 'sure': .25, 'kareler': ['MBP', 'A', 'A'],
                                     'cizelge': [{'t': 0, 'sure': .125, 'sekil': 'O'}]}))
            self.assertEqual([cf.agiz_cizelgesi(y, 24)(i) for i in (-1, 0, 2, 3)], ['IDLE', 'MBP', 'A', 'IDLE'])
            self.assertEqual([cf.agiz_cizelgesi(y, 12)(i) for i in (0, 1, 2)], ['O', 'O', 'IDLE'])

    def test_dolgu_tutarsiz_sayida_hata_verir(self):
        t = cf.Tuval(20, 20)
        with self.assertRaises(ValueError):
            t.dolgu([(0, 0), (5, 0), (5, 5)], [3, 4], [255, 255])
        with self.assertRaises(ValueError):
            t.dolgu([(0, 0), (5, 0), (5, 5)], [3], [255, 255])
        with self.assertRaises(ValueError):
            t.cokgen([1, 2, 3, 4, 5], '#FF0000')

    def test_saydam_paletli_resim_alfayi_korur(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            im = Image.new('P', (8, 8), 0)
            im.putpalette([0, 0, 0, 255, 0, 0] + [0] * 762)
            im.putpixel((4, 4), 1)
            im.save(Path(d) / 'p.png', transparency=0)
            r = cf.Resim(Path(d) / 'p.png')
        self.assertFalse(r.alfasiz)
        t = cf.Tuval(8, 8)
        t.temizle('#FFFFFF')
        t.resim(r, yumusak=False)
        self.assertEqual(tuple(t.rgb()[0, 0]), (255, 255, 255))

    @unittest.skipUnless(__import__('shutil').which('ffmpeg') and __import__('shutil').which('ffprobe'), 'ffmpeg yok')
    def test_kisa_ses_videoyu_kesmez(self):
        import subprocess, wave
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with wave.open(str(d / 's.wav'), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\0\0' * 24000)   # 0,5 sn
            f = cf.Film(64, 64, 24, 48)                                                                       # 2 sn
            f.ciz(lambda t, i: t.temizle('#204060'))
            f.video(d / 'v.mp4', ses=d / 's.wav')
            sn = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(d / 'v.mp4')],
                                      capture_output=True, text=True, check=True).stdout)
        self.assertAlmostEqual(sn, 2.0, delta=0.15)

    def test_denetle_siyah_ve_donuk(self):
        o = [{'kare': i, 'parlaklik': 100., 'fark': 1.} for i in range(60)]
        self.assertEqual(cf.denetle(o, 24), [])
        o[5]['parlaklik'] = 0
        for i in range(10, 50):
            o[i]['fark'] = 0
        b = cf.denetle(o, 24)
        self.assertTrue(any(s.startswith('SİYAH') for s in b) and any(s.startswith('DONUK') for s in b), b)


if __name__ == '__main__':
    unittest.main()
