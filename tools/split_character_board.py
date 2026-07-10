#!/usr/bin/env python3
"""Split the four-class key-art exploration board into class concept images."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

CLASSES = ["martial_artist", "immortal_cultivator", "mechanist", "nielong"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--cols", type=int, default=4)
    parser.add_argument("--trim", type=int, default=12)
    parser.add_argument("--width", type=int, default=512)
    parser.add_argument("--height", type=int, default=768)
    args = parser.parse_args()

    src = Image.open(args.input).convert("RGB")
    cell_w = src.width // args.cols
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for col, class_name in enumerate(CLASSES):
        left = col * cell_w + args.trim
        right = (col + 1) * cell_w - args.trim
        crop = src.crop((left, args.trim, right, src.height - args.trim))
        crop.thumbnail((args.width, args.height), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (args.width, args.height), (231, 224, 209))
        canvas.paste(crop, ((args.width - crop.width) // 2, (args.height - crop.height) // 2))
        out = args.out_dir / f"{class_name}_key_art_v1.png"
        canvas.save(out)
        print(out)


if __name__ == "__main__":
    main()
