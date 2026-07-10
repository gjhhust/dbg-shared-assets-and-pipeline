#!/usr/bin/env python3
"""Build a compact manifest for generated art assets."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET_ROOTS = [
    ROOT / "assets" / "generated",
    ROOT / "godot" / "assets" / "characters_v2",
]


CLASS_NAMES = {"martial_artist", "immortal_cultivator", "mechanist", "nielong"}
RARITIES = {"rainbow", "gold", "blue", "white"}


def classify(path: Path) -> dict:
    rel = path.relative_to(ROOT)
    parts = rel.parts
    meta = {
        "path": str(rel),
        "bytes": path.stat().st_size,
        "asset_type": "unknown",
        "class": None,
        "rarity": None,
        "version": None,
        "review_status": "待人工验收",
    }
    text = str(rel)
    for cls in CLASS_NAMES:
        if cls in parts or cls in path.stem:
            meta["class"] = cls
            break
    for rarity in RARITIES:
        if rarity in path.stem or rarity in parts:
            meta["rarity"] = rarity
            break
    if "rendered_v2" in parts:
        meta["asset_type"] = "assembled_card"
        meta["version"] = "v2"
    elif "layers_v2" in parts:
        meta["asset_type"] = "card_layer"
        meta["version"] = "v2"
    elif "art_windows" in parts:
        meta["asset_type"] = "card_art_window"
    elif "key_art" in parts:
        meta["asset_type"] = "character_key_art"
    elif "spritesheet_rows_v2" in parts:
        meta["asset_type"] = "sprite_sheet_or_gif"
        meta["version"] = "v2"
    elif "characters_v2" in parts:
        meta["asset_type"] = "godot_idle_frame"
        meta["version"] = "v2"
    elif "full_card_preview" in parts:
        meta["asset_type"] = "style_exploration"
    elif "style_exploration" in text:
        meta["asset_type"] = "style_exploration"
    return meta


def main() -> None:
    entries = []
    for root in ASSET_ROOTS:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if path.is_file() and path.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg", ".gif"}:
                entries.append(classify(path))

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "asset_roots": [str(p.relative_to(ROOT)) for p in ASSET_ROOTS if p.exists()],
        "entries": entries,
    }
    target = ROOT / "assets" / "generated" / "_metadata" / "art_manifest.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {target} with {len(entries)} image assets")


if __name__ == "__main__":
    main()
