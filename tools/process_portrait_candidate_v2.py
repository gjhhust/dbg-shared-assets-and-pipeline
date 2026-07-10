#!/usr/bin/env python3
"""Extract, normalize, and QA a single full-body portrait candidate."""

from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parents[1]


def edge_background_color(rgb: np.ndarray, strip: int = 12) -> np.ndarray:
    samples = np.concatenate(
        [
            rgb[:strip].reshape(-1, 3),
            rgb[-strip:].reshape(-1, 3),
            rgb[:, :strip].reshape(-1, 3),
            rgb[:, -strip:].reshape(-1, 3),
        ],
        axis=0,
    )
    return np.median(samples, axis=0)


def connected_background(candidate: np.ndarray) -> np.ndarray:
    h, w = candidate.shape
    seen = np.zeros((h, w), dtype=np.bool_)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if candidate[0, x]:
            seen[0, x] = True
            q.append((x, 0))
        if candidate[h - 1, x] and not seen[h - 1, x]:
            seen[h - 1, x] = True
            q.append((x, h - 1))
    for y in range(h):
        if candidate[y, 0] and not seen[y, 0]:
            seen[y, 0] = True
            q.append((0, y))
        if candidate[y, w - 1] and not seen[y, w - 1]:
            seen[y, w - 1] = True
            q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and candidate[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((nx, ny))
    return seen


def extract(image: Image.Image) -> tuple[Image.Image, dict]:
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    bg = edge_background_color(rgb)
    distance = np.sqrt(np.sum((rgb - bg) ** 2, axis=2))
    connected = connected_background(distance < 78.0)
    alpha = np.where(connected, 0, 255).astype(np.uint8)
    alpha_image = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.65))
    rgba = image.convert("RGBA")
    rgba.putalpha(alpha_image)
    edge_samples = np.concatenate(
        [rgb[:12].reshape(-1, 3), rgb[-12:].reshape(-1, 3), rgb[:, :12].reshape(-1, 3), rgb[:, -12:].reshape(-1, 3)],
        axis=0,
    )
    return rgba, {
        "estimated_background_rgb": [round(float(v), 1) for v in bg],
        "edge_background_std": round(float(edge_samples.std(axis=0).mean()), 3),
    }


def alpha_components(alpha: np.ndarray) -> list[int]:
    mask = alpha > 24
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=np.bool_)
    areas = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            seen[y, x] = True
            q = deque([(x, y)])
            area = 0
            while q:
                cx, cy = q.popleft()
                area += 1
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((nx, ny))
            areas.append(area)
    return sorted(areas, reverse=True)


def normalize(image: Image.Image, canvas=(1024, 1280), padding=54) -> Image.Image:
    bbox = image.getchannel("A").getbbox()
    if not bbox:
        raise ValueError("no subject found after background extraction")
    subject = image.crop(bbox)
    scale = min((canvas[0] - 2 * padding) / subject.width, (canvas[1] - 2 * padding) / subject.height)
    subject = subject.resize((round(subject.width * scale), round(subject.height * scale)), Image.Resampling.LANCZOS)
    output = Image.new("RGBA", canvas, (0, 0, 0, 0))
    x = (canvas[0] - subject.width) // 2
    y = canvas[1] - padding - subject.height
    output.alpha_composite(subject, (x, y))
    return output


def verify(image: Image.Image, source_info: dict) -> dict:
    alpha = np.asarray(image.getchannel("A"))
    areas = alpha_components(alpha)
    total = int((alpha > 24).sum())
    border = max(alpha[0].max(), alpha[-1].max(), alpha[:, 0].max(), alpha[:, -1].max())
    tiny = sum(1 for area in areas[1:] if area < max(30, total * 0.001))
    detached_share = (sum(areas[1:]) / total) if areas and total else 1.0
    report = {
        **source_info,
        "visible_fraction": round(total / alpha.size, 4),
        "component_count": len(areas),
        "tiny_component_count": tiny,
        "detached_component_share": round(detached_share, 4),
        "largest_component_share": round(areas[0] / total, 4) if areas and total else 0,
        "max_border_alpha": int(border),
    }
    report["ok"] = bool(
        source_info["edge_background_std"] <= 20
        and 0.12 <= report["visible_fraction"] <= 0.78
        and report["largest_component_share"] >= 0.88
        and (report["tiny_component_count"] <= 3 or report["detached_component_share"] <= 0.005)
        and report["max_border_alpha"] == 0
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--candidate", required=True, choices=("a", "b", "c"))
    parser.add_argument("--out-root", type=Path, default=ROOT / "assets/generated/v2/portraits/candidates")
    args = parser.parse_args()
    source = Image.open(args.input).convert("RGB")
    extracted, source_info = extract(source)
    normalized = normalize(extracted)
    report = verify(normalized, source_info)
    output_root = args.out_root / args.subject / args.candidate
    output_root.mkdir(parents=True, exist_ok=True)
    normalized.save(output_root / "portrait.png")
    report.update({"subject": args.subject, "candidate": args.candidate, "source": str(args.input)})
    (output_root / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
