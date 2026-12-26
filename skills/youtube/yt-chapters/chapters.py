#!/usr/bin/env python3
"""chapters.py - YouTube chapters from a timestamped transcript.

    python3 chapters.py transcript.srt            # or .vtt / whisper .json
    python3 chapters.py transcript.srt --target 8 --json

Prints a description block you can paste straight under a video. YouTube's own rules, enforced here
rather than assumed: the list must start at 00:00, needs at least three entries, and each chapter
must be at least 10 seconds long. A block that breaks any of those silently does not become
chapters, which is why this checks instead of trusting: an invalid list is not printed as a block.

Exit: 0 valid block printed, 1 the list breaks a YouTube rule, 2 bad arguments or an unreadable file.

Boundaries come from the gaps - the pauses you actually took between sections - scored by how long
the pause was and how much the vocabulary changes across it. It is a first draft you retitle, not a
summariser.
"""
import json, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
from deadair import InputError, load, one_file, take  # noqa: E402  (same parser, one implementation)

STOP = set("the a an of for to in on and or is are was were be been with this that it as at by from "
           "you your i my we our they them he she but so if then than there here what which who how "
           "when where why not no yes do does did just really very like about into over out up down "
           "can could will would should have has had get got make made go going went one two "
           # Turkish, in the spelling keywords() produces (four letters and up is all that can reach a title)
           "için daha gibi kadar şimdi sonra önce böyle şöyle öyle bunu bunun buna bunlar şunu onun onlar "
           "bize size bizim sizin benim senin bana sana beni seni bence değil evet hayır yani işte hani "
           "falan filan zaten artık yine bile sadece ancak fakat veya çünkü eğer diye olan olarak oldu "
           "olur olsun oluyor olduğu nasıl neden niye hangi bütün bazı biraz birkaç herkes burada orada "
           "şurada bugün aslında mesela tamam peki arkadaşlar şeyler ediyor etti yapıyor diyor dedi".split())
TURKISH = re.compile("[ğışĞİŞ]")

def is_turkish(text):
    """Turkish when its own letters (ğ ı ş İ) are at least 4% of all letters - about 8% in Turkish prose.
    One "Beşiktaş" in an English transcript stays under that; an English line under ~50 letters with such a name does not."""
    n = sum(c.isalpha() for c in text)
    return bool(n) and len(TURKISH.findall(text)) / n >= 0.04

def lower(text, tr):
    # Turkish lowers I to ı and İ to i; plain .lower() would turn IŞIK into "işik". English keeps its I.
    return (text.replace("İ", "i").replace("I", "ı") if tr else text).lower()

def keywords(text, tr=None):
    """Words of four letters and up that are not stop words, in order, repeats kept."""
    if tr is None: tr = is_turkish(text)
    return [w for w in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", lower(text, tr)) if len(w) >= 4 and w not in STOP]

def capital(w, tr):
    return ("İ" if tr and w[0] == "i" else w[0].upper()) + w[1:]

def mmss(t):
    t = int(t); h, m, s = t // 3600, (t % 3600) // 60, t % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    try:
        target = take(a, "--target", int, 7)
        cues = load(one_file(a, __doc__))
        if len(cues) < 6: raise InputError(f"too few cues to chapter ({len(cues)}, need at least 6)")
    except (InputError, OSError) as e:
        print(f"HATA: {e}", file=sys.stderr); sys.exit(2)
    tr = is_turkish(" ".join(c[2] for c in cues))
    dur = cues[-1][1]
    cand = []
    for i in range(1, len(cues)):
        gap = cues[i][0] - cues[i - 1][1]
        before = " ".join(c[2] for c in cues[max(0, i - 12):i])
        after = " ".join(c[2] for c in cues[i:i + 12])
        kb, ka = set(keywords(before, tr)), set(keywords(after, tr))
        shift = 1 - (len(kb & ka) / len(kb | ka)) if (kb | ka) else 0
        cand.append((gap * 1.6 + shift * 3.2, cues[i][0], i))
    cand.sort(reverse=True)
    picked, MIN = [0.0], 10.0
    for _, t, i in cand:
        if len(picked) >= target: break
        if all(abs(t - p) >= MIN for p in picked) and dur - t >= MIN:
            picked.append(t)
    picked.sort()
    chapters = []
    for n, t in enumerate(picked):
        end = picked[n + 1] if n + 1 < len(picked) else dur
        kw = keywords(" ".join(c[2] for c in cues if c[0] >= t and c[1] <= end), tr)
        count = Counter(kw)
        top = sorted(count, key=lambda w: (-count[w], kw.index(w)))[:3]   # ties: first spoken first
        title = " ".join(capital(w, tr) for w in top) or "Section"
        chapters.append({"start": round(t, 2), "label": mmss(t), "draft_title": title,
                         "seconds": round(end - t, 2)})
    why = []
    if len(chapters) < 3: why.append(f"{len(chapters)} chapter(s) found, YouTube needs at least 3")
    if chapters[0]["start"] != 0: why.append("the first entry is not 0:00")
    why += [f"{c['label']} lasts {c['seconds']:.0f}s, under the 10s minimum" for c in chapters if c["seconds"] < MIN]
    if as_json:
        print(json.dumps({"valid": not why, "invalid_because": why, "chapters": chapters}, indent=1))
        sys.exit(1 if why else 0)
    if why:
        # No block to paste: a list that breaks a rule does not become chapters, it just sits in the description.
        print("\n  INVALID - not printing a block, YouTube would not turn it into chapters:")
        for w in why: print(f"    - {w}")
        print(f"  The transcript runs {mmss(dur)}.\n")
        sys.exit(1)
    print()
    for c in chapters: print(f"  {c['label']} {c['draft_title']}")
    print(f"\n  {len(chapters)} chapters")
    print("  Retitle every line before pasting. These are the topic words, not your words.\n")

if __name__ == "__main__":
    main()
