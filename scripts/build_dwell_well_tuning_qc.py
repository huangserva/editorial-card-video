#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
ANNOTATED = SKILL_ROOT / "assets/reference-crops"
CARD_OUT = Path("editorial-card-video-output/guizang_cards/output")
OLD_SAMPLE = Path("__missing_old_sample__.mp4")
NEW_SAMPLE = Path("__missing_new_sample__.mp4")
OUT = Path("dwell_wells_qc")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build dwell and video-well tuning QC contacts.")
    parser.add_argument("--annotated-dir", default=str(ANNOTATED), help="Directory containing measured reference crop images.")
    parser.add_argument("--card-out", default=str(CARD_OUT), help="Directory containing rendered Guizang card keyframes.")
    parser.add_argument("--old-sample", default=str(OLD_SAMPLE), help="Optional old sample video for same-scene comparison.")
    parser.add_argument("--new-sample", default=str(NEW_SAMPLE), help="Optional new sample video for same-scene comparison.")
    parser.add_argument("--out-dir", default=str(OUT), help="Directory for QC images and reports.")
    return parser.parse_args()


def configure_paths(args: argparse.Namespace) -> None:
    global ANNOTATED, CARD_OUT, OLD_SAMPLE, NEW_SAMPLE, OUT
    ANNOTATED = Path(args.annotated_dir).expanduser().resolve()
    CARD_OUT = Path(args.card_out).expanduser().resolve()
    OLD_SAMPLE = Path(args.old_sample).expanduser().resolve()
    NEW_SAMPLE = Path(args.new_sample).expanduser().resolve()
    OUT = Path(args.out_dir).expanduser().resolve()


REFERENCE_MEASUREMENTS = [
    {
        "id": "reference_single_stack_2s",
        "label": "reference single video card, 2.0s left poster",
        "file": "photo-card-stack_crop_2p0s.png",
        "card_bbox": [8, 87, 340, 528],
        "well_bbox": [36, 216, 289, 391],
        "shape": "single-video",
    },
    {
        "id": "reference_triptych_stack_2s",
        "label": "reference triptych card, 2.0s right poster",
        "file": "photo-card-stack_crop_2p0s.png",
        "card_bbox": [420, 148, 751, 588],
        "well_bbox": [448, 306, 724, 455],
        "shape": "triptych-union",
    },
    {
        "id": "reference_single_diagnosis_16s",
        "label": "reference compact single card, 16.0s lower poster",
        "file": "long-video-diagnosis_crop_16p0s.png",
        "card_bbox": [792, 439, 1123, 882],
        "well_bbox": [818, 572, 1085, 682],
        "shape": "single-video-compact",
    },
    {
        "id": "reference_dark_full_bleed_16s",
        "label": "reference dark full-bleed card, 16.0s lower right",
        "file": "long-video-diagnosis_crop_16p0s.png",
        "card_bbox": [1146, 438, 1477, 882],
        "well_bbox": [1146, 438, 1477, 882],
        "shape": "dark-full-bleed",
    },
]


OUR_WELL_RATIOS = [
    {
        "shape": "single-video",
        "old_card": [0, 0, 720, 960],
        "old_well": [46, 396, 674, 640],
        "new_card": [0, 0, 720, 960],
        "new_well": [46, 346, 674, 648],
        "note": "single card video well height raised; issue/title/lead/list/footer retained",
        "key": "gzc_home_brief_key.jpg",
    },
    {
        "shape": "triptych-union",
        "old_card": [0, 0, 720, 960],
        "old_well": [46, 374, 674, 660],
        "new_card": [0, 0, 720, 960],
        "new_well": [46, 342, 674, 670],
        "note": "three wells keep width/gutters; height raised for stronger motion visibility",
        "key": "gzc_morning_flow_key.jpg",
    },
    {
        "shape": "dark-full-bleed",
        "old_card": [0, 0, 720, 960],
        "old_well": [0, 0, 720, 960],
        "new_card": [0, 0, 720, 960],
        "new_well": [0, 0, 720, 960],
        "note": "already full-bleed; unchanged",
        "key": "gzc_action_digest_key.jpg",
    },
]


DWELL_TABLE = [
    {
        "batch": "reference intro batch A",
        "entry_complete_s": 1.50,
        "exit_start_s": 3.88,
        "hold_s": 2.38,
        "basis": "8fps visual scan around the 1-4s poster-card stack; first batch is stable before the 4s swap",
    },
    {
        "batch": "reference intro batch B",
        "entry_complete_s": 4.10,
        "exit_start_s": 4.78,
        "hold_s": 0.68,
        "basis": "second batch appears during the in-scene swap and quickly transitions out",
    },
    {
        "batch": "old sample intro batch A",
        "entry_complete_s": 2.42,
        "exit_start_s": 3.47,
        "hold_s": 1.05,
        "basis": "layoutfix generator: localStart 0.88, 0.30s stagger, 0.94s entrance, swapAt 3.18",
    },
    {
        "batch": "old sample intro batch B",
        "entry_complete_s": 4.92,
        "exit_start_s": 4.14,
        "hold_s": 0.00,
        "basis": "second batch starts after 3.38s but the 4.6s scene is already ending",
    },
    {
        "batch": "new sample intro primary batch",
        "entry_complete_s": 2.42,
        "exit_start_s": 6.78,
        "hold_s": 4.36,
        "basis": "24s spec: intro duration 7.8s, holdPrimaryBatch true, no swap, card exit at scene end",
    },
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for item in [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]:
        try:
            return ImageFont.truetype(item, size)
        except Exception:
            pass
    return ImageFont.load_default()


def wh(bbox: list[int]) -> tuple[int, int]:
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def ratio(card: list[int], well: list[int]) -> dict[str, float]:
    cw, ch = wh(card)
    ww, whh = wh(well)
    return {
        "well_width_px": ww,
        "well_height_px": whh,
        "card_width_px": cw,
        "card_height_px": ch,
        "well_width_ratio": round(ww / cw, 3),
        "well_height_ratio": round(whh / ch, 3),
    }


def draw_bbox(draw: ImageDraw.ImageDraw, bbox: list[int], color: tuple[int, int, int], width: int = 4) -> None:
    for i in range(width):
        draw.rectangle((bbox[0] - i, bbox[1] - i, bbox[2] + i, bbox[3] + i), outline=color)


def annotated_reference_panels() -> list[tuple[str, Image.Image]]:
    panels: list[tuple[str, Image.Image]] = []
    for item in REFERENCE_MEASUREMENTS:
        image = Image.open(ANNOTATED / item["file"]).convert("RGB")
        draw = ImageDraw.Draw(image)
        draw_bbox(draw, item["card_bbox"], (255, 196, 55), 3)
        draw_bbox(draw, item["well_bbox"], (0, 93, 255), 4)
        panels.append((item["label"], image))
    return panels


def annotated_our_panels() -> list[tuple[str, Image.Image]]:
    panels: list[tuple[str, Image.Image]] = []
    for item in OUR_WELL_RATIOS:
        key = CARD_OUT / item["key"]
        if key.exists():
            image = Image.open(key).convert("RGB")
        else:
            image = Image.new("RGB", (720, 960), (238, 231, 218))
        draw = ImageDraw.Draw(image)
        draw_bbox(draw, item["new_card"], (255, 196, 55), 3)
        draw_bbox(draw, item["new_well"], (0, 93, 255), 4)
        panels.append((f"new {item['shape']}", image))
    return panels


def fit(img: Image.Image, box: tuple[int, int]) -> Image.Image:
    canvas = Image.new("RGB", box, (235, 229, 216))
    scale = min(box[0] / img.width, box[1] / img.height)
    size = (max(1, round(img.width * scale)), max(1, round(img.height * scale)))
    resized = img.resize(size, Image.Resampling.LANCZOS)
    canvas.paste(resized, ((box[0] - size[0]) // 2, (box[1] - size[1]) // 2))
    return canvas


def make_annotation_contact() -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    panels = annotated_reference_panels() + annotated_our_panels()
    cols = 2
    thumb = (520, 360)
    margin = 32
    row_h = 430
    width = margin * 2 + cols * thumb[0] + 30
    height = margin + 80 + ((len(panels) + 1) // cols) * row_h
    canvas = Image.new("RGB", (width, height), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title = font(28)
    small = font(16)
    draw.text((margin, 22), "Video-well measurement overlay: yellow=card, blue=media well", fill=(9, 20, 24), font=title)
    for idx, (label, image) in enumerate(panels):
        row = idx // cols
        col = idx % cols
        x = margin + col * (thumb[0] + 30)
        y = margin + 70 + row * row_h
        draw.text((x, y), label, fill=(9, 20, 24), font=small)
        canvas.paste(fit(image, thumb), (x, y + 28))
        draw.rectangle((x, y + 28, x + thumb[0], y + 28 + thumb[1]), outline=(92, 86, 75), width=1)
    out = OUT / "well_ratio_measurement_overlay_contact.jpg"
    canvas.save(out, quality=92)
    return out


def extract(video: Path, time_s: float, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg",
        "-y",
        "-ss",
        f"{time_s:.3f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(out),
    ])


def make_old_new_contact() -> Path | None:
    if not OLD_SAMPLE.exists() or not NEW_SAMPLE.exists():
        return None
    frame_dir = OUT / "old_new_frames"
    old_frame = frame_dir / "old_layoutfix_2p80s.jpg"
    new_frame = frame_dir / "new_dwell_wells_2p80s.jpg"
    extract(OLD_SAMPLE, 2.8, old_frame)
    extract(NEW_SAMPLE, 2.8, new_frame)
    crop = (1060, 80, 1805, 750)
    old_img = Image.open(old_frame).convert("RGB").crop(crop)
    new_img = Image.open(new_frame).convert("RGB").crop(crop)
    thumb = (640, 576)
    canvas = Image.new("RGB", (32 * 2 + thumb[0] * 2 + 24, 700), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    title = font(26)
    small = font(17)
    draw.text((32, 24), "Old vs new same-scene card crop, t=2.8s", fill=(9, 20, 24), font=title)
    draw.text((32, 64), "old layoutfix: smaller internal media wells", fill=(94, 88, 75), font=small)
    draw.text((32 + thumb[0] + 24, 64), "new dwell-wells: larger wells + longer hold", fill=(94, 88, 75), font=small)
    canvas.paste(fit(old_img, thumb), (32, 96))
    canvas.paste(fit(new_img, thumb), (32 + thumb[0] + 24, 96))
    out = OUT / "old_vs_new_same_scene_well_size_contact.jpg"
    canvas.save(out, quality=92)
    return out


def write_reports(annotation: Path, old_new: Path | None) -> None:
    ref = []
    for item in REFERENCE_MEASUREMENTS:
        ref.append({**item, **ratio(item["card_bbox"], item["well_bbox"])})
    ours = []
    for item in OUR_WELL_RATIOS:
        old_ratio = ratio(item["old_card"], item["old_well"])
        new_ratio = ratio(item["new_card"], item["new_well"])
        ours.append({
            "shape": item["shape"],
            "old": old_ratio,
            "new": new_ratio,
            "note": item["note"],
        })
    data = {
        "reference_measurements": ref,
        "our_measurements": ours,
        "dwell_table": DWELL_TABLE,
        "outputs": {
            "measurement_overlay": str(annotation),
            "old_new_contact": str(old_new) if old_new else None,
        },
    }
    (OUT / "well_ratio_and_dwell_measurements.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Live Card Dwell + Well Tuning Measurements",
        "",
        "## Video Well Ratio",
        "",
        "| Shape | Source | Well W/Card W | Well H/Card H | Pixel evidence |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for item in ref:
        lines.append(
            f"| {item['shape']} | {item['label']} | {item['well_width_ratio']:.3f} | {item['well_height_ratio']:.3f} | card={item['card_bbox']} well={item['well_bbox']} |"
        )
    for item in ours:
        lines.append(
            f"| {item['shape']} | old sample | {item['old']['well_width_ratio']:.3f} | {item['old']['well_height_ratio']:.3f} | CSS well={OUR_WELL_RATIOS[ours.index(item)]['old_well']} |"
        )
        lines.append(
            f"| {item['shape']} | new sample | {item['new']['well_width_ratio']:.3f} | {item['new']['well_height_ratio']:.3f} | CSS well={OUR_WELL_RATIOS[ours.index(item)]['new_well']} |"
        )
    lines += [
        "",
        "## Dwell Duration",
        "",
        "| Batch | Entry complete | Exit starts | Stable hold | Basis |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for item in DWELL_TABLE:
        lines.append(
            f"| {item['batch']} | {item['entry_complete_s']:.2f}s | {item['exit_start_s']:.2f}s | {item['hold_s']:.2f}s | {item['basis']} |"
        )
    lines += [
        "",
        f"- Measurement overlay: `{annotation}`",
        f"- Old/new well-size contact: `{old_new}`" if old_new else "- Old/new well-size contact: not generated yet because the new sample video is missing.",
    ]
    (OUT / "well_ratio_and_dwell_measurements.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    configure_paths(parse_args())
    OUT.mkdir(parents=True, exist_ok=True)
    annotation = make_annotation_contact()
    old_new = make_old_new_contact()
    write_reports(annotation, old_new)
    print(json.dumps({
        "measurement_overlay": str(annotation),
        "old_new_contact": str(old_new) if old_new else None,
        "report_md": str(OUT / "well_ratio_and_dwell_measurements.md"),
        "report_json": str(OUT / "well_ratio_and_dwell_measurements.json"),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
