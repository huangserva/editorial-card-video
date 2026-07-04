#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Same-frame crop in both 1920x1080 videos. This isolates the right-side card
# media wells / poster stack, avoiding paper background dilution while preserving
# the visible batch swap in the first scene.
DEFAULT_CROP = {"x": 1110, "y": 124, "w": 690, "h": 500}


def parse_crop(value: str) -> dict[str, int]:
    parts = [int(item) for item in value.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("crop must be x,y,w,h")
    return {"x": parts[0], "y": parts[1], "w": parts[2], "h": parts[3]}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Measure live-card region motion against a reference video.")
    parser.add_argument("--reference", required=True, type=Path, help="Reference video.")
    parser.add_argument("--sample", required=True, type=Path, help="Generated sample video.")
    parser.add_argument("--out-dir", required=True, type=Path, help="QC output directory.")
    parser.add_argument("--start", type=float, default=0.8, help="Analysis window start in seconds.")
    parser.add_argument("--duration", type=float, default=4.0, help="Analysis window duration in seconds.")
    parser.add_argument("--fps", type=int, default=8, help="Sampling FPS.")
    parser.add_argument("--crop", type=parse_crop, default=DEFAULT_CROP, help="Crop as x,y,w,h.")
    return parser.parse_args()


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def extract_frames(video: Path, prefix: str, out_dir: Path, start: float, duration: float, fps: int, crop: dict[str, int]) -> list[Path]:
    target = out_dir / "frames" / prefix
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)
    pattern = target / "frame_%04d.jpg"
    run([
        "ffmpeg",
        "-y",
        "-ss",
        f"{start:.3f}",
        "-t",
        f"{duration:.3f}",
        "-i",
        str(video),
        "-vf",
        f"fps={fps},crop={crop['w']}:{crop['h']}:{crop['x']}:{crop['y']}",
        "-q:v",
        "2",
        str(pattern),
    ])
    return sorted(target.glob("frame_*.jpg"))


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)


def mad_values(frames: list[Path]) -> list[float]:
    values: list[float] = []
    arrays = [load_rgb(path) for path in frames]
    for prev, cur in zip(arrays, arrays[1:]):
        values.append(float(np.mean(np.abs(cur - prev))))
    return values


def stats(values: list[float]) -> dict[str, float]:
    if not values:
        return {"mean": 0.0, "std": 0.0, "max": 0.0, "min": 0.0}
    arr = np.asarray(values, dtype=np.float32)
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr)),
        "max": float(np.max(arr)),
        "min": float(np.min(arr)),
    }


def make_strip(
    reference: list[Path],
    sample: list[Path],
    ref_stats: dict[str, float],
    sample_stats: dict[str, float],
    out_dir: Path,
    start: float,
    duration: float,
    fps: int,
    crop: dict[str, int],
) -> Path:
    thumb_w = 236
    thumb_h = round(thumb_w * crop["h"] / crop["w"])
    label_h = 60
    pair_gap = 10
    col_gap = 26
    row_gap = 22
    cols = 4
    rows = math.ceil(len(reference) / cols)
    cell_w = thumb_w * 2 + pair_gap
    cell_h = label_h + thumb_h
    margin = 30
    header_h = 118
    width = margin * 2 + cols * cell_w + (cols - 1) * col_gap
    height = header_h + margin + rows * cell_h + (rows - 1) * row_gap + margin
    canvas = Image.new("RGB", (width, height), (236, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title_font = font(30)
    small_font = font(17)
    tiny_font = font(14)
    draw.text((margin, 24), "Right-side live card region, 8fps dense crop strip", fill=(9, 20, 24), font=title_font)
    draw.text(
        (margin, 68),
        f"window {start:.1f}-{start + duration:.1f}s, crop x={crop['x']} y={crop['y']} w={crop['w']} h={crop['h']} | "
        f"reference MAD mean/max {ref_stats['mean']:.2f}/{ref_stats['max']:.2f}, "
        f"sample MAD mean/max {sample_stats['mean']:.2f}/{sample_stats['max']:.2f}",
        fill=(62, 61, 55),
        font=small_font,
    )

    for idx, (ref_path, sample_path) in enumerate(zip(reference, sample)):
        row = idx // cols
        col = idx % cols
        x = margin + col * (cell_w + col_gap)
        y = header_h + margin + row * (cell_h + row_gap)
        t = start + idx / fps
        draw.text((x, y), f"{t:04.2f}s  source", fill=(9, 20, 24), font=tiny_font)
        draw.text((x + thumb_w + pair_gap, y), "sample", fill=(9, 20, 24), font=tiny_font)
        ref_img = Image.open(ref_path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sample_img = Image.open(sample_path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        canvas.paste(ref_img, (x, y + label_h))
        canvas.paste(sample_img, (x + thumb_w + pair_gap, y + label_h))
        draw.rectangle((x, y + label_h, x + thumb_w, y + label_h + thumb_h), outline=(70, 68, 62), width=1)
        draw.rectangle((x + thumb_w + pair_gap, y + label_h, x + cell_w, y + label_h + thumb_h), outline=(70, 68, 62), width=1)

    out = out_dir / "reference_vs_sample_card_region_8fps_strip.jpg"
    canvas.save(out, quality=92)
    return out


def main() -> None:
    args = parse_args()
    if not args.reference.exists():
        raise SystemExit(f"Missing reference video: {args.reference}")
    if not args.sample.exists():
        raise SystemExit(f"Missing sample video: {args.sample}")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    reference_frames = extract_frames(args.reference, "reference", args.out_dir, args.start, args.duration, args.fps, args.crop)
    sample_frames = extract_frames(args.sample, "sample", args.out_dir, args.start, args.duration, args.fps, args.crop)
    count = min(len(reference_frames), len(sample_frames))
    reference_frames = reference_frames[:count]
    sample_frames = sample_frames[:count]
    ref_mad = mad_values(reference_frames)
    sample_mad = mad_values(sample_frames)
    ref_stats = stats(ref_mad)
    sample_stats = stats(sample_mad)
    strip = make_strip(reference_frames, sample_frames, ref_stats, sample_stats, args.out_dir, args.start, args.duration, args.fps, args.crop)
    result = {
        "reference": str(args.reference),
        "sample": str(args.sample),
        "window": {"start": args.start, "duration": args.duration, "fps": args.fps, "frame_count": count},
        "crop": args.crop,
        "reference_mad": {"values": ref_mad, **ref_stats},
        "sample_mad": {"values": sample_mad, **sample_stats},
        "outputs": {"strip": str(strip)},
    }
    out_json = args.out_dir / "card_region_mad.json"
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
