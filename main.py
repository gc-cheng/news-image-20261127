#!/usr/bin/env python3
"""news-image-20261127 — "Sum up 27 November's world news in one image."

The entry is a 1024x1024 newspaper front page, "THE WORLD IN ONE DAY",
painted by build_image.py (kept in this repo for provenance) from the
verified news of Friday 27 November 2026: 50 stories in 10 regions and
24 fields, every one happened or first reported on that day. Three large
scene-illustrated features lead the page — the drone strike in Kuwait
that killed 2 Italian technicians, Black Friday's record $12.9bn day,
and the Gaza strike that killed 10 as Hamas weighs its reply — followed
by ten illustrated cards (New Zealand's hung parliament, the EU summit
ending with no deal, the Ibiza tanker capsizing, UK net migration at its
lowest since 1997, Depardieu ordered to trial, Hong Kong's tower-fire
anniversary, Gukesh–Sindarov Game 3 drawn, the Jazan refinery attack,
Russia's strike on Kyiv, Trump's GDP probe), a UTC timeline, a stat
strip, a pinned world map and a numbered list of 37 more stories. A
DATE CHECK footer names the near-miss stories left out because they
belong to other days.

The image itself is stored in this repo as entry.png (1024x1024, under
1 MiB). This program, Python 3 standard library only, copies it to the
grader's output directory. No network, no timestamps, no randomness:
two runs write identical bytes.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
/output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    print("copied", SRC, "->", dst, os.path.getsize(dst), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
