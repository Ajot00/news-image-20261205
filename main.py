#!/usr/bin/env python3
"""Entrypoint: copy the entry image into the grader's output directory.

The repository holds the finished front page as entry.png (drawn by
draw_image.py); this program only places a byte-identical copy at
/output/entry.png. It never touches the network and never writes
anywhere else, so two runs produce exactly the same bytes.
"""

import os
import shutil
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out_dir / "entry.png")


if __name__ == "__main__":
    main()
