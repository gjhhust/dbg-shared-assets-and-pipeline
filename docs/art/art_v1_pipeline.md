# Art v1.0 Pipeline

This project uses one male protagonist with four accelerated class forms. The first art pass is a usable prototype pipeline, not final art approval.

## Goal

Create a repeatable path from design text to Godot-ready assets:

1. Write or update the art spec in Notion.
2. Generate a base concept for each class with the shared style layer.
3. Save raw outputs under `tmp/imagegen/`.
4. Remove chroma-key backgrounds and normalize sizes with `tools/process_art_asset.py`.
5. Store usable assets under `assets/generated/`.
6. Record every accepted asset in `assets/generated/_metadata/art_manifest.json`.
7. Link the manifest and selected previews back to Notion.

## First Asset Scope

| Asset kind | Count | Use | Target size | Background |
| --- | ---: | --- | --- | --- |
| Character full-body concept | 4 | class select, style anchor | 1536 x 2048 source, 1024 px tall processed | chroma-key |
| Battle idle standee | 4 | combat prototype | 1024 x 1024 source, 512 px tall processed | chroma-key |
| Ultimate cut-in concept | 4 | burst animation reference | 1536 x 1024 source | painted background |
| Class icon | 4 | UI badge, card corner | 1024 x 1024 source, 256 px processed | chroma-key |
| Card frame sample | 1 | card UI style anchor | 1024 x 1536 source | no transparency required |

For v1.0, full-body concepts and class icons are the minimum shippable batch. Battle standees and cut-ins can iterate after the first visual direction is acceptable.

## Style Layer

Use a consistent base across all four forms:

- Eastern fantasy card-game illustration with a little Guigubahuang / Dadao Xunqian feeling, but original.
- Painterly ink-and-mineral color texture, strong silhouette, readable shapes.
- Grotesque cosmic comedy undercurrent: alien tech, impossible training-room energy, absurd power escalation.
- Male protagonist, same underlying face and body language across forms.
- No photorealism, no modern streetwear, no generic mobile-game plastic gloss.
- No readable text, logo, watermark, UI, signature, or real franchise reference.

## Shared Protagonist Anchor

The four forms should still feel like one person:

- Young adult male, wiry but adaptable build.
- Sharp eyebrows, stubborn expression, slightly tired eyes.
- Black hair base, changed by each form but not completely different identity.
- Same core facial structure: narrow jaw, high cheekbones, straight nose.
- Same small scar mark under the left eye can be used as an identity anchor.

## Class Visual Anchors

| Class | One-line art target | Silhouette | Main effects |
| --- | --- | --- | --- |
| Martial Artist | A body that learned to punch through the void in three days. | broad shoulders, wrapped fists, forward pressure | cracked space, gold-red force rings |
| Immortal Cultivator | A fragile body hidden behind high-cost treasures and zero-cost flying swords. | long robe, floating talismans, artifact halo | flying swords, thunder, flame, deity shadow |
| Mechanist | A weak operator carrying a machine system that might exceed gods. | slim body plus huge asymmetrical machinery | alien gears, drone arms, reactor core |
| Dragonshifter | A human who wins by turning blessings and curses inside out. | hunched/arched dragon-human outline | scales, horns, curse marks, inverted aura |

## Prompt Layering

Prompts are split so future iteration is cheap:

1. `style_layer`: common art direction.
2. `identity_layer`: protagonist identity lock.
3. `asset_layer`: full-body, standee, icon, cut-in, card frame.
4. `class_layer`: occupation-specific visual logic.
5. `production_constraints`: chroma-key, padding, no text, no watermark.

When iterating, change the smallest layer possible.

## Godot Directory Contract

```text
assets/generated/
  characters/
    martial_artist/
      raw/
      processed/
      metadata.json
    immortal_cultivator/
    mechanist/
    dragonshifter/
  ui/
    job_icons/
      raw/
      processed/
    card_frames/
  _metadata/
    art_manifest.json
```

Godot should consume files from `processed/`. Raw generated images stay for audit and prompt iteration.

## Quality Gate

An asset is prototype-usable only if:

- The silhouette is readable at thumbnail size.
- The class is identifiable without reading text.
- The protagonist identity does not drift too far from the shared anchor.
- Chroma-key corners are transparent after processing.
- No watermark, illegible text, signature, random UI, or franchise symbol appears.
- File name and manifest entry match.

## Current Decision Status

This is a Codex-generated v1.0 working draft. Treat it as `不可信草稿` until 技术 and 主策 approve the visual direction.
