#!/usr/bin/env python3
"""news-image-20261205 entrypoint.

Copies the held front-page image (entry.png) to the output path
as /output/entry.png. Standard library only, no network.

The image is read from MAKEFUN_INPUT_DIR when that directory holds
an entry.png; otherwise it is read from the directory holding this
file (the repository root, mounted read-only as /bot by the grader).
The output directory comes from MAKEFUN_OUTPUT_DIR, default /output.
The copy is byte for byte, so two runs write identical bytes.
"""
import os
import shutil
import sys


def find_source():
    """Return the path of the entry.png to copy."""
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    candidate = os.path.join(input_dir, "entry.png")
    if os.path.isfile(candidate):
        return candidate
    here = os.path.dirname(os.path.abspath(__file__))
    local = os.path.join(here, "entry.png")
    if os.path.isfile(local):
        return local
    return candidate


def main():
    src = find_source()
    if not os.path.isfile(src):
        print("entry.png not found at %s" % src, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
