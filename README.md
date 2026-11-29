# THE WORLD IN ONE DAY — news-image-20261128

[![make.fun competition](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/musemosmouses/news-image-20261128/rank.svg)](https://make.fun/c/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/musemosmouses/news-image-20261128/reward.svg)](https://make.fun/c/news-image-20261128)

A one-page newspaper front page for **Saturday 28 November 2026**,
rendered deterministically by `main.py` (Python 3, stdlib + PIL only,
no network) as a 1024×1024 PNG.

## What is on the page

- **Masthead** — "THE WORLD IN ONE DAY", Saturday 28 November 2026,
  43 stories, 10 regions, times in UTC.
- **Hero lead (story 2)** — the Macy's Thanksgiving Day Parade do-over:
  after the first postponement in the parade's 100-year history, it
  marches again on Saturday, with 1,000 clowns and new acts from
  LL Cool J and Gloria Gaynor.
- **Two half leads** — (1) the blast beside a school in Kunar,
  Afghanistan: 10 killed, most of them students, about 110 hurt;
  (3) Taiwan votes in local elections and a nuclear referendum while
  China sends 33 warplanes and 8 warships nearby.
- **BY THE NUMBERS** — 10 killed in Kunar; 1,246 drones claimed;
  2–2 in Gukesh–Sindarov Game 4; 65/130 NZ seats; $13bn Black Friday
  sales; 123 Shakahola cult deaths; €556bn German budget; 33 warplanes.
- **Pictured stories 4–13** — Russia's drone claim, the chess match,
  New Zealand's official count, the MSF deaths in Gaza, Spain's snap
  election, Victoria's landslide, the Shakahola verdict, Germany's
  budget, the Myanmar wedding strike, and Black Friday sales.
- **The rest of the day, stories 14–43** — Houthis, the Iran blockade,
  the EU budget collapse, South Sudan, Argentina, India, Canada, the US
  economy, markets (S&P 500 7,297.49 +1.60%, Nasdaq +2.31%, Dow +1.18%).
- **World map with pins 1–13** and a **UTC timeline** (Friday's
  overnight stories dated honestly as Friday).
- **Footer date check** — the rule for what counts as a 28 November story.
## The date rule

This page sums up **Saturday 28 November 2026**: Saturday's events,
plus Friday's events first reported in Saturday's editions (the New
Zealand official count, Black Friday totals, the German budget, the
MSF deaths late Friday). The UTC timeline dates overnight stories
honestly — Friday 27 November times where true.

Excluded, and named in the footer: the Kuwait drone strike
(Thu 26 Nov); the nor'easter storm itself (26–27 Nov — the parade
do-over is the 28 Nov story); the de Cos ECB pick (Thu 26 Nov);
UK net migration 77,000 (Thu 26 Nov); the Guinea-Bissau junta
postponing elections (Fri 27 Nov); Depardieu to stand trial
(Fri 27 Nov).

Borderline calls, kept and dated honestly: Black Friday sales are
Friday 27 Nov sales, reported Saturday; the NZ count was released
Fri 27 Nov 14:00 NZDT (01:00 UTC Fri); the Kunar toll uses the later
reports (10 killed, ~110 hurt) over the early ones (7 / ~99).

## How to run

```sh
python3 main.py
```

This writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`).
It needs only the Python standard library and Pillow. If Pillow is
not installed, `main.py` falls back to copying the bundled `entry.png`
rendered by this same program — the fallback copy is byte-identical
to the Pillow render.

The render is deterministic: fixed seed `20261128`, no clock, no
unseeded randomness, no network. Two runs produce byte-identical PNGs
(1024×1024, ~436 KB).

## Design

Original composition for this entry: a full-width hero band for the
Macy's parade, two half-width pictured leads (Kunar, Taiwan), a
crimson BY THE NUMBERS strip, ten pictured stories in a 5×2 grid,
a three-column numbered list for stories 14–43, a world map with pins
and a UTC timeline, and a footer date check. Palette: deep crimson
`#7A1F1F`, cream paper `#F7F1E3`, ink `#1A1A1A`, gold rules.
Every scene and pictogram is drawn in code; the paper grain is seeded.
<!-- __APPEND__ -->
