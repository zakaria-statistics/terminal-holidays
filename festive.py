#!/usr/bin/env python3
"""Animated holiday scenes made of DevOps words.

    python3 festive.py christmas            play in the terminal, Ctrl+C to stop
    python3 festive.py halloween --still    print one frame
    python3 festive.py all --svg images     write images/<scene>.svg
"""

import argparse
import sys
from pathlib import Path

from scenes import SCENES
from svg import to_svg
from terminal import frame, play, to_text


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # needed for ★ on some Windows consoles
    parser = argparse.ArgumentParser(description="Animated holiday scenes made of DevOps words.")
    parser.add_argument("scene", choices=[*SCENES, "all"])
    parser.add_argument("--still", action="store_true", help="print one frame and stop")
    parser.add_argument("--seconds", type=float, help="stop after this many seconds")
    parser.add_argument("--svg", metavar="DIR", type=Path, help="write SVG files to DIR")
    args = parser.parse_args()
    names = list(SCENES) if args.scene == "all" else [args.scene]

    for name in names:
        if args.svg:
            args.svg.mkdir(parents=True, exist_ok=True)
            path = args.svg / f"{name}.svg"
            path.write_bytes(to_svg(name).encode("utf-8"))
            print(path)
        elif args.still or not sys.stdout.isatty():
            print(to_text(frame(name, 11), color=sys.stdout.isatty()) + "\n")
        else:
            # With "all", show each scene for one loop unless told otherwise.
            play(name, args.seconds or (12 if len(names) > 1 else None))


if __name__ == "__main__":
    main()
