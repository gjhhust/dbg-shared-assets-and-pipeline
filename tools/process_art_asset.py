#!/usr/bin/env python3
"""Process generated chroma-key game art into Godot-friendly PNG assets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image


def parse_color(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError("key color must be RRGGBB")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def remove_key(img: Image.Image, key: tuple[int, int, int], tolerance: int) -> Image.Image:
    rgba = img.convert("RGBA")
    pixels = rgba.load()
    width, height = rgba.size

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            dist = max(abs(r - key[0]), abs(g - key[1]), abs(b - key[2]))
            if dist <= tolerance:
                pixels[x, y] = (r, g, b, 0)
            elif g > r * 1.25 and g > b * 1.25:
                # Soft despill for green edges without trying to solve hair/smoke.
                pixels[x, y] = (r, min(g, max(r, b)), b, a)
    return rgba


def alpha_bbox(img: Image.Image) -> tuple[int, int, int, int] | None:
    return img.getchannel("A").getbbox()


def crop_and_pad(img: Image.Image, padding: int) -> Image.Image:
    bbox = alpha_bbox(img)
    if bbox is None:
        return img
    left, top, right, bottom = bbox
    left = max(0, left - padding)
    top = max(0, top - padding)
    right = min(img.width, right + padding)
    bottom = min(img.height, bottom + padding)
    return img.crop((left, top, right, bottom))


def resize_to_height(img: Image.Image, target_height: int | None) -> Image.Image:
    if not target_height or img.height == target_height:
        return img
    width = max(1, round(img.width * (target_height / img.height)))
    return img.resize((width, target_height), Image.Resampling.LANCZOS)


def canvas_fit(img: Image.Image, canvas: tuple[int, int] | None) -> Image.Image:
    if not canvas:
        return img
    canvas_w, canvas_h = canvas
    scale = min(canvas_w / img.width, canvas_h / img.height, 1.0)
    fitted = img
    if scale < 1.0:
        fitted = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    out.alpha_composite(fitted, ((canvas_w - fitted.width) // 2, (canvas_h - fitted.height) // 2))
    return out


def transparent_corners(img: Image.Image) -> bool:
    rgba = img.convert("RGBA")
    corners = [(0, 0), (rgba.width - 1, 0), (0, rgba.height - 1), (rgba.width - 1, rgba.height - 1)]
    return all(rgba.getpixel(p)[3] == 0 for p in corners)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--key", default="#00ff00")
    parser.add_argument("--tolerance", type=int, default=36)
    parser.add_argument("--padding", type=int, default=24)
    parser.add_argument("--height", type=int)
    parser.add_argument("--canvas", help="Optional WIDTHxHEIGHT transparent canvas.")
    parser.add_argument("--metadata", type=Path)
    args = parser.parse_args()

    img = Image.open(args.input)
    processed = remove_key(img, parse_color(args.key), args.tolerance)
    processed = crop_and_pad(processed, args.padding)
    processed = resize_to_height(processed, args.height)

    canvas: tuple[int, int] | None = None
    if args.canvas:
        w, h = args.canvas.lower().split("x", 1)
        canvas = (int(w), int(h))
        processed = canvas_fit(processed, canvas)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    processed.save(args.output)

    report: dict[str, Any] = {
        "input": str(args.input),
        "output": str(args.output),
        "source_size": img.size,
        "output_size": processed.size,
        "has_alpha": processed.mode == "RGBA",
        "transparent_corners": transparent_corners(processed),
        "alpha_bbox": alpha_bbox(processed),
    }
    if args.metadata:
        args.metadata.parent.mkdir(parents=True, exist_ok=True)
        args.metadata.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
