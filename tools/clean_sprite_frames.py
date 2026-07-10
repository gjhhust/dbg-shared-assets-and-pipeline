#!/usr/bin/env python3
"""Remove small detached alpha artifacts from generated sprite frames."""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

from PIL import Image


def components(alpha: Image.Image, threshold: int) -> list[dict]:
    w, h = alpha.size
    px = alpha.load()
    seen = [[False] * w for _ in range(h)]
    found: list[dict] = []
    for y in range(h):
        for x in range(w):
            if seen[y][x] or px[x, y] <= threshold:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            pts: list[tuple[int, int]] = []
            while q:
                cx, cy = q.popleft()
                pts.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny] > threshold:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            found.append({"points": pts, "bbox": [min(xs), min(ys), max(xs) + 1, max(ys) + 1], "area": len(pts)})
    found.sort(key=lambda item: item["area"], reverse=True)
    return found


def overlaps_or_near(a: list[int], b: list[int], margin: int) -> bool:
    return not (
        a[2] < b[0] - margin
        or a[0] > b[2] + margin
        or a[3] < b[1] - margin
        or a[1] > b[3] + margin
    )


def clean_frame(path: Path, threshold: int, min_area: int, margin: int) -> int:
    img = Image.open(path).convert("RGBA")
    alpha = img.getchannel("A")
    found = components(alpha, threshold)
    if not found:
        return 0
    main = found[0]
    remove: list[tuple[int, int]] = []
    for comp in found[1:]:
        if comp["area"] >= min_area or overlaps_or_near(comp["bbox"], main["bbox"], margin):
            continue
        remove.extend(comp["points"])
    if not remove:
        return 0
    px = img.load()
    for x, y in remove:
        px[x, y] = (0, 0, 0, 0)
    img.save(path)
    return len(remove)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--threshold", type=int, default=16)
    parser.add_argument("--min-area", type=int, default=80)
    parser.add_argument("--margin", type=int, default=14)
    args = parser.parse_args()

    total = 0
    for path in sorted(args.root.glob("*/idle/*.png")):
        removed = clean_frame(path, args.threshold, args.min_area, args.margin)
        if removed:
            print(f"{path}: removed {removed} px")
        total += removed
    print(f"removed_total={total}")


if __name__ == "__main__":
    main()
