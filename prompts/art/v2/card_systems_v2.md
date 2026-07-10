# 卡牌卡图与完整卡框候选 v2

## 卡图共享硬约束

```text
Use case: stylized-concept
Asset type: card-art source for a PC roguelike deckbuilder, NOT hero key art
Visual target: bright, playful, readable Chinese cultivation-game illustration with a small amount of original strange technology or biology. Use graphic shapes instead of painterly rendering: thick clean brush outline, very large flat color blocks, two-tone cel shading, medium-high saturation, clear warm highlights, and only a faint clean paper texture. The image must feel closer to a polished game icon or compact action vignette than to a detailed fantasy painting.
Composition: one oversized object, one hand action, one creature part, or one compact action silhouette as the only focal point. Subject fills 65%-80% of the image. Background uses only one or two broad bright shapes, such as a cloud curl, circular impact, talisman strip, leaf, or simple energy arc. No complete standing hero. It must remain immediately readable when reduced to 160-pixel width.
Lighting: bright neutral daylight or warm magical light. Shadows may be colored but must not dominate the image. At least 65% of the image area should be medium-value or brighter.
Hard reject: dark horror, grimdark, black or near-black background, muddy brown-black palette, cinematic night lighting, occult-gothic atmosphere, intricate ink painting, fine crosshatching, painterly realism, detailed full character, crowded scene, tiny ornaments, pseudo-text, UI, card border, watermark, 3D render, micro-detail that disappears at card size.
```

## 三套候选

### A 明快仙卷

- 最接近明快、轻松、概括的修仙游戏气质。
- 卡图轮廓圆润，背景是明亮云团、叶形或圆形气旋；不得靠暗色营造“高级感”。
- 卡框以职业暗色为主体，卡图入口用云头形非矩形遮罩。

### B 灵兽签

- 更接近精怪、道具和可爱生物的收集感。
- 卡图最简化，像粗线条彩色贴纸或木刻图标，色块最大、细节最少。
- 卡框有较厚的纸签内层和小型印章式费用位。

### C 仙机牌牒

- 仙术与科技生物结合，怪诞但仍然明快，禁止转向暗黑生物机械。
- 卡图使用青铜机关、玉色核心和圆润生物结构。
- 卡框用少量铆钉、符箓插槽和不对称角件，不使用现代科幻面板。

三套都遵守：职业色占大面积、稀有度只做边缘强调、标题和规则由代码渲染、卡图约占卡高40%-44%。

## 同题对照样本

三套都先生成下面 12 个内容，避免因题材不同误判画风：

| 职业 | 攻击 | 防御/准备 | 核心机制 |
|---|---|---|---|
| 武道家 | 巨拳冲击 | 交叉护臂 | 燃烧气血拳印 |
| 修仙者 | 三柄飞剑 | 玉符护罩 | 法宝吐出零费剑光 |
| 机械师 | 机械臂炮击 | 铜壳挡板 | 青玉核心驱动机关兽 |
| 孽龙 | 龙爪寒焰 | 盘尾护体 | 赐福翻转为幽冷龙蚀 |

第一轮只生成无字卡图源。标题、费用、规则、稀有度、职业背景和边框全部由代码合成。
