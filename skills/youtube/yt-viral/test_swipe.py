"""python3 test_swipe.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class Swipe(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = self.tmp.name
    def tearDown(self): self.tmp.cleanup()

    def cli(self, veri, *a, enc="utf-8"):
        p = os.path.join(self.d, "v.json")
        with open(p, "w", encoding=enc) as fh: fh.write(veri if isinstance(veri, str) else json.dumps(veri))
        return subprocess.run([sys.executable, os.path.join(HERE, "swipe.py"), p, *a], capture_output=True, text=True,
                              encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def outliers(self, veri, *a, **k):
        r = self.cli(veri, "--json", *a, **k)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(r.stdout)["outliers"]

    def test_own_list_ranks_by_channel_median(self):
        veri = [{"channel": "A", "title": f"v{i}", "views": v} for i, v in enumerate((100, 100, 100, 100, 900))]
        o = self.outliers(veri)
        self.assertEqual([(x["title"], x["multiple"]) for x in o], [("v4", 9.0)])

    def test_views_as_text_and_null_title(self):
        veri = [{"channel": "A", "title": None, "views": v} for v in ("412,000", "412 000", 412000, "412000", "4,120,000")]
        o = self.outliers(veri, enc="utf-8-sig")
        self.assertEqual([(x["views"], x["multiple"], x["title"]) for x in o], [(4120000, 10.0, "")])

    def test_yt_dlp_playlist_json(self):
        veri = {"_type": "playlist", "channel": "Kanal", "uploader": "Kanal",
                "entries": [{"title": f"v{i}", "view_count": v, "url": f"https://youtu.be/{i}", "duration": 60}
                            for i, v in enumerate((100, 100, 100, 100, 500))]
                + [{"title": "üyelere özel", "view_count": None}]}
        o = self.outliers(veri)
        self.assertEqual([(x["channel"], x["title"], x["multiple"], x["url"]) for x in o],
                         [("Kanal", "v4", 5.0, "https://youtu.be/4")])
        veri["entries"][4]["uploader"] = "Konuk"      # kaydın kendi kanalı üstteki addan önce gelir
        self.assertEqual(self.outliers(veri), [])

    def test_yt_dlp_channel_root_nests_the_videos_in_tabs(self):
        def sekme(ad, izlenmeler):
            return {"_type": "playlist", "title": "Kanal - " + ad, "id": "UC1",
                    "entries": [{"title": f"{ad}{i}", "view_count": v, "url": f"https://youtu.be/{ad}{i}"}
                                for i, v in enumerate(izlenmeler)]}
        veri = {"_type": "playlist", "title": "Kanal", "channel": "Kanal",
                "entries": [sekme("Videos", (100, 100, 100, 900)), sekme("Shorts", (100, 100))]}
        o = self.outliers(veri)
        self.assertEqual([(x["channel"], x["title"], x["views"], x["median"], x["multiple"]) for x in o],
                         [("Kanal", "Videos3", 900, 100, 9.0)])

    def test_null_view_count_is_skipped_not_counted_as_zero(self):
        veri = {"channel": "Kanal", "entries": [{"title": f"v{i}", "view_count": v}
                                                for i, v in enumerate((100, 200, 300, 1000, None, None, None, None))]}
        r = self.cli(veri, "--json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual([(x["title"], x["median"], x["multiple"]) for x in d["outliers"]], [("v3", 250, 4.0)])
        self.assertEqual(d["skipped_no_views"], 4)
        self.assertIn("4 ", [l for l in self.cli(veri).stdout.splitlines() if "no view count" in l][0])

    def test_dotted_thousands_in_text_views(self):
        veri = [{"channel": "A", "title": f"v{i}", "views": v} for i, v in enumerate(("12.345", "12.345", "12.345", "1.5", "1.234.567"))]
        o = self.outliers(veri)
        self.assertEqual([(x["title"], x["views"], x["median"], x["multiple"]) for x in o], [("v4", 1234567, 12345, 100.01)])

    def test_unrecognised_input_is_an_error_not_a_threshold_hint(self):
        for veri in ({"baska": 1}, {"entries": []}, [{"baslik": "x", "izlenme": 3}] * 5, "[bozuk", [1, 2, 3],
                     [{"channel": "A", "title": "x", "views": "çok"}] * 4):
            r = self.cli(veri)
            self.assertEqual(r.returncode, 2, (veri, r.stdout, r.stderr))
            self.assertIn("HATA:", r.stderr); self.assertNotIn("Traceback", r.stderr)
            self.assertNotIn("lower --min", r.stdout)

    def test_bad_arguments_exit_2(self):
        veri = [{"channel": "A", "title": "x", "views": 1}] * 4
        for a in (["--min"], ["--min", "x"]):
            r = self.cli(veri, *a)
            self.assertEqual(r.returncode, 2, (a, r.stdout, r.stderr))
            self.assertIn("HATA:", r.stderr); self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
