#!/usr/bin/env python3
"""Build the v0.3 portrait style comparison board and basic image QA."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "assets/generated/v3/portraits/style_boards"
REVIEW_DIR = ROOT / "assets/generated/v3/review"
DATA_DIR = ROOT / "data/art/v3"
REFERENCE = (
    ROOT
    / "assets/generated/characters/style_exploration/"
    / "four_classes_style_exploration_v5_saturated_dragon_mechanist.png"
)

SOURCES = [
    ("A", "FIRST-VERSION BRIGHT", SOURCE_DIR / "a_first_version_bright.png"),
    ("B", "IMPACT / PRODUCTION BALANCE", SOURCE_DIR / "b_impact_production_balance.png"),
    ("C", "MODULAR CHARACTER + AURA", SOURCE_DIR / "c_modular_aura.png"),
]


def image_metrics(image: Image.Image) -> dict[str, float | int | str]:
    rgb = image.convert("RGB")
    sample = rgb.copy()
    sample.thumbnail((384, 384), Image.Resampling.LANCZOS)
    hsv = sample.convert("HSV")
    brightness = ImageStat.Stat(sample).mean
    pixels = list(sample.getdata())
    dark = sum(max(pixel) < 58 for pixel in pixels) / len(pixels)
    saturation = ImageStat.Stat(hsv).mean[1] / 255.0
    return {
        "width": image.width,
        "height": image.height,
        "mode": image.mode,
        "mean_brightness_rgb": round(sum(brightness) / 3.0, 2),
        "dark_fraction": round(dark, 4),
        "mean_saturation": round(saturation, 4),
    }


def main() -> None:
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    cards: list[tuple[str, str, Image.Image]] = []
    report: dict[str, object] = {"status": "concept_style_test", "candidates": {}}
    for key, label, path in SOURCES:
        image = Image.open(path)
        metrics = image_metrics(image)
        metrics["path"] = str(path.relative_to(ROOT))
        metrics["technical_pass"] = (
            image.width >= 1400
            and image.height >= 900
            and metrics["mean_brightness_rgb"] >= 135
            and metrics["dark_fraction"] <= 0.18
        )
        report["candidates"][key] = metrics
        cards.append((key, label, image.convert("RGB")))

    card_w, card_h = 600, 400
    margin, gap, header_h, label_h = 28, 20, 62, 46
    board = Image.new(
        "RGB",
        (margin * 2 + card_w * 3 + gap * 2, header_h + card_h + label_h + margin),
        "#eee8da",
    )
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=26)
    small = ImageFont.load_default(size=17)
    draw.text((margin, 18), "PORTRAIT STYLE v0.3 | THREE SHARED-DIRECTION BOARDS", fill="#2d2a25", font=font)

    for index, (key, label, image) in enumerate(cards):
        x = margin + index * (card_w + gap)
        y = header_h
        fitted = image.copy()
        fitted.thumbnail((card_w, card_h), Image.Resampling.LANCZOS)
        tile = Image.new("RGB", (card_w, card_h), "#f7f1e5")
        tile.paste(fitted, ((card_w - fitted.width) // 2, (card_h - fitted.height) // 2))
        board.paste(tile, (x, y))
        draw.rectangle((x, y, x + card_w - 1, y + card_h - 1), outline="#b8ae9e", width=2)
        draw.text((x + 10, y + card_h + 12), f"{key}  {label}", fill="#332f2a", font=small)

    board_path = REVIEW_DIR / "portrait_style_v03_comparison.png"
    board.save(board_path, optimize=True)

    full_w = max(image.width for _, _, image in cards)
    full_header = 74
    full_label = 50
    full_gap = 24
    full_h = full_header + sum(image.height + full_label for _, _, image in cards) + full_gap * 2
    vertical = Image.new("RGB", (full_w, full_h), "#eee8da")
    vertical_draw = ImageDraw.Draw(vertical)
    vertical_draw.text(
        (28, 20),
        "PORTRAIT STYLE v0.3 | FULL-RES VERTICAL REVIEW",
        fill="#2d2a25",
        font=font,
    )
    y = full_header
    for key, label, image in cards:
        vertical.paste(image, ((full_w - image.width) // 2, y))
        y += image.height
        vertical_draw.text((28, y + 12), f"{key}  {label}", fill="#332f2a", font=small)
        y += full_label + full_gap

    vertical_path = REVIEW_DIR / "portrait_style_v03_fullres_vertical.png"
    vertical.save(vertical_path, optimize=True)
    report["comparison_board_quick"] = str(board_path.relative_to(ROOT))
    report["comparison_board_fullres"] = str(vertical_path.relative_to(ROOT))
    reference_metrics = image_metrics(Image.open(REFERENCE))
    reference_metrics["path"] = str(REFERENCE.relative_to(ROOT))
    report["v01_reference"] = reference_metrics
    report["all_technical_pass"] = all(
        item["technical_pass"] for item in report["candidates"].values()
    )

    report_path = DATA_DIR / "portrait_style_v03_review.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
