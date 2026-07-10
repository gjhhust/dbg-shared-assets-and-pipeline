# Battle Sprite Sheet v1

Purpose: convert the four class illustration directions into battle pawn idle sprites. This version explores a 4-row by 6-frame atlas layout, based on the row-by-row sprite workflow from small character asset pipelines.

## Output

`assets/generated/characters/spritesheet_exploration/four_classes_idle_spritesheet_v1.png`

## Prompt

```text
Create a 2D game sprite sheet concept for a roguelike deckbuilder battle scene.

Canvas/layout: 4 horizontal rows, 6 animation frames per row, total 24 sprites. Each row is one character. Each frame should be a small idle animation pose variation for that same character: subtle breathing, cloth sway, weapon/effect bob, small body shift. Use consistent cell size, consistent baseline per row, clear spacing between frames, no overlap. No text labels, no frame numbers, no UI, no logo, no watermark.

Background: perfectly flat solid #00ff00 chroma-key background for later cutout. No shadows, no floor, no gradients, no texture in the background. Do not use #00ff00 inside characters.

Sprite style: battle pawn / chibi-adjacent game sprite, larger head-to-body ratio than full character art, around 2.5 to 3 heads tall for humanoids, readable at small size, slightly cute but not babyish. Keep the original vast guofeng card-game feeling: hand-drawn rough contour lines, large clean flat color blocks, simple bold shapes, paper-cut / ink-brush flavor, no tiny decorations, no detailed facial rendering. More simplified and animation-friendly than full illustration. Each character must clearly resemble its full character concept by silhouette, color, and core props.

Shared art direction: original minimalist cangmang guofeng cultivation fantasy, clean card-game readability, medium saturation ancient colors, no neon, no glossy 3D, no photorealism, no detailed anime rendering. Strong silhouettes, clear negative space, complete anatomy, stable shapes across frames.

Row 1 - Martial Artist idle sprites: exaggerated muscular male brawler, thick neck, huge shoulders and forearms, rough cloth martial robe, wrapped fists, red-gold-brown palette. Small chibi battle version but still powerful and heavy. Idle animation: low stance breathing, fists pulsing, robe hem swaying, one fist slightly raises and lowers. Keep giant blocky silhouette and wrapped fists consistent across all six frames.

Row 2 - Immortal Cultivator idle sprites: slender divine young cultivator, feminine or androgynous, tall robe silhouette but simplified into flowing big sleeves, glowing cold eyes as small cyan blocks, floating mini swords and talisman shapes orbiting. Jade cyan, cold white, deep blue, pale gold palette. Idle animation: hovering slightly, sleeves and hair drifting, tiny swords bobbing around. Must look graceful, divine, and different from the martial artist.

Row 3 - Mechanist idle sprites: mad ancient-mechanism scientist, small hunched body, partially mechanical arm and half-machine torso, huge asymmetric backpack mechanism, floating mechanical arm or small drone limb, bronze black iron with cyan core glow and ochre accents. Cute sprite proportions allowed, but expression/pose should feel weird and obsessive. Idle animation: bent-over tinkering pose, mechanical arm opening and closing, cyan reactor flickering, small body twitching. No modern guns, no clean sci-fi armor.

Row 4 - Dragonshifter idle sprites: fully non-human cold ancient dragon battle sprite, not a human with horns. Make it a compact readable dragon-form sprite: dragon head, horns, long neck, coiled tail, clear claws, bits of tattered robe or talisman cloth to connect with cultivation class.幽冷墨蓝、墨紫、玉绿、冷旧金、骨白 palette. It can be cuter and more compact for battle, but must still feel cold, ancient, and dragon-like. Idle animation: coiled body breathing, tail curling slightly, head lowering and lifting, cold jade aura flickering. Do not make it a humanoid dragon person.

Animation consistency requirements: within each row, the same character design must remain consistent across all six frames. Same colors, same head, same props, same scale, same baseline. Only small idle pose variations. Characters should not change costume or identity between frames.

Strong negative constraints: no text, no labels, no watermark, no UI, no grid numbers, no photorealism, no glossy 3D, no detailed anime face, no tiny decorative clutter, no complex background, no cast shadows, no floor. Avoid broken anatomy, missing limbs, extra limbs, fused hands, malformed fingers, disconnected head, melted body, inconsistent character identity across frames. Avoid making all rows the same body shape or same pose.
```
