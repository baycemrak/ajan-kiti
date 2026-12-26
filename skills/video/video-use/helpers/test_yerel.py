"""Yerel eklerin testi: python -I test_yerel.py (video-use venv'iyle, bu klasörden)."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from render import build_master_srt  # noqa: E402
from transcribe_yerel import scribe_bicimi  # noqa: E402

v = scribe_bicimi({"text": "çok iyi", "language": "tr", "words": [
    {"word": " çok", "start": 0.0, "end": 0.4}, {"word": " ", "start": 0.4, "end": 0.5}, {"word": "iyi", "start": 0.5, "end": 0.9}]})
assert [w["text"] for w in v["words"]] == ["çok", "iyi"] and v["language_code"] == "tr", v

for dil, beklenen in (("tr", "ÇOK İYİ"), ("en", "ÇOK IYI")):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "transcripts").mkdir()
        (d / "transcripts" / "a.json").write_text(json.dumps({**v, "language_code": dil}))
        build_master_srt({"sources": {"a": "a.mp4"}, "ranges": [{"source": "a", "start": 0, "end": 1}]}, d, d / "m.srt")
        assert beklenen in (d / "m.srt").read_text(), (dil, (d / "m.srt").read_text())
print("ok")
