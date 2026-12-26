#!/usr/bin/env python3
"""swipe.py - rank collected videos by how far each beat its OWN channel, then name the formula.

    python3 swipe.py collected.json
    python3 swipe.py collected.json --min 2.0 --json

Input is a list you collected - one object per video:

    [{"channel":"Some Channel","title":"...","views":412000,"url":"...","duration":613}, ...]

The output of `yt-dlp --flat-playlist -J <channel url>` is read as it is: "entries" with title,
view_count and uploader or channel (the playlist's own channel name fills in when an entry has none).
At a channel's root the entries are its tabs (Videos, Shorts) and the videos sit in each tab's own
"entries"; those are opened too. A video with no view count (null: members-only, a premiere) is left
out, not counted as 0, and the report says how many were.

Views given as text: "412,000", "412 000" and "12.345" are thousands - a point is a thousands mark when
every group after it has three digits, so "1.5" stays one and a half. Known limit: "1.500" is read as
1500, never as 1.5; write the number itself when it matters.

Raw view counts rank channel size, not ideas. A 400k video on a 2M-subscriber channel is a normal
Tuesday; a 400k video on a channel whose median is 30k is the thing worth studying. So every video
is scored as a MULTIPLE OF ITS OWN CHANNEL'S MEDIAN, which needs at least four videos per channel
to mean anything - the tool says so rather than quietly ranking on noise.

The formula comes from skills/yt-script/hooks.json, matched against the TITLE. It is a judgement
about the words on screen, not a claim about why the video worked.

Exit: 0 ranking printed, 2 bad arguments or a file with no recognisable videos.
"""
import json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "yt-script", "hooks.json"), encoding="utf-8") as _fh:
    FORMULAS = json.load(_fh)["hooks"]

def classify(title):
    scored = []
    for f in FORMULAS:
        n = sum(1 for p in f["match"] if re.search(p, title, re.I))
        if n: scored.append((n, f["name"]))
    scored.sort(reverse=True)
    return scored[0][1] if scored else "Unclassified"

def number(v):
    if not isinstance(v, str): return float(v)
    v = re.sub(r"[,\s]", "", v)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", v): v = v.replace(".", "")   # 12.345 is twelve thousand; 1.5 is not
    return float(v)

def read(path):
    """-> ([{channel, title, views, url}], how many had no view count) from your own list or `yt-dlp --flat-playlist -J`."""
    with open(path, encoding="utf-8-sig") as fh: d = json.load(fh)
    top = d if isinstance(d, dict) else {}
    rows = top.get("entries", top.get("videos")) if top else d
    if not isinstance(rows, list): raise ValueError("expected a list of videos, or yt-dlp -J output with \"entries\"")
    out, seen, no_views = [], [0], [0]
    def walk(rows, channel):
        for r in rows:
            if not isinstance(r, dict): continue
            ch = r.get("channel") or r.get("uploader") or channel
            if isinstance(r.get("entries"), list): walk(r["entries"], ch); continue   # a tab or a nested playlist
            seen[0] += 1
            if not ({"title", "views", "view_count"} & set(r)): continue
            v = r.get("views", r.get("view_count"))
            if v is None: no_views[0] += 1; continue
            try: views = number(v)
            except (TypeError, ValueError): raise ValueError(f"video {seen[0]}: views is not a number: {v!r}")
            out.append({"channel": str(ch or "?"), "title": str(r.get("title") or ""), "views": views,
                        "url": str(r.get("url") or r.get("webpage_url") or "")})
    walk(rows, top.get("channel") or top.get("uploader"))
    if not out:
        raise ValueError(f"none of the {seen[0]} entries has a title and a view count - expected "
                         "[{\"channel\", \"title\", \"views\"}] or yt-dlp -J output (title, view_count, uploader)")
    return out, no_views[0]

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    try:
        lo = 1.5
        if "--min" in a:
            i = a.index("--min")
            if i + 1 >= len(a): raise ValueError("--min needs a number")
            lo = float(a[i + 1]); del a[i:i + 2]
        if not a: print(__doc__, file=sys.stderr); sys.exit(2)
        rows, no_views = read(a[0])
    except (OSError, ValueError) as e:
        print(f"HATA: {e}", file=sys.stderr); sys.exit(2)
    by = {}
    for r in rows: by.setdefault(r["channel"], []).append(r)
    out, thin = [], []
    for ch, vids in by.items():
        med = statistics.median(v["views"] for v in vids)
        if len(vids) < 4:
            thin.append((ch, len(vids)))
            continue
        for v in vids:
            out.append({"channel": ch, "title": v["title"], "views": int(v["views"]),
                        "median": int(med), "multiple": round(v["views"] / med, 2) if med else 0,
                        "formula": classify(v["title"]), "url": v["url"]})
    out = [r for r in out if r["multiple"] >= lo]
    out.sort(key=lambda r: -r["multiple"])
    if as_json: print(json.dumps({"outliers": out, "skipped_thin_channels": thin, "skipped_no_views": no_views}, indent=1)); return
    print(f"\n  {len(rows)} videos across {len(by)} channels, outliers at {lo}x or better\n")
    for r in out[:25]:
        print(f"    {r['multiple']:5.2f}x  {r['views']:>9,}  vs {r['median']:>9,} median   {r['channel'][:22]:<22} {r['title'][:52]}")
        print(f"            {r['formula']}")
    if not out: print("    nothing cleared the threshold - collect more per channel or lower --min")
    if no_views: print(f"\n  left out {no_views} video(s) with no view count (null) - not counted as 0 views")
    if thin:
        print(f"\n  skipped {len(thin)} channel(s) with under 4 videos collected - a median off one or")
        print( "  two videos is not a median: " + ", ".join(f"{c} ({n})" for c, n in thin[:6]))
    counts = {}
    for r in out: counts[r["formula"]] = counts.get(r["formula"], 0) + 1
    if counts:
        print("\n  formulas among the outliers")
        for f, n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"    {n:2d}x  {f}")
    print()

if __name__ == "__main__":
    main()
