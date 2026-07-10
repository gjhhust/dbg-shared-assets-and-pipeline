# Card Layering v1

This project should not ask the image model to design complete cards in production. The stable path is:

```text
AI generates card art window only
Codex crops/saves it
Codex renders full cards from JSON data + deterministic layers
Godot consumes the rendered preview or reconstructs the layers in UI
```

## Card Layer Contract

Current sample size: `512 x 768`.

| Layer | Source | Purpose |
| --- | --- | --- |
| `01_class_bg.png` | code | Large class-color dark card body |
| `02_rarity_art_frame.png` | code | Rarity frame around upper art window |
| `03_ai_art_window.png` | AI image crop | Card illustration, about 40% card height |
| `04_ui_text_placeholders.png` | code | Cost gem, title strip, rules line placeholders |

Rendered cards live in:

```text
assets/generated/cards/rendered_v2/
```

Layer exports live in:

```text
assets/generated/cards/layers_v2/<card_id>/
```

## Visual Rules

- Class color owns the large surface.
- Rarity color is an accent, not the main identity.
- AI art should be simple, chunky, and mostly object/action based.
- The bottom 60% stays stable for title and rules text.
- Text should be added by code/Godot, not image generation.

## Current Commands

Split the AI card-art sheet:

```bash
python3 tools/split_contact_sheet.py \
  --input assets/generated/cards/art_sheets/card_art_windows_4x4_v1.png \
  --out-dir assets/generated/cards/art_windows \
  --rows 4 --cols 4 --trim 12 --width 448 --height 320
```

Render full cards and transparent layers:

```bash
python3 tools/render_card_deck.py \
  --data data/cards/sample_cards.json \
  --out-dir assets/generated/cards/rendered_v2 \
  --layers-dir assets/generated/cards/layers_v2 \
  --board assets/generated/cards/rendered_v2/sample_deck_board_v2.png \
  --save-layers
```

## Current Rough Result

`assets/generated/cards/rendered_v2/sample_deck_board_v2.png`

This is intentionally rough. It proves the composition path: AI art windows can be generated once, then assembled into consistent cards by code.
