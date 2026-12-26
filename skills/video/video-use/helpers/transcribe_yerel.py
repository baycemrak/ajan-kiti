"""Yerel transkript: ElevenLabs Scribe yerine VoiceStudio'nun whisper uç noktası (localhost:3900).

transcribe.py ile aynı önbellek yoluna (<edit>/transcripts/<ad>.json) Scribe biçiminde
({"text", "words": [{"type": "word", "text", "start", "end"}]}) yazar; pack_transcripts.py ve
render.py değişmeden çalışır. Konuşmacı ayrımı (speaker_id) ve ses olayları yoktur.

Kullanım: python transcribe_yerel.py <video> [--edit-dir DIR] [--language tr] [--audio-track N]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

import requests

from transcribe import count_audio_tracks, extract_audio, peak_dbfs, transcript_path

API = os.environ.get("VOICESTUDIO_URL", "http://localhost:3900")


def scribe_bicimi(yanit: dict) -> dict:
    """VoiceStudio verbose_json {"text", "words": [{"word", "start", "end"}]} → Scribe biçimi."""
    words = [
        {"type": "word", "text": w["word"].strip(), "start": float(w["start"]), "end": float(w["end"])}
        for w in yanit.get("words", [])
        if (w.get("word") or "").strip()
    ]
    return {"text": yanit.get("text", ""), "language_code": yanit.get("language") or "", "words": words}


def main() -> None:
    ap = argparse.ArgumentParser(description="VoiceStudio (yerel whisper) ile kelime zamanlı transkript")
    ap.add_argument("video", type=Path)
    ap.add_argument("--edit-dir", type=Path, default=None)
    ap.add_argument("--language", default="tr")
    ap.add_argument("--audio-track", type=int, default=0)
    a = ap.parse_args()

    video = a.video.resolve()
    if not video.exists():
        sys.exit(f"video yok: {video}")
    edit_dir = (a.edit_dir or video.parent / "edit").resolve()
    out = transcript_path(edit_dir, video, a.audio_track)
    if out.exists():
        print(f"önbellekte: {out.name}")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    if count_audio_tracks(video) == 0:
        sys.exit(f"{video.name}: ses izi yok")

    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / f"{video.stem}.wav"
        extract_audio(video, wav, a.audio_track)
        if peak_dbfs(wav) < -60.0:
            sys.exit(f"{video.name}: iz {a.audio_track + 1} sessiz")
        with wav.open("rb") as f:
            r = requests.post(
                f"{API}/v1/audio/transcriptions",
                files={"file": (wav.name, f, "audio/wav")},
                data={"model": "whisper-1", "language": a.language, "response_format": "verbose_json",
                      "timestamp_granularities[]": "word"},
                timeout=600,
            )
    if r.status_code != 200:
        sys.exit(f"VoiceStudio hatası {r.status_code}: {r.text[:200]} — uygulama açık mı? ({API})")
    veri = scribe_bicimi(r.json())
    veri["language_code"] = veri["language_code"] or a.language  # render.py Türkçe büyük harfi buna bakar
    if not veri["words"]:
        sys.exit("kelime zamanı dönmedi; transkript yazılmadı")
    out.write_text(json.dumps(veri, ensure_ascii=False, indent=2))
    print(f"yazıldı: {out} ({len(veri['words'])} kelime)")


if __name__ == "__main__":
    main()
