#!/usr/bin/env python3
"""Create a single animated preview GIF from per-class idle frames."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def load_font(size: int):
    for p in ["/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Light.ttc"]:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--classes", default="martial_artist,immortal_cultivator,mechanist,nielong")
    parser.add_argument("--frames", type=int, default=6)
    parser.add_argument("--write-class-gifs", action="store_true")
    args = parser.parse_args()

    classes = [c.strip() for c in args.classes.split(",")]
    labels = {
        "martial_artist": "武道家",
        "immortal_cultivator": "修仙者",
        "mechanist": "机械师",
        "nielong": "孽龙",
    }
    font = load_font(24)
    cell_w, cell_h = 220, 240
    frames = []
    for frame_index in range(args.frames):
        board = Image.new("RGBA", (cell_w * len(classes), cell_h), (229, 222, 206, 255))
        draw = ImageDraw.Draw(board)
        for i, cls in enumerate(classes):
            p = args.root / cls / "idle" / f"idle_{frame_index:02d}.png"
            img = Image.open(p).convert("RGBA")
            x = i * cell_w + (cell_w - img.width) // 2
            y = 32
            board.alpha_composite(img, (x, y))
            draw.text((i * cell_w + 72, 202), labels.get(cls, cls), fill=(44, 35, 28, 255), font=font)
        frames.append(board.convert("P", palette=Image.Palette.ADAPTIVE))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(args.out, save_all=True, append_images=frames[1:], duration=140, loop=0)
    print(args.out)

    if args.write_class_gifs:
        for cls in classes:
            class_frames = []
            for frame_index in range(args.frames):
                p = args.root / cls / "idle" / f"idle_{frame_index:02d}.png"
                class_frames.append(Image.open(p).convert("RGBA").convert("P", palette=Image.Palette.ADAPTIVE))
            class_out = args.root / cls / f"{cls}_idle.gif"
            class_frames[0].save(class_out, save_all=True, append_images=class_frames[1:], duration=140, loop=0, transparency=0)
            print(class_out)


if __name__ == "__main__":
    main()
