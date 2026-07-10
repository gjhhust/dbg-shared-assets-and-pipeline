#!/usr/bin/env python3
"""Turn a three-candidate static sprite board into aligned 12-frame idle loops."""

from __future__ import annotations

import argparse
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE_NAMES = ("a", "b", "c")


def load_font(size: int):
    for path in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Light.ttc"):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def chroma_to_alpha(image: Image.Image, key=(255, 0, 255), transparent=32.0, opaque=125.0) -> Image.Image:
    arr = np.asarray(image.convert("RGBA"), dtype=np.float32).copy()
    rgb = arr[:, :, :3]
    key_arr = np.asarray(key, dtype=np.float32)
    distance = np.sqrt(np.sum((rgb - key_arr) ** 2, axis=2))
    alpha = np.clip((distance - transparent) / (opaque - transparent), 0.0, 1.0) * 255.0
    arr[:, :, 3] = np.minimum(arr[:, :, 3], alpha)

    # Contract the magenta fringe without changing opaque subject colors.
    edge = alpha < 245
    spill = np.maximum(rgb[:, :, 0] - rgb[:, :, 1], rgb[:, :, 2] - rgb[:, :, 1])
    correction = np.clip(spill * (1.0 - alpha / 255.0), 0, 80)
    arr[:, :, 0][edge] = np.maximum(0, arr[:, :, 0][edge] - correction[edge])
    arr[:, :, 2][edge] = np.maximum(0, arr[:, :, 2][edge] - correction[edge])
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)), "RGBA")


def alpha_components(alpha: Image.Image, threshold: int = 24) -> list[dict]:
    w, h = alpha.size
    px = alpha.load()
    seen = np.zeros((h, w), dtype=np.bool_)
    found = []
    for y in range(h):
        for x in range(w):
            if seen[y, x] or px[x, y] <= threshold:
                continue
            q = deque([(x, y)])
            seen[y, x] = True
            pts = []
            while q:
                cx, cy = q.popleft()
                pts.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny, nx] and px[nx, ny] > threshold:
                        seen[ny, nx] = True
                        q.append((nx, ny))
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            found.append({"points": pts, "area": len(pts), "bbox": (min(xs), min(ys), max(xs) + 1, max(ys) + 1)})
    found.sort(key=lambda x: x["area"], reverse=True)
    return found


def remove_tiny_islands(image: Image.Image) -> tuple[Image.Image, int]:
    comps = alpha_components(image.getchannel("A"))
    if not comps:
        return image, 0
    main_area = comps[0]["area"]
    min_area = max(18, int(main_area * 0.0015))
    arr = np.asarray(image).copy()
    removed = 0
    for comp in comps[1:]:
        if comp["area"] >= min_area:
            continue
        for x, y in comp["points"]:
            arr[y, x, 3] = 0
            removed += 1
    return Image.fromarray(arr, "RGBA"), removed


def crop_candidate(board: Image.Image, index: int) -> Image.Image:
    cell_w = board.width / 3.0
    gutter = int(cell_w * 0.025)
    left = int(round(index * cell_w)) + gutter
    right = int(round((index + 1) * cell_w)) - gutter
    return board.crop((left, 0, right, board.height))


def crop_replacement(board: Image.Image, index: int, count: int = 2) -> Image.Image:
    cell_w = board.width / count
    gutter = int(cell_w * 0.025)
    left = int(round(index * cell_w)) + gutter
    right = int(round((index + 1) * cell_w)) - gutter
    return board.crop((left, 0, right, board.height))


def normalize_sprite(image: Image.Image, canvas=256, max_w=218, max_h=222, baseline=238) -> Image.Image:
    bbox = image.getchannel("A").getbbox()
    if not bbox:
        raise ValueError("candidate contains no visible subject after chroma removal")
    sprite = image.crop(bbox)
    scale = min(max_w / sprite.width, max_h / sprite.height)
    size = (max(1, round(sprite.width * scale)), max(1, round(sprite.height * scale)))
    sprite = sprite.resize(size, Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    x = (canvas - sprite.width) // 2
    y = baseline - sprite.height
    out.alpha_composite(sprite, (x, y))
    return out


def transform_anchored(base: Image.Image, sx: float, sy: float, dx: int, dy: int, baseline=238) -> Image.Image:
    bbox = base.getchannel("A").getbbox()
    if not bbox:
        return base.copy()
    sprite = base.crop(bbox)
    new_size = (max(1, round(sprite.width * sx)), max(1, round(sprite.height * sy)))
    sprite = sprite.resize(new_size, Image.Resampling.LANCZOS)
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    x = (base.width - sprite.width) // 2 + dx
    y = baseline - sprite.height + dy
    out.alpha_composite(sprite, (x, y))
    return out


def pulse_cyan(frame: Image.Image, strength: float) -> Image.Image:
    if strength <= 0:
        return frame
    arr = np.asarray(frame).copy()
    rgb = arr[:, :, :3]
    mask = (rgb[:, :, 1] > rgb[:, :, 0] * 1.12) & (rgb[:, :, 2] > rgb[:, :, 0] * 1.05) & (arr[:, :, 3] > 80)
    lift = int(28 * strength)
    rgb[mask] = np.minimum(255, rgb[mask].astype(np.int16) + np.array([0, lift, lift], dtype=np.int16))
    arr[:, :, :3] = rgb
    return Image.fromarray(arr, "RGBA")


def make_frames(base: Image.Image, motion: str, count: int = 12) -> list[Image.Image]:
    frames = []
    for i in range(count):
        phase = 2.0 * math.pi * i / count
        breath = math.sin(phase)
        lift = 0
        sx = 1.0
        sy = 1.0
        glow = 0.0
        if motion == "grounded_breath":
            sx = 1.0 - 0.004 * breath
            sy = 1.0 + 0.012 * breath
        elif motion == "float_breath":
            sx = 1.0 - 0.003 * breath
            sy = 1.0 + 0.006 * breath
            lift = round(-2.0 * math.sin(phase))
            glow = (1.0 + breath) / 2.0
        elif motion == "machine_pulse":
            sx = 1.0 + 0.004 * breath
            sy = 1.0 - 0.004 * breath
            glow = (1.0 + breath) / 2.0
        elif motion == "coiled_breath":
            sx = 1.0 + 0.009 * breath
            sy = 1.0 - 0.005 * breath
            glow = (1.0 + breath) / 2.0
        elif motion == "soft_bounce":
            # Keep all 12 phase pairs visually unique after GIF quantization.
            # The sine/cosine pair also avoids the old two-frame bobbing feel.
            sy = 1.0 + 0.016 * breath
            sx = 1.0 - 0.008 * breath
            lift = -round(3.0 * (1.0 - math.cos(phase)) / 2.0)
        frame = transform_anchored(base, sx, sy, 0, lift)
        frames.append(pulse_cyan(frame, glow))
    return frames


def centroid_and_area(frame: Image.Image) -> tuple[tuple[float, float], int]:
    alpha = np.asarray(frame.getchannel("A"))
    ys, xs = np.where(alpha > 24)
    if len(xs) == 0:
        return (0.0, 0.0), 0
    return (float(xs.mean()), float(ys.mean())), int(len(xs))


def border_alpha(frame: Image.Image) -> int:
    a = np.asarray(frame.getchannel("A"))
    return int(max(a[0, :].max(), a[-1, :].max(), a[:, 0].max(), a[:, -1].max()))


def verify_frames(frames: list[Image.Image]) -> dict:
    metrics = [centroid_and_area(f) for f in frames]
    jumps = [math.dist(metrics[i][0], metrics[(i + 1) % len(metrics)][0]) for i in range(len(metrics))]
    areas = [m[1] for m in metrics]
    borders = [border_alpha(f) for f in frames]
    area_ratio = max(areas) / min(areas) if areas and min(areas) else float("inf")
    result = {
        "frame_count": len(frames),
        "max_centroid_jump": max(jumps) if jumps else 0,
        "area_ratio": area_ratio,
        "max_border_alpha": max(borders) if borders else 255,
    }
    result["ok"] = (
        result["frame_count"] == 12
        and result["max_centroid_jump"] <= 3.0
        and result["area_ratio"] <= 1.08
        and result["max_border_alpha"] == 0
    )
    return result


def save_gif(frames: list[Image.Image], path: Path, matte=(238, 233, 218, 255)) -> None:
    paletted = []
    for frame in frames:
        bg = Image.new("RGBA", frame.size, matte)
        bg.alpha_composite(frame)
        paletted.append(bg.convert("P", palette=Image.Palette.ADAPTIVE, colors=255))
    path.parent.mkdir(parents=True, exist_ok=True)
    paletted[0].save(path, save_all=True, append_images=paletted[1:], duration=90, loop=0, optimize=False)


def make_review_gif(candidate_frames: list[list[Image.Image]], subject_name: str, path: Path) -> None:
    font = load_font(22)
    frames = []
    for idx in range(12):
        board = Image.new("RGBA", (3 * 286, 320), (238, 233, 218, 255))
        draw = ImageDraw.Draw(board)
        for col, name in enumerate(CANDIDATE_NAMES):
            frame = candidate_frames[col][idx]
            board.alpha_composite(frame, (col * 286 + 15, 12))
            draw.text((col * 286 + 125, 276), name.upper(), fill=(55, 45, 35, 255), font=font)
        draw.text((22, 288), subject_name, fill=(55, 45, 35, 255), font=font)
        frames.append(board)
    save_gif(frames, path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/art/v2/candidate_manifest.json")
    parser.add_argument("--out-root", type=Path, default=ROOT / "assets/generated/v2/sprites/candidates")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    subject = next((s for s in manifest["subjects"] if s["id"] == args.subject), None)
    if not subject:
        raise SystemExit(f"unknown subject: {args.subject}")

    board = Image.open(args.input).convert("RGBA")
    replacement_path = args.input.with_name(f"{args.subject}_replacements.png")
    replacement_board = Image.open(replacement_path).convert("RGBA") if replacement_path.exists() else None
    replacement_mapping = {0: 0, 2: 1} if args.subject == "immortal_cultivator" and replacement_board else {}
    subject_root = args.out_root / args.subject
    all_frames = []
    report = {"subject": args.subject, "source": str(args.input), "candidates": {}}
    for i, name in enumerate(CANDIDATE_NAMES):
        crop = crop_replacement(replacement_board, replacement_mapping[i]) if i in replacement_mapping else crop_candidate(board, i)
        keyed = chroma_to_alpha(crop)
        cleaned, removed = remove_tiny_islands(keyed)
        static = normalize_sprite(cleaned)
        candidate_root = subject_root / name
        frame_root = candidate_root / "idle"
        frame_root.mkdir(parents=True, exist_ok=True)
        static.save(candidate_root / "static.png")
        frames = make_frames(static, subject["motion"])
        all_frames.append(frames)
        for frame_index, frame in enumerate(frames):
            frame.save(frame_root / f"idle_{frame_index:02d}.png")
        save_gif(frames, candidate_root / "idle_preview.gif")
        verification = verify_frames(frames)
        verification["removed_tiny_pixels"] = removed
        if i in replacement_mapping:
            verification["replacement_source"] = str(replacement_path)
        report["candidates"][name] = verification

    subject_root.mkdir(parents=True, exist_ok=True)
    make_review_gif(all_frames, subject["name"], subject_root / "candidates_preview.gif")
    report["ok"] = all(c["ok"] for c in report["candidates"].values())
    (subject_root / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
