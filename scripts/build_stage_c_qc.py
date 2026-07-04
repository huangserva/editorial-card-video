#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


SCENES = [
    ("01 intro", 2.0, 1.8),
    ("02 platform/modules", 5.5, 4.8),
    ("03 information budget", 8.5, 7.9),
    ("04 material layouts", 12.0, 11.2),
    ("05 long video diagnosis", 16.0, 14.8),
    ("06 closing principles", 20.5, 18.4),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build source-vs-sample scene contact sheet for editorial-card-video QC.")
    parser.add_argument("--reference", required=True, type=Path, help="Reference video to compare against.")
    parser.add_argument("--sample", required=True, type=Path, help="Generated sample video.")
    parser.add_argument("--out-dir", required=True, type=Path, help="Directory for extracted frames and contact sheet.")
    return parser.parse_args()


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def extract(video: Path, t: float, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg",
        "-y",
        "-ss",
        f"{t:.3f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(out),
    ])


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for item in candidates:
        try:
            return ImageFont.truetype(item, size)
        except Exception:
            pass
    return ImageFont.load_default()


def fit(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    return img.resize(size, Image.Resampling.LANCZOS)


def main() -> None:
    args = parse_args()
    if not args.reference.exists():
        raise SystemExit(f"Missing reference video: {args.reference}")
    if not args.sample.exists():
        raise SystemExit(f"Missing sample video: {args.sample}")
    frames = args.out_dir / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    rows: list[tuple[str, Path, Path, float, float]] = []
    for idx, (label, ref_t, sample_t) in enumerate(SCENES, start=1):
        ref_path = frames / f"row{idx:02d}_reference_{ref_t:.1f}s.jpg"
        sample_path = frames / f"row{idx:02d}_sample_{sample_t:.1f}s.jpg"
        extract(args.reference, ref_t, ref_path)
        extract(args.sample, sample_t, sample_path)
        rows.append((label, ref_path, sample_path, ref_t, sample_t))

    card_w, card_h = 900, 506
    label_h = 56
    gutter = 28
    margin = 36
    row_h = label_h + card_h + 34
    width = margin * 2 + card_w * 2 + gutter
    height = margin + row_h * len(rows)
    canvas = Image.new("RGB", (width, height), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title_font = font(24)
    small_font = font(18)
    for i, (label, ref_path, sample_path, ref_t, sample_t) in enumerate(rows):
        y = margin + i * row_h
        draw.text((margin, y), f"{label}    source {ref_t:.1f}s", fill=(9, 20, 24), font=title_font)
        draw.text((margin + card_w + gutter, y), f"sample {sample_t:.1f}s", fill=(9, 20, 24), font=title_font)
        draw.line((margin, y + label_h - 10, width - margin, y + label_h - 10), fill=(185, 179, 167), width=1)
        ref_img = fit(Image.open(ref_path).convert("RGB"), (card_w, card_h))
        sample_img = fit(Image.open(sample_path).convert("RGB"), (card_w, card_h))
        canvas.paste(ref_img, (margin, y + label_h))
        canvas.paste(sample_img, (margin + card_w + gutter, y + label_h))
        draw.rectangle((margin, y + label_h, margin + card_w, y + label_h + card_h), outline=(188, 187, 183), width=2)
        draw.rectangle((margin + card_w + gutter, y + label_h, margin + card_w * 2 + gutter, y + label_h + card_h), outline=(188, 187, 183), width=2)
        draw.text((margin, y + label_h + card_h + 8), "reference: original editorial card infographic", fill=(102, 100, 90), font=small_font)
        draw.text((margin + card_w + gutter, y + label_h + card_h + 8), "generated from one content-spec: family AI assistant", fill=(102, 100, 90), font=small_font)

    out = args.out_dir / "reference_vs_sample_scene_contact.jpg"
    canvas.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
