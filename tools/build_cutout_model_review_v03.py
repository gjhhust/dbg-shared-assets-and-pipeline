#!/usr/bin/env python3
"""Build full-resolution review strips for the v0.3 cutout model test."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "assets/generated/v3/portraits/layer_tests/model_tests/birefnet_general"

TESTS = {
    "martial": [
        ROOT / "assets/generated/v3/portraits/layer_tests/a/pass1/panels/martial_artist/physical_chroma.png",
        ROOT / "assets/generated/v3/portraits/layer_tests/a/pass1/panels/martial_artist/physical_alpha_decontaminated.png",
        MODEL_DIR / "martial_alpha_matting.png",
        MODEL_DIR / "martial_mask.png",
    ],
    "mechanist": [
        ROOT / "assets/generated/v3/portraits/layer_tests/c/pass1/panels/mechanist/physical_chroma.png",
        ROOT / "assets/generated/v3/portraits/layer_tests/c/pass1/panels/mechanist/physical_alpha_decontaminated.png",
        MODEL_DIR / "mechanist_alpha_matting.png",
        MODEL_DIR / "mechanist_mask.png",
    ],
}

LABELS = ["CHROMA INPUT", "CHROMA SCRIPT", "BIREFNET + MATTING", "BIREFNET MASK"]


def on_paper(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    background = Image.new("RGBA", rgba.size, (247, 240, 225, 255))
    background.alpha_composite(rgba)
    return background.convert("RGB")


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default(size=18)
    for name, paths in TESTS.items():
        images = [Image.open(path) for path in paths]
        panel_w = max(image.width for image in images)
        panel_h = max(image.height for image in images)
        label_h = 44
        board = Image.new("RGB", (panel_w * 4, panel_h + label_h), "#e8dfcf")
        draw = ImageDraw.Draw(board)
        for index, (label, image) in enumerate(zip(LABELS, images)):
            rendered = image.convert("RGB") if index == 0 else on_paper(image)
            x = index * panel_w + (panel_w - rendered.width) // 2
            y = label_h + (panel_h - rendered.height) // 2
            board.paste(rendered, (x, y))
            draw.text((index * panel_w + 12, 13), label, fill="#2e2923", font=font)
            draw.line((index * panel_w, 0, index * panel_w, board.height), fill="#b8aa97", width=2)
        board.save(MODEL_DIR / f"{name}_fullres_review.png", optimize=True)


if __name__ == "__main__":
    main()
