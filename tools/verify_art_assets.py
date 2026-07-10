#!/usr/bin/env python3
"""Verify generated prototype art assets have expected dimensions and alpha where needed."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

CHECKS = {
    "cards_rendered": ("assets/generated/cards/rendered/*.png", None, False),
    "cards_rendered_v2": ("assets/generated/cards/rendered_v2/*.png", None, False),
    "card_layers": ("assets/generated/cards/layers/*/*.png", (512, 768), True),
    "card_layers_v2": ("assets/generated/cards/layers_v2/*/*.png", (512, 768), True),
    "card_art_windows": ("assets/generated/cards/art_windows/*.png", (448, 320), False),
    "key_art": ("assets/generated/characters/key_art/*.png", (512, 768), False),
    "godot_idle_frames": ("godot/assets/characters/*/idle/*.png", (192, 192), True),
    "godot_idle_frames_v2": ("godot/assets/characters_v2/*/idle/*.png", (192, 192), True),
}


def has_transparency(img: Image.Image) -> bool:
    return img.mode == "RGBA" and img.getchannel("A").getextrema()[0] < 255


def main() -> None:
    report = {}
    ok = True
    for group, (pattern, expected_size, expect_alpha) in CHECKS.items():
        files = sorted(ROOT.glob(pattern))
        items = []
        if not files:
            ok = False
        for path in files:
            img = Image.open(path)
            item_ok = True
            if expected_size and img.size != expected_size:
                item_ok = False
            if expect_alpha and not has_transparency(img.convert("RGBA")):
                item_ok = False
            ok = ok and item_ok
            items.append(
                {
                    "path": str(path.relative_to(ROOT)),
                    "size": img.size,
                    "mode": img.mode,
                    "has_transparency": has_transparency(img.convert("RGBA")),
                    "ok": item_ok,
                }
            )
        report[group] = {"count": len(files), "items": items}

    target = ROOT / "assets/generated/_metadata/verify_art_assets.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": ok, "report": str(target.relative_to(ROOT))}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
