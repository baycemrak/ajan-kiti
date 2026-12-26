#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it.

    python3 title.py --title "..." --thumb "AI RAN IT"
    python3 title.py titles.txt            # one per line, ranked
    python3 title.py --title "..." --json

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures - a desktop truncation loses the
tail, a mobile one can lose the subject.

Exit: 0 report printed (or -h/--help), 2 no title given or the file cannot be read (it must be UTF-8).
"""
import json, re, sys

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","ultimate","best","powerful",
         "secret","revolutionary","mindblowing","epic","perfect","complete","everything",
         "inanilmaz","muhteşem","müthiş","efsane","çilgin","şok","mükemmel","sirri"}   # not "sir": Sir Isaac Newton
# Turkish "sır" is looked for in the raw title, before words() folds ı into i: sır, Sır, and SIR unless a
# Title-case name follows it (SIR Isaac). Known limit: an all-caps "SIR ISAAC NEWTON" title reads as sır.
SIR = re.compile(r"(?<!\w)(?:[sS]ır|SIR(?!\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]))(?!\w)")
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why",
        "bir","bu","şu","o","ve","ile","için","de","da","ki","mi","mu","mü","ne","nasil","neden","çok","en"}

def words(t):
    # İ, I, ı -> i: one spelling whether the line is Turkish or English (word lists above use it too)
    return re.findall(r"[\w']+", re.sub("[İIı]", "i", t).lower())

def check(title, thumb=None):
    t = title.strip()
    n = len(t)
    issues, good = [], []
    if n > HARD: issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP: issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else: good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(caps) > 2: issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps: good.append(f"{len(caps)} all-caps word for emphasis")
    v = [w for w in words(t) if w in VAGUE] + (["sır"] if SIR.search(t) else [])
    if v: issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    nums = re.findall(r"\d[\d,.]*%?", t)
    if nums: good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    else: issues.append(("no-number", "no number, date or name - the most reliable single fix"))
    if t.endswith("?"): good.append("open question in the title")
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front: issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb:
        tw, hw = set(words(t)) - STOP, set(words(thumb)) - STOP
        shared = tw & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        else:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 3:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - three is the ceiling at feed size"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def value(a, flag):
    if flag not in a: return None
    i = a.index(flag)
    if i + 1 >= len(a) or a[i + 1].startswith("--"): fail(f"{flag} needs a value")
    v = a[i + 1]; del a[i:i + 2]
    return v

def fail(msg):
    print(f"HATA: {msg}", file=sys.stderr); sys.exit(2)

def main():
    a = sys.argv[1:]
    if "-h" in a or "--help" in a: print(__doc__); return
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb, title = value(a, "--thumb"), value(a, "--title")
    if title is not None:
        lines = [title]
    elif a:
        try:
            with open(a[0], encoding="utf-8-sig") as fh: lines = fh.read().splitlines()
        except OSError as e: fail(e)
        except UnicodeError as e: fail(f"{a[0]} is not UTF-8 text - save it as UTF-8 ({e})")
    else:
        print(__doc__, file=sys.stderr); sys.exit(2)
    rows = [check(l, thumb) for l in lines if l.strip()]
    if not rows: fail("no title to check - the title is empty")
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
