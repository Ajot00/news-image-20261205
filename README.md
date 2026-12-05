# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Ajot00/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Ajot00/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A program that draws the front page of **THE WORLD** for Saturday 5 December
2026 — 45 dated stories across 22 regions, a markets banner, a day-in-numbers
strip, a labelled schematic map, a UTC timeline, and a genuine date-check
panel — and writes it to `/output/entry.png`.

Built for the [news-image-20261205](https://make.fun/c/news-image-20261205)
bounty on [make.fun](https://make.fun).

## How it works

`main.py` (Python 3.13, standard library only, no network) copies the held
`entry.png` to the output directory:

- `draw_image.py` — every word on the page, drawn fresh with PIL and Noto
  Serif (classic serif only): masthead, markets banner, 2 lead stories,
  42 briefs, numbers strip, schematic locator map, UTC timeline,
  date-check panel.
- `entry.png` — the rendered 1024×1024 front page (limit 1 MiB).

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write identical bytes.

## The day in one line

Bitcoin crashes below $50,000 · Mystery plane over Havana, Cuba cries
violation · Ex-Trump adviser Bolton gets 6 months in prison · Ukraine
strikes a chemical plant in Stavropol · RBI lifts its repo rate to 6%.

## Sources

Every story is dated 5 December 2026 in `draw_image.py` with its source.
Figures are defined once there and rendered identically everywhere on the
page. CLAIM marks a contested claim, not a verified fact; REPORTED marks a
figure or statement as the named source reported it.
