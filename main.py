# make.fun bounty entry: news-image-20261127
# "Sum up 27 November's world news in one image."
#
# The entry image is a 1024x1024 newspaper front page ("THE WORLD IN
# ONE DAY"), painted with Python/PIL by build_image.py (kept in this
# repo for provenance) from the verified news of Friday 27 November
# 2026 -- 50 stories in 10 regions and 20 fields, every one happened or
# first reported on that day: a drone strike in Kuwait kills 2 Italian
# technicians; the EU summit ends early with no budget or Ukraine deal;
# New Zealand's final count leaves a hung parliament at 65/130; the
# Saudi-led coalition hits 50 Houthi targets after the Jazan refinery
# attack; Israel warns it may displace 1m Gazans; Russia strikes Kyiv
# overnight; Trump demands a probe into the GDP revision and says Putin
# may come to the December G20; Asian shares rebound (Nikkei +1.9%,
# Kospi +3.9%) and Brent holds $96; plus 37 more stories in a numbered
# list, a UTC timeline, a stat strip and a pinned world map. Each of the
# 13 biggest stories carries its own drawn scene and an OFFICIAL /
# CONFIRMED / REPORTED tag; a date check names the near-miss stories
# left out because they belong to other days (the Cairo tanker fire is
# 25 November; the Trabuco pick, the Mexico/SpaceX talks, the Ebola
# 12,000 milestone and the ECB pick are 26 November).
#
# The image itself is stored in this repo as entry.png (1024x1024, under
# 1 MiB). This program, Python 3.13 standard library only, copies it to
# /output/entry.png. No network, no timestamps, no randomness -- two runs
# write identical bytes.
#
# Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "entry.png", OUT / "entry.png")


if __name__ == "__main__":
    main()
