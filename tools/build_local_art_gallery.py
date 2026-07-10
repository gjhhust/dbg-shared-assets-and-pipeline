#!/usr/bin/env python3
"""Build a GitHub Pages friendly gallery for generated art assets."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CLASS_ORDER = ["martial_artist", "immortal_cultivator", "mechanist", "nielong"]
CLASS_LABELS = {
    "martial_artist": "武道家",
    "immortal_cultivator": "修仙者",
    "mechanist": "机械师",
    "nielong": "孽龙",
}
RARITY_LABELS = {"rainbow": "彩", "gold": "金", "blue": "蓝", "white": "白"}

HIGHLIGHTS = [
    {
        "title": "职业立绘总览",
        "kind": "Key Art",
        "path": "assets/generated/characters/style_exploration/four_classes_style_exploration_v5_saturated_dragon_mechanist.png",
        "note": "当前四职业主视觉方向：粗轮廓、苍莽国风、夸张职业剪影。",
    },
    {
        "title": "Q版待机总览 v2",
        "kind": "Animation",
        "path": "assets/generated/characters/spritesheet_rows_v2/four_classes_idle_preview_v2.gif",
        "note": "由单职业横向帧生成，已通过重心跳动和碎片检查。",
    },
    {
        "title": "卡牌模板 v2",
        "kind": "Cards",
        "path": "assets/generated/cards/rendered_v2/sample_deck_board_v2.png",
        "note": "职业暗色底 + 稀有度边框 + AI卡图窗口 + 代码文本区。",
    },
    {
        "title": "卡图窗口 Sheet",
        "kind": "Card Art",
        "path": "assets/generated/cards/art_sheets/card_art_windows_4x4_v1.png",
        "note": "后续生产建议只让AI生成卡图窗口，整卡由脚本/Godot组装。",
    },
]

CLASS_ASSETS = [
    ("武道家立绘", "assets/generated/characters/key_art/martial_artist_key_art_v1.png"),
    ("修仙者立绘", "assets/generated/characters/key_art/immortal_cultivator_key_art_v1.png"),
    ("机械师立绘", "assets/generated/characters/key_art/mechanist_key_art_v1.png"),
    ("孽龙立绘", "assets/generated/characters/key_art/nielong_key_art_v1.png"),
]

SPRITE_GIFS = [
    ("武道家", "godot/assets/characters_v2/martial_artist/martial_artist_idle.gif"),
    ("修仙者", "godot/assets/characters_v2/immortal_cultivator/immortal_cultivator_idle.gif"),
    ("机械师", "godot/assets/characters_v2/mechanist/mechanist_idle.gif"),
    ("孽龙", "godot/assets/characters_v2/nielong/nielong_idle.gif"),
]


def rel_from_gallery(path: str) -> str:
    return "../../" + path


def asset_card(title: str, path: str, note: str = "", kind: str = "") -> str:
    href = rel_from_gallery(path)
    badge = f"<span>{kind}</span>" if kind else ""
    return f"""
    <article class="asset-card">
      <div class="asset-head">
        <h3>{title}</h3>
        {badge}
      </div>
      <a class="asset-media" href="{href}" target="_blank" rel="noreferrer">
        <img src="{href}" alt="{title}" loading="lazy">
      </a>
      <p>{note}</p>
      <code>{path}</code>
    </article>
    """


def card_grid() -> str:
    data = json.loads((ROOT / "data/cards/sample_cards.json").read_text(encoding="utf-8"))
    cards_by_class: dict[str, list[dict]] = {cls: [] for cls in CLASS_ORDER}
    for card in data["cards"]:
        cards_by_class[card["class"]].append(card)

    blocks = []
    for cls in CLASS_ORDER:
        cards = sorted(cards_by_class[cls], key=lambda item: ["rainbow", "gold", "blue", "white"].index(item["rarity"]))
        items = []
        for card in cards:
            path = f"assets/generated/cards/rendered_v2/{card['id']}.png"
            href = rel_from_gallery(path)
            items.append(
                f"""
                <figure class="card-sample">
                  <a href="{href}" target="_blank" rel="noreferrer"><img src="{href}" alt="{card['title']}"></a>
                  <figcaption>{RARITY_LABELS[card['rarity']]} · {card['title']}</figcaption>
                </figure>
                """
            )
        blocks.append(
            f"""
            <section class="class-block">
              <h3>{CLASS_LABELS[cls]}</h3>
              <div class="card-strip">{''.join(items)}</div>
            </section>
            """
        )
    return "\n".join(blocks)


def write_root_index() -> None:
    html = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="0; url=docs/art/gallery_v1.html">
  <title>预制主角速成班 DBG 美术画廊</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif; background: #17130f; color: #eadfc9; padding: 40px; }
    a { color: #80d3bf; }
  </style>
</head>
<body>
  <h1>预制主角速成班 DBG 美术画廊</h1>
  <p>正在跳转到 <a href="docs/art/gallery_v1.html">美术v1.0资产画廊</a>。</p>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    highlight_cards = "\n".join(asset_card(item["title"], item["path"], item["note"], item["kind"]) for item in HIGHLIGHTS)
    class_cards = "\n".join(asset_card(title, path, "职业立绘裁切，可用于职业选择或概念说明。") for title, path in CLASS_ASSETS)
    sprite_cards = "\n".join(asset_card(title, path, "单职业待机 GIF，可直接嵌入 Notion 或 issue。", "GIF") for title, path in SPRITE_GIFS)

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>美术v1.0资产画廊</title>
  <style>
    :root {{
      color-scheme: dark;
      --bg: #17130f;
      --panel: #241d15;
      --panel-2: #2f261b;
      --line: #654c31;
      --text: #f0e2c7;
      --muted: #c2ad8b;
      --accent: #87cdbf;
      --gold: #ca9635;
      --red: #9b4029;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif; background: var(--bg); color: var(--text); }}
    a {{ color: inherit; }}
    header {{ padding: 34px clamp(18px, 5vw, 64px) 22px; border-bottom: 1px solid var(--line); background: linear-gradient(180deg, #261c12 0%, #17130f 100%); }}
    .eyebrow {{ color: var(--accent); font-size: 13px; letter-spacing: .08em; text-transform: uppercase; }}
    h1 {{ margin: 8px 0 10px; font-size: clamp(28px, 4vw, 48px); line-height: 1.08; }}
    .lead {{ max-width: 920px; color: var(--muted); font-size: 16px; line-height: 1.7; }}
    .status {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }}
    .status span {{ border: 1px solid var(--line); background: rgba(135, 205, 191, .08); color: #d9f0e9; padding: 8px 10px; border-radius: 6px; font-size: 13px; }}
    nav {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 22px; }}
    nav a {{ color: var(--text); text-decoration: none; border: 1px solid var(--line); border-radius: 6px; padding: 8px 10px; background: #211a13; }}
    main {{ padding: 28px clamp(14px, 4vw, 48px) 60px; }}
    section {{ margin: 0 0 38px; }}
    h2 {{ margin: 0 0 16px; font-size: 24px; }}
    h3 {{ margin: 0; font-size: 17px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 18px; }}
    .asset-card {{ border: 1px solid var(--line); background: var(--panel); border-radius: 8px; padding: 14px; min-width: 0; }}
    .asset-head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 10px; }}
    .asset-head span {{ color: #17130f; background: var(--accent); border-radius: 999px; padding: 4px 8px; font-size: 12px; }}
    .asset-media {{ display: block; background: #e7dcc7; border-radius: 6px; border: 1px solid #0f0c09; overflow: hidden; min-height: 120px; }}
    img {{ display: block; width: 100%; max-height: 680px; object-fit: contain; }}
    .asset-card p {{ color: var(--muted); line-height: 1.55; min-height: 48px; margin: 10px 0; }}
    code {{ display: block; color: #a9d9ce; word-break: break-all; white-space: normal; font-size: 12px; line-height: 1.45; }}
    .class-block {{ border: 1px solid var(--line); border-radius: 8px; padding: 14px; background: var(--panel); margin-bottom: 18px; }}
    .class-block h3 {{ margin-bottom: 12px; color: #f5d8a0; }}
    .card-strip {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; }}
    .card-sample {{ margin: 0; background: var(--panel-2); border: 1px solid #4d3c29; border-radius: 7px; padding: 10px; }}
    .card-sample img {{ max-height: 420px; }}
    figcaption {{ color: var(--muted); font-size: 13px; margin-top: 8px; text-align: center; }}
    .note {{ border-left: 4px solid var(--gold); background: #221b13; padding: 14px 16px; color: var(--muted); line-height: 1.7; }}
    footer {{ color: var(--muted); border-top: 1px solid var(--line); padding: 22px clamp(18px, 5vw, 64px); }}
  </style>
</head>
<body>
  <header>
    <div class="eyebrow">DBG Art Prototype · v1.0</div>
    <h1>预制主角速成班 DBG 美术资源画廊</h1>
    <p class="lead">公开预览页，用来给 Notion、QQ 和 GitHub 协作共用。当前资产是 MVP 原型用，不是最终美术定稿；目标是验证风格、卡牌分层、Q版待机和 Godot 导入链路。</p>
    <div class="status">
      <span>Q版GIF：验证通过</span>
      <span>卡牌v2：职业暗色底</span>
      <span>Godot 4：资源路径已建</span>
      <span>Notion：评论收口</span>
    </div>
    <nav>
      <a href="#highlights">关键预览</a>
      <a href="#cards">16张样例卡</a>
      <a href="#sprites">单职业GIF</a>
      <a href="#docs">文档与验证</a>
    </nav>
  </header>
  <main>
    <section id="highlights">
      <h2>关键预览</h2>
      <div class="grid">{highlight_cards}</div>
    </section>

    <section>
      <h2>职业立绘裁切</h2>
      <div class="grid">{class_cards}</div>
    </section>

    <section id="cards">
      <h2>16张样例卡</h2>
      <p class="note">这组卡用于讨论卡牌视觉结构，不代表最终卡牌数值。主策可以先评论卡名、卡图语义和职业辨识度；技术侧维护 JSON、脚本和 Godot UI 实现。</p>
      {card_grid()}
    </section>

    <section id="sprites">
      <h2>单职业待机 GIF</h2>
      <div class="grid">{sprite_cards}</div>
    </section>

    <section id="docs">
      <h2>文档与验证</h2>
      <div class="grid">
        {asset_card("帧展开复核图", "assets/generated/_metadata/sprite_v2_frame_strip.png", "静态检查每个职业的6帧是否居中、连贯。", "QA")}
        {asset_card("旧卡牌模板v1对照", "assets/generated/cards/rendered/sample_deck_board.png", "保留对照，说明为什么v2改成职业暗色下半区。", "Archive")}
      </div>
      <p class="note">验证报告：<code>assets/generated/_metadata/verify_art_assets.json</code>、<code>assets/generated/_metadata/sprite_verify_v2_rows.json</code>、<code>docs/art/final_ai_art_v1_validation.md</code>。</p>
    </section>
  </main>
  <footer>
    Generated by Codex. Source assets and scripts are kept in this repository so the gallery can be rebuilt.
  </footer>
</body>
</html>
"""
    out = ROOT / "docs" / "art" / "gallery_v1.html"
    out.write_text(html, encoding="utf-8")
    write_root_index()
    print(out)
    print(ROOT / "index.html")


if __name__ == "__main__":
    main()
