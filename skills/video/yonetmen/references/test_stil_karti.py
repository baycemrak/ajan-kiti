import copy
import glob
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

import stil_karti as sk

BURASI = os.path.dirname(os.path.abspath(__file__))
KARTLAR = sorted(glob.glob(os.path.join(BURASI, 'stil-kartlari', '*.json')))
EN, BOY = 480, 270


def kart(ad):
    with open(os.path.join(BURASI, 'stil-kartlari', ad + '.json'), encoding='utf-8') as d:
        return json.load(d)


def png(klasor, ad, renk_at):
    """renk_at(x, y) → (r, g, b). Ham PPM yazılır, ffmpeg PNG'ye çevirir."""
    ppm, yol = os.path.join(klasor, ad + '.ppm'), os.path.join(klasor, ad + '.png')
    with open(ppm, 'wb') as d:
        d.write(b'P6 %d %d 255\n' % (EN, BOY) + bytes(v for y in range(BOY) for x in range(EN) for v in renk_at(x, y)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ppm, yol], check=True)
    return yol


def cizgili(k, kay=0, kalin=4):
    """Düz boyalı, tek gölgeli, konturlu figür: kart paletinden. kay: figürü yatay kaydırır (başka poz)."""
    p = {r: sk.rgb(h) for r, h in k['palet'].items() if r in sk.ROLLER}
    x0, x1, y0, y1 = 150 + kay, 330 + kay, 50, 220

    def renk(x, y):
        if not (x0 <= x < x1 and y0 <= y < y1):
            return p['fon']
        if min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y) < kalin or abs(y - 110) < kalin // 2 or abs(x - (x0 + 60)) < kalin // 2:
            return p['cizgi']
        if 70 <= y < 95 and x0 + 80 <= x < x0 + 110:
            return p['vurgu']
        return p['golge'] if x > x0 + 120 else p['ozne']
    return renk


def boyali(k, tohum=1):
    """Kontursuz, fırça gürültülü, ton geçişli kütle."""
    z = random.Random(tohum)
    p = {r: sk.rgb(h) for r, h in k['palet'].items() if r in sk.ROLLER}

    def renk(x, y):
        if 140 <= x < 340 and 40 <= y < 230:
            t = (x - 140) / 200
            taban = [a + (b - a) * t for a, b in zip(p['ozne'], p['golge'])]
        else:
            taban = [v * (0.8 + 0.4 * y / BOY) for v in p['fon']]
        return tuple(max(0, min(255, round(v + z.uniform(-18, 18)))) for v in taban)
    return renk


class Dogrula(unittest.TestCase):
    def test_butun_kartlar_gecer(self):
        self.assertTrue(12 <= len(KARTLAR) <= 14, len(KARTLAR))
        for yol in KARTLAR:
            with self.subTest(yol=os.path.basename(yol)):
                k = sk.kart_oku(yol)
                self.assertEqual(sk.dogrula(k), [])
                self.assertEqual(k['ad'] + '.json', os.path.basename(yol))

    def test_kartlar_birbirinden_ayrisir(self):
        imza = [(k['cizgi']['tip'], k['golgeleme'], k['hareket']['kare'], k['palet']['fon']) for k in map(sk.kart_oku, KARTLAR)]
        self.assertEqual(len(set(imza)), len(imza))

    def test_belge_kartlarla_ayni(self):
        with open(os.path.join(BURASI, 'stil-kartlari.md'), encoding='utf-8') as d:
            md = d.read()
        for k in map(sk.kart_oku, KARTLAR):
            for parca in [f"(`{k['ad']}`)", k['baslik'], k['istem_eki'], *k['bozulma'], *(h for _, h in sk.kart_paleti(k))]:
                self.assertIn(parca, md, k['ad'])

    def bulgu(self, degis):
        k = copy.deepcopy(kart('cagdas-tv-cizgisi'))
        degis(k)
        return ' | '.join(sk.dogrula(k))

    def test_eksik_alan_ve_bozuk_deger(self):
        self.assertIn('eksik ya da boş alan: doku', self.bulgu(lambda k: k.pop('doku')))
        self.assertIn('palet:', self.bulgu(lambda k: k['palet'].update(fon='#12345')))
        self.assertIn('palet:', self.bulgu(lambda k: k['palet'].pop('vurgu')))
        self.assertIn('golgeleme:', self.bulgu(lambda k: k.update(golgeleme='yumuşak')))
        self.assertIn('bozulma:', self.bulgu(lambda k: k.update(bozulma=['tek belirti'])))
        self.assertIn('hareket:', self.bulgu(lambda k: k['hareket'].pop('smear')))
        self.assertIn('olcu:', self.bulgu(lambda k: k.update(olcu={'ayrik_renk': [9, 3]})))
        self.assertEqual(sk.dogrula([]), ['kart bir JSON nesnesi olmalı'])

    def test_yanlis_tipli_alan_bulgudur_iz_dokmez(self):
        self.assertIn('palet:', self.bulgu(lambda k: k['palet'].update(ek=None)))
        self.assertIn('palet:', self.bulgu(lambda k: k['palet'].update(ek=5)))
        self.assertIn('palet:', self.bulgu(lambda k: k['palet'].update(ek='#112233')))
        self.assertIn('golgeleme:', self.bulgu(lambda k: k.update(golgeleme=['duz'])))
        self.assertIn('golgeleme:', self.bulgu(lambda k: k.update(golgeleme={'a': 1})))
        self.assertIn('cizgi:', self.bulgu(lambda k: k['cizgi'].update(tip=['yok'])))
        self.assertIn('hareket:', self.bulgu(lambda k: k['hareket'].update(kare=['ikiler'])))

    def test_palet_buyuklugu(self):
        self.assertIn('5 ayrı renk var, en_cok_renk 4', self.bulgu(lambda k: k.update(en_cok_renk=4)))

    def test_kontrast(self):
        # özne fona yakın ve çizgi de fondan ayrışmıyor: siluet kaybolur
        self.assertIn('özne–fon kontrastı', self.bulgu(lambda k: k['palet'].update(ozne='#35506F', cizgi='#22384F')))
        # dolgu fona yakın ama koyu kontur ikisinden de ayrışıyor: geçer
        self.assertEqual(self.bulgu(lambda k: k['palet'].update(ozne='#F4EEDF', fon='#EFE8D8')), '')
        # aynı dolgu kontursuz kartta kalır
        self.assertIn('özne–fon kontrastı', self.bulgu(lambda k: (k['palet'].update(ozne='#F4EEDF', fon='#EFE8D8'), k['cizgi'].update(tip='yok'))))

    def test_istem_ekinde_ozel_ad(self):
        self.assertIn('Hayali Stüdyo', self.bulgu(lambda k: k.update(istem_eki='flat fills, Hayali Stüdyo look')))
        self.assertIn('style of', self.bulgu(lambda k: k.update(istem_eki='in the style of a famous series')))
        self.assertIn("Usta's", self.bulgu(lambda k: k.update(istem_eki="thick lines like Usta's films")))
        # yanlış alarm olmamalı: cümle başı, tek büyük harfli sıfat, kısaltma
        self.assertEqual(self.bulgu(lambda k: k.update(istem_eki='Flat fills. Thick ink line, Japanese woodblock feel, TV cartoon, 2D look')), '')


class Kare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gecici = tempfile.TemporaryDirectory()
        d = cls.gecici.name
        cls.tv, cls.guaj = kart('cagdas-tv-cizgisi'), kart('boyali-guaj')
        cls.duz = png(d, 'duz', cizgili(cls.tv))
        cls.duz2 = png(d, 'duz2', cizgili(cls.tv, kay=40))
        cls.tablo = png(d, 'tablo', boyali(cls.guaj))
        cls.tablo2 = png(d, 'tablo2', boyali(cls.guaj, tohum=2))
        baska = copy.deepcopy(cls.tv)
        baska['palet'].update(ozne='#4CAF50', golge='#2E7D32', fon='#F8E9F0')
        cls.baska_renk = png(d, 'baska', cizgili(baska))
        kayip = copy.deepcopy(cls.tv)
        kayip['palet'].update(ozne=cls.tv['palet']['fon'], golge=cls.tv['palet']['fon'], vurgu=cls.tv['palet']['fon'])
        cls.kayip = png(d, 'kayip', cizgili(kayip))

    @classmethod
    def tearDownClass(cls):
        cls.gecici.cleanup()

    def test_olc_uyan_kareler(self):
        for kare, k in ((self.duz, self.tv), (self.tablo, self.guaj)):
            satir, bulgu = sk.olc(kare, k)
            self.assertEqual(bulgu, [], '\n'.join(satir))

    def test_olc_duz_kare_boyali_karta_uymaz(self):
        _, bulgu = sk.olc(self.duz, self.guaj)
        self.assertIn('ayrık renk sayısı (boyali)', bulgu)
        self.assertIn('çizgi piksel payı (yok)', bulgu)

    def test_olc_boyali_kare_duz_karta_uymaz(self):
        _, bulgu = sk.olc(self.tablo, self.tv)
        self.assertIn('ayrık renk sayısı (tek-golge)', bulgu)

    def test_olc_baska_palet(self):
        _, bulgu = sk.olc(self.baska_renk, self.tv)
        self.assertEqual(bulgu, ['palet dışı piksel payı'])

    def test_olc_ozne_fona_karismis(self):
        _, bulgu = sk.olc(self.kayip, self.tv)
        self.assertIn('özne kutusunda fondan ayrışan kütle', bulgu)

    def test_olc_ozne_kutusu(self):
        # kutu figürün dışına verilirse orada kütle bulunmaz
        _, bulgu = sk.olc(self.duz, self.tv, (0.0, 0.0, 0.2, 0.2))
        self.assertEqual(bulgu, ['özne kutusunda fondan ayrışan kütle'])

    def test_olc_kartin_kendi_araligi(self):
        k = copy.deepcopy(self.tv)
        k['olcu'] = {'cizgi_orani': [0.20, 0.40]}
        _, bulgu = sk.olc(self.duz, k)
        self.assertEqual(bulgu, ['çizgi piksel payı (kalin)'])

    def test_karsilastir(self):
        self.assertEqual(sk.karsilastir(self.duz, self.duz2)[1], [])       # aynı stil, başka poz
        self.assertEqual(sk.karsilastir(self.tablo, self.tablo2)[1], [])   # aynı boya, başka gürültü
        self.assertEqual(sk.karsilastir(self.duz, self.baska_renk)[1], ['palet uzaklığı (ağırlıklı ΔE)'])
        fark = sk.karsilastir(self.duz, self.tablo)[1]
        self.assertIn('ayrık renk sayısı', fark)
        self.assertIn('ince yapı (çizgi) payı', fark)

    def test_komut_satiri(self):
        def kos(*arg):
            c = subprocess.run([sys.executable, os.path.join(BURASI, 'stil_karti.py'), *arg], capture_output=True, text=True)
            return c.returncode, c.stdout
        tv, guaj = (os.path.join(BURASI, 'stil-kartlari', a + '.json') for a in ('cagdas-tv-cizgisi', 'boyali-guaj'))
        self.assertEqual(kos('dogrula', *KARTLAR)[0], 0)
        bozuk = os.path.join(self.gecici.name, 'bozuk.json')
        with open(bozuk, 'w', encoding='utf-8') as d:
            json.dump({**self.tv, 'en_cok_renk': 2}, d)
        self.assertEqual(kos('dogrula', tv, bozuk)[0], 1)
        kod, cikti = kos('olc', self.duz, tv)
        self.assertEqual(kod, 0, cikti)
        self.assertIn('stilin tuttuğunu göz söyler', cikti)
        self.assertEqual(kos('olc', self.duz, guaj)[0], 1)
        self.assertEqual(kos('olc', self.duz, tv, '--ozne', '0,0,0.2,0.2')[0], 1)
        self.assertEqual(kos('karsilastir', self.duz, self.duz2)[0], 0)
        self.assertEqual(kos('karsilastir', self.duz, self.tablo)[0], 1)
        for arg in ((), ('olc', self.duz), ('olc', self.duz, bozuk), ('olc', bozuk, tv), ('olc', 'yok.png', tv),
                    ('olc', self.duz, tv, '--ozne', '1,2'), ('dogrula', 'yok.json'), ('karsilastir', self.duz, 'yok.png')):
            self.assertEqual(kos(*arg)[0], 2, arg)


if __name__ == '__main__':
    unittest.main()
