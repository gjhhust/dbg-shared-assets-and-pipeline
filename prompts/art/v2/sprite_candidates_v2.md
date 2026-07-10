# 战斗小人静态母版 Prompt v2

不再生成多帧图。每个角色只生成一张三候选横板，脚本从静态母版生成稳定待机动画。

## 共享 Prompt

```text
Use case: stylized-concept
Asset type: source board for 2D roguelike deckbuilder battle sprites
Primary request: create exactly three distinct static design candidates of the SAME named character, arranged left to right with wide equal gutters. Candidate A is stable and clean, candidate B has a more exaggerated silhouette, candidate C adds one bright playful weird-tech or biological detail. These are three alternatives, not animation frames.
Style: original bright Chinese cultivation game battle pawn; friendly and lively like a polished mobile cultivation adventure, simplified 2.5-to-3-head proportions, thick confident outline, very large flat color blocks, minimal interior lines, soft cel shading limited to two tones, medium-high saturation, readable at 96 pixels. Slightly cute, not babyish.
Composition: one complete isolated character per third, same approximate visual scale, front three-quarter combat stance, feet or coil fully visible, generous padding, no overlap.
Background: perfectly flat solid #ff00ff chroma-key background, one uniform color, no shadow, no floor, no gradient, no texture. Do not use magenta inside the characters.
Constraints: no text, no labels, no frame numbers, no UI, no border, no watermark. No repeated animation poses. No tiny ornaments, no painterly ink splashes, no detailed face, no full illustration background.
Avoid: dark horror, grimdark, gore, muddy low saturation, black-dominated costume, photorealism, glossy 3D, delicate anime rendering, broken anatomy, missing or extra limbs, disconnected props, cropped feet, cast shadow.
```

## 角色追加描述

| ID | 追加描述 |
| --- | --- |
| martial_artist | stocky male brawler, extremely thick neck and shoulders, giant wrapped fists, low stance, red/ochre/brown/cream; A compact guard, B one fist and forearm hugely exaggerated, C a cheerful cracked training-bell gauntlet |
| immortal_cultivator | slender androgynous hovering cultivator, large sleeves, cold cyan eyes, exactly three short flying swords, jade/white/blue/gold; A calm hover, B sleeves and sword triangle exaggerated, C one playful jade halo-device |
| mechanist | lean young adult mad scientist, spring-loaded forward posture, wild black hair with one white lightning streak, cyan-jade monocle, manic grin, one mechanical arm, huge asymmetric backpack, bronze/cyan/ochre; A readable restless tool pose, B backpack silhouette exaggerated, C one odd smiling helper drone, no modern gun |
| nielong | fully non-human compact ancient dragon, long neck, horns, foreclaws and coiled tail, blue/violet/jade/gold, visibly bound by one continuous heavy seal-chain crossing neck/body/tail, narrowed calculating eyes and restrained struggle; A controlled chained coil, B taut-chain struggling silhouette, C one luminous jade alien seal-collar visibly being corroded, never humanoid and never gore |
| herb_mole | round mole field spirit, leaf hat, short wooden hoe, seed pouch, ochre/leaf-green/cream; A simple guard, B huge digging claws, C sprouting mechanical seed pack |
| clockwork_toad | broad squat brass mechanical toad, one cyan furnace core, four short legs, brass/jade/cyan; A clean shell, B giant mouth-and-core silhouette, C playful talisman piston, no gun |
| runaway_lingzhi | walking lingzhi mushroom spirit, huge red cap, tiny legs, steam-like ears, crooked friendly face, coral/cream/moss; A simple cap, B cap silhouette exaggerated, C one warm bubbling alchemy valve |
| star_shell_beetle | round alien beetle spirit, star-cracked shell, short antennae, jade suction mouth, teal/violet/ivory; A simple beetle, B shell exaggerated, C one bright brass orbit ring, uncanny but cute |
