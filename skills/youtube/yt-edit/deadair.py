#!/usr/bin/env python3
"""deadair.py - an edit decision list from a timestamped transcript.

    python3 deadair.py transcript.srt            # or .vtt, or whisper .json
    python3 deadair.py transcript.srt --floor 0.35 --json

Finds three things and prints the cuts as a list you can act on, newest problem first:
  DEAD    gaps between spoken cues longer than the floor
  FILLER  cues that are only filler ("um", "so yeah", "basically"; Turkish "ııı", "eee", "şey", "yani",
          "işte", "hani" - only when the cue is nothing else)
  REPEAT  a sentence restarted - the second take of the same opening

WHAT IT DOES NOT DO. It does not cut the file. It prints an EDL, the total it would remove, and the
runtime you would land on, and you apply it in whatever editor you use. Nothing here touches media.

Exit: 0 list printed (or -h/--help), 2 bad arguments or an unreadable file.
"""
import json, os, re, sys

# Matched against the folded text (see norm), so "ııı" is "iii" and "İşte" is "işte" here.
FILLER = (r"um+|uh+|er+|ah+|hm+|so|okay|ok|right|yeah|like|anyway|basically|actually|you know|i mean|"
          r"let me see|hold on|e{2,}|i{2,}|a{2,}|i+m{2,}|şey|yani|işte|hani")
FILLER_ONLY = re.compile(rf"(?:(?:{FILLER})(?: |$))+")

class InputError(Exception):
    """Bad arguments or an unreadable file: main() prints it as HATA: and exits 2."""

def take(a, flag, cast=str, default=None):
    """Remove `flag value` from the argument list, so the value is never mistaken for a file."""
    if flag not in a: return default
    i = a.index(flag)
    if i + 1 >= len(a) or a[i + 1].startswith("--"): raise InputError(f"{flag} needs a value")
    try: v = cast(a[i + 1])
    except ValueError: raise InputError(f"{flag} needs a number, got {a[i + 1]!r}")
    del a[i:i + 2]
    return v

def one_file(a, doc):
    """What is left after the options must be exactly one existing file. -h/--help prints `doc` and exits 0."""
    if "-h" in a or "--help" in a: print(doc); sys.exit(0)
    bad = [x for x in a if x.startswith("--")]
    if bad: raise InputError(f"unknown option {bad[0]}")
    if not a: raise InputError("no input file\n" + doc)
    if not os.path.isfile(a[0]): raise InputError(f"file not found: {a[0]}")
    return a[0]

def parse_ts(s):
    s = s.strip().replace(",", ".")
    p = s.split(":")
    return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2]) if len(p) == 3 else int(p[0]) * 60 + float(p[1])

def load(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh: raw = fh.read()
    try:
        if path.endswith(".json"):
            d = json.loads(raw)
            segs = d.get("segments", []) if isinstance(d, dict) else d
            return [(float(s["start"]), float(s["end"]), (s.get("text") or "").strip()) for s in segs]
        cues, cur = [], None
        for line in raw.splitlines():
            m = re.match(r"\s*(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)", line)
            if m:
                cur = [parse_ts(m.group(1)), parse_ts(m.group(2)), []]
                cues.append(cur)
            elif cur is not None and line.strip() and not line.strip().isdigit():
                cur[2].append(line.strip())
    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
        raise InputError(f"{path}: not a readable srt, vtt or whisper json ({type(e).__name__}: {e})")
    return [(a, b, " ".join(t)) for a, b, t in cues if t]

def norm(t):
    # İ, I, ı -> i before lowering: one spelling for Turkish and English, and no letter is dropped
    return re.findall(r"[^\W\d_]+", re.sub("[İIı]", "i", t).lower())

def filler_only(t):
    """True when the whole cue is filler. "Yani" alone is; "Yani bu iş böyle olmaz" is a sentence."""
    return bool(FILLER_ONLY.fullmatch(" ".join(norm(t))))

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    try:
        floor = take(a, "--floor", float, 0.45)
        src = one_file(a, __doc__)
        cues = load(src)
        if not cues: raise InputError("no cues found - is this an srt, vtt or whisper json?")
    except (InputError, OSError) as e:
        print(f"HATA: {e}", file=sys.stderr); sys.exit(2)
    dur = cues[-1][1]
    cuts = []
    for i, (s, e, t) in enumerate(cues):
        if filler_only(t):
            cuts.append({"kind": "FILLER", "start": s, "end": e, "why": t.strip()[:48]})
        if i:
            gap = s - cues[i - 1][1]
            if gap > floor:
                keep = floor / 2
                cuts.append({"kind": "DEAD", "start": round(cues[i - 1][1] + keep, 3),
                             "end": round(s - keep, 3), "why": f"{gap:.2f}s gap"})
        # A restart is compared against the last cue that was actually SPEECH. Comparing against
        # the literal previous cue misses every retake with an "um" between the two attempts, which
        # is most of them.
        if t.strip() and not filler_only(t):
            j = i - 1
            while j >= 0 and (filler_only(cues[j][2]) or not cues[j][2].strip()): j -= 1
            if j >= 0:
                a1, b1 = norm(cues[j][2])[:5], norm(t)[:5]
                if len(a1) >= 3 and a1 == b1:
                    cuts.append({"kind": "REPEAT", "start": cues[j][0], "end": cues[j][1],
                                 "why": f'restart of "{" ".join(a1)}"'})
    cuts = [c for c in cuts if c["end"] > c["start"]]
    cuts.sort(key=lambda c: c["start"])
    removed = sum(c["end"] - c["start"] for c in cuts)
    if as_json:
        print(json.dumps({"source": src, "duration": dur, "cuts": cuts,
                          "removed": round(removed, 3), "out": round(dur - removed, 3)}, indent=1)); return
    print(f"\n  {src}   {dur:.2f}s in, {len(cues)} cues, dead-air floor {floor}s\n")
    for c in cuts:
        print(f"    {c['kind']:<7} {c['start']:8.2f} -> {c['end']:8.2f}   {c['end']-c['start']:5.2f}s   {c['why']}")
    print(f"\n  {len(cuts)} cuts, {removed:.2f}s removed, {dur - removed:.2f}s out "
          f"({removed / dur * 100 if dur else 0:.1f}% shorter)\n")

if __name__ == "__main__":
    main()
