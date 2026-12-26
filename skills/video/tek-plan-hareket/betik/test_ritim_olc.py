"""python3 test_ritim_olc.py — bilinen kesmeleri olan üretilmiş videolarla sınar."""
import pathlib, subprocess, tempfile
import ritim_olc as r


def video(yol, planlar):
    """planlar: (süre, x) — koyu zeminde x konumunda desenli kutu; x None ise bambaşka desen."""
    giris, ad = [], ""
    for i, (sn, x) in enumerate(planlar):
        kaynak = f"testsrc2=s=192x192:r=30:d={sn},hue=s=0" if x is None else \
            f"color=0x101010:s=192x192:r=30:d={sn},drawbox=x={x}:y=60:w=70:h=70:c=white:t=fill"
        giris += ["-f", "lavfi", "-i", kaynak]; ad += f"[{i}:v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *giris, "-filter_complex", f"{ad}concat=n={len(planlar)}:v=1", "-crf", "12", yol], check=True)


with tempfile.TemporaryDirectory() as d:
    y = str(pathlib.Path(d, "v.mp4"))
    video(y, [(1, None), (1, 20), (1, None), (1, 100), (1, None)]); s = r.olc(r.kareler(y))
    assert [c["sn"] for c in s["kesmeler"]] == [1, 2, 3, 4], s
    assert s["tekduze"], s
    video(y, [(.4, None), (2.6, 20), (.5, None), (1.5, 100)]); s = r.olc(r.kareler(y))
    assert s["plan_sn"] == [.4, 2.6, .5, 1.5] and not s["tekduze"], s
    video(y, [(1, 20), (1, 50)]); s = r.olc(r.kareler(y))      # aynı kutu yer değiştirir: taşınıyor
    assert len(s["kesmeler"]) == 1 and s["kesmeler"][0]["tasima"] > .8, s
    video(y, [(1, 20), (1, None)]); s = r.olc(r.kareler(y))    # bambaşka görüntü: taşınmıyor
    assert len(s["kesmeler"]) == 1 and s["kesmeler"][0]["tasima"] < .6, s
    video(y, [(2, 20)]); s = r.olc(r.kareler(y))
    assert s["plan_sayisi"] == 1 and s["durgun_pay"] == 1, s
print("5 sınama geçti")
