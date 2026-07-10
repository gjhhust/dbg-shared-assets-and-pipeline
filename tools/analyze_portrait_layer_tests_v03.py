#!/usr/bin/env python3
"""Split, key, reconstruct, and inspect the v0.3 portrait layer triptychs."""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageStat


ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = ROOT / "assets/generated/v3/portraits/layer_tests"
REPORT_PATH = ROOT / "data/art/v3/portrait_layer_tests_v03.json"

PROFESSIONS = {
    "martial_artist": (0, 255, 60),
    "immortal_cultivator": (255, 0, 212),
    "mechanist": (255, 0, 212),
    "nielong": (255, 23, 68),
}


def distance_from_key(image: Image.Image, key: tuple[int, int, int]) -> Image.Image:
    rgb = image.convert("RGB")
    channels = rgb.split()
    squared = None
    for channel, value in zip(channels, key):
        delta = ImageChops.subtract(channel, Image.new("L", rgb.size, value), scale=1.0, offset=128)
        # Convert the signed-offset delta back to an approximate absolute distance.
        delta = delta.point(lambda pixel: abs(pixel - 128))
        term = delta.point(lambda pixel: min(255, pixel * pixel // 255))
        squared = term if squared is None else ImageChops.add(squared, term, scale=1.0)
    return squared.point(lambda pixel: min(255, int(math.sqrt(pixel / 255.0) * 255)))


def sample_actual_key(image: Image.Image) -> tuple[int, int, int]:
    rgb = image.convert("RGB")
    samples: list[tuple[int, int, int]] = []
    size = 18
    inset = 12
    boxes = [
        (inset, inset, inset + size, inset + size),
        (rgb.width - inset - size, inset, rgb.width - inset, inset + size),
        (inset, rgb.height - inset - size, inset + size, rgb.height - inset),
        (
            rgb.width - inset - size,
            rgb.height - inset - size,
            rgb.width - inset,
            rgb.height - inset,
        ),
    ]
    for box in boxes:
        samples.extend(rgb.crop(box).getdata())
    return tuple(int(statistics.median(channel)) for channel in zip(*samples))


def remove_key(image: Image.Image, key: tuple[int, int, int]) -> Image.Image:
    rgb = image.convert("RGB")
    pixels = rgb.load()
    out = Image.new("RGBA", rgb.size)
    target = out.load()
    transparent, opaque = 12.0, 84.0
    for y in range(rgb.height):
        for x in range(rgb.width):
            r, g, b = pixels[x, y]
            distance = math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
            alpha = int(max(0.0, min(1.0, (distance - transparent) / (opaque - transparent))) * 255)
            target[x, y] = (r, g, b, alpha)
    return out


def key_like(rgb: tuple[int, int, int], key: tuple[int, int, int]) -> bool:
    spill = [index for index, value in enumerate(key) if value >= max(key) - 20]
    other = [index for index in range(3) if index not in spill]
    if not spill or not other:
        return False
    spill_strength = min(rgb[index] for index in spill)
    other_strength = max(rgb[index] for index in other)
    return spill_strength - other_strength >= 14


def decontaminate_edge(image: Image.Image, key: tuple[int, int, int], radius: int = 6) -> Image.Image:
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    foreground = alpha.point(lambda value: 255 if value > 8 else 0)
    eroded = foreground.filter(ImageFilter.MinFilter(7))
    edge = ImageChops.subtract(foreground, eroded)
    source = rgba.load()
    edge_pixels = edge.load()
    out = rgba.copy()
    target = out.load()

    for y in range(rgba.height):
        for x in range(rgba.width):
            if edge_pixels[x, y] == 0:
                continue
            red, green, blue, opacity = source[x, y]
            if opacity == 0 or (opacity >= 245 and not key_like((red, green, blue), key)):
                continue
            replacement = None
            for distance in range(1, radius + 1):
                for yy in range(max(0, y - distance), min(rgba.height, y + distance + 1)):
                    for xx in range(max(0, x - distance), min(rgba.width, x + distance + 1)):
                        rr, gg, bb, aa = source[xx, yy]
                        if aa >= 250 and not key_like((rr, gg, bb), key):
                            replacement = (rr, gg, bb)
                            break
                    if replacement:
                        break
                if replacement:
                    break
            if replacement:
                target[x, y] = (*replacement, opacity)
    return out


def chroma_metrics(image: Image.Image, key: tuple[int, int, int]) -> dict[str, float | int]:
    rgb = image.convert("RGB")
    sample = rgb.copy()
    sample.thumbnail((384, 384), Image.Resampling.LANCZOS)
    pixels = list(sample.getdata())
    distances = [
        math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
        for r, g, b in pixels
    ]
    key_pixels = [distance for distance in distances if distance <= 24]
    corner_points = [
        sample.getpixel((2, 2)),
        sample.getpixel((sample.width - 3, 2)),
        sample.getpixel((2, sample.height - 3)),
        sample.getpixel((sample.width - 3, sample.height - 3)),
    ]
    corner_delta = sum(
        math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
        for r, g, b in corner_points
    ) / len(corner_points)
    return {
        "key_pixel_fraction": round(len(key_pixels) / len(pixels), 4),
        "key_pixel_mean_delta": round(sum(key_pixels) / max(1, len(key_pixels)), 3),
        "corner_mean_delta": round(corner_delta, 3),
    }


def alpha_metrics(image: Image.Image) -> dict[str, float | int]:
    alpha = image.getchannel("A")
    histogram = alpha.histogram()
    total = image.width * image.height
    corners = [
        alpha.getpixel((0, 0)),
        alpha.getpixel((alpha.width - 1, 0)),
        alpha.getpixel((0, alpha.height - 1)),
        alpha.getpixel((alpha.width - 1, alpha.height - 1)),
    ]
    return {
        "transparent_fraction": round(histogram[0] / total, 4),
        "opaque_fraction": round(histogram[255] / total, 4),
        "partial_alpha_fraction": round(sum(histogram[1:255]) / total, 4),
        "corner_alpha_max": max(corners),
    }


def mean_abs_difference(left: Image.Image, right: Image.Image) -> float:
    difference = ImageChops.difference(left.convert("RGB"), right.convert("RGB"))
    return round(sum(ImageStat.Stat(difference).mean) / 3.0, 3)


def split_triptych(image: Image.Image) -> tuple[Image.Image, Image.Image, Image.Image]:
    # Generated strips use separators and sometimes a thin outer stroke. Trim them
    # mechanically before keying so they are not mistaken for chroma contamination.
    one_third = image.width // 3
    ranges = [(0, one_third), (one_third + 1, one_third * 2), (one_third * 2 + 1, image.width)]
    panel_width = min(end - start for start, end in ranges) - 4
    return tuple(
        image.crop((start + 2, 2, start + 2 + panel_width, image.height - 2))
        for start, _ in ranges
    )


def main() -> None:
    report: dict[str, object] = {
        "status": "concept_layer_separation_test",
        "note": "Clean chroma extraction does not imply pixel-perfect AI layer registration.",
        "directions": {},
    }
    for direction in ("a", "c"):
        direction_report: dict[str, object] = {}
        for pass_name in ("pass1", "pass2"):
            pass_report: dict[str, object] = {}
            for profession, key in PROFESSIONS.items():
                source = TEST_ROOT / direction / pass_name / f"{profession}_triptych.png"
                image = Image.open(source).convert("RGB")
                combined, physical_chroma, aura_chroma = split_triptych(image)
                panel_dir = source.parent / "panels" / profession
                panel_dir.mkdir(parents=True, exist_ok=True)
                combined.save(panel_dir / "combined.png", optimize=True)
                physical_chroma.save(panel_dir / "physical_chroma.png", optimize=True)
                aura_chroma.save(panel_dir / "aura_chroma.png", optimize=True)

                physical_actual_key = sample_actual_key(physical_chroma)
                aura_actual_key = sample_actual_key(aura_chroma)
                physical = remove_key(physical_chroma, physical_actual_key)
                aura = remove_key(aura_chroma, aura_actual_key)
                physical.save(panel_dir / "physical_alpha.png", optimize=True)
                aura.save(panel_dir / "aura_alpha.png", optimize=True)
                physical_decontaminated = decontaminate_edge(physical, physical_actual_key)
                aura_decontaminated = decontaminate_edge(aura, aura_actual_key)
                physical_decontaminated.save(
                    panel_dir / "physical_alpha_decontaminated.png", optimize=True
                )
                aura_decontaminated.save(
                    panel_dir / "aura_alpha_decontaminated.png", optimize=True
                )

                reconstruction = Image.new("RGBA", combined.size, (247, 240, 225, 255))
                reconstruction.alpha_composite(aura_decontaminated)
                reconstruction.alpha_composite(physical_decontaminated)
                reconstruction_rgb = reconstruction.convert("RGB")
                reconstruction_rgb.save(panel_dir / "script_reconstruction.png", optimize=True)

                physical_chroma_report = chroma_metrics(physical_chroma, physical_actual_key)
                aura_chroma_report = chroma_metrics(aura_chroma, aura_actual_key)
                physical_chroma_report["sampled_key_rgb"] = list(physical_actual_key)
                aura_chroma_report["sampled_key_rgb"] = list(aura_actual_key)
                physical_chroma_report["requested_key_delta"] = round(
                    math.sqrt(sum((a - b) ** 2 for a, b in zip(physical_actual_key, key))), 3
                )
                aura_chroma_report["requested_key_delta"] = round(
                    math.sqrt(sum((a - b) ** 2 for a, b in zip(aura_actual_key, key))), 3
                )
                physical_alpha_report = alpha_metrics(physical)
                aura_alpha_report = alpha_metrics(aura)
                reconstruction_difference = mean_abs_difference(combined, reconstruction_rgb)
                pass_report[profession] = {
                    "source": str(source.relative_to(ROOT)),
                    "source_size": [image.width, image.height],
                    "panel_size": [combined.width, combined.height],
                    "key_rgb": list(key),
                    "physical_chroma": physical_chroma_report,
                    "aura_chroma": aura_chroma_report,
                    "physical_alpha": physical_alpha_report,
                    "aura_alpha": aura_alpha_report,
                    "reconstruction_mean_abs_difference": reconstruction_difference,
                    "pixel_registration_pass": reconstruction_difference <= 10,
                    "chroma_technical_pass": (
                        physical_chroma_report["corner_mean_delta"] <= 10
                        and aura_chroma_report["corner_mean_delta"] <= 10
                        and physical_chroma_report["key_pixel_fraction"] >= 0.2
                        and aura_chroma_report["key_pixel_fraction"] >= 0.2
                        and physical_alpha_report["partial_alpha_fraction"] <= 0.08
                        and aura_alpha_report["partial_alpha_fraction"] <= 0.08
                    ),
                }
            direction_report[pass_name] = pass_report
        report["directions"][direction] = direction_report

    entries = [
        item
        for direction in report["directions"].values()
        for pass_data in direction.values()
        for item in pass_data.values()
    ]
    report["summary"] = {
        "triptych_count": len(entries),
        "chroma_technical_pass_count": sum(item["chroma_technical_pass"] for item in entries),
        "pixel_registration_pass_count": sum(item["pixel_registration_pass"] for item in entries),
        "reconstruction_difference_min": min(
            item["reconstruction_mean_abs_difference"] for item in entries
        ),
        "reconstruction_difference_max": max(
            item["reconstruction_mean_abs_difference"] for item in entries
        ),
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
