#!/usr/bin/env python3
"""Split 4x3 card-art boards and reject dark or over-detailed source art."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat


ROOT = Path(__file__).resolve().parents[1]
SYSTEMS = {
    "a": "system_a_mingkuai_xianjuan.png",
    "b": "system_b_lingshou_qian.png",
    "c": "system_c_xianji_paidie.png",
}
SUBJECTS = (
    ("martial_artist", "giant_fist", "巨拳冲击"),
    ("martial_artist", "guard_arms", "交叉护臂"),
    ("martial_artist", "qi_fist", "气血拳印"),
    ("immortal_cultivator", "flying_swords", "三剑齐发"),
    ("immortal_cultivator", "talisman_shield", "玉符护罩"),
    ("immortal_cultivator", "treasure_swords", "法宝剑光"),
    ("mechanist", "arm_cannon", "机械臂炮"),
    ("mechanist", "brass_shield", "铜壳挡板"),
    ("mechanist", "clockwork_beast", "玉芯机关兽"),
    ("nielong", "cold_claw", "寒焰龙爪"),
    ("nielong", "tail_guard", "盘尾护体"),
    ("nielong", "blessing_flip", "赐福逆转"),
)


def font(size: int):
    for path in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Light.ttc"):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def split_cell(board: Image.Image, row: int, col: int) -> Image.Image:
    x0 = round(col * board.width / 3)
    x1 = round((col + 1) * board.width / 3)
    y0 = round(row * board.height / 4)
    y1 = round((row + 1) * board.height / 4)
    # Generated boards use broad white gutters. The inset removes them while
    # preserving the art's own pale background shape.
    inset_x = max(10, round((x1 - x0) * 0.035))
    inset_y = max(8, round((y1 - y0) * 0.035))
    cell = board.crop((x0 + inset_x, y0 + inset_y, x1 - inset_x, y1 - inset_y))
    return cell.resize((512, 384), Image.Resampling.LANCZOS)


def metrics(image: Image.Image) -> dict[str, float | bool]:
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    maxc = rgb.max(axis=2)
    minc = rgb.min(axis=2)
    saturation = np.where(maxc > 0, (maxc - minc) / np.maximum(maxc, 1e-6), 0)
    edge = np.asarray(image.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255.0
    result: dict[str, float | bool] = {
        "mean_luminance": round(float(lum.mean()), 4),
        "medium_bright_fraction": round(float((lum >= 0.36).mean()), 4),
        "dark_fraction": round(float((lum < 0.20).mean()), 4),
        "mean_saturation": round(float(saturation.mean()), 4),
        "edge_density": round(float((edge > 0.22).mean()), 4),
    }
    result["ok"] = bool(
        result["medium_bright_fraction"] >= 0.65
        and result["dark_fraction"] <= 0.18
        and result["mean_saturation"] >= 0.20
        and result["edge_density"] <= 0.32
    )
    return result


def make_contact_sheet(paths: list[Path], records: list[dict], output: Path) -> None:
    cell_w, cell_h = 220, 210
    board = Image.new("RGB", (3 * cell_w, 4 * cell_h), (241, 237, 225))
    draw = ImageDraw.Draw(board)
    small = font(16)
    for index, (path, record) in enumerate(zip(paths, records)):
        art = Image.open(path).convert("RGB")
        art.thumbnail((190, 142), Image.Resampling.LANCZOS)
        x = (index % 3) * cell_w + 15
        y = (index // 3) * cell_h + 12
        board.paste(art, (x + (190 - art.width) // 2, y))
        status = "PASS" if record["metrics"]["ok"] else "REJECT"
        color = (31, 112, 70) if status == "PASS" else (176, 52, 45)
        draw.text((x, y + 148), f"{record['title']}  {status}", font=small, fill=color)
        draw.text(
            (x, y + 170),
            f"亮{record['metrics']['medium_bright_fraction']:.2f} 暗{record['metrics']['dark_fraction']:.2f} 线{record['metrics']['edge_density']:.2f}",
            font=small,
            fill=(70, 62, 54),
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)


def process_system(system: str, source_root: Path, out_root: Path) -> dict:
    source = source_root / SYSTEMS[system]
    board = Image.open(source).convert("RGB")
    system_root = out_root / system
    paths: list[Path] = []
    records = []
    for index, (class_id, art_id, title) in enumerate(SUBJECTS):
        row, col = divmod(index, 3)
        art = split_cell(board, row, col)
        output = system_root / class_id / f"{art_id}.png"
        output.parent.mkdir(parents=True, exist_ok=True)
        art.save(output)
        record = {
            "class": class_id,
            "art_id": art_id,
            "title": title,
            "path": str(output.relative_to(ROOT)),
            "metrics": metrics(art),
        }
        paths.append(output)
        records.append(record)
    # Two B cells were semantically rejected after visual inspection: the guard
    # contained a human bust and the beast was denser than the selected system.
    # The replacement board keeps these corrections reproducible.
    if system == "b" and (source_root / "system_b_replacements_v1.png").exists():
        replacements = Image.open(source_root / "system_b_replacements_v1.png").convert("RGB")
        targets = ((1, "martial_artist", "guard_arms"), (8, "mechanist", "clockwork_beast"))
        for source_col, (record_index, class_id, art_id) in enumerate(targets):
            x0 = round(source_col * replacements.width / 2) + 24
            x1 = round((source_col + 1) * replacements.width / 2) - 24
            replacement = replacements.crop((x0, 18, x1, replacements.height - 18)).resize((512, 384), Image.Resampling.LANCZOS)
            output = system_root / class_id / f"{art_id}.png"
            replacement.save(output)
            paths[record_index] = output
            records[record_index]["path"] = str(output.relative_to(ROOT))
            records[record_index]["metrics"] = metrics(replacement)
            records[record_index]["replacement_source"] = "system_b_replacements_v1.png"

    report = {
        "system": system,
        "source": str(source.relative_to(ROOT)),
        "items": records,
        "ok": all(item["metrics"]["ok"] for item in records),
    }
    make_contact_sheet(paths, records, system_root / "contact_sheet_160px.png")
    (system_root / "qa_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--system", choices=("a", "b", "c", "all"), default="all")
    parser.add_argument("--source-root", type=Path, default=ROOT / "assets/generated/v2/cards/source_boards")
    parser.add_argument("--out-root", type=Path, default=ROOT / "assets/generated/v2/cards/art")
    args = parser.parse_args()
    systems = SYSTEMS if args.system == "all" else (args.system,)
    reports = [process_system(system, args.source_root, args.out_root) for system in systems]
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(report["ok"] for report in reports) else 1)


if __name__ == "__main__":
    main()
