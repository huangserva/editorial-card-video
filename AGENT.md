# editorial-card-video Agent Notes

This skill packages a production pipeline, not a design prompt.

Rules:
- Start from a `content-spec.json`; do not freestyle card content directly in HTML.
- Reuse `assets/components`, `assets/card_media_pack`, and the scripts here before writing new code.
- Keep output isolated under the caller-provided `--out-dir`.
- Do not write back into the source recipe/sample directories.
- Treat current timing and ratio values as recipe-current, not immutable law; sync from the active production recipe when Orchestrator asks.
- Gate with motion/contact evidence, not screenshots alone.

Minimum delivery:
- final MP4 path, MD5, ffprobe
- rendered project path
- live-card output path
- QC artifacts and metric summary
- note any spec text that exceeded length guidance
