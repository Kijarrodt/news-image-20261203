# Thursday 3 December 2026 — dense world front page

[![make.fun bounty](https://img.shields.io/badge/make.fun-news--image--20261203-blue)](https://make.fun/bounty/news-image-20261203)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

A dense newspaper front page summing up the world news of Thursday
3 December 2026 in one 1024×1024 image: 28 stories (3 leads, 12 medium
cards, 13 one-line briefs), a UTC timeline, a numbered world map, a
day-in-numbers panel and a date-check footer. Every illustration is drawn
in code with Pillow — no photographs.

Lead stories: the Kyiv mall drone strike (5 killed), November passing
2°C for the first time, and India voting to enlarge parliament to
850 seats.

## Run

```sh
python3 render_front.py   # draws entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/
```

`main.py` is the entrypoint: it copies the repository's `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, so both runs write identical bytes.

## Data

Stories, badges and attributions come from the make.fun news edition of
2026-12-03 (via the `news_edition` API): 28 stories across 7 regions.
