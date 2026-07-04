# Content Spec Guide

Use `content-spec.schema.json` as the contract. The generator expects six scenes and a 1920x1080 / 24fps / 18-24s output.

## Copy Length Boundaries

These boundaries came from the accepted sample and code-review pass:
- Main Chinese title: 8-11 Chinese characters per line. Split into two lines instead of making one long line.
- Body paragraph: 38-48 Chinese characters.
- Card title: 4-7 Chinese characters.
- Card caption / description: 8-14 Chinese characters.
- Card `aside`: 8-18 Chinese characters; write it like a marginal editor note, not a second body paragraph.
- Kicker: short uppercase English, usually 1-3 words.
- Numbered row desc: one compact sentence, no wrap-heavy paragraphs.

If a line exceeds the boundary, shorten the copy before touching CSS.

## Six Scene Shape

The default six beats are:
1. `intro`
2. `platform-rules`
3. `information-budget`
4. `material-layouts`
5. `long-video-diagnosis`
6. `closing-principles`

Keep the scene count at six unless the generator and schema are changed together.

## BGM

For final work, prefer `meta.bgm.mode = "external-window"` with a real music file and a deliberate window. The accepted sample uses a `24s` window with `fadeIn`, `fadeOut`, and `targetLufs`.

For portable smoke tests, use:
```json
"bgm": {
  "mode": "generated-ambient",
  "description": "Portable smoke-test fallback."
}
```

The fallback is not a production-quality music bed.

## Live Card Fields

Use `media.focus` on every video-backed card:
- `face-top` for people/talking heads.
- `center-top` for subjects slightly high in frame.
- `center` for balanced subjects.
- `none` for scenery or abstract motion.

Use `aside` when the card face needs the final C-route marginal note. Keep it short enough to read vertically beside the media well.
