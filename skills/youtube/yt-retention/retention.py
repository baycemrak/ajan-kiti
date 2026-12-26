#!/usr/bin/env python3
"""retention.py - read a YouTube Studio audience-retention export and find the leaks.

    python3 retention.py retention.csv
    python3 retention.py retention.csv --duration 600                # video length in seconds
    python3 retention.py retention.csv --duration 600 --transcript transcript.srt   # what was said at each drop
    python3 retention.py retention.csv --axis seconds --json

Get the file from Studio: Analytics -> a video -> Engagement -> the audience-retention chart ->
the download icon -> "Audience retention". Two columns, a position (percent or seconds) and a
percentage still watching. Comma, semicolon and tab files are read, decimal commas included.

--duration turns a percentage position into seconds: the opening becomes the real first 30 seconds
(without it, the first 10%) and cliffs are reported in seconds. --transcript needs it whenever the
position is a percentage. The position is a percentage when its column header says "%" or
"percent", seconds when it says "seconds", "sec" or "(s)"; otherwise values up to 100 are read as
a percentage. --axis percent|seconds overrides that (a Short under 100 seconds with a bare header).

Exit: 0 report printed, 2 bad arguments or an unreadable file.

It reports three things, because they are three different problems with three different fixes:
  HOOK LEAK    what you lost in the first 30 seconds
  CLIFFS       single steep drops - a specific moment people left at
  SLIDE        the steady bleed rate across the flat middle

With --transcript it prints what you were saying at each cliff, which is the only version of this
report you can act on without scrubbing the video yourself.
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
from deadair import InputError, load as load_cues, one_file, take  # noqa: E402

def number(c, comma_is_decimal):
    c = c.strip().replace("%", "").replace("\u00a0", "")
    # 45,3 is 45.3; 1,234 stays a thousand. A point is a thousands mark only in a cell that also has a
    # comma after it (1.234,5): in a ; or tab file 99.25 keeps its decimal point.
    if "," in c and (comma_is_decimal or re.fullmatch(r"-?\d+,\d{1,2}", c) or c.rfind(",") > c.rfind(".") >= 0):
        c = c.replace(".", "").replace(",", ".")
    try: return float(c.replace(",", ""))
    except ValueError: return None

def load_csv(path):
    """-> (rows, header of the position column or None). Reads , ; and tab files, decimal comma included."""
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh: text = fh.read()
    lines = [l for l in text.splitlines() if l.strip()][:20]
    # ; and tab first: in such a file the comma is the decimal mark, not the separator
    sep = next((d for d in ";\t," if lines and all(d in l for l in lines)), ",")
    rows, header = [], None
    for r in csv.reader(text.splitlines(), delimiter=sep):
        vals = [n for n in (number(c, sep != ",") for c in r) if n is not None]
        if len(vals) >= 2: rows.append((vals[0], vals[1]))
        elif not rows and header is None and r and r[0].strip(): header = r[0].strip()
    return rows, header

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    try:
        tr = take(a, "--transcript")
        dur = take(a, "--duration", float)
        axis = take(a, "--axis")
        if axis not in (None, "percent", "seconds"): raise InputError("--axis is percent or seconds")
        src = one_file(a, __doc__)
        rows, header = load_csv(src)
        if len(rows) < 8: raise InputError("could not read at least 8 data points from that csv")
        xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
        # Whose word counts, in order: --axis, the header of the position column, then a guess from the values.
        # The guess alone reads a Short measured in seconds as a percentage.
        h = (header or "").lower()
        if axis: pct_axis = axis == "percent"
        elif "%" in h or "percent" in h or "yüzde" in h: pct_axis = True
        elif re.search(r"second|saniye|\(s\)|\bsn\b|\bsec\b", h): pct_axis = False
        else: pct_axis = max(xs) <= 100.5
        if dur is not None and dur <= 0: raise InputError("--duration must be above 0")
        if tr and pct_axis and not dur:
            raise InputError("the csv position is a percentage, so --transcript needs --duration <video length "
                             "in seconds> to find what was said at each drop")
        cues = load_cues(one_file([tr], __doc__)) if tr else []
    except (InputError, OSError) as e:
        print(f"HATA: {e}", file=sys.stderr); sys.exit(2)
    def at(x): return (x / 100.0 * dur) if (pct_axis and dur) else x
    start = ys[0] or 100.0
    # HOOK: the first 30 seconds, or the first 10% when the axis is a percentage and we have no duration
    cutoff = 30.0 if not pct_axis else (30.0 / dur * 100 if dur else 10.0)
    hook_end = min((y for x, y in rows if x <= cutoff), default=start)
    hook_leak = start - hook_end
    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = xs[i] - xs[i - 1] or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    drops.sort(reverse=True)
    cliffs = [{"from": round(a1, 2), "to": round(b1, 2), "lost": round(d, 2),
               "at_seconds": round(at(a1), 1) if (not pct_axis or dur) else None}
              for _, a1, b1, d in drops[:5] if d > 0.8]
    mid = [d for d, x0, _, _ in [(r[0], r[1], r[2], r[3]) for r in drops] if x0 > cutoff]
    slide = sum(mid) / len(mid) if mid else 0
    said = {}
    for c in cliffs if tr else []:
        t = c["at_seconds"]
        near = [q[2] for q in cues if q[0] <= t + 4 and q[1] >= t - 4]
        said[str(c["from"])] = " ".join(near)[:140]
    out = {"points": len(rows), "axis": "percent" if pct_axis else "seconds", "start": start,
           "hook_leak": round(hook_leak, 2),
           "end": ys[-1], "cliffs": cliffs, "slide_per_unit": round(slide, 3), "said": said}
    if as_json: print(json.dumps(out, indent=1)); return
    print(f"\n  {src}   {len(rows)} points   {ys[0]:.1f}% -> {ys[-1]:.1f}%\n")
    verdict = "healthy" if hook_leak < 25 else "leaking" if hook_leak < 40 else "severe"
    print(f"  HOOK LEAK   {hook_leak:.1f}% lost in the opening   [{verdict}]")
    print(f"              under 25 is healthy for this length. Fix the first line before anything else.\n")
    print("  CLIFFS      the moments people actually left")
    for c in cliffs:
        where = f"{c['at_seconds']:.0f}s" if c["at_seconds"] is not None else f"{c['from']}"
        print(f"    -{c['lost']:5.1f}%  at {where:>8}" + (f"   \"{said.get(str(c['from']),'')}\"" if said else ""))
    if not cliffs: print("    none steeper than 0.8% - the loss is all slide, not moments")
    print(f"\n  SLIDE       {slide:.3f}% per unit across the middle")
    print( "              a flat slide is pacing, not content. Cut the middle, do not rewrite it.\n")

if __name__ == "__main__":
    main()
