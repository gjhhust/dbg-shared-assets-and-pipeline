# Godot Art Import v1

This is a minimal Godot 4 import path for the current AI prototype assets.

## Project

Open this folder in Godot 4:

```text
godot/
```

Main scene:

```text
godot/scenes/battle_idle_preview.tscn
```

The scene creates four `AnimatedSprite2D` nodes in code and loads idle frames from:

```text
godot/assets/characters_v2/<class>/idle/idle_00.png
```

## Current Limitation

`godot --version` is not available in the current shell PATH, so this run could not launch Godot headlessly. The files are still valid project/scene/script files for Godot 4.x.

For command-line rendering later, add Godot to PATH or run the app directly and open the `godot/` folder.

## Sprite Split Command

The current accepted rough path uses one generated row per class, then fixed-cell splitting. This avoids per-frame recentering drift.

```bash
python3 tools/split_sprite_sheet.py \
  --input assets/generated/characters/spritesheet_rows_v2/martial_artist_idle_row_v2.png \
  --out-dir godot/assets/characters_v2 \
  --rows 1 --cols 6 --frame-size 192x192 \
  --crop-mode fixed-cell \
  --class-names martial_artist
```

Run once per class row. This produces:

- 24 transparent PNG idle frames
- 4 GIF previews, one per class

## Preview GIFs

```text
assets/generated/characters/spritesheet_rows_v2/four_classes_idle_preview_v2.gif
godot/assets/characters_v2/martial_artist/martial_artist_idle.gif
godot/assets/characters_v2/immortal_cultivator/immortal_cultivator_idle.gif
godot/assets/characters_v2/mechanist/mechanist_idle.gif
godot/assets/characters_v2/nielong/nielong_idle.gif
```

## Quantitative QA

```bash
python3 tools/verify_sprite_animation.py \
  --root godot/assets/characters_v2 \
  --out assets/generated/_metadata/sprite_verify_v2_rows.json
```

Current result: passed. Max centroid jump is under 5 px for all four classes.
