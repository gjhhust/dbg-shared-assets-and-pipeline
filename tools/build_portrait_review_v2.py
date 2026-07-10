#!/usr/bin/env python3
"""Build portrait selection boards and aggregate verification reports."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ("a", "b", "c")


def font(size: int):
    for path in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Light.ttc"):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def preview(path: Path, size=(260, 330)) -> Image.Image:
    image = Image.open(path).convert("RGBA")
    image.thumbnail((size[0] - 18, size[1] - 18), Image.Resampling.LANCZOS)
    output = Image.new("RGBA", size, (247, 240, 223, 255))
    output.alpha_composite(image, ((size[0] - image.width) // 2, size[1] - image.height - 9))
    return output


def build_main(subjects: list[dict], root: Path, output: Path) -> dict:
    label_w, cell_w, cell_h = 150, 282, 382
    board = Image.new("RGBA", (label_w + 3 * cell_w, 58 + len(subjects) * cell_h), (232, 226, 211, 255))
    d = ImageDraw.Draw(board)
    d.text((18, 12), "职业立绘 v2｜正式三候选（旧方向另板保留）", font=font(27), fill=(54, 46, 39, 255))
    aggregate = {"subjects": {}, "ok": True}
    for row, subject in enumerate(subjects):
        y = 58 + row * cell_h
        d.text((18, y + 145), subject["name"], font=font(22), fill=(54, 46, 39, 255))
        aggregate["subjects"][subject["id"]] = {}
        for col, candidate in enumerate(CANDIDATES):
            candidate_root = root / subject["id"] / candidate
            report = json.loads((candidate_root / "verification.json").read_text(encoding="utf-8"))
            aggregate["subjects"][subject["id"]][candidate] = report
            aggregate["ok"] = aggregate["ok"] and report["ok"]
            x = label_w + col * cell_w + 10
            board.alpha_composite(preview(candidate_root / "portrait.png"), (x, y + 8))
            status = "PASS" if report["ok"] else "REJECT"
            color = (38, 113, 76, 255) if report["ok"] else (174, 49, 42, 255)
            d.text((x + 70, y + 343), f"{candidate.upper()}  {status}", font=font(18), fill=color)
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)
    return aggregate


def build_alternatives(output: Path) -> None:
    entries = [
        ("机械师旧年龄方向 A", ROOT / "assets/generated/v2/portraits/alternatives/mechanist_older_concept/a_processed/portrait.png"),
        ("机械师旧年龄方向 B", ROOT / "assets/generated/v2/portraits/alternatives/mechanist_older_concept/b_processed/portrait.png"),
        ("孽龙无锁链方向 A", ROOT / "assets/generated/v2/portraits/alternatives/nielong_without_chains/a_processed/portrait.png"),
        ("孽龙无锁链方向 B", ROOT / "assets/generated/v2/portraits/alternatives/nielong_without_chains/b_processed/portrait.png"),
    ]
    board = Image.new("RGBA", (4 * 282 + 30, 430), (232, 226, 211, 255))
    d = ImageDraw.Draw(board)
    d.text((16, 10), "旧方向备选｜未删除，主策可反选", font=font(25), fill=(54, 46, 39, 255))
    for index, (label, path) in enumerate(entries):
        x = 10 + index * 282
        board.alpha_composite(preview(path), (x, 52))
        d.text((x + 24, 390), label, font=font(17), fill=(81, 70, 59, 255))
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)


def main() -> None:
    manifest = json.loads((ROOT / "data/art/v2/candidate_manifest.json").read_text(encoding="utf-8"))
    heroes = [subject for subject in manifest["subjects"] if subject["kind"] == "hero"]
    root = ROOT / "assets/generated/v2/portraits/candidates"
    output = ROOT / "assets/generated/v2/review"
    aggregate = build_main(heroes, root, output / "portraits_selection.png")
    build_alternatives(output / "portraits_previous_directions.png")
    (output / "portraits_verification.json").write_text(json.dumps(aggregate, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(output), "ok": aggregate["ok"]}, ensure_ascii=False))
    raise SystemExit(0 if aggregate["ok"] else 1)


if __name__ == "__main__":
    main()
