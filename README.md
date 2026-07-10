# 预制主角速成班 DBG 美术资源

这是当前项目的 AI 美术 v1.0 原型资源库，用来公开预览、嵌入 Notion、记录生成流程，并给 Godot 4 原型导入使用。

当前状态：MVP 原型可用，不是最终美术定稿。

## 快速入口

- GitHub 仓库：https://github.com/gjhhust/dbg-shared-assets-and-pipeline
- GitHub Pages 画廊：https://gjhhust.github.io/dbg-shared-assets-and-pipeline/
- 公开画廊：`index.html` / `docs/art/gallery_v1.html`
- 卡牌样例：`assets/generated/cards/rendered_v2/sample_deck_board_v2.png`
- Q版待机总览：`assets/generated/characters/spritesheet_rows_v2/four_classes_idle_preview_v2.gif`
- Godot 示例：`godot/project.godot`
- 验收报告：`docs/art/final_ai_art_v1_validation.md`

## 工作流约定

1. AI 生成职业立绘、Q版小人行图、卡图窗口。
2. Codex 用脚本裁切、分层、组装完整卡牌。
3. Notion 负责评论、审批和返修记录。
4. GitHub Pages 负责稳定展示图片和 GIF。
5. Godot 4 负责最终游戏内 UI 和动画集成。

## 关键命令

```bash
python3 tools/render_card_deck.py --data data/cards/sample_cards.json --out-dir assets/generated/cards/rendered_v2 --layers-dir assets/generated/cards/layers_v2 --board assets/generated/cards/rendered_v2/sample_deck_board_v2.png --save-layers
python3 tools/make_sprite_preview_gif.py --root godot/assets/characters_v2 --out assets/generated/characters/spritesheet_rows_v2/four_classes_idle_preview_v2.gif --write-class-gifs
python3 tools/verify_art_assets.py
python3 tools/verify_sprite_animation.py --root godot/assets/characters_v2 --out assets/generated/_metadata/sprite_verify_v2_rows.json
python3 tools/build_local_art_gallery.py
```

## 注意

本库中的图像为 AI 生成原型素材，只用于当前项目的风格探索和 MVP 验证。进入正式商用前，需要再次做版权、风格一致性和生产质量审查。
