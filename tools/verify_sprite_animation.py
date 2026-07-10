#!/usr/bin/env python3
"""Measure sprite idle-frame stability for rough animation QA."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image


def alpha_components(alpha: Image.Image, threshold: int = 16) -> list[dict]:
    """Return connected alpha islands so tiny detached artifacts can be flagged."""
    w, h = alpha.size
    px = alpha.load()
    seen = [[False] * w for _ in range(h)]
    components: list[dict] = []
    for y in range(h):
        for x in range(w):
            if seen[y][x] or px[x, y] <= threshold:
                continue
            stack = [(x, y)]
            seen[y][x] = True
            area = 0
            l = r = x
            t = b = y
            while stack:
                cx, cy = stack.pop()
                area += 1
                l = min(l, cx)
                r = max(r, cx)
                t = min(t, cy)
                b = max(b, cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny] > threshold:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            components.append({"bbox": [l, t, r + 1, b + 1], "area": area})
    components.sort(key=lambda item: item["area"], reverse=True)
    return components


def overlaps_or_near(a: list[int], b: list[int], margin: int) -> bool:
    return not (
        a[2] < b[0] - margin
        or a[0] > b[2] + margin
        or a[3] < b[1] - margin
        or a[1] > b[3] + margin
    )


def frame_metrics(path: Path) -> dict:
    img = Image.open(path).convert("RGBA")
    alpha = img.getchannel("A")
    bbox = alpha.getbbox()
    if not bbox:
        return {"path": str(path), "empty": True}
    components = alpha_components(alpha)
    main = components[0] if components else {"area": 0, "bbox": [0, 0, 0, 0]}
    stray_components = [
        c
        for c in components[1:]
        if c["area"] < max(80, main["area"] * 0.02)
        and not overlaps_or_near(c["bbox"], main["bbox"], margin=16)
    ]
    l, t, r, b = bbox
    pixels = alpha.load()
    total = 0
    sx = 0
    sy = 0
    for y in range(img.height):
        for x in range(img.width):
            if pixels[x, y] > 16:
                total += 1
                sx += x
                sy += y
    return {
        "path": str(path),
        "bbox": [l, t, r, b],
        "bbox_center": [(l + r) / 2, (t + b) / 2],
        "centroid": [sx / total, sy / total] if total else [0, 0],
        "bbox_size": [r - l, b - t],
        "alpha_pixels": total,
        "component_count": len(components),
        "stray_component_count": len(stray_components),
        "stray_components": stray_components[:8],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--max-centroid-jump", type=float, default=20.0)
    parser.add_argument("--max-area-ratio", type=float, default=2.4)
    parser.add_argument("--max-stray-components", type=int, default=0)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    report: dict[str, dict] = {}
    ok = True
    for class_dir in sorted(p for p in args.root.iterdir() if p.is_dir()):
        frames = sorted((class_dir / "idle").glob("*.png"))
        metrics = [frame_metrics(p) for p in frames]
        centroids = [m["centroid"] for m in metrics if not m.get("empty")]
        areas = [m["alpha_pixels"] for m in metrics if not m.get("empty")]
        jumps = [
            math.dist(centroids[i], centroids[i - 1])
            for i in range(1, len(centroids))
        ]
        area_ratio = (max(areas) / min(areas)) if areas and min(areas) else float("inf")
        max_strays = max((m.get("stray_component_count", 0) for m in metrics), default=0)
        class_ok = (
            len(frames) == 6
            and (max(jumps) if jumps else 0) <= args.max_centroid_jump
            and area_ratio <= args.max_area_ratio
            and max_strays <= args.max_stray_components
        )
        ok = ok and class_ok
        report[class_dir.name] = {
            "ok": class_ok,
            "frame_count": len(frames),
            "max_centroid_jump": max(jumps) if jumps else 0,
            "area_ratio": area_ratio,
            "max_stray_components": max_strays,
            "frames": metrics,
        }

    result = {"ok": ok, "classes": report}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
