"""python3 test_title.py"""
import os, subprocess, sys, tempfile
from title import check, words

HERE = os.path.dirname(os.path.abspath(__file__))
def cli(*a):
    return subprocess.run([sys.executable, os.path.join(HERE, "title.py"), *a], capture_output=True, text=True,
                          encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

def kinds(title, thumb=None): return {k for k, _ in check(title, thumb)["issues"]}

assert len(words("Üç Şüpheli Çöpten Çıktı")) == 4
assert "duplicate" in kinds("Kapı Neden AÇIK?", "açık")
assert "duplicate" in kinds("İki Cuma, Bir Casus", "IKI")
assert "duplicate" not in kinds("İki Şüpheli ve Bir Casus", "BİR KASA VE")
assert "thumb-length" not in kinds("Almanya Bebeği Neden Yasakladı?", "KİM DİNLİYOR?")
assert "thumb-length" in kinds("Almanya Bebeği Neden Yasakladı?", "BU BEBEK SİZİ DİNLİYOR")
assert "vague" in kinds("İnanılmaz Sır: 3 Mektup")
assert "vague" not in kinds("Sir Isaac Newton'ın 1687 Hatası")       # "Sir" unvandır, "sır" değil
assert "vague" in kinds("Kasanın Sırrı: 3 Mektup")
for baslik in ("En Büyük Sır", "en büyük sır", "EN BÜYÜK SIR", "SIR: 3 MEKTUP"):       # Türkçe "sır" belirsiz sözdür
    assert "vague" in kinds(baslik), baslik
for baslik in ("Sir Isaac Newton'ın 1687 Hatası", "SIR Isaac Newton'ın 1687 Hatası", "Sir Alex 1999'da Ne Dedi?"):
    assert "vague" not in kinds(baslik), baslik

with tempfile.TemporaryDirectory() as d:
    def dosya(ad, metin, enc="utf-8"):
        with open(os.path.join(d, ad), "w", encoding=enc) as fh: fh.write(metin)
        return os.path.join(d, ad)
    bom = cli(dosya("bom.txt", "Üç Mektup, 1 Kasa\n", "utf-8-sig"), "--json")
    assert bom.returncode == 0 and '"chars": 17' in bom.stdout, bom.stdout + bom.stderr
    for enc in ("utf-16", "cp1254"):                      # UTF-8 olmayan dosya: iz dökümü değil HATA: + 2
        r = cli(dosya("kod.txt", "Üç Şüpheli Çöpten Çıktı\n", enc))
        assert r.returncode == 2 and "HATA:" in r.stderr and "Traceback" not in r.stderr, (enc, r.returncode, r.stderr)
    for a in (["-h"], ["--help"]):
        r = cli(*a)
        assert r.returncode == 0 and "title.py" in r.stdout and not r.stderr, (a, r.returncode, r.stdout, r.stderr)
    for a in (["--title"], ["--title", ""], ["--title", "   "], [dosya("bos.txt", "\n\n")],
              [os.path.join(d, "yok.txt")], ["--title", "x", "--thumb"], []):
        r = cli(*a)
        assert r.returncode == 2, (a, r.returncode, r.stdout, r.stderr)
        assert "Traceback" not in r.stderr and (not a or "HATA:" in r.stderr), (a, r.stderr)
print("title: ok")
