#!/usr/bin/env python3
"""Render deterministic layered card previews from AI art windows and JSON card data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def rgba(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_rgb(value)
    return r, g, b, alpha


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int, fill, outline=None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def card_layer_base(size: tuple[int, int], cls: dict[str, str], rarity: dict[str, str]) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Outer body: class identity owns the large surface. Rarity stays an accent.
    rounded(d, (8, 8, w - 8, h - 8), 30, rgba("#19130f"), rgba(rarity["color"]), 9)
    rounded(d, (22, 22, w - 22, h - 22), 22, rgba(cls["bg"]), rgba(cls["accent"], 160), 3)
    rounded(d, (34, 36, w - 34, h - 36), 16, rgba(cls["panel"], 225), rgba("#120d0a", 180), 2)

    # Slay-like readable lower body: still class-dark, not white paper.
    d.polygon([(38, 330), (w - 38, 292), (w - 38, h - 44), (38, h - 76)], fill=rgba(cls["bg"], 190))
    rounded(d, (44, 372, w - 44, 430), 10, rgba(cls["text_box"], 235), rgba(rarity["color"], 190), 3)
    rounded(d, (44, 448, w - 44, h - 72), 14, rgba(cls["text_box"], 225), rgba("#120d0a", 150), 3)
    d.line((58, 444, w - 58, 444), fill=rgba(cls["accent"], 180), width=4)
    return img


def card_layer_art_frame(size: tuple[int, int], rarity: dict[str, str]) -> Image.Image:
    w, _h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    art_box = (42, 48, w - 42, 352)
    rounded(d, art_box, 18, rgba("#1a1712", 230), rgba(rarity["color"]), 8)
    rounded(d, (art_box[0] + 10, art_box[1] + 10, art_box[2] - 10, art_box[3] - 10), 12, rgba("#e4dcc8"), rgba(rarity["secondary"]), 3)
    return img


def card_layer_ui(size: tuple[int, int], cls: dict[str, str], rarity: dict[str, str], title: str) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font_title = load_font(26)
    font_body = load_font(20)

    # Cost gem and rarity tab.
    d.ellipse((24, 24, 88, 88), fill=rgba("#17100c"), outline=rgba(rarity["color"]), width=5)
    d.ellipse((39, 39, 73, 73), fill=rgba(cls["accent"], 230))
    d.polygon([(w - 94, 24), (w - 24, 24), (w - 44, 94), (w - 114, 94)], fill=rgba(rarity["color"], 235))
    d.polygon([(w - 86, 34), (w - 36, 34), (w - 50, 84), (w - 100, 84)], fill=rgba(cls["bg"], 180))

    # Title and text placeholders.
    d.text((58, 385), title, fill=rgba("#f1e5cc"), font=font_title)
    for y in [472, 510, 548, 586, 624]:
        d.rounded_rectangle((64, y, w - 64, y + 10), radius=5, fill=rgba("#f0dfbf", 120))
    d.text((58, h - 98), "AI v1 / prototype", fill=rgba("#f0dfbf", 120), font=font_body)
    return img


def render_card(card: dict[str, str], data: dict[str, Any], out_dir: Path, layers_dir: Path, save_layers: bool) -> Path:
    size = tuple(data["card_size"])
    cls = data["classes"][card["class"]]
    rarity = data["rarities"][card["rarity"]]
    art_path = ROOT / card["art"]
    art = Image.open(art_path).convert("RGBA")

    base = card_layer_base(size, cls, rarity)
    art_frame = card_layer_art_frame(size, rarity)
    ui = card_layer_ui(size, cls, rarity, card["title"])

    art_box_inner = (60, 66, size[0] - 60, 334)
    art.thumbnail((art_box_inner[2] - art_box_inner[0], art_box_inner[3] - art_box_inner[1]), Image.Resampling.LANCZOS)
    art_layer = Image.new("RGBA", size, (0, 0, 0, 0))
    art_layer.alpha_composite(art, (art_box_inner[0] + (art_box_inner[2] - art_box_inner[0] - art.width) // 2, art_box_inner[1] + (art_box_inner[3] - art_box_inner[1] - art.height) // 2))

    card_img = Image.alpha_composite(base, art_frame)
    card_img = Image.alpha_composite(card_img, art_layer)
    card_img = Image.alpha_composite(card_img, ui)

    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{card['id']}.png"
    card_img.save(out)

    if save_layers:
        card_layers = layers_dir / card["id"]
        card_layers.mkdir(parents=True, exist_ok=True)
        base.save(card_layers / "01_class_bg.png")
        art_frame.save(card_layers / "02_rarity_art_frame.png")
        art_layer.save(card_layers / "03_ai_art_window.png")
        ui.save(card_layers / "04_ui_text_placeholders.png")
    return out


def make_board(paths: list[Path], out: Path, card_size: tuple[int, int], cols: int = 4) -> None:
    rows = (len(paths) + cols - 1) // cols
    gap = 30
    board = Image.new("RGBA", (cols * card_size[0] + (cols + 1) * gap, rows * card_size[1] + (rows + 1) * gap), (238, 232, 218, 255))
    for i, path in enumerate(paths):
        img = Image.open(path).convert("RGBA")
        x = gap + (i % cols) * (card_size[0] + gap)
        y = gap + (i // cols) * (card_size[1] + gap)
        board.alpha_composite(img, (x, y))
    out.parent.mkdir(parents=True, exist_ok=True)
    board.save(out)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/cards/sample_cards.json", type=Path)
    parser.add_argument("--out-dir", default="assets/generated/cards/rendered", type=Path)
    parser.add_argument("--layers-dir", default="assets/generated/cards/layers", type=Path)
    parser.add_argument("--board", default="assets/generated/cards/rendered/sample_deck_board.png", type=Path)
    parser.add_argument("--save-layers", action="store_true")
    args = parser.parse_args()

    data = json.loads((ROOT / args.data).read_text(encoding="utf-8"))
    paths = [render_card(card, data, ROOT / args.out_dir, ROOT / args.layers_dir, args.save_layers) for card in data["cards"]]
    make_board(paths, ROOT / args.board, tuple(data["card_size"]), cols=4)
    print(f"rendered {len(paths)} cards")
    print(ROOT / args.board)


if __name__ == "__main__":
    main()
