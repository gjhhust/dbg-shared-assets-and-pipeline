#!/usr/bin/env python3
"""Split the 4x6 battle sprite exploration sheet into per-class idle frames."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

DEFAULT_CLASSES = ["martial_artist", "immortal_cultivator", "mechanist", "nielong"]


def chroma_to_alpha(img: Image.Image, tolerance: int = 46) -> Image.Image:
    rgba = img.convert("RGBA")
    px = rgba.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            r, g, b, a = px[x, y]
            # The generated sheet may not be perfect #00ff00, so use green dominance.
            if g > 120 and g > r * 1.35 and g > b * 1.35:
                px[x, y] = (r, g, b, 0)
            elif max(abs(r), abs(g - 255), abs(b)) < tolerance:
                px[x, y] = (r, g, b, 0)
    return rgba


def alpha_crop(img: Image.Image, pad: int = 8) -> Image.Image:
    bbox = img.getchannel("A").getbbox()
    if not bbox:
        return img
    l, t, r, b = bbox
    l = max(0, l - pad)
    t = max(0, t - pad)
    r = min(img.width, r + pad)
    b = min(img.height, b + pad)
    return img.crop((l, t, r, b))


def fit_canvas(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    img.thumbnail(size, Image.Resampling.LANCZOS)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.alpha_composite(img, ((size[0] - img.width) // 2, size[1] - img.height))
    return out


def fit_fixed_cell(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resize a whole cell into the target canvas without per-frame recentering.

    Per-frame alpha cropping makes sprite identity look cleaner frame-by-frame,
    but it destroys animation anchors because a moving sleeve/effect changes the
    alpha bbox. Keeping the whole generated cell preserves the model's original
    slot center and baseline.
    """
    rgba = img.convert("RGBA")
    rgba.thumbnail(size, Image.Resampling.LANCZOS)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.alpha_composite(rgba, ((size[0] - rgba.width) // 2, (size[1] - rgba.height) // 2))
    return out


def make_gif(frames: list[Path], out: Path) -> None:
    imgs = [Image.open(p).convert("RGBA") for p in frames]
    bg_imgs = []
    for img in imgs:
        bg = Image.new("RGBA", img.size, (232, 226, 210, 255))
        bg.alpha_composite(img)
        bg_imgs.append(bg.convert("P", palette=Image.Palette.ADAPTIVE))
    out.parent.mkdir(parents=True, exist_ok=True)
    bg_imgs[0].save(out, save_all=True, append_images=bg_imgs[1:], duration=120, loop=0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--rows", type=int, default=4)
    parser.add_argument("--cols", type=int, default=6)
    parser.add_argument("--frame-size", default="192x192")
    parser.add_argument("--crop-mode", choices=["fixed-cell", "alpha-crop"], default="fixed-cell")
    parser.add_argument("--class-names", help="Comma-separated row class names. Defaults to the four standard classes.")
    args = parser.parse_args()

    fw, fh = (int(v) for v in args.frame_size.lower().split("x", 1))
    src = Image.open(args.input).convert("RGB")
    cell_w = src.width // args.cols
    cell_h = src.height // args.rows
    args.out_dir.mkdir(parents=True, exist_ok=True)
    classes = [c.strip() for c in args.class_names.split(",")] if args.class_names else DEFAULT_CLASSES
    if len(classes) < args.rows:
        raise SystemExit(f"not enough class names for {args.rows} rows: {classes}")

    for row, cls in enumerate(classes[: args.rows]):
        class_dir = args.out_dir / cls / "idle"
        class_dir.mkdir(parents=True, exist_ok=True)
        paths: list[Path] = []
        for col in range(args.cols):
            crop = src.crop((col * cell_w, row * cell_h, (col + 1) * cell_w, (row + 1) * cell_h))
            crop = chroma_to_alpha(crop)
            if args.crop_mode == "alpha-crop":
                crop = fit_canvas(alpha_crop(crop, pad=8), (fw, fh))
            else:
                crop = fit_fixed_cell(crop, (fw, fh))
            out = class_dir / f"idle_{col:02d}.png"
            crop.save(out)
            paths.append(out)
            print(out)
        make_gif(paths, args.out_dir / cls / f"{cls}_idle.gif")


if __name__ == "__main__":
    main()
