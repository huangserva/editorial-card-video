#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT = Path("cardfacefix_qc")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build C-route native/script/reference three-way contact sheet.")
    parser.add_argument("--experiments-dir", required=True, help="Directory containing guizang_native_vs_ours experiment outputs.")
    parser.add_argument("--card-out", required=True, help="Directory containing rendered Guizang card keyframes.")
    parser.add_argument("--out-dir", default="cardfacefix_qc", help="Directory for QC outputs.")
    return parser.parse_args()


def build_rows(exp: Path, card_out: Path) -> list[dict[str, object]]:
    return [
        {
            "label": "single live card / 睡前例行",
            "native": exp / "native/output/native_bedtime_note.png",
            "ours": card_out / "gzc_bedtime_note_key.jpg",
            "reference": exp / "compare/reference_single_text_crop.jpg",
            "note": "C-route移植: 更高视频井 + 右侧旁注 + 松弛杂志排版",
        },
        {
            "label": "triptych card / 今日节奏",
            "native": exp / "native/output/native_morning_flow.png",
            "ours": card_out / "gzc_morning_flow_key.jpg",
            "reference": exp / "compare/reference_three_moments_crop.jpg",
            "note": "C-route移植: 三联井加高 + 右侧旁注 + 三列说明保留",
        },
    ]


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]:
        try:
            return ImageFont.truetype(candidate, size)
        except Exception:
            pass
    return ImageFont.load_default()


def fit(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    canvas = Image.new("RGB", size, (235, 229, 216))
    scale = min(size[0] / img.width, size[1] / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2))
    return canvas


def main() -> None:
    args = parse_args()
    global OUT
    OUT = Path(args.out_dir).expanduser().resolve()
    rows = build_rows(Path(args.experiments_dir).expanduser().resolve(), Path(args.card_out).expanduser().resolve())
    for row in rows:
        for key in ["native", "ours", "reference"]:
            if not Path(row[key]).exists():
                raise FileNotFoundError(f"Missing {key} image for {row['label']}: {row[key]}")
    OUT.mkdir(parents=True, exist_ok=True)
    margin = 34
    gap = 28
    cell = (315, 420)
    label_h = 76
    row_h = label_h + cell[1] + 32
    width = margin * 2 + 3 * cell[0] + 2 * gap
    height = margin * 2 + 60 + row_h * len(rows)
    canvas = Image.new("RGB", (width, height), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title_font = font(28)
    label_font = font(20)
    small_font = font(15)
    draw.text((margin, 20), "C-route card face comparison: native guizang vs repaired script vs reference crop", fill=(9, 20, 24), font=title_font)

    headers = ["guizang native", "script C-route", "reference crop"]
    y = margin + 60
    for row in rows:
        draw.text((margin, y), row["label"], fill=(9, 20, 24), font=label_font)
        draw.text((margin, y + 30), row["note"], fill=(83, 78, 68), font=small_font)
        img_y = y + label_h
        for idx, key in enumerate(["native", "ours", "reference"]):
            x = margin + idx * (cell[0] + gap)
            draw.text((x, y + 54), headers[idx], fill=(45, 44, 40), font=small_font)
            img = fit(Image.open(row[key]).convert("RGB"), cell)
            canvas.paste(img, (x, img_y))
            draw.rectangle((x, img_y, x + cell[0] - 1, img_y + cell[1] - 1), outline=(130, 123, 110), width=1)
        y += row_h

    out = OUT / "croute_native_script_reference_threeway_contact.jpg"
    canvas.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
