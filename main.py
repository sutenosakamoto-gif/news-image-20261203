# -*- coding: utf-8 -*-
"""Entry point for the 3 December 2026 news-image entry.

The page was rendered during the build (see render.py and content.py)
and is held in this repository as page.png.  This program copies that
image to the output path the harness asks for and verifies the copy
byte for byte, so the two graded runs always produce identical bytes.
Standard library only; no network.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "page.png")


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if os.path.getsize(ASSET) > 1048576:
        print("asset exceeds the 1 MiB entry limit", file=sys.stderr)
        return 1
    target = output_path()
    parent = os.path.dirname(target)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(ASSET, target)
    if digest(ASSET) != digest(target):
        print("copy verification failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
