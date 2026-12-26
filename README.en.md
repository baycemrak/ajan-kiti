# ajan-kiti

One source of working rules, 85 skills and 25 specialist subagents for Claude Code, Codex and Antigravity.
It covers software, automation, web design, SEO, video and sound made in code, YouTube and Instagram, all under
one discipline: think first, make the smallest complete change, run the check, say what was not tested.

Built and used daily by a one-person studio that ships business software, web sites and three faceless YouTube
channels. Skill bodies are written in Turkish; descriptions carry English triggers where the skill is useful
outside Turkish projects. Türkçe: [README.md](README.md).

## What is different here

- **Evidence before "done".** Most skills end in a check that is actually run. The kit ships more than twenty
  checker scripts (risky SQL migrations, pre-PR scan, cron/launchd jobs, Dockerfile and Actions smells, logs, CSV
  profiling, mobile projects, film frames, lip sync). Each exits 1 on a finding and comes with its own unit test.
- **Small on purpose.** Skill descriptions load in every session, so the kit measures them
  (`araclar/aciklama.py rapor`), tests whether descriptions steal each other's requests with 418 real sentences
  (`araclar/tetik.py`), and merges skills that compete for the same request.
- **A film crew, not one "video agent".** A director skill with thirteen subagents: producer, line producer,
  screenwriter, fact checker, blind viewer, cinematographer, art director, acting director, prompt writer, animator,
  editor, sound director. Each owns one field and none approves its own work.
- **Its own film engine.** `film-atolyesi` renders an HTML page frame by frame: deterministic frames, twelve looks,
  nine map styles, a motion library, checks for the measurable ones among the twelve animation principles, and
  delivery checks. No install beyond Node, Chrome and ffmpeg.
- **Tools written for Turkish.** Install-free Turkish lip sync, a lyric tool that counts syllables and rhyme,
  an "AI smell" counter for Turkish prose, CSV profiling that understands decimal commas.
- **Licences on record.** Every borrowed file or idea is listed with source, commit and licence in
  [KAYNAKLAR.md](KAYNAKLAR.md). Skills whose licence forbids redistribution are not in this repository; their
  functions were rewritten independently.

![Nine map styles](gorseller/harita-stilleri.jpg)

## Examples

![Sample film: a first-draft opening line, the six findings the checker counts, and a second draft with none](gorseller/ornek-film.gif)

The ten-second film above was rendered from one HTML page with `film-atolyesi`
([source](ornekler/film/film.html), `bash ornekler/film/uret.sh`). The check it shows is the script of the
`dopamin` skill that reads the opening line of a short video. First draft, then the corrected one (the tools
print Turkish):

```text
$ python3 skills/video/dopamin/betik/kanca.py ornekler/kanca/girdi.txt
aday 1 satır 2: [ACILIS] boş giriş: "merhaba arkadaşlar", "bugün sizlere evde ekşi maya nasıl yapılır onu adım adım anlatacağım"
aday 1 satır 2: [GORUNTU] ilk karede ne görünüyor? Sesi kapalı izleyen yalnız bunu ve yazıyı alır
aday 1 satır 2: [SOZ-UZUN] söz 13 kelime (üst sınır 12): konudan önceki her şeyi sil
aday 1 satır 3: [YINELEME] ekran yazısının %100'i sözde var: yazı sözü yinelemesin, tamamlasın (sayı, sonuç, bedel)
aday 2 satır 6: [CEVAP] sorudan sonra devam ediyor ("Çünkü mutfağınız soğuk."): cevabı veriyorsa sil, merak kanca bitince kalsın
aday 2 satır 7: [YINELEME] ekran yazısının %100'i sözde var: yazı sözü yinelemesin, tamamlasın (sayı, sonuç, bedel)
2 aday, 6 bulgu, 0 gerekçeli kabul
$ python3 skills/video/dopamin/betik/kanca.py ornekler/kanca/duzeltilmis.txt
1 aday, 0 bulgu, 0 gerekçeli kabul
```

The same pattern on a PostgreSQL migration (`migration-guvenligi`):

```text
$ python3 skills/cekirdek/migration-guvenligi/betik/riskli_sql.py ornekler/migration/girdi.sql
ornekler/migration/girdi.sql:2: [lock-timeout-yok] ALTER TABLE kilidi beklerken arkasındaki bütün sorguları bekletir; önce SET lock_timeout
ornekler/migration/girdi.sql:3: [index-kilit] CREATE INDEX yazmayı index bitene kadar kilitler; CONCURRENTLY kullan (işlem bloğu dışında)
ornekler/migration/girdi.sql:4: [drop] geri alınamaz veri kaybı; önce kodun okumadığını kanıtla, yedeği geri okuyarak doğrula, ayrı dağıtımda çalıştır
ornekler/migration/girdi.sql:5: [where-yok] WHERE yok, tablonun tamamı etkilenir; anahtar aralığıyla parçala
ornekler/migration/girdi.sql:6: [tip-degisimi] tip değişimi tabloyu ve indexleri ACCESS EXCLUSIVE altında yeniden yazabilir; yeni kolon + doldurma + geçiş
1 dosya, 5 bulgu
$ python3 skills/cekirdek/migration-guvenligi/betik/riskli_sql.py ornekler/migration/duzeltilmis.sql
1 dosya, 0 bulgu
```

None of this output was typed by hand. [`ornekler/`](ornekler/) holds eight before-and-after examples (hook,
caption and call to action, AI-sounding prose, Dockerfile/compose, migration, logs, idea table, lip-sync chart),
each with its input, command and recorded output. `python3 ornekler/dogrula.py` reruns them all and exits 1 if
anything differs from the record.

## Install (macOS, Linux)

```bash
git clone https://github.com/baycemrak/ajan-kiti.git ~/ajan-kiti
```

```bash
bash ~/ajan-kiti/kur.sh
```

The folder can live anywhere; `kur.sh` works from its own location.

Read the script before running it, as you should with any kit. `kur.sh` symlinks skills and agents into
`~/.claude`, `~/.codex/skills` and Antigravity's config, writes the shared rules into `~/.claude/CLAUDE.md` and
`~/.codex/AGENTS.md` as one managed block, and is safe to run again. `bash kur.sh --kontrol` validates every skill;
`bash kur.sh --kaldir` removes only what the kit added; `--paket cekirdek,tasarim` installs a subset.

Some video and audio skills expect a clone of an external repository. `python3 araclar/dis_araclar.py` prints the
plan (what, where, size, licence), `--kur <name>` clones at a pinned commit, `--kontrol` lists missing repositories and
programs. No script from a cloned repository is ever run for you; see [ARACLAR.md](ARACLAR.md).

As a Claude Code plugin: `claude plugin marketplace add baycemrak/ajan-kiti`, then
`claude plugin install ajan-kiti@ajan-kiti`. The manifests pass `claude plugin validate`; installing from the
marketplace has not been tried yet. The plugin does not carry the shared rules in `global/`.

Windows: `powershell -ExecutionPolicy Bypass -File kur.ps1` (no Antigravity). Not tried by hand on a Windows machine;
install, reinstall and uninstall are exercised on Windows, macOS and Linux on every push by
`.github/workflows/kurulum.yml`, and the current result is in the repository's Actions tab.

## Contents

| Package | Skills |
|---|---|
| `skills/cekirdek` (software and automation, 23) | planning, grilling, domain modelling · TDD, source-grounded coding, integration assurance · review, audit, expert panel, sceptic · debugging, prove-then-finish, end-to-end tests · migration safety, deployment, observability, mobile · automation (schedulers, headless agents) · data analysis, weekly business panel · PR discipline, handoff, writing for agents |
| `skills/tasarim` (design, 8) | design-taste-frontend, hallmark, ui-ux-pro-max, frontend-design, web-design-guidelines, web-ui-standard, scroll-driven video site and scroll patterns, antialgorithm (moves off the default pick) |
| `skills/seo` (6) | evidence-based SEO, schema, programmatic SEO, site architecture, sourced content, local and AI-search visibility |
| `skills/video` (35) | director (with 14 drawing style cards), film engine, object film, one-take motion direction, retention ("dopamin"), storytelling workshop (33 guides), explainer, hand-drawn animation, collage B-roll, HyperFrames family, Remotion guide, Blender (94 guides), interactive cutaway explainers (Visualize), cartoon 3D shorts, pixel art to rotatable models, conversational editing, sound (earshot, real-sound, sfxwright), local voice, music, Turkish lip sync, 2D cel drawing engine (traces your pose sheets, redraws every frame with its own C++/Cairo pen; ships no character, only a test puppet) |
| `skills/youtube` (13) | thumbnail design with blind tournament, title packaging, script, chapters, Shorts, retention, niche research, Instagram profile/audit/caption, short-video distribution, short-form rules for TikTok/Reels/Shorts (sourced platform limits, single call to action, engagement-bait linter) |
| `agents/claude` (25) | the film crew above plus developer, reviewer, sceptic, security auditor, performance engineer, blind-spot hunter, design director, product strategist, creative strategist, traffic and conversion specialists, chief of staff |
| `global/` | `DISIPLIN.md` (working discipline after Karpathy's observations) and `AGENTS.md` (shared principles and the "which skill when" table) |

## The kit checks itself

| Command | What it shows |
|---|---|
| `bash kur.sh --kontrol` | name, description and YAML validity of every skill |
| `python3 araclar/aciklama.py rapor` | the description budget loaded in every session |
| `python3 araclar/tetik.py rapor` | word overlap between descriptions (418 queries) |
| `python3 araclar/tetik.py istem` → a model → `puanla --secim` | which skill a real model picks (no API key needed) |
| `python3 -m unittest discover -s testler` | the trigger scorer and the plugin manifests |

The same checks run on every push (`.github/workflows/kontrol.yml`); `kurulum.yml` exercises the installers on three
operating systems.

## Status

Tested on macOS with Claude Code, Codex and Antigravity; Linux and Windows installs are exercised in CI only. Checker thresholds are starting values, mostly tuned on
synthetic samples; each skill says in its own files which of its claims were not verified. The newest skills
(mobile, deployment, observability, data analysis, lip sync) have not yet been used on a real project. Skill bodies
are Turkish only. Decisions and the research behind them: [DEGERLENDIRME.md](DEGERLENDIRME.md), [kayit/](kayit/).

## Licence

The kit's own writing is [MIT](LICENSE). Third-party material keeps its own licence
(see [KAYNAKLAR.md](KAYNAKLAR.md) and `lisanslar/`). Not MIT:

- **CC BY-NC 4.0** (non-commercial sharing; attribution at the top of the file): `skills/video/lemo-opuscar/SKILL.md`.
- **AGPL-3.0**: `skills/video/voicestudio/SKILL.md` (its body comes from an AGPL-3.0 repository).
- **Apache-2.0**: the HyperFrames family (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`,
  `reverse-any-video`, `style-sampling`, `slideshow`, `remotion-to-hyperframes`, `figma`), `frontend-design`,
  `video-shotcraft`. `hata-ayiklama` and `kanitla-bitir` are Turkish syntheses; one of their sources is Apache-2.0.
- **SIL OFL 1.1** fonts and **ISC** map data: `film-atolyesi/kit/yazi/`, `film-atolyesi/kit/veri/` and
  `hyperframes/assets/frame-presets/code-editorial/fonts/` (licence texts in the same folders).
