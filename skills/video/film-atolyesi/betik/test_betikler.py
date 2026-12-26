"""python3 test_betikler.py — sentetik ses ve görüntüyle bütün ölçü betiklerini sınar (~20 sn)."""
import array, json, math, os, random, subprocess, sys, tempfile, unittest, wave
B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [B, os.path.join(B, '../../boyali-kisa-film/betik')]
import altyazi, istem_denetle, muzik_harita, teslim
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def davul(yol, bpm, sn=20, kay=.37, seed=1):
    r = random.Random(seed); n = 16000; a = [r.gauss(0, 60) for _ in range(sn * n)]; per = 60 / bpm; i = 0
    while (t := kay + i * per / 2) < sn - .2:
        tam = i % 2 == 0; hz, g, u = ((55 if i % 8 == 0 else 190), (16000 if i % 8 == 0 else 9000), .15) if tam else (3000, 2500, .03)
        for j in range(int(u * n)): a[int(t * n) + j] += g * math.exp(-j / n * 5 / u) * (math.sin(2 * math.pi * hz * j / n) + r.uniform(-.2, .2))
        i += 1
    with wave.open(yol, 'wb') as w: w.setparams((1, 2, n, 0, 'NONE', '')); w.writeframes(array.array('h', [max(-32767, min(32767, int(x))) for x in a]).tobytes())
class T(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.g = tempfile.TemporaryDirectory(); c.y = lambda s, ad: os.path.join(c.g.name, ad)
    @classmethod
    def tearDownClass(c): c.g.cleanup()
    def test_tempo(self):
        for bpm in (84, 93, 128):
            davul(self.y('d.wav'), bpm); h = muzik_harita.harita(self.y('d.wav')); self.assertAlmostEqual(h['bpm'], bpm, delta=1, msg=str(bpm)); p = 60 / bpm
            sapma = sorted(abs((v - .37 + p / 2) % p - p / 2) for v in h['vuruslar']); self.assertLess(sapma[len(sapma) * 9 // 10], .04, f'{bpm}: vuruş kayması')
            o = sorted(abs((v - .37 + 2 * p) % (4 * p) - 2 * p) for v in h['olcuBaslari']); self.assertLess(o[len(o) // 2], .05, f'{bpm}: ölçü başı')
    def test_vurussuz(self):
        ff('-f', 'lavfi', '-i', 'anoisesrc=d=12:a=0.2:seed=4', self.y('g.wav')); self.assertLess(muzik_harita.harita(self.y('g.wav'))['guven'], .25)
    def test_altyazi(self):
        open(self.y('a.srt'), 'w').write('1\n00:00:01,000 --> 00:00:04,000\nİlk satır oldukça uzun olduğu için ikiye bölünmeli\n\n2\n00:00:04,500 --> 00:00:06,000\n<i>Kısa</i>\n')
        o = altyazi.cevir(altyazi.oku(self.y('a.srt')), 30); self.assertEqual(' '.join(x['metin'] for x in o), 'İlk satır oldukça uzun olduğu için ikiye bölünmeli Kısa'); self.assertTrue(all(len(x['metin']) <= 30 for x in o)); self.assertEqual(o[-1]['bas'], 4.5)
        self.assertTrue(all(a['son'] <= b['bas'] for a, b in zip(o, o[1:])))
        json.dump({'segments': [{'start': 0, 'end': 1, 'text': ' Merhaba dünya', 'words': [{'start': 0, 'end': .4, 'word': ' Merhaba'}, {'start': .4, 'end': 1, 'word': ' dünya'}]}]}, open(self.y('w.json'), 'w')); self.assertEqual(altyazi.cevir(altyazi.oku(self.y('w.json')))[0]['kelimeler'][1], {'bas': .4, 'metin': 'dünya'})
    def test_altyazi_dosyayi_kapatir(self):
        import gc, warnings
        with open(self.y('k.srt'), 'w') as d: d.write('1\n00:00:01,000 --> 00:00:02,000\nKısa\n')
        with warnings.catch_warnings(record=True) as w: warnings.simplefilter('always'); o = altyazi.oku(self.y('k.srt')); gc.collect()
        self.assertEqual(o[0]['metin'], 'Kısa'); self.assertEqual([str(x.message) for x in w if issubclass(x.category, ResourceWarning)], [])
    def test_teslim(self):
        iyi = ['-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-ar', '48000', '-movflags', '+faststart']; tr = 'testsrc2=s=1080x1920:r=30:d=4'
        ff('-f', 'lavfi', '-i', tr, '-f', 'lavfi', '-i', 'sine=440:d=4:r=48000', '-af', 'volume=8dB', *iyi, self.y('i.mp4')); k, b = teslim.denetle(self.y('i.mp4')); self.assertEqual(k, [], b)
        ff('-f', 'lavfi', '-i', 'color=black:s=640x360:r=30:d=4', '-f', 'lavfi', '-i', 'anullsrc=r=44100:d=4', '-shortest', '-c:v', 'libx264', '-pix_fmt', 'yuv444p', self.y('k.mp4')); m = ' '.join(teslim.denetle(self.y('k.mp4'))[0])
        for s in ('çözünürlük', 'siyah', 'donuyor', 'sessizlik', 'LUFS', '44100', 'hızlı açılış', 'yuv444p'): self.assertIn(s, m)
    def test_karsilastir(self):
        t = 'testsrc2=s=540x960:r=30:d=4'; ff('-f', 'lavfi', '-i', t, self.y('e.mp4')); ff('-f', 'lavfi', '-i', t + ",drawbox=0:200:540:500:red:fill:enable='between(t,2,3)'", self.y('n.mp4')); c = lambda *a: subprocess.run([sys.executable, B + '/karsilastir.py', self.y('e.mp4'), *a], capture_output=True, text=True)
        r = c(self.y('n.mp4'), '--koru', '0-1.8', '--serit', self.y('s.png')); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('2.0-3.0', r.stdout); self.assertTrue(os.path.getsize(self.y('s.png')))
        self.assertEqual(c(self.y('n.mp4'), '--koru', '1.5-2.5').returncode, 1); self.assertIn('değişen bölüm yok', c(self.y('e.mp4')).stdout)
    def test_girdi_hatalari_2_ile_cikar(self):
        c = lambda betik, *a: subprocess.run([sys.executable, os.path.join(B, betik), *a], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        for koru in ('1-1', '1:2', '3-2', 'a-b'):
            r = c('karsilastir.py', self.y('yok-e.mp4'), self.y('yok-n.mp4'), '--koru', koru); self.assertEqual(r.returncode, 2, (koru, r.stderr)); self.assertNotIn('Traceback', r.stderr); self.assertIn('--koru', r.stderr)
        r = c('muzik_harita.py', self.y('yok.wav'), '--olcu', '0'); self.assertEqual(r.returncode, 2, r.stderr); self.assertNotIn('Traceback', r.stderr); self.assertIn('--olcu', r.stderr)
        with open(self.y('ters.vtt'), 'w', encoding='utf-8') as d: d.write('WEBVTT\n\n00:00:05.000 --> 00:00:06.000\nSonra\n\n00:00:01.000 --> 00:00:02.000\nÖnce\n')
        r = c('altyazi.py', self.y('ters.vtt'), '--cikti', self.y('ters.json')); self.assertEqual(r.returncode, 2, r.stderr); self.assertNotIn('Traceback', r.stderr); self.assertIn('HATA:', r.stderr); self.assertFalse(os.path.exists(self.y('ters.json')))
        r = c('altyazi.py', self.y('yok.srt'), '--cikti', self.y('x.json')); self.assertEqual(r.returncode, 2, r.stderr); self.assertNotIn('Traceback', r.stderr)
    def test_istem(self):
        iyi = '''REFERENCES: image 1 = fox (identity only). image 2 = harbour (place and light only).
LOOK: thick gouache, short visible strokes, melting edges, slate blue and ochre with one red accent, low warm light from the left, paper grain
STORY: A fox wants the last lantern.
0.0–2.5s Wide, slow push in. The fox lifts one paw because the rope is wet. Ends on: paw above the rope.
2.5–5.0s Close, static. The rope sags under the paw. Ends on: lantern tilting.
SOUND: 1.0s rope creak
KEEP: red scarf, short tail, one fox.'''
        self.assertEqual(istem_denetle.denetle(iyi, 5), []); k = ' '.join(istem_denetle.denetle(iyi.replace('2.5–5.0s', '3.0–5.0s').replace('slow push in', 'epic pan and zoom').replace('Ends on: lantern tilting.', 'then it falls'), 6))
        for s in ('boşluk', 'epic', 'birden çok kamera', 'Ends on', 'iki eylem', 'istenen 6'): self.assertIn(s, k)
if __name__ == '__main__': unittest.main(verbosity=1)
