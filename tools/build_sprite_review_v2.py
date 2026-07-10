#!/usr/bin/env python3
"""Build static and animated review boards for all v2 sprite candidates."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ("a", "b", "c")


def font(size: int):
    for path in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Light.ttc"):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def matte(image: Image.Image, size=(160, 160)) -> Image.Image:
    sprite = image.convert("RGBA")
    sprite.thumbnail((size[0] - 10, size[1] - 10), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", size, (241, 237, 225, 255))
    out.alpha_composite(sprite, ((size[0] - sprite.width) // 2, size[1] - sprite.height - 4))
    return out


def static_board(subjects: list[dict], root: Path, output: Path) -> None:
    label_w, cell_w, cell_h = 160, 254, 184
    board = Image.new("RGBA", (label_w + 3 * cell_w, len(subjects) * cell_h + 48), (232, 226, 211, 255))
    d = ImageDraw.Draw(board)
    title_font, label_font, small = font(24), font(20), font(17)
    d.text((18, 10), "战斗小人 v2｜96像素识别与三候选", font=title_font, fill=(55, 47, 40, 255))
    for row, subject in enumerate(subjects):
        y = 48 + row * cell_h
        d.text((18, y + 72), subject["name"], font=label_font, fill=(55, 47, 40, 255))
        d.text((18, y + 100), "主角" if subject["kind"] == "hero" else "怪物", font=small, fill=(116, 102, 87, 255))
        for col, candidate in enumerate(CANDIDATES):
            img = Image.open(root / subject["id"] / candidate / "static.png")
            preview = matte(img, (144, 144))
            tiny = matte(img, (96, 96))
            x = label_w + col * cell_w + 10
            board.alpha_composite(preview, (x, y + 8))
            board.alpha_composite(tiny, (x + 150, y + 32))
            d.text((x + 108, y + 158), candidate.upper(), font=small, fill=(55, 47, 40, 255))
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)


def animated_board(subjects: list[dict], root: Path, output: Path) -> None:
    label_w, cell_w, cell_h = 132, 170, 180
    frames = []
    for frame_index in range(12):
        board = Image.new("RGBA", (label_w + 3 * cell_w, len(subjects) * cell_h + 44), (238, 233, 218, 255))
        d = ImageDraw.Draw(board)
        d.text((14, 8), "固定锚点待机｜A 稳定  B 夸张  C 怪诞", font=font(20), fill=(55, 47, 40, 255))
        for row, subject in enumerate(subjects):
            y = 44 + row * cell_h
            d.text((12, y + 78), subject["name"], font=font(18), fill=(55, 47, 40, 255))
            for col, candidate in enumerate(CANDIDATES):
                frame = Image.open(root / subject["id"] / candidate / "idle" / f"idle_{frame_index:02d}.png")
                board.alpha_composite(matte(frame), (label_w + col * cell_w + 5, y + 5))
        frames.append(board.convert("P", palette=Image.Palette.ADAPTIVE, colors=255))
    output.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(output, save_all=True, append_images=frames[1:], duration=90, loop=0, optimize=False)


def main() -> None:
    manifest = json.loads((ROOT / "data/art/v2/candidate_manifest.json").read_text(encoding="utf-8"))
    subjects = manifest["subjects"]
    root = ROOT / "assets/generated/v2/sprites/candidates"
    output = ROOT / "assets/generated/v2/review"
    static_board(subjects, root, output / "all_sprites_static_selection.png")
    animated_board([s for s in subjects if s["kind"] == "hero"], root, output / "heroes_idle_selection.gif")
    animated_board([s for s in subjects if s["kind"] == "monster"], root, output / "monsters_idle_selection.gif")
    print(output)


if __name__ == "__main__":
    main()
