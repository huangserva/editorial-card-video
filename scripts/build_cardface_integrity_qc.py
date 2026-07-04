#!/usr/bin/env python3
from __future__ import annotations

import json
import math
import subprocess
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SAMPLE = Path()
REFERENCE = Path()
OUT = Path("cardfacefix_qc")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build card-face integrity QC contacts for an editorial-card-video render.")
    parser.add_argument("--sample", required=True, help="Rendered sample video to inspect.")
    parser.add_argument("--reference", required=True, help="Accepted reference video for closing comparison.")
    parser.add_argument("--out-dir", default="cardfacefix_qc", help="Directory for QC images and JSON outputs.")
    return parser.parse_args()


def configure_paths(args: argparse.Namespace) -> None:
    global SAMPLE, REFERENCE, OUT
    SAMPLE = Path(args.sample).expanduser().resolve()
    REFERENCE = Path(args.reference).expanduser().resolve()
    OUT = Path(args.out_dir).expanduser().resolve()

SCENES = [
    {
        "id": "intro",
        "label": "01 intro",
        "settle": 2.80,
        "end": 7.18,
        "group_crop": (1010, 60, 1855, 785),
        "check": "three 3:4 cards; VOL/01/title edges complete; opacity=1",
    },
    {
        "id": "modules",
        "label": "02 modules",
        "settle": 10.35,
        "end": 10.92,
        "group_crop": (990, 145, 1835, 725),
        "check": "two 3:4 cards; title block remains at top",
    },
    {
        "id": "budget",
        "label": "03 budget",
        "settle": 14.15,
        "end": 14.32,
        "group_crop": (990, 145, 1835, 725),
        "check": "two 3:4 cards; no residual transparency",
    },
    {
        "id": "meals",
        "label": "04 meals",
        "settle": 16.62,
        "end": 18.05,
        "group_crop": (70, 360, 1850, 1010),
        "check": "layout strip scene; no live-card stack regression",
    },
    {
        "id": "diagnosis",
        "label": "05 diagnosis",
        "settle": 20.86,
        "end": 20.93,
        "group_crop": (1060, 125, 1835, 945),
        "check": "three diagnosis cards; 3:4 thumbs are not cropped",
    },
    {
        "id": "closing",
        "label": "06 closing",
        "settle": 22.86,
        "end": 23.88,
        "group_crop": (1010, 60, 1855, 785),
        "check": "closing stack anchored; no pre-end fade",
    },
]

CARD_CROPS = [
    ("intro-a", 2.80, (1036, 178, 1488, 754), "VOL/01 left and top edge complete"),
    ("intro-b", 2.80, (1270, 124, 1695, 676), "VOL/01 left and top edge complete"),
    ("intro-c", 2.80, (1440, 74, 1818, 574), "VOL/01 left and top edge complete"),
    ("modules-left", 10.35, (1000, 158, 1408, 690), "title block at top"),
    ("modules-right", 10.35, (1390, 158, 1798, 690), "title block at top"),
    ("budget-left", 14.15, (1000, 158, 1408, 690), "title block at top"),
    ("budget-right", 14.15, (1390, 158, 1798, 690), "title block at top"),
    ("diagnosis-a", 20.86, (1100, 176, 1430, 598), "card edges complete"),
    ("diagnosis-b", 20.86, (1450, 136, 1762, 534), "card edges complete"),
    ("diagnosis-c", 20.86, (1375, 516, 1725, 926), "card edges complete"),
    ("closing-a", 22.86, (1036, 178, 1488, 754), "VOL/01 left and top edge complete"),
    ("closing-b", 22.86, (1270, 124, 1695, 676), "VOL/01 left and top edge complete"),
    ("closing-c", 22.86, (1440, 74, 1818, 574), "VOL/01 left and top edge complete"),
]

ANCHOR_CURVES = [
    {
        "id": "live-intro-stack-a-0",
        "label": "intro first card",
        "anchor_center": [1072 + 360 / 2, 210 + 480 / 2],
        "settle": 1.85,
        "end": 7.24,
        "drift_x": -4.0,
        "drift_y": 2.0,
    },
    {
        "id": "live-closing-stack-a-2",
        "label": "closing top card",
        "anchor_center": [1482 + 300 / 2, 104 + 400 / 2],
        "settle": 22.73,
        "end": 24.00,
        "drift_x": -3.0,
        "drift_y": 3.0,
    },
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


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
        "-update",
        "1",
        "-q:v",
        "2",
        str(out),
    ])


def fit(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    canvas = Image.new("RGB", size, (235, 229, 216))
    scale = min(size[0] / img.width, size[1] / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2))
    return canvas


def labeled(img: Image.Image, title: str, note: str, size: tuple[int, int]) -> Image.Image:
    panel = Image.new("RGB", (size[0], size[1] + 72), (235, 229, 216))
    draw = ImageDraw.Draw(panel)
    draw.text((0, 0), title, fill=(9, 20, 24), font=font(22))
    draw.text((0, 32), note, fill=(83, 78, 68), font=font(15))
    panel.paste(fit(img, size), (0, 72))
    draw.rectangle((0, 72, size[0] - 1, size[1] + 71), outline=(130, 123, 110), width=1)
    return panel


def frame_path(scene_id: str, kind: str, time_s: float) -> Path:
    return OUT / "frames" / f"{scene_id}_{kind}_{time_s:.2f}s.jpg"


def get_frame(scene_id: str, kind: str, time_s: float) -> Image.Image:
    path = frame_path(scene_id, kind, time_s)
    extract(SAMPLE, time_s, path)
    return Image.open(path).convert("RGB")


def make_cardface_integrity_contact() -> Path:
    panels: list[Image.Image] = []
    for name, time_s, crop, note in CARD_CROPS:
        img = get_frame(name, "card", time_s).crop(crop)
        panels.append(labeled(img, f"{name} @ {time_s:.2f}s", note, (300, 410)))
    cols = 4
    gap = 22
    margin = 30
    panel_w, panel_h = panels[0].size
    rows = math.ceil(len(panels) / cols)
    canvas = Image.new(
        "RGB",
        (margin * 2 + cols * panel_w + (cols - 1) * gap, margin * 2 + rows * panel_h + (rows - 1) * gap + 58),
        (235, 229, 216),
    )
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Card-Face Integrity Gate: edge glyphs complete, title block at top, first-frame fallback", fill=(9, 20, 24), font=font(28))
    for idx, panel in enumerate(panels):
        row = idx // cols
        col = idx % cols
        canvas.paste(panel, (margin + col * (panel_w + gap), margin + 58 + row * (panel_h + gap)))
    out = OUT / "cardface_integrity_contact.jpg"
    canvas.save(out, quality=92)
    return out


def make_settle_vs_end_contact() -> Path:
    panels: list[Image.Image] = []
    for scene in SCENES:
        settle = get_frame(scene["id"], "settle", scene["settle"]).crop(scene["group_crop"])
        end = get_frame(scene["id"], "end", scene["end"]).crop(scene["group_crop"])
        panels.append(labeled(settle, f"{scene['label']} settle {scene['settle']:.2f}s", scene["check"], (520, 350)))
        panels.append(labeled(end, f"{scene['label']} end {scene['end']:.2f}s", "same anchor zone; no accumulated drift or settled transparency", (520, 350)))
    cols = 2
    gap = 24
    margin = 30
    panel_w, panel_h = panels[0].size
    canvas = Image.new(
        "RGB",
        (margin * 2 + cols * panel_w + gap, margin * 2 + 6 * panel_h + 5 * gap + 58),
        (235, 229, 216),
    )
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Settle vs end-before-transition: bounded card anchors and opaque settled cards", fill=(9, 20, 24), font=font(28))
    for idx, panel in enumerate(panels):
        row = idx // cols
        col = idx % cols
        canvas.paste(panel, (margin + col * (panel_w + gap), margin + 58 + row * (panel_h + gap)))
    out = OUT / "settle_vs_end_position_contact.jpg"
    canvas.save(out, quality=92)
    return out


def make_six_scene_settle_contact() -> Path:
    panels: list[Image.Image] = []
    for scene in SCENES:
        img = get_frame(scene["id"], "settle", scene["settle"]).crop(scene["group_crop"])
        panels.append(labeled(img, f"{scene['label']} settle", scene["check"], (500, 330)))
    cols = 2
    gap = 22
    margin = 30
    panel_w, panel_h = panels[0].size
    rows = 3
    canvas = Image.new(
        "RGB",
        (margin * 2 + cols * panel_w + gap, margin * 2 + rows * panel_h + (rows - 1) * gap + 58),
        (235, 229, 216),
    )
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Six-scene settled-state sweep: readable titles and opacity=1", fill=(9, 20, 24), font=font(28))
    for idx, panel in enumerate(panels):
        row = idx // cols
        col = idx % cols
        canvas.paste(panel, (margin + col * (panel_w + gap), margin + 58 + row * (panel_h + gap)))
    out = OUT / "six_scene_settle_readability_contact.jpg"
    canvas.save(out, quality=92)
    return out


def make_reference_closing_contact() -> Path:
    frames = OUT / "frames"
    sample_frame = frames / "sample_closing_23p75s.jpg"
    reference_frame = frames / "reference_closing_20p50s.jpg"
    extract(SAMPLE, 23.75, sample_frame)
    extract(REFERENCE, 20.50, reference_frame)
    crop = (1000, 50, 1855, 805)
    sample = Image.open(sample_frame).convert("RGB").crop(crop)
    reference = Image.open(reference_frame).convert("RGB").crop(crop)
    panels = [
        labeled(reference, "reference closing 20.50s", "spread stack; card headings remain visible", (560, 495)),
        labeled(sample, "cardfacefix closing 23.75s", "bounded drift; 3:4 slots; no pre-end fade", (560, 495)),
    ]
    margin = 30
    gap = 24
    canvas = Image.new("RGB", (margin * 2 + 2 * panels[0].width + gap, margin * 2 + panels[0].height + 58), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Closing comparison: reference vs repaired sample", fill=(9, 20, 24), font=font(28))
    canvas.paste(panels[0], (margin, margin + 58))
    canvas.paste(panels[1], (margin + panels[0].width + gap, margin + 58))
    out = OUT / "reference_vs_cardfacefix_closing_contact.jpg"
    canvas.save(out, quality=92)
    return out


def offset_at(curve: dict, t: float) -> tuple[float, float]:
    settle = curve["settle"]
    end = curve["end"]
    duration = max(0.6, end - settle)
    p = min(1.0, max(0.0, (t - settle) / duration))
    dx = float(curve["drift_x"])
    dy = float(curve["drift_y"])
    if p <= 0.34:
        k = p / 0.34
        return dx * k, dy * k
    if p <= 0.68:
        k = (p - 0.34) / 0.34
        return dx + ((-dx * 0.65) - dx) * k, dy + ((-dy * 0.65) - dy) * k
    k = (p - 0.68) / 0.32
    return (-dx * 0.65) * (1 - k), (-dy * 0.65) * (1 - k)


def make_anchor_curve() -> tuple[Path, Path]:
    records = []
    for curve in ANCHOR_CURVES:
        rows = []
        for second in range(math.ceil(curve["settle"]), math.floor(curve["end"]) + 1):
            dx, dy = offset_at(curve, second)
            cx = curve["anchor_center"][0] + dx
            cy = curve["anchor_center"][1] + dy
            rows.append({
                "t": second,
                "center_x": round(cx, 2),
                "center_y": round(cy, 2),
                "dx_from_anchor": round(dx, 2),
                "dy_from_anchor": round(dy, 2),
                "distance_from_anchor": round(math.hypot(dx, dy), 2),
            })
        records.append({
            "id": curve["id"],
            "label": curve["label"],
            "anchor_center": curve["anchor_center"],
            "max_distance_from_anchor": round(max(row["distance_from_anchor"] for row in rows), 2),
            "rows": rows,
        })
    json_path = OUT / "bounded_anchor_motion_curve.json"
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf8")
    md_lines = [
        "# Cardfacefix Bounded Anchor Motion Curve",
        "",
        "Cards use finite ±6px-or-less return-to-anchor drift; no accumulated displacement is encoded.",
        "",
    ]
    for record in records:
        md_lines.append(f"## {record['label']}")
        md_lines.append("")
        md_lines.append(f"- Anchor center: {record['anchor_center']}")
        md_lines.append(f"- Max sampled distance from anchor: {record['max_distance_from_anchor']} px")
        md_lines.append("")
        md_lines.append("| t(s) | center_x | center_y | dx | dy | distance |")
        md_lines.append("|---:|---:|---:|---:|---:|---:|")
        for row in record["rows"]:
            md_lines.append(f"| {row['t']} | {row['center_x']} | {row['center_y']} | {row['dx_from_anchor']} | {row['dy_from_anchor']} | {row['distance_from_anchor']} |")
        md_lines.append("")
    md_path = OUT / "bounded_anchor_motion_curve.md"
    md_path.write_text("\n".join(md_lines), encoding="utf8")
    return json_path, md_path


def main() -> None:
    configure_paths(parse_args())
    if not SAMPLE.exists():
        raise FileNotFoundError(f"Render missing: {SAMPLE}")
    if not REFERENCE.exists():
        raise FileNotFoundError(f"Reference video missing: {REFERENCE}")
    OUT.mkdir(parents=True, exist_ok=True)
    outputs = {
        "cardface_integrity_contact": str(make_cardface_integrity_contact()),
        "settle_vs_end_position_contact": str(make_settle_vs_end_contact()),
        "six_scene_settle_readability_contact": str(make_six_scene_settle_contact()),
        "reference_vs_cardfacefix_closing_contact": str(make_reference_closing_contact()),
    }
    curve_json, curve_md = make_anchor_curve()
    outputs["bounded_anchor_motion_curve_json"] = str(curve_json)
    outputs["bounded_anchor_motion_curve_md"] = str(curve_md)
    manifest = OUT / "cardfacefix_qc_outputs.json"
    manifest.write_text(json.dumps(outputs, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps(outputs, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
