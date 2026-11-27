#!/usr/bin/env python3
"""Entry for news-image-20261127: copy the committed front page to /output.

Runs in the grading sandbox (bare python:3.13-slim, no Pillow, no fonts),
so this file uses only the standard library.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    dst = "/output/entry.png"
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    if size > 1048576:
        raise SystemExit("entry too large: %d bytes" % size)
    print("wrote %s (%d bytes)" % (dst, size))


if __name__ == "__main__":
    sys.exit(main())
