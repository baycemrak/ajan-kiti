"""python3 test_deadair.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import deadair


def srt(*cues):
    return "".join(f"{i}\n00:00:{a:06.3f} --> 00:00:{b:06.3f}\n{t}\n\n".replace(".", ",", 2)
                   for i, (a, b, t) in enumerate(cues, 1))


class DeadAir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = self.tmp.name
    def tearDown(self): self.tmp.cleanup()

    def write(self, name, text, enc="utf-8"):
        p = os.path.join(self.d, name)
        with open(p, "w", encoding=enc) as fh: fh.write(text)
        return p

    def run_cli(self, *a, cwd=None):
        return subprocess.run([sys.executable, os.path.join(HERE, "deadair.py"), *a], capture_output=True, cwd=cwd,
                              text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def cuts(self, *cues):
        r = self.run_cli(self.write("t.srt", srt(*cues)), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [(c["kind"], c["start"]) for c in json.loads(r.stdout)["cuts"]]

    def test_turkish_filler_alone_is_cut(self):
        for t in ("Iıı", "Eee...", "Şey,", "Yani", "İşte", "hani", "Yani, şey"):
            self.assertEqual(self.cuts((0, 2, "Kapıyı açtım ve içeri girdim."), (2.1, 2.6, t),
                                       (2.7, 5, "İçeride kimse yoktu.")), [("FILLER", 2.1)], t)

    def test_turkish_filler_word_inside_a_sentence_is_kept(self):
        for t in ("İşte bu yüzden kapıyı açtım.", "Yani bu iş böyle olmaz.", "Garip bir şey gördüm.",
                  "Hani bana söz vermiştin?"):
            self.assertEqual(self.cuts((0, 2, "Kapıyı açtım ve içeri girdim."), (2.1, 4, t)), [], t)

    def test_turkish_restart_with_a_filler_between(self):
        self.assertEqual(self.cuts((0, 2, "Bugün size üç şey anlatacağım"), (2.1, 2.5, "ııı"),
                                   (2.6, 5, "Bugün size üç şey anlatacağım, ilki şu.")),
                         [("REPEAT", 0.0), ("FILLER", 2.1)])

    def test_different_turkish_sentences_are_not_a_restart(self):
        # yanlış alarm: yalnız Türkçe harfte ayrışan iki cümle yeniden alış değildir
        self.assertEqual(self.cuts((0, 2, "Çünkü çöl çok sıcaktı o gün"), (2.1, 4, "Çünkü göl çok soğuktu o gün")), [])

    def test_whisper_json_with_bom(self):
        p = self.write("w.json", json.dumps({"segments": [{"start": 0, "end": 1, "text": " um"},
                                                          {"start": 1, "end": 3, "text": " Hello there"}]}), "utf-8-sig")
        r = self.run_cli(p, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["cuts"][0]["kind"], "FILLER")

    def test_input_errors_exit_2_without_traceback(self):
        ok = self.write("t.srt", srt((0, 2, "Hello there"), (3, 5, "General Kenobi")))
        for a in ([ok, "--floor"], [ok, "--floor", "x"], [os.path.join(self.d, "yok.srt")], [],
                  [self.write("bos.srt", "")], [self.write("b.json", "[bozuk")],
                  [self.write("s.json", '{"segments":[{"text":"x"}]}')], [ok, "--bilinmeyen"]):
            r = self.run_cli(*a)
            self.assertEqual(r.returncode, 2, (a, r.stdout, r.stderr))
            self.assertNotIn("Traceback", r.stderr, a)
            if a: self.assertIn("HATA:", r.stderr, a)

    def test_file_named_with_digits_only(self):
        self.write("2024", srt((0, 2, "Hello there"), (3, 5, "General Kenobi")))
        r = self.run_cli("2024", "--floor", "0.5", cwd=self.d)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("1 cuts", r.stdout)

    def test_single_zero_length_cue(self):
        r = self.run_cli(self.write("z.srt", "1\n00:00:00,000 --> 00:00:00,000\nHello\n"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("0 cuts", r.stdout)

    def test_help_prints_the_doc_and_exits_0(self):
        for a in ("-h", "--help"):
            r = self.run_cli(a)
            self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout + r.stderr)
            self.assertIn("deadair.py", r.stdout); self.assertNotIn("file not found", r.stdout)


if __name__ == "__main__":
    unittest.main()
