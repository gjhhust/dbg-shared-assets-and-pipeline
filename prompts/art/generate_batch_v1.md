# Generate Batch v1

This file stores the first reusable prompt recipes. Use built-in image generation first. Save raw outputs to each class `raw/` folder, then process with `tools/process_art_asset.py`.

## Full-body concept template

```text
Use case: stylized-concept
Asset type: game character concept, class-select full-body art
Primary request: create one full-body concept of the {CLASS_NAME} form of the same male protagonist.
Style/medium: {style_layer_v1}
Subject identity: {identity_layer_v1}
Composition/framing: {asset_layer_full_body_v1}
Class design: {class_layer}
Color palette: {palette}
Production constraints: {chroma_key_constraints_v1}
```

## Class icon template

```text
Use case: stylized-concept
Asset type: game UI class emblem icon
Primary request: create one original class emblem icon for {CLASS_NAME}.
Style/medium: {style_layer_v1}
Composition/framing: {asset_layer_icon_v1}
Class design: symbol should summarize {class_layer_short}.
Color palette: {palette}
Production constraints: {chroma_key_constraints_v1}
```

## Battle idle template

```text
Use case: stylized-concept
Asset type: 2D card-battle character standee
Primary request: create one battle idle standee of the {CLASS_NAME} form of the same male protagonist.
Style/medium: {style_layer_v1}
Subject identity: {identity_layer_v1}
Composition/framing: {asset_layer_battle_idle_v1}
Class design: {class_layer}
Color palette: {palette}
Production constraints: {chroma_key_constraints_v1}
```

## Ultimate cut-in template

```text
Use case: stylized-concept
Asset type: ultimate skill cut-in concept art
Primary request: create one dramatic ultimate cut-in illustration of the {CLASS_NAME} form of the same male protagonist.
Style/medium: {style_layer_v1}
Subject identity: {identity_layer_v1}
Composition/framing: {asset_layer_ultimate_cutin_v1}
Class design: {class_layer}
Color palette: {palette}
Production constraints: {painted_background_constraints_v1}
```
