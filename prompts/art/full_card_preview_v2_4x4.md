# Full Card Preview v2 - 4x4 Rarity Board

Purpose: explore complete card presentation with four rarity levels and lower illustration area.

## Output

`assets/generated/cards/full_card_preview/four_classes_full_card_preview_v2_4x4.png`

## Changes From v1

- 4 rows x 4 columns: 彩 / 金 / 蓝 / 白.
- Illustration window target reduced to about 38%-45% of card height.
- More chunky Q-version-like block shapes.
- Harder rough guofeng outlines.
- Fewer fine details to reduce defect probability.
- Nielong row explicitly preserved and not cropped.

## Prompt

```text
Create a complete full-card preview board for an original roguelike deckbuilder card game.

Canvas/layout: 4 rows x 4 columns, total 16 complete vertical playing cards. Each row is one profession/class. Each column is one rarity from left to right: RAINBOW mythic, GOLD rare, BLUE uncommon, WHITE common. All 16 cards must be fully visible, evenly spaced, not cropped, not squeezed out of the canvas. Keep wide gutters between cards. No text, no readable letters, no numbers, no logos, no watermark.

Important card layout requirement: each card must look like a usable game card, not just an illustration. The illustration window should occupy only about 38% to 45% of the card height, placed in the upper half. The lower half must contain a blank title strip and a large blank rules/description box. The bottom UI area should be visually obvious and clean. No written text inside these areas. Make the cards feel ready for later UI text overlay.

Overall visual direction: more simplified than the previous version. Use chunky Q-version-like brush shapes and large flat color blocks, but with harder, rougher guofeng contour lines. Bold silhouettes, thick ink outlines, large simple areas, paper-cut / ink-brush feeling, fewer details, fewer thin lines, less painterly complexity. Medium-high saturation ancient guofeng colors, clearer and brighter than ink wash, but no neon, no glossy 3D, no delicate anime rendering. The card illustrations should be robust and low-defect: mostly props, symbols, claws, fists, tools, artifacts, auras, and silhouettes; avoid detailed faces and complex hands.

Shared style: original minimalist cangmang guofeng cultivation card game, desolate ancient immortal world feeling, hard hand-drawn brush outlines, large flat color areas, strong card readability, simplified Q-ish proportions in any figure fragments, class-colored abstract backgrounds. No photorealism, no smooth 3D, no fine embroidery, no tiny decorative filigree, no realistic shading.

Rarity frame rules for every row:
Column 1 RAINBOW mythic card: controlled rainbow mineral accent, iridescent but matte, not neon, with the strongest outer rim.
Column 2 GOLD rare card: old-gold outer rim and warm accent, not shiny 3D.
Column 3 BLUE uncommon card: deep blue / lapis border accent.
Column 4 WHITE common card: bone-white / gray-white simple border accent.
Keep the same class frame structure within each row. Only rarity accents and inner illustration change.

Row 1 - Martial Artist profession cards. Class background/frame identity: dark red, vermilion, old gold,焦褐, ink black, bone white. Rough, heavy, heroic, blunt. Four full cards:
Rainbow mythic: an enormous wrapped fist punching through a round void seal, very chunky red-gold-black impact blocks.
Gold rare: two huge fists crossing over a cracked stone pressure mark, no full person.
Blue uncommon: broad low-stance brawler silhouette cropped at torso and fists, face hidden, simple pressure rings.
White common: torn fist wraps and broken training beads around one square stone punch mark.

Row 2 - Immortal Cultivator profession cards. Class background/frame identity: jade cyan, cold white, deep blue, pale gold, dark ink. Divine, cold, elegant. Four full cards:
Rainbow mythic: a giant jade artifact wheel and seven simplified flying sword silhouettes, strong negative space.
Gold rare: three flying swords forming a triangle around a blank talisman, no full character.
Blue uncommon: one wide robe sleeve and a simple lightning hand gesture, face absent or only a cold eye block.
White common: small jade gourd or treasure furnace releasing two simple sword-light shapes.

Row 3 - Mechanist profession cards. Class background/frame identity: bronze, black iron, cold cyan, ochre, gray green. Weird ancient mechanism science, obsessive, slightly funny-grotesque but not horror. Four full cards:
Rainbow mythic: a mad ancient machine core shaped like a broken bronze sun, cyan reactor eye, huge gear silhouettes.
Gold rare: a giant ritual mechanical arm opening like a clamp around a cyan core, no full person.
Blue uncommon: a simplified mechanist silhouette crouched behind a cracked alien control disk, mostly tool and disk shapes.
White common: compact ancient turret / drone / machine heart made from three chunky bronze blocks and one cyan dot.

Row 4 - Dragonshifter / Nielong profession cards. Class background/frame identity: cold ink blue,墨紫, jade green, cold old gold, bone white. Cold ancient non-human dragon power, mysterious, not horror. Four full cards:
Rainbow mythic: full non-human cold dragon head silhouette coiling around a jade curse moon, chunky and iconic, no humanoid face.
Gold rare: a dragon claw breaking a blessing halo into curse-chain blocks, large simple shapes.
Blue uncommon: cold dragon eye and horn silhouette in blue-violet mist, close-up, no human traits.
White common: coiled dragon scales and talisman cloth forming an S-shaped curse reversal mark.

Composition rules for inner illustrations: the illustration area is less than half the card; keep illustrations iconic and simple. Use one clear focal object or partial action per card. Avoid detailed full-body characters. Use large readable shapes, thick outlines, strong negative space, class-colored abstract background. Make each row visually distinct and make every card fully contained inside its card frame.

Strong negative constraints: no readable text, no letters, no numbers, no UI labels, no watermark, no signature, no real game logo, no franchise imitation, no photorealism, no glossy 3D render, no fine anime linework, no delicate detailed faces, no tiny decoration clutter, no complex scenery, no crowded battles, no excessive gradients, no neon cyberpunk, no pastel candy colors, no gore, no horror, no broken anatomy, no malformed hands, no extra fingers, no melted objects, no overly detailed full-body character illustrations, no cropped-off cards, no missing row, no squeezed Dragonshifter/Nielong row.
```
