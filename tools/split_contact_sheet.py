#!/usr/bin/env python3
"""Split fixed-grid AI contact sheets into named art assets."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

NAMES_4X4 = [
    "martial_artist_rainbow",
    "martial_artist_gold",
    "martial_artist_blue",
    "martial_artist_white",
    "immortal_cultivator_rainbow",
    "immortal_cultivator_gold",
    "immortal_cultivator_blue",
    "immortal_cultivator_white",
    "mechanist_rainbow",
    "mechanist_gold",
    "mechanist_blue",
    "mechanist_white",
    "nielong_rainbow",
    "nielong_gold",
    "nielong_blue",
    "nielong_white",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--rows", type=int, default=4)
    parser.add_argument("--cols", type=int, default=4)
    parser.add_argument("--trim", type=int, default=10, help="Pixels to trim from each cell edge.")
    parser.add_argument("--width", type=int, default=448)
    parser.add_argument("--height", type=int, default=320)
    args = parser.parse_args()

    src = Image.open(args.input).convert("RGB")
    cell_w = src.width // args.cols
    cell_h = src.height // args.rows
    args.out_dir.mkdir(parents=True, exist_ok=True)

    idx = 0
    for row in range(args.rows):
        for col in range(args.cols):
            left = col * cell_w + args.trim
            top = row * cell_h + args.trim
            right = (col + 1) * cell_w - args.trim
            bottom = (row + 1) * cell_h - args.trim
            crop = src.crop((left, top, right, bottom))
            crop.thumbnail((args.width, args.height), Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", (args.width, args.height), (230, 222, 205))
            canvas.paste(crop, ((args.width - crop.width) // 2, (args.height - crop.height) // 2))
            name = NAMES_4X4[idx] if len(NAMES_4X4) == args.rows * args.cols else f"cell_{row}_{col}"
            out = args.out_dir / f"{name}.png"
            canvas.save(out)
            print(out)
            idx += 1


if __name__ == "__main__":
    main()
