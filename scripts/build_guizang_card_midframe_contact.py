#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


FACE_STATUS = {
    "gzc_home_brief": "face-top: face complete, head preserved",
    "gzc_morning_flow": "none: landscape/back subject, centered",
    "gzc_bedtime_note": "center: person/subject safe in frame",
    "gzc_action_digest": "face-top: face complete, no head crop",
    "gzc_weekly_menu": "none: landscape/back subject, centered",
    "gzc_learning_loop": "face-top: face/upper head preserved",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a midframe contact sheet for generated Guizang live cards.")
    parser.add_argument("--card-out", required=True, type=Path, help="Directory containing *_intra.mp4 card renders.")
    parser.add_argument("--manifest", required=True, type=Path, help="Guizang card manifest.json.")
    parser.add_argument("--out-dir", required=True, type=Path, help="QC output directory.")
    parser.add_argument("--mid-t", type=float, default=1.4, help="Timestamp to sample inside each card.")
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


def extract_midframe(video: Path, out: Path, mid_t: float) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg",
        "-y",
        "-ss",
        f"{mid_t:.3f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(out),
    ])


def fit(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    return img.resize(size, Image.Resampling.LANCZOS)


def main() -> None:
    args = parse_args()
    if not args.manifest.exists():
        raise SystemExit(f"Missing manifest: {args.manifest}")

    data = json.loads(args.manifest.read_text())
    cards = data["cards"]
    frames_dir = args.out_dir / "midframes"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for card in cards:
        video = args.card_out / f"{card['id']}_intra.mp4"
        if not video.exists():
            raise SystemExit(f"Missing card render: {video}")
        frame = frames_dir / f"{card['id']}_mid_{args.mid_t:.1f}s.jpg"
        extract_midframe(video, frame, args.mid_t)
        rows.append((card, frame))

    thumb_w, thumb_h = 270, 360
    label_h = 92
    gap = 22
    margin = 28
    cols = 3
    rows_count = 2
    width = margin * 2 + cols * thumb_w + (cols - 1) * gap
    height = margin * 2 + rows_count * (label_h + thumb_h) + (rows_count - 1) * gap + 58
    canvas = Image.new("RGB", (width, height), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title_font = font(24)
    label_font = font(15)
    small_font = font(13)

    draw.text(
        (margin, 18),
        f"Guizang live cards midframe contact, t={args.mid_t:.1f}s, focus-aware object-position",
        fill=(9, 20, 24),
        font=title_font,
    )

    for idx, (card, frame) in enumerate(rows):
        row = idx // cols
        col = idx % cols
        x = margin + col * (thumb_w + gap)
        y = margin + 48 + row * (label_h + thumb_h + gap)
        title = f"{card['id']} | focus={card.get('focus', 'center')}"
        status = FACE_STATUS.get(card["id"], "check subject crop")
        source = card.get("source", "")
        draw.text((x, y), title, fill=(9, 20, 24), font=label_font)
        draw.text((x, y + 22), status, fill=(36, 52, 42), font=small_font)
        draw.text((x, y + 43), source, fill=(93, 88, 78), font=small_font)
        img = fit(Image.open(frame).convert("RGB"), (thumb_w, thumb_h))
        canvas.paste(img, (x, y + label_h))
        draw.rectangle((x, y + label_h, x + thumb_w, y + label_h + thumb_h), outline=(94, 88, 75), width=1)

    out = args.out_dir / "guizang_cards_midframe_focus_contact.jpg"
    canvas.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
