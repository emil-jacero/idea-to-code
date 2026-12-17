#!/usr/bin/env python3
"""Print the lines of one file of the patch that match a pattern, with their line numbers.

Usage: find_lines.py <file as the patch names it> <regex> [--hunks]

Each match prints: the line number on the new side, `new` (an added line) or `ctx` (an unchanged
line of a hunk), and the text. A note of the guide takes these numbers as lineStart and lineEnd,
and must sit inside one hunk: --hunks prints the hunks of the file as `new side first-last`.
"""
import re
import sys
from pathlib import Path

import patchlib

PATCH = Path(__file__).parent / "out" / "review.patch"


def main():
    files = patchlib.parse(PATCH)
    name = sys.argv[1]
    if name not in files:
        near = [f for f in files if f.endswith(name.split("/", 1)[-1])]
        sys.exit("not a file of the patch: %s\nnear: %s" % (name, ", ".join(near) or "none"))
    if "--hunks" in sys.argv:
        for o0, o1, n0, n1 in files[name]["hunks"]:
            print("new side %d-%d (old side %d-%d)" % (n0, n1, o0, o1))
        return
    pattern = sys.argv[2]
    for side, n, text in files[name]["lines"]:
        if side != "old" and re.search(pattern, text):
            print(n, side, text[:140])


if __name__ == "__main__":
    main()
