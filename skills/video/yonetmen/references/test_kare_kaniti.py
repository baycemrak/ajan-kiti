"""python3 test_kare_kaniti.py"""
import hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path
BETIK = Path(__file__).with_name('kare_kaniti.py')

def sha(b): return hashlib.sha256(b).hexdigest()

class KareKaniti(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.k = Path(self.t.name)
        (self.k/'film.mp4').write_bytes(b'film'); (self.k/'p1.png').write_bytes(b'pano')
        self.yaz('kapsam.json', ['açılış'])
        self.kayit = {'film': sha(b'film'), 'satirlar': [{'id': 'açılış', 'pano': 'p1.png', 'sha256': sha(b'pano'), 'gozlem': 'el kapıda', 'karar': 'GEÇTİ'}]}
        self.yaz('inceleme.json', self.kayit)
    def tearDown(self): self.t.cleanup()

    def yaz(self, ad, veri, kodlama='utf-8'):
        (self.k/ad).write_text(veri if isinstance(veri, str) else json.dumps(veri, ensure_ascii=False), encoding=kodlama)
    def cal(self, *a):
        a = a or ('film.mp4', 'kapsam.json', 'inceleme.json')
        return subprocess.run([sys.executable, str(BETIK), *a], capture_output=True, text=True, encoding='utf-8', cwd=self.k)

    def test_eslesen_kayit_gecer_bom_ile_de(self):
        self.assertEqual(self.cal().returncode, 0, self.cal().stderr)
        self.yaz('kapsam.json', ['açılış'], 'utf-8-sig'); self.yaz('inceleme.json', self.kayit, 'utf-8-sig')
        c = self.cal(); self.assertEqual(c.returncode, 0, c.stderr); self.assertIn('1 kaydın', c.stdout)

    def test_bulgu_1_ile_cikar(self):
        (self.k/'film.mp4').write_bytes(b'yeni kurgu')
        c = self.cal(); self.assertEqual(c.returncode, 1, c.stderr); self.assertIn('Film değişti', c.stderr); self.assertNotIn('Traceback', c.stderr)
        (self.k/'film.mp4').write_bytes(b'film'); self.kayit['satirlar'][0]['karar'] = 'KALDI'; self.yaz('inceleme.json', self.kayit)
        c = self.cal(); self.assertEqual(c.returncode, 1); self.assertIn('Açık bulgu', c.stderr)

    def test_girdi_hatasi_2_ile_cikar(self):
        for hazirla, a in ((lambda: None, ('film.mp4',)), (lambda: None, ('yok.mp4', 'kapsam.json', 'inceleme.json')),
                           (lambda: self.yaz('inceleme.json', '{bozuk'), ()), (lambda: self.yaz('inceleme.json', {'satirlar': []}), ()),
                           (lambda: self.yaz('inceleme.json', {'film': sha(b'film'), 'satirlar': [{'id': 'açılış'}]}), ()),
                           (lambda: self.yaz('inceleme.json', [1]), ())):
            hazirla(); c = self.cal(*a)
            self.assertEqual(c.returncode, 2, (a, c.stdout, c.stderr)); self.assertNotIn('Traceback', c.stderr)
            if len(a) != 1: self.assertIn('HATA:', c.stderr)

if __name__ == '__main__': unittest.main()
