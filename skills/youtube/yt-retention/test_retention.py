"""python3 test_retention.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRT = "1\n00:00:00,000 --> 00:00:10,000\nGiriş\n\n2\n00:04:25,000 --> 00:04:35,000\nSponsor okuması\n"


def egri(xs, ucurum):
    """x -> yüzde izleyen: her adımda 0,5 düşer, `ucurum` noktasında 12 birden."""
    y, out = 100.0, []
    for x in xs:
        y -= 12 if x == ucurum else 0.5
        out.append((x, y))
    return out


class Retention(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = self.tmp.name
    def tearDown(self): self.tmp.cleanup()

    def write(self, name, text):
        p = os.path.join(self.d, name)
        with open(p, "w", encoding="utf-8") as fh: fh.write(text)
        return p

    def csv(self, baslik, satirlar, ayrac=",", ondalik="."):
        govde = "".join(f"{x}{ayrac}{str(y).replace('.', ondalik)}\n" for x, y in satirlar)
        return self.write("r.csv", (baslik + "\n" if baslik else "") + govde)

    def run_cli(self, *a):
        return subprocess.run([sys.executable, os.path.join(HERE, "retention.py"), *a], capture_output=True,
                              text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def json_out(self, *a):
        r = self.run_cli(*a, "--json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(r.stdout)

    def test_percent_axis_with_transcript_needs_duration(self):
        yuzde = self.csv("Video position (%),Absolute audience retention (%)", egri(range(0, 101, 5), 50))
        tr = self.write("t.srt", SRT)
        r = self.run_cli(yuzde, "--transcript", tr)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("HATA:", r.stderr); self.assertIn("--duration", r.stderr)
        d = self.json_out(yuzde, "--transcript", tr, "--duration", "600")
        self.assertEqual(d["cliffs"][0]["at_seconds"], 270.0)
        self.assertIn("Sponsor", " ".join(d["said"].values()))

    def test_duration_before_the_file_is_not_the_file(self):
        yuzde = self.csv("Video position (%),Absolute audience retention (%)", egri(range(0, 101, 5), 50))
        self.assertEqual(self.json_out("--duration", "600", yuzde)["cliffs"][0]["at_seconds"], 270.0)

    def test_semicolon_csv_with_decimal_comma(self):
        p = self.csv("Video position (%);Absolute audience retention (%)", egri(range(0, 101, 5), 50), ";", ",")
        d = self.json_out(p)
        self.assertEqual((d["points"], d["start"], d["cliffs"][0]["lost"]), (21, 99.5, 12.0))

    def test_tab_file_keeps_the_decimal_point(self):
        p = self.csv("Video position (%)\tAbsolute audience retention (%)", egri(range(0, 101, 5), 50), "\t", ".")
        d = self.json_out(p)
        self.assertEqual((d["points"], d["start"], d["cliffs"][0]["lost"]), (21, 99.5, 12.0))

    def test_point_is_a_thousands_mark_only_next_to_a_comma(self):
        sys.path.insert(0, HERE)
        from retention import number
        self.assertEqual([number("99.25", True), number("45,3", True), number("1.234,5", True), number("1.234,5", False),
                          number("1,234", False), number("45,3", False)], [99.25, 45.3, 1234.5, 1234.5, 1234.0, 45.3])

    def test_quoted_decimal_comma_in_a_comma_csv(self):
        p = self.write("q.csv", "Video position (%),Absolute audience retention (%)\n"
                       + "".join(f'{x},"{str(y).replace(".", ",")}"\n' for x, y in egri(range(0, 101, 5), 50)))
        self.assertEqual(self.json_out(p)["start"], 99.5)

    def test_short_video_in_seconds_is_not_read_as_percent(self):
        p = self.csv("Seconds,Audience retention (%)", egri(range(0, 46, 3), 30))
        d = self.json_out(p)
        self.assertEqual(d["axis"], "seconds")
        self.assertEqual(d["cliffs"][0]["at_seconds"], 27.0)
        self.assertEqual(self.json_out(self.csv("", egri(range(0, 46, 3), 30)), "--axis", "seconds")["axis"], "seconds")
        self.assertEqual(self.json_out(self.csv("", egri(range(0, 46, 3), 30)))["axis"], "percent")  # başlıksız: eski tahmin

    def test_input_errors_exit_2(self):
        iyi = self.csv("Seconds,Audience retention (%)", egri(range(0, 46, 3), 30))
        for a in ([iyi, "--duration"], [iyi, "--duration", "on"], [iyi, "--transcript", os.path.join(self.d, "yok.srt")],
                  [os.path.join(self.d, "yok.csv")], [self.write("az.csv", "1,2\n3,4\n")], [iyi, "--axis", "dakika"], []):
            r = self.run_cli(*a)
            self.assertEqual(r.returncode, 2, (a, r.stdout, r.stderr))
            self.assertNotIn("Traceback", r.stderr, a)
            if a: self.assertIn("HATA:", r.stderr, a)


if __name__ == "__main__":
    unittest.main()
