# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Kijarrodt/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Kijarrodt/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A dense newspaper front page summing up the world news of Thursday 3 December 2026 in one image: 29 stories (3 big, 12 medium, 14 one-line), verification badges and source attributions on every story, a UTC timeline, a world map with numbered pins, a "Day in Numbers" panel and a DATE CHECK footer. Kyiv mall drone strike, November passing 2°C for the first time, and India voting to enlarge parliament to 850 seats lead the page. Every illustration is drawn in code with PIL — no photos, no external assets.

## Run it

```sh
python3 render_front.py   # renders entry.png (development time)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=avkd674h&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
