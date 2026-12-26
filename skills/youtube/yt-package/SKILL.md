---
name: yt-package
description: "Write and lint the title and thumbnail for a YouTube video as one pairing, checking truncation, duplication and vagueness before publish. Use for \"title ideas\", \"what should I call this\", \"thumbnail text\", \"my CTR is bad\", packaging, or any request to rename or repackage an existing video. Türkçe: \"başlık öner\", \"kapak yazısı\", \"başlığı değiştir\", \"paket hazırla\"."
---

# yt-package

The title and the thumbnail are ONE unit. Writing them separately is why most packaging fails: the
thumbnail repeats the title, and half the click surface says the same thing twice.

```bash
python3 title.py --title "..." --thumb "AI RAN IT"
python3 title.py titles.txt            # one per line, ranked
```

## Before you write

1. Read the channel's voice notes (project adaptation; a project may run several channels, so
   there is no global voice file): the project's per-channel voice or identity document, if it exists
   (its narrator and rules sections). If none applies, ask the user. Do NOT
   create `~/.claude/youtube/voice.md`. Project rules in `CLAUDE.md` (sources, AI disclosure, no
   publishing without approval) override this skill.
2. Never invent a number, a result or a source. If a figure would strengthen it and you do not have
   one, ask for it or write the line without it.

## Rules the tool enforces, and why

- **60 characters** is where desktop search truncates, **40** is a mobile home feed. Both are
  reported because they fail differently: a desktop cut loses the tail, a mobile cut can lose the
  subject.
- **The thumbnail must not repeat the title.** Different words, same promise.
- **Three words maximum on the thumbnail.** At feed size a fourth word is a grey smear.
- **A number, a name or a date** beats every adjective available to you.
- **Two all-caps words is the ceiling** before a title reads as spam.

## The pair must be true (project rule, added after a rejected package)

Read title and thumbnail together, as one sentence, the way a stranger would:
- **Same subject.** The object in the picture is the object the title talks about. "This doll" next to a different toy is a false claim even if each half is true.
- **Promise paid early.** Quote the line in the first 30 seconds of the script that delivers it. No such line: change the package or the opening.
- **It carries the channel's purpose.** Read the channel purpose in the project's `CLAUDE.md`. The pair must show the one surprising fact, gag or image the video is built on, without giving away the punchline or the answer. If you cannot name that moment with a timecode, the video is not ready to package.
- **Stock is not evidence.** A stock photo or an AI image never stands in for the real person, object or event.

## Write ten, show three

Generate ten titles, run them all through `title.py`, show the user the top three with their scores
and the specific issue on each. The score ranks lint, not appeal; say so. For the winner, write the thumbnail brief: the expression, the
framing, the three words, and what the background has to do to hold contrast at feed size. For a long video brief at least two different thumbnails, for YouTube's
"Test & compare".

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
