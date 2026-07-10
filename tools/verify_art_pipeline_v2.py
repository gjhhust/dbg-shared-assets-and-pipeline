#!/usr/bin/env python3
"""Final reproducible integrity and count verification for the v2 art pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/generated/v2"


def check_image(path: Path) -> tuple[bool, str | None]:
    try:
        with Image.open(path) as image:
            image.verify()
        return True, None
    except Exception as error:  # Pillow exposes several format-specific errors.
        return False, f"{type(error).__name__}: {error}"


def main() -> None:
    manifest = json.loads((ROOT / "data/art/v2/candidate_manifest.json").read_text(encoding="utf-8"))
    heroes = [item for item in manifest["subjects"] if item["kind"] == "hero"]
    subjects = manifest["subjects"]
    result = {
        "expected": {
            "portrait_candidates": len(heroes) * 3,
            "sprite_candidates": len(subjects) * 3,
            "sprite_frames": len(subjects) * 3 * 12,
            "card_systems": 3,
            "cards_per_system": 12,
        },
        "actual": {},
        "failures": [],
    }

    portrait_reports = []
    for hero in heroes:
        for candidate in ("a", "b", "c"):
            path = ASSETS / "portraits/candidates" / hero["id"] / candidate / "verification.json"
            report = json.loads(path.read_text(encoding="utf-8"))
            portrait_reports.append(report)
            if not report["ok"]:
                result["failures"].append(f"portrait QA failed: {hero['id']}/{candidate}")
    result["actual"]["portrait_candidates"] = len(portrait_reports)

    sprite_candidates = 0
    sprite_frames = 0
    for subject in subjects:
        report_path = ASSETS / "sprites/candidates" / subject["id"] / "verification.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if not report["ok"]:
            result["failures"].append(f"sprite QA failed: {subject['id']}")
        for candidate in ("a", "b", "c"):
            sprite_candidates += 1
            frame_dir = ASSETS / "sprites/candidates" / subject["id"] / candidate / "idle"
            frames = sorted(frame_dir.glob("idle_*.png"))
            sprite_frames += len(frames)
            if len(frames) != 12:
                result["failures"].append(f"sprite frame count: {subject['id']}/{candidate}={len(frames)}")
            with Image.open(ASSETS / "sprites/candidates" / subject["id"] / candidate / "idle_preview.gif") as gif:
                if getattr(gif, "n_frames", 1) != 12:
                    result["failures"].append(f"sprite GIF frame count: {subject['id']}/{candidate}")
    result["actual"]["sprite_candidates"] = sprite_candidates
    result["actual"]["sprite_frames"] = sprite_frames

    cards = 0
    for system in ("a", "b", "c"):
        report = json.loads((ASSETS / "cards/art" / system / "qa_report.json").read_text(encoding="utf-8"))
        if not report["ok"]:
            result["failures"].append(f"card art QA failed: {system}")
        system_cards = list((ASSETS / "cards/systems" / system / "cards").glob("*.png"))
        cards += len(system_cards)
        if len(system_cards) != 12:
            result["failures"].append(f"card count: {system}={len(system_cards)}")
    result["actual"]["card_systems"] = 3
    result["actual"]["cards_total"] = cards

    image_files = sorted([path for path in ASSETS.rglob("*") if path.suffix.lower() in {".png", ".gif"}])
    for path in image_files:
        ok, error = check_image(path)
        if not ok:
            result["failures"].append(f"corrupt image: {path.relative_to(ROOT)}: {error}")
    result["actual"]["images_verified"] = len(image_files)

    for review_gif in ("heroes_idle_selection.gif", "monsters_idle_selection.gif"):
        with Image.open(ASSETS / "review" / review_gif) as gif:
            if getattr(gif, "n_frames", 1) != 12:
                result["failures"].append(f"review GIF frame count: {review_gif}")

    expected = result["expected"]
    if result["actual"]["portrait_candidates"] != expected["portrait_candidates"]:
        result["failures"].append("portrait candidate total mismatch")
    if result["actual"]["sprite_candidates"] != expected["sprite_candidates"]:
        result["failures"].append("sprite candidate total mismatch")
    if result["actual"]["sprite_frames"] != expected["sprite_frames"]:
        result["failures"].append("sprite frame total mismatch")
    if cards != expected["card_systems"] * expected["cards_per_system"]:
        result["failures"].append("card total mismatch")

    result["ok"] = not result["failures"]
    output = ASSETS / "review/final_pipeline_verification.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
