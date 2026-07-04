# QC Checklist

Run the gates that match the task. Do not deliver on visual memory alone.

## Required Deliverables

- Final MP4 absolute path
- MD5
- ffprobe summary: dimensions, fps, duration, audio stream
- Render/project output path
- QC artifacts path

## Visual Gates

1. Paper/editorial style
   - warm paper background
   - Swiss grid
   - blue/red accent discipline
   - visible typographic hierarchy

2. Live-card motion
   - card-region frame-to-frame MAD should be near the accepted live-media band, about `14` for the main right-side crop.
   - if the content is intentionally quiet, explain why the MAD is lower and provide a strip proving actual motion.

3. Subject safety
   - faces remain complete in `face-top` wells
   - no center-cover head crop
   - no placeholder blocks

4. Layout density
   - well proportions match the source card anatomy
   - card text does not overflow
   - dwell time is long enough to read

5. Entrance rhythm
   - current recipe values are the source of truth
   - cards should enter with the paper layout, not pop as unstyled media

## Useful Commands

```bash
python3 scripts/build_live_media_qc.py \
  --reference reference.mp4 \
  --sample final.mp4 \
  --out-dir qc/live_media

python3 scripts/build_guizang_card_midframe_contact.py \
  --card-out "$OUT/guizang_cards/output" \
  --manifest "$OUT/guizang_cards/manifest.json" \
  --out-dir "$OUT/qc/guizang_cards"

python3 scripts/build_guizang_layout_density_contact.py \
  --card-out "$OUT/guizang_cards/output" \
  --manifest "$OUT/guizang_cards/manifest.json" \
  --out-dir "$OUT/qc/guizang_cards"

python3 scripts/build_dwell_well_tuning_qc.py \
  --annotated-dir assets/reference-crops \
  --card-out "$OUT/guizang_cards/output" \
  --old-sample old_sample.mp4 \
  --new-sample final.mp4 \
  --out-dir "$OUT/qc/dwell_wells"

python3 scripts/build_stackfix_qc.py \
  --sample final.mp4 \
  --reference reference.mp4 \
  --out-dir "$OUT/qc/stackfix"

python3 scripts/build_cardface_integrity_qc.py \
  --sample final.mp4 \
  --reference reference.mp4 \
  --out-dir "$OUT/qc/cardfacefix"

python3 scripts/build_croute_threeway_contact.py \
  --experiments-dir experiments/guizang_native_vs_ours \
  --card-out "$OUT/guizang_cards/output" \
  --out-dir "$OUT/qc/cardfacefix"
```

## Card-Face Integrity Gate (MUST PASS — added 2026-07-04 after stackfix regression)

These checks exist because a drift-fix round silently broke card faces. They are non-negotiable for every render.

1. **Edge-character check (四边字符完整)**: sample frames from each scene; on every visible card verify the corner/edge glyphs are complete — `VOL.` not `OL.`, `01` not `1`, footer first letters present (`MEALS` not `EALS`, `WEEK` not `EEK`). Any clipped glyph = card well/slot is cropping the card texture = FAIL.
2. **Title-position check (标题区在顶部)**: every magazine card's kicker+title block must appear at the TOP of the card. A title appearing mid/bottom means layer misalignment (video texture vs fallback face composing a franken-card) = FAIL.
3. **Layer-consistency check (双层一致)**: the fallback card face MUST be the first frame of the card's video texture (or hidden entirely). Fallback and video layers with different layouts are forbidden — any misalignment then produces mixed-layout cards.
4. **Slot aspect lock (槽比例锁死)**: card slots are ALWAYS the card texture's native aspect (3:4 for magazine cards). Readable-zone / stacking adjustments may only move slots (position offsets), never reshape them. Fill mode must never crop text: prefer exact-aspect slots; `contain` as fallback — `cover` into a non-native-aspect slot is forbidden.
5. **Time-evolution check (随时间演化)**: for every scene with持续动画, compare the settle frame vs the end-before-transition frame at the same coordinates (cards must not migrate), AND check per-second center displacement stays within the bounded-drift rule (±6px oscillation around anchor, no accumulation).
6. **Regression sweep (回归检查)**: every fix round must re-run ALL previously passed checks on the new render — fixing A must not break B. A gate is only passed when the full checklist passes, not just the item this round targeted.
