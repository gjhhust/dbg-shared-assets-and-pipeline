#!/usr/bin/env python3
"""Render three deterministic card systems from AI-generated art sources."""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CARD_SIZE = (360, 540)
SYSTEMS = {
    "a": "明快仙卷",
    "b": "灵兽签",
    "c": "仙机牌牒",
}


def rgb(value: str, alpha=255):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def font(size: int, bold=False):
    candidates = (
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc" if bold else "/System/Library/Fonts/STHeiti Light.ttc",
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def fit_cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    left = (resized.width - size[0]) // 2
    top = (resized.height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def art_mask(system: str, size: tuple[int, int]) -> Image.Image:
    w, h = size
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    if system == "a":
        d.rounded_rectangle((8, 6, w - 8, h - 24), radius=28, fill=255)
        for x in range(30, w - 20, 42):
            d.ellipse((x - 28, h - 55, x + 28, h - 2), fill=255)
    elif system == "b":
        d.rounded_rectangle((12, 8, w - 12, h - 8), radius=48, fill=255)
    else:
        d.polygon([(38, 4), (w - 38, 4), (w - 4, 42), (w - 18, h - 8), (18, h - 8), (4, 42)], fill=255)
    return mask


def paste_masked(canvas: Image.Image, art: Image.Image, box: tuple[int, int, int, int], system: str, border) -> None:
    w, h = box[2] - box[0], box[3] - box[1]
    art = fit_cover(art.convert("RGBA"), (w, h))
    mask = art_mask(system, (w, h))
    outline = mask.filter(ImageFilter.MaxFilter(13))
    edge = Image.new("RGBA", (w, h), border)
    canvas.alpha_composite(Image.composite(edge, Image.new("RGBA", (w, h)), outline), (box[0], box[1]))
    clipped = Image.composite(art, Image.new("RGBA", (w, h)), mask)
    canvas.alpha_composite(clipped, (box[0], box[1]))


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_base(system: str, cls: dict, rarity: dict) -> Image.Image:
    w, h = CARD_SIZE
    img = Image.new("RGBA", CARD_SIZE, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if system == "a":
        rounded(d, (6, 6, w - 6, h - 6), 25, rgb(cls["ink"]), rgb(rarity["color"]), 7)
        rounded(d, (17, 17, w - 17, h - 17), 19, rgb(cls["dark"]), rgb(cls["light"]), 3)
        rounded(d, (30, 286, w - 30, h - 34), 15, rgb("#F7EBD0"), rgb(cls["mid"]), 4)
    elif system == "b":
        rounded(d, (6, 6, w - 6, h - 6), 30, rgb("#453126"), rgb(rarity["color"]), 8)
        rounded(d, (18, 18, w - 18, h - 18), 23, rgb("#F7F0DE"), rgb(cls["mid"]), 5)
        d.polygon([(18, 18), (w - 18, 18), (w - 18, 78), (18, 100)], fill=rgb(cls["mid"]))
        rounded(d, (35, 298, w - 35, h - 38), 18, rgb("#FFF9E9"), rgb("#D9C89E"), 3)
    else:
        rounded(d, (6, 6, w - 6, h - 6), 18, rgb(cls["ink"]), rgb(rarity["color"]), 7)
        rounded(d, (17, 17, w - 17, h - 17), 14, rgb(cls["dark"]), rgb("#D7B35D"), 3)
        d.polygon([(25, 286), (w - 25, 286), (w - 38, h - 32), (38, h - 32)], fill=rgb("#EFF0D8"))
        d.line((38, 304, w - 38, 304), fill=rgb(cls["mid"]), width=5)
        for x in (25, w - 25):
            d.ellipse((x - 7, 142, x + 7, 156), fill=rgb("#D7B35D"))
    return img


def draw_ui(img: Image.Image, system: str, card: dict, cls: dict, rarity: dict) -> None:
    w, h = CARD_SIZE
    d = ImageDraw.Draw(img)
    title_font = font(28, True)
    body_font = font(21)
    small_font = font(16)
    cost_font = font(29, True)
    ink = rgb(cls["ink"])

    # Stable cost anchor across all systems.
    d.ellipse((17, 17, 83, 83), fill=rgb("#FFF5D8"), outline=rgb(cls["ink"]), width=5)
    d.ellipse((27, 27, 73, 73), fill=rgb(cls["light"]), outline=rgb(rarity["color"]), width=3)
    text = str(card["cost"])
    box = d.textbbox((0, 0), text, font=cost_font)
    d.text(((100 - (box[2] - box[0])) / 2 - 17, 34), text, font=cost_font, fill=ink)

    title_y = 314 if system != "a" else 310
    title_box = d.textbbox((0, 0), card["title"], font=title_font)
    d.text(((w - (title_box[2] - title_box[0])) / 2, title_y), card["title"], font=title_font, fill=ink)
    d.line((58, title_y + 43, w - 58, title_y + 43), fill=rgb(cls["mid"]), width=3)

    badge_w = 88
    rounded(d, ((w - badge_w) // 2, title_y + 52, (w + badge_w) // 2, title_y + 80), 12, rgb(cls["mid"]), None)
    type_box = d.textbbox((0, 0), card["type"], font=small_font)
    d.text(((w - (type_box[2] - type_box[0])) / 2, title_y + 55), card["type"], font=small_font, fill=rgb("#FFF8E8"))

    lines = textwrap.wrap(card["rule"], width=14)
    for index, line in enumerate(lines[:3]):
        line_box = d.textbbox((0, 0), line, font=body_font)
        d.text(((w - (line_box[2] - line_box[0])) / 2, title_y + 96 + index * 31), line, font=body_font, fill=ink)

    rarity_text = rarity["name"]
    rbox = d.textbbox((0, 0), rarity_text, font=small_font)
    d.text((w - 35 - (rbox[2] - rbox[0]), h - 61), rarity_text, font=small_font, fill=rgb(cls["mid"]))


def render_card(system: str, card: dict, data: dict, output: Path) -> Path:
    cls = data["classes"][card["class"]]
    rarity = data["rarities"][card["rarity"]]
    art = Image.open(ROOT / f"assets/generated/v2/cards/art/{system}/{card['class']}/{card['art_id']}.png")
    img = draw_base(system, cls, rarity)
    border = rgb(rarity["color"])
    art_box = (30, 36, 330, 289)
    paste_masked(img, art, art_box, system, border)
    draw_ui(img, system, card, cls, rarity)
    output.parent.mkdir(parents=True, exist_ok=True)
    img.save(output)
    return output


def make_board(paths: list[Path], title: str, output: Path) -> None:
    cols, gap, top = 4, 26, 72
    rows = (len(paths) + cols - 1) // cols
    w = cols * CARD_SIZE[0] + (cols + 1) * gap
    h = rows * CARD_SIZE[1] + (rows + 1) * gap + top
    board = Image.new("RGBA", (w, h), rgb("#EEE8D8"))
    d = ImageDraw.Draw(board)
    d.text((gap, 20), title, font=font(32, True), fill=rgb("#3A3028"))
    for index, path in enumerate(paths):
        x = gap + (index % cols) * (CARD_SIZE[0] + gap)
        y = top + gap + (index // cols) * (CARD_SIZE[1] + gap)
        board.alpha_composite(Image.open(path).convert("RGBA"), (x, y))
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)


def make_comparison(rendered: dict[str, list[Path]], output: Path) -> None:
    selected = (0, 3, 6, 9)
    gap, label_h = 24, 54
    board = Image.new("RGBA", (4 * CARD_SIZE[0] + 5 * gap, 3 * (CARD_SIZE[1] + label_h) + 4 * gap), rgb("#E9E3D3"))
    d = ImageDraw.Draw(board)
    for row, (system, name) in enumerate(SYSTEMS.items()):
        y = gap + row * (CARD_SIZE[1] + label_h + gap)
        d.text((gap, y + 6), f"{system.upper()}  {name}", font=font(27, True), fill=rgb("#3A3028"))
        for col, index in enumerate(selected):
            x = gap + col * (CARD_SIZE[0] + gap)
            board.alpha_composite(Image.open(rendered[system][index]).convert("RGBA"), (x, y + label_h))
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)


def main() -> None:
    data = json.loads((ROOT / "data/art/v2/card_samples.json").read_text(encoding="utf-8"))
    root = ROOT / "assets/generated/v2/cards/systems"
    rendered: dict[str, list[Path]] = {}
    for system, name in SYSTEMS.items():
        paths = []
        for card in data["cards"]:
            output = root / system / "cards" / f"{card['class']}_{card['art_id']}.png"
            paths.append(render_card(system, card, data, output))
        rendered[system] = paths
        make_board(paths, f"{system.upper()}  {name}｜同题完整卡牌", root / system / "full_system_board.png")
    make_comparison(rendered, root / "three_systems_comparison.png")
    print(root / "three_systems_comparison.png")


if __name__ == "__main__":
    main()
