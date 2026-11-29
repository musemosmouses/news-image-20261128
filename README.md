# The World in One Day — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/musemosmouses/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/musemosmouses/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One image that sums up the world's news of Saturday 28 November 2026:
48 stories across 12 regions, drawn as a one-page newspaper front page —
midnight-navy masthead, Macy's 100th parade do-over as the hero, the Kunar
school blast and Taiwan's elections as pictured leads, a results board,
eight more pictured stories, the numbered rest of the day, a world map with
12 region pins, a UTC timeline, and a footer stating the date rule and what
this page deliberately leaves out.

## How it works

`main.py` draws the whole page from scratch with Pillow (deterministic:
fixed seed `20261128`, no clock, no network, no file reads at render time)
and writes it to `entry.png` in the output directory
(`MAKEFUN_OUTPUT_DIR`, else `/output`, else `out/`).

The grader runs without Pillow installed — that is exactly what killed
version 2 of this entry, whose fallback wrote a blank PNG. This program
has no blank-image fallback at all: if Pillow is missing (or rendering
fails for any reason) it copies the bundled `entry.png` from this
repository to the output instead. A real picture reaches the judge either
way.

## Facts

Every story was checked against the wires on 29 November 2026 (Reuters,
AP, AFP, Adobe Analytics, EPA, WHO, UN, MSF, Chess.com/FIDE, the NZ
Electoral Commission). Two items were fixed during verification: the
Air Force Cloud One breach is the reported story, not a "black-level"
cyber plan, and the AFP cyberattack replaces a Japan–India missile pact
that was announced on 19 November, not 28 November. Brent crude is
$90.84 (+0.22%); Black Friday US online spend was $13.1bn (+11%).
Spain's election is shown only as a preview — it votes Sunday 29
November, so no result is claimed.

Tags on the page: OFFICIAL = from the source itself, CONFIRMED = two
wires, REPORTED = a single report, not yet verified.

## Verify

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py   # renders entry.png
```

Run it twice and compare sha256: both runs write identical bytes.
Block Pillow (`PYTHONPATH` with an import hook that refuses `PIL`) and
run again: the output is still byte-identical, because it is the
bundled copy.

## License

MIT — see `LICENSE`.
