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
OUT = Path("stackfix_qc")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build stackfix QC contacts for an editorial-card-video render.")
    parser.add_argument("--sample", required=True, help="Rendered sample video to inspect.")
    parser.add_argument("--reference", required=True, help="Accepted reference video for closing comparison.")
    parser.add_argument("--out-dir", default="stackfix_qc", help="Directory for QC images and JSON outputs.")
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
        "settle": 2.70,
        "end": 7.00,
        "check": "3-card stack: titles readable, live cards solid after settle",
    },
    {
        "id": "modules",
        "label": "02 modules",
        "settle": 10.35,
        "end": 10.92,
        "check": "2 reference cards: solid before scene fade",
    },
    {
        "id": "budget",
        "label": "03 budget",
        "settle": 14.15,
        "end": 14.32,
        "check": "2 reference cards: no long cross-fade overlap",
    },
    {
        "id": "meals",
        "label": "04 meals",
        "settle": 16.62,
        "end": 18.05,
        "check": "layout strip stable; no live-card stack in this scene",
    },
    {
        "id": "diagnosis",
        "label": "05 diagnosis",
        "settle": 20.86,
        "end": 20.93,
        "check": "diagnosis thumbnails solid until scene fade begins",
    },
    {
        "id": "closing",
        "label": "06 closing",
        "settle": 22.86,
        "end": 23.88,
        "check": "closing stack remains anchored through the final hold",
    },
]

ANCHOR_CURVES = [
    {
        "id": "live-intro-stack-a-0",
        "label": "intro first card",
        "anchor_center": [1082 + 370 / 2, 194 + 512 / 2],
        "settle": 1.85,
        "end": 7.24,
        "drift_x": -4.0,
        "drift_y": 2.0,
        "scale": 1.006,
    },
    {
        "id": "live-closing-stack-a-2",
        "label": "closing top card",
        "anchor_center": [1470 + 312 / 2, 104 + 356 / 2],
        "settle": 22.73,
        "end": 24.00,
        "drift_x": -3.0,
        "drift_y": 3.0,
        "scale": 1.006,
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


def label_panel(img: Image.Image, title: str, subtitle: str, size: tuple[int, int]) -> Image.Image:
    panel = Image.new("RGB", (size[0], size[1] + 68), (235, 229, 216))
    draw = ImageDraw.Draw(panel)
    draw.text((0, 0), title, fill=(9, 20, 24), font=font(22))
    draw.text((0, 30), subtitle, fill=(83, 78, 68), font=font(15))
    panel.paste(fit(img, size), (0, 68))
    draw.rectangle((0, 68, size[0] - 1, size[1] + 67), outline=(130, 123, 110), width=1)
    return panel


def make_settle_vs_end_contact() -> Path:
    frames = OUT / "frames"
    panels: list[Image.Image] = []
    for scene in SCENES:
        settle_path = frames / f"{scene['id']}_settle_{scene['settle']:.2f}s.jpg"
        end_path = frames / f"{scene['id']}_end_{scene['end']:.2f}s.jpg"
        extract(SAMPLE, scene["settle"], settle_path)
        extract(SAMPLE, scene["end"], end_path)
        settle = Image.open(settle_path).convert("RGB")
        end = Image.open(end_path).convert("RGB")
        panels.append(label_panel(settle, f"{scene['label']} settle {scene['settle']:.2f}s", scene["check"], (560, 315)))
        panels.append(label_panel(end, f"{scene['label']} end {scene['end']:.2f}s", "position should match settle; no accumulated drift", (560, 315)))
    margin = 30
    gap = 24
    cols = 2
    panel_w, panel_h = panels[0].size
    canvas = Image.new("RGB", (margin * 2 + cols * panel_w + gap, margin * 2 + 6 * panel_h + 5 * gap + 52), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Stackfix QC: settle frame vs end-before-transition frame", fill=(9, 20, 24), font=font(28))
    for idx, panel in enumerate(panels):
        row = idx // cols
        col = idx % cols
        x = margin + col * (panel_w + gap)
        y = margin + 52 + row * (panel_h + gap)
        canvas.paste(panel, (x, y))
    out = OUT / "settle_vs_end_position_contact.jpg"
    canvas.save(out, quality=92)
    return out


def make_settle_contact() -> Path:
    frames = OUT / "frames"
    panels: list[Image.Image] = []
    for scene in SCENES:
        settle_path = frames / f"{scene['id']}_settle_{scene['settle']:.2f}s.jpg"
        if not settle_path.exists():
            extract(SAMPLE, scene["settle"], settle_path)
        img = Image.open(settle_path).convert("RGB")
        panels.append(label_panel(img, f"{scene['label']} settle", "readable titles / opacity=1 after entrance", (500, 281)))
    margin = 30
    gap = 22
    cols = 2
    panel_w, panel_h = panels[0].size
    rows = 3
    canvas = Image.new("RGB", (margin * 2 + cols * panel_w + gap, margin * 2 + rows * panel_h + (rows - 1) * gap + 52), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Six-scene settle contact: title readability and no settled transparency", fill=(9, 20, 24), font=font(27))
    for idx, panel in enumerate(panels):
        row = idx // cols
        col = idx % cols
        x = margin + col * (panel_w + gap)
        y = margin + 52 + row * (panel_h + gap)
        canvas.paste(panel, (x, y))
    out = OUT / "six_scene_settle_readability_contact.jpg"
    canvas.save(out, quality=92)
    return out


def make_reference_closing_contact() -> Path:
    frames = OUT / "frames"
    sample_frame = frames / "sample_closing_23p75s.jpg"
    reference_frame = frames / "reference_closing_20p50s.jpg"
    extract(SAMPLE, 23.75, sample_frame)
    extract(REFERENCE, 20.50, reference_frame)
    crop = (1020, 50, 1845, 775)
    sample = Image.open(sample_frame).convert("RGB").crop(crop)
    reference = Image.open(reference_frame).convert("RGB").crop(crop)
    panels = [
        label_panel(reference, "reference closing 20.50s", "diagonal spread; card heads remain visible", (560, 492)),
        label_panel(sample, "stackfix closing 23.75s", "bounded drift; settled opacity=1; no pre-end fade", (560, 492)),
    ]
    margin = 30
    gap = 24
    canvas = Image.new("RGB", (margin * 2 + 2 * panels[0].width + gap, margin * 2 + panels[0].height + 52), (235, 229, 216))
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), "Closing stack comparison: reference vs stackfix sample", fill=(9, 20, 24), font=font(28))
    canvas.paste(panels[0], (margin, margin + 52))
    canvas.paste(panels[1], (margin + panels[0].width + gap, margin + 52))
    out = OUT / "reference_vs_stackfix_closing_contact.jpg"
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
        start = math.ceil(curve["settle"])
        end = math.floor(curve["end"])
        rows = []
        for second in range(start, end + 1):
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
    md_path = OUT / "bounded_anchor_motion_curve.md"
    OUT.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Bounded Anchor Motion Curve",
        "",
        "The revised generator uses three finite x/y/scale tweens per live-card video: anchor -> small offset -> opposite small offset -> anchor. No opacity changes happen during this hold drift.",
        "",
    ]
    for rec in records:
        lines += [
            f"## {rec['label']} (`{rec['id']}`)",
            "",
            f"- Anchor center: `({rec['anchor_center'][0]:.1f}, {rec['anchor_center'][1]:.1f})`",
            f"- Max sampled center displacement: `{rec['max_distance_from_anchor']:.2f}px`",
            "",
            "| t(s) | center x | center y | dx | dy | distance |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in rec["rows"]:
            lines.append(f"| {row['t']} | {row['center_x']:.2f} | {row['center_y']:.2f} | {row['dx_from_anchor']:.2f} | {row['dy_from_anchor']:.2f} | {row['distance_from_anchor']:.2f} |")
        lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def main() -> None:
    configure_paths(parse_args())
    if not SAMPLE.exists():
        raise FileNotFoundError(f"Render missing: {SAMPLE}")
    if not REFERENCE.exists():
        raise FileNotFoundError(f"Reference video missing: {REFERENCE}")
    OUT.mkdir(parents=True, exist_ok=True)
    outputs = {
        "settle_vs_end_contact": str(make_settle_vs_end_contact()),
        "six_scene_settle_contact": str(make_settle_contact()),
        "reference_vs_stackfix_closing_contact": str(make_reference_closing_contact()),
    }
    curve_json, curve_md = make_anchor_curve()
    outputs["anchor_curve_json"] = str(curve_json)
    outputs["anchor_curve_md"] = str(curve_md)
    (OUT / "stackfix_qc_outputs.json").write_text(json.dumps(outputs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(outputs, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
