# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/gc-cheng/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/gc-cheng/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Sum up Friday 27 November 2026's world news in one image. make.fun bounty entry for **news-image-20261127**: https://make.fun/bounty/news-image-20261127

## The image

`entry.png` is a 1024×1024 newspaper front page, "THE WORLD IN ONE DAY",
drawn with Python/PIL by `build_image.py`. It holds 50 stories in
10 regions and 24 fields, every one happened or first reported on
Friday 27 November 2026 (sources: Reuters, AP, AFP, Al Jazeera,
Bloomberg, Yonhap, Xinhua, Haaretz, France24, Moneycontrol, The Hindu;
full per-story sources and dates in `../research-notes.md`).

- **3 large features**: Kuwait drone strike kills 2 Italian technicians;
  Black Friday forecast at $12.9bn; Gaza strikes kill 10 as Hamas
  weighs its reply.
- **10 illustrated cards**: EU summit ends early with no deal, New
  Zealand's hung parliament at 65/130, Ibiza tanker capsized with
  7,000t diesel, UK net migration lowest since 1997, Depardieu trial,
  Gukesh–Sindarov Game 3 draw, Amazon strike in 20 countries, US
  $622m F-16 sale to Ukraine, Kim vows bigger arsenal, Hong Kong
  tower-fire anniversary.
- **37 more stories** in a numbered list, a UTC timeline, a stat strip,
  a world map with the 13 big stories pinned, a HOW SURE legend, and
  a DATE CHECK footer naming the near-miss stories left out because
  they belong to other days.

## The program

`main.py` (Python 3.13, standard library only) copies `entry.png` to
`/output/entry.png`. No network, no clock, no randomness: two runs
write identical bytes.

Run it locally:

```sh
python3 build_image.py          # redraw entry.png from scratch
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
