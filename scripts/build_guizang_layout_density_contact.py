#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_ANNOTATED = SKILL_ROOT / "assets/reference-crops"

REFERENCE_BY_LAYOUT = {
    "single": ("photo-card-stack_crop_2p0s.png", "source: stacked editorial poster cards, 2.0s"),
    "triptych": ("layout-showcase-strip_crop_12p0s.png", "source: multi-layout strip / three-up rhythm, 12.0s"),
    "dark-bleed": ("long-video-diagnosis_crop_16p0s.png", "source: dense dark/media diagnosis layout, 16.0s"),
    "text": ("blue-list-reverse_crop_8p5s.png", "source: reverse block + list density, 8.5s"),
}

LAYOUT_NOTES = {
    "single": "single video card: issue/kicker/masthead/title/lead/video/list/footer",
    "triptych": "triptych card: three wells + 01/02/03 captions + editorial head/footer",
    "dark-bleed": "dark full-bleed: video background + overlay title/list/footer",
    "text": "pure editorial text card: stat + reverse block + dense list/footer",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a layout-density contact sheet for Guizang live cards.")
    parser.add_argument("--card-out", required=True, type=Path, help="Directory containing *_intra.mp4 / *_key.jpg card renders.")
    parser.add_argument("--manifest", required=True, type=Path, help="Guizang card manifest.json.")
    parser.add_argument("--out-dir", required=True, type=Path, help="QC output directory.")
    parser.add_argument("--annotated-dir", type=Path, default=DEFAULT_ANNOTATED, help="Reference crop directory.")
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


def fit_contain(img: Image.Image, box: tuple[int, int], bg=(244, 239, 229)) -> Image.Image:
    canvas = Image.new("RGB", box, bg)
    scale = min(box[0] / img.width, box[1] / img.height)
    size = (max(1, int(img.width * scale)), max(1, int(img.height * scale)))
    resized = img.resize(size, Image.Resampling.LANCZOS)
    canvas.paste(resized, ((box[0] - size[0]) // 2, (box[1] - size[1]) // 2))
    return canvas


def ensure_key(card_id: str, card_out: Path) -> Path:
    key = card_out / f"{card_id}_key.jpg"
    if key.exists():
        return key
    video = card_out / f"{card_id}_intra.mp4"
    if not video.exists():
        raise SystemExit(f"Missing card render: {video}")
    run([
        "ffmpeg",
        "-y",
        "-ss",
        "1.400",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        "-update",
        "1",
        str(key),
    ])
    return key


def main() -> None:
    args = parse_args()
    if not args.manifest.exists():
        raise SystemExit(f"Missing manifest: {args.manifest}")
    if not args.annotated_dir.exists():
        raise SystemExit(f"Missing annotated crop directory: {args.annotated_dir}")
    data = json.loads(args.manifest.read_text())
    cards = data["cards"]
    args.out_dir.mkdir(parents=True, exist_ok=True)

    row_h = 390
    margin = 28
    ref_w, our_w = 520, 300
    gap = 28
    width = margin * 2 + ref_w + gap + our_w + 330
    height = margin * 2 + 58 + row_h * len(cards)
    canvas = Image.new("RGB", (width, height), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title_font = font(26)
    label_font = font(18)
    small_font = font(14)

    draw.text(
        (margin, 18),
        "Guizang full-layout cards: source shape crop vs rebuilt card midframe",
        fill=(9, 20, 24),
        font=title_font,
    )

    y0 = margin + 58
    for idx, card in enumerate(cards):
        y = y0 + idx * row_h
        ref_file, ref_label = REFERENCE_BY_LAYOUT.get(card["layout"], REFERENCE_BY_LAYOUT["single"])
        ref_path = args.annotated_dir / ref_file
        if not ref_path.exists():
            raise SystemExit(f"Missing reference crop: {ref_path}")
        ref = fit_contain(Image.open(ref_path).convert("RGB"), (ref_w, 320))
        ours = fit_contain(Image.open(ensure_key(card["id"], args.card_out)).convert("RGB"), (our_w, 320))

        draw.text((margin, y), ref_label, fill=(45, 44, 40), font=small_font)
        draw.text((margin + ref_w + gap, y), f"ours: {card['id']} / {card['layout']}", fill=(9, 20, 24), font=label_font)
        draw.text((margin + ref_w + gap + our_w + 24, y), LAYOUT_NOTES.get(card["layout"], ""), fill=(45, 44, 40), font=small_font)
        draw.text((margin + ref_w + gap + our_w + 24, y + 26), f"title: {card.get('title', '')}", fill=(9, 20, 24), font=small_font)
        draw.text((margin + ref_w + gap + our_w + 24, y + 48), f"kicker: {card.get('kicker', '')}", fill=(9, 20, 24), font=small_font)
        draw.text((margin + ref_w + gap + our_w + 24, y + 70), f"footer: {card.get('footer', '')}", fill=(93, 88, 78), font=small_font)

        img_y = y + 38
        canvas.paste(ref, (margin, img_y))
        canvas.paste(ours, (margin + ref_w + gap, img_y))
        draw.rectangle((margin, img_y, margin + ref_w, img_y + 320), outline=(94, 88, 75), width=1)
        draw.rectangle((margin + ref_w + gap, img_y, margin + ref_w + gap + our_w, img_y + 320), outline=(94, 88, 75), width=1)
        draw.line((margin, y + row_h - 14, width - margin, y + row_h - 14), fill=(203, 194, 177), width=1)

    out = args.out_dir / "guizang_cards_layout_density_source_vs_render_contact.jpg"
    canvas.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
