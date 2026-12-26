"""python3 test_chapters.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chapters

# Üç konu, aralarında uzun duraklama; her konu ~40 sn.
KONU = [("kapağı", "Kavanozun kapağı sabah yerdeydi, kapağı kim açtı bilmiyorum, kapağı yine kapattım."),
        ("ışığın", "Mutfaktaki ışığın rengi değişti, ışığın sarısı gitti, ışığın altında çiçekler soldu."),
        ("yağmur", "Öğleden sonra yağmur başladı, yağmur camı dövdü, yağmur akşama kadar sürdü.")]


def srt(cues):
    f = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}".replace(".", ",")
    return "".join(f"{i}\n{f(a)} --> {f(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1))


def uzun():
    cues, t = [], 0.0
    for _, cumle in KONU:
        for _ in range(8):
            cues.append((t, t + 4.5, cumle)); t += 5
        t += 6
    return cues


class Chapters(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = self.tmp.name
    def tearDown(self): self.tmp.cleanup()

    def run_cli(self, cues, *a):
        p = os.path.join(self.d, "t.srt")
        with open(p, "w", encoding="utf-8") as fh: fh.write(srt(cues))
        return subprocess.run([sys.executable, os.path.join(HERE, "chapters.py"), p, *a], capture_output=True,
                              text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def test_turkish_words_stay_whole(self):
        self.assertEqual(chapters.keywords("Kapağı AÇTIĞIMDA ışığın rengi değişti"),
                         ["kapağı", "açtığımda", "ışığın", "rengi", "değişti"])
        self.assertEqual(chapters.keywords("İstanbul'da IŞIK"), ["istanbul'da", "ışık"])

    def test_english_text_is_not_lowered_the_turkish_way(self):
        self.assertEqual(chapters.keywords("I think Thumbnails Insist"), ["think", "thumbnails", "insist"])

    def test_one_turkish_name_does_not_make_an_english_transcript_turkish(self):
        self.assertEqual(chapters.keywords("Inside the stadium Beşiktaş fans Insist on singing while the Lights Flicker in"),
                         ["inside", "stadium", "beşiktaş", "fans", "insist", "singing", "while", "lights", "flicker"])
        konu = [("inside", "Inside the stadium the Beşiktaş fans kept singing, inside every stand, inside every corridor."),
                ("ticket", "The ticket office closed early, every ticket was gone, a ticket cost double outside."),
                ("police", "Then the police arrived, the police closed the gate, the police stayed until midnight.")]
        cues, t = [], 0.0
        for _, cumle in konu:
            for _ in range(8):
                cues.append((t, t + 4.5, cumle)); t += 5
            t += 6
        r = self.run_cli(cues, "--target", "3", "--json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([c["draft_title"].split()[0] for c in json.loads(r.stdout)["chapters"]], ["Inside", "Ticket", "Police"])

    def test_turkish_stop_words_are_not_titles(self):
        self.assertEqual(chapters.keywords("çünkü şimdi böyle değil ama kapağı için"), ["kapağı"])

    def test_turkish_srt_gives_whole_word_titles(self):
        r = self.run_cli(uzun(), "--target", "3", "--json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = json.loads(r.stdout)
        self.assertTrue(d["valid"])
        for c, (kok, _) in zip(d["chapters"], KONU):
            self.assertEqual(chapters.lower(c["draft_title"].split()[0], True), kok, d)
        self.assertTrue(d["chapters"][1]["draft_title"].startswith("Işığın"), d)
        self.assertEqual(r.stdout, self.run_cli(uzun(), "--target", "3", "--json").stdout)  # sıra her koşuda aynı

    def test_invalid_list_is_not_printed_and_exits_1(self):
        kisa = [(i * 4.5, i * 4.5 + 4, f"{w} hakkında konuşuyorum bugün") for i, w in enumerate("elma armut kiraz erik ayva muz".split())]
        r = self.run_cli(kisa)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("INVALID", r.stdout)
        self.assertNotIn("0:00 ", r.stdout)          # yapıştırılacak blok yok
        j = self.run_cli(kisa, "--json")
        self.assertEqual(j.returncode, 1)
        self.assertFalse(json.loads(j.stdout)["valid"])

    def test_input_errors_exit_2(self):
        for a in (["--target"], ["--target", "x"]):
            r = self.run_cli(uzun(), *a)
            self.assertEqual(r.returncode, 2, (a, r.stdout, r.stderr))
            self.assertIn("HATA:", r.stderr); self.assertNotIn("Traceback", r.stderr)
        r = self.run_cli(uzun()[:3])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
