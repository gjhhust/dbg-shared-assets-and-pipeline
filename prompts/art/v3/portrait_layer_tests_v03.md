# 职业立绘拆层实验 Prompt v0.3

## 目标

A 与 C 各做两轮，每轮四职业各一张 `1 x 3` 横条：

1. 组合预览：人物、物理道具与写意气场。
2. 物理主体层：人物与随身/可交互物理道具，纯色色键背景。
3. 写意气场层：只保留抽象笔刷、法轮、机械阵或封印气场，同色色键背景。

本实验检查 GPT 生图是否适合概念级拆层。它不是 PSD 或 ComfyUI 的像素级分层替代。

## 层归属

| 职业 | 物理主体层 | 写意气场层 | 色键 |
| --- | --- | --- | --- |
| 武道家 | 身体、衣物 | 赤金拳压笔刷环 | `#00FF3C` |
| 修仙者 | 身体、衣物、三把飞剑 | 玉青法轮与气流 | `#FF00D4` |
| 机械师 | 人物、浮空椅、两个召唤机械 | 青铜冷青机械阵与气流 | `#FF00D4` |
| 孽龙 | 龙身、连续封印锁链 | 墨紫封印环与写意湍流 | `#FF1744` |

## 第一轮

```text
Create exactly one horizontal 1-by-3 triptych with equal cells and thin neutral dividers. No labels or text.

Left: the complete class composition on warm pale rice paper.
Middle: only the physical subject and assigned physical props, with the same pose, scale, crop, silhouette and coordinates, on the specified perfectly flat chroma-key color. No aura, smoke, brush ring, scenery, floor, shadow or paper texture.
Right: only the assigned expressive aura, matching the left cell's scale, position and shape, on the same flat chroma-key color. No character, body fragment, physical prop, floor, shadow or paper texture.

The left cell should plausibly be reconstructed by overlaying the middle and right layers over pale paper. Do not use the chroma color inside either foreground layer.
```

## 第二轮加强项

```text
Use pass 1 as the exact identity and registration target. Rebuild the same triptych with stricter layer purity. Keep identical camera, anchor, bounding boxes, centerline, top and bottom bounds. Remove detached aura from the physical layer and remove all body or prop fragments from the aura layer. The chroma field must be perfectly flat with no gradient, texture, lighting or paper grain. Do not reinterpret the design.
```

## 判断口径

- 色键均匀、透明角落干净：说明可以脚本抠图。
- 三栏人物看似相同：只说明概念保持较好。
- 脚本重组与左栏仍有差异：说明 GPT 不是像素级真实分层，生产阶段仍需 ComfyUI、蒙版或人工拆层。
- 即使背景能完整变透明，只要人物边缘仍出现绿色、洋红或红色色边，就不能标记为正式抠图通过。
- 本轮结果已证明高饱和色键会污染复杂笔刷边缘；此 Prompt 作为审计实验保留，不升级为正式生产 Prompt。

## 过程保留

每轮原始三栏图、拆出的三栏、自动透明层、加强去色边层、脚本重组图、Prompt 和检查 JSON 全部保留。即使某一轮没有改善，也作为主策审计生成稳定性与生产风险的依据，不覆盖、不删除。
