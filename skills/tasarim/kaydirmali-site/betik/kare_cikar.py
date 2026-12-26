#!/usr/bin/env python3
"""Videodan kaydırmayla oynatılacak WebP kare dizisi çıkarır. Yalnız ffmpeg/ffprobe ister.

python3 kare_cikar.py film.mp4 site/kareler [--kare 120] [--bas 0] [--son 6.5] [--en 1600] [--mobil-en 828] [--kalite 72]

Çıktı: genis/0001.webp…, dar/0001.webp…, ilk.webp ve liste.json. Dolu klasörün üstüne yazmaz.
"""
import argparse, json, pathlib, subprocess, sys


def calistir(*a):
    s = subprocess.run(a, capture_output=True, text=True)
    if s.returncode:
        sys.exit(f"{a[0]} hatası: {s.stderr.strip()}")
    return s.stdout


def cikar(video, hedef, kare=120, bas=0.0, son=None, en=1600, mobil_en=828, kalite=72):
    video, hedef = pathlib.Path(video), pathlib.Path(hedef)
    if not video.is_file():
        sys.exit(f"video yok: {video}")
    if hedef.exists() and any(hedef.iterdir()):
        sys.exit(f"klasör dolu, üstüne yazılmadı: {hedef}")
    b = json.loads(calistir("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate:format=duration", "-of", "json", str(video)))
    if not b.get("streams"):
        sys.exit("dosyada görüntü izi yok")
    sure = float(b["format"]["duration"]); pay, payda = map(int, b["streams"][0]["avg_frame_rate"].split("/"))
    son = min(son or sure, sure)
    if not 0 <= bas < son or kare < 2:
        sys.exit(f"aralık geçersiz: {bas}–{son} (video {sure:.2f} sn), kare {kare}")
    kare = min(kare, int((son - bas) * pay / payda))  # kaynakta olmayan kare çoğaltılmaz
    liste = {"boyutlar": {}}
    for ad, w in (("genis", en), ("dar", mobil_en)):
        k = hedef / ad; k.mkdir(parents=True)
        calistir("ffmpeg", "-v", "error", "-ss", str(bas), "-t", str(son - bas), "-i", str(video), "-an", "-vf",
                 f"fps={kare / (son - bas)},scale='min({w},iw)':-2:flags=lanczos", "-frames:v", str(kare), "-c:v", "libwebp", "-quality", str(kalite), str(k / "%04d.webp"))
        d = sorted(k.glob("*.webp"))
        olcu = calistir("ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(d[0])).strip().split(",")
        liste["boyutlar"][ad] = {"en": int(olcu[0]), "boy": int(olcu[1]), "bayt": sum(x.stat().st_size for x in d)}
        liste["kare"] = min(liste.get("kare", len(d)), len(d))
    (hedef / "ilk.webp").write_bytes((hedef / "genis/0001.webp").read_bytes())
    (hedef / "liste.json").write_text(json.dumps(liste, indent=1))
    return liste


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video"); p.add_argument("hedef")
    for ad, tur, v in (("kare", int, 120), ("bas", float, 0.0), ("son", float, None), ("en", int, 1600), ("mobil-en", int, 828), ("kalite", int, 72)):
        p.add_argument("--" + ad, type=tur, default=v)
    s = cikar(**vars(p.parse_args()))
    for ad, o in s["boyutlar"].items():
        mb = o["bayt"] / 1e6
        print(f"{ad}: {s['kare']} kare, {o['en']}x{o['boy']}, {mb:.1f} MB" + ("  ← ağır: --kare ya da --kalite düşür" if mb > (12 if ad == "genis" else 5) else ""))
