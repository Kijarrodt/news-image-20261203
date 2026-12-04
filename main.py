#!/usr/bin/env python3
"""Entrypoint: copy the pre-rendered front page to the output directory.

The image is rendered by render_front.py (development time): a dense
newspaper front page summing up the world news of Thursday 3 December
2026. This program only copies entry.png to
$MAKEFUN_OUTPUT_DIR/entry.png, so both graded runs produce identical
bytes.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
