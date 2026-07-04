# Live Media Rules

The card media must feel alive inside the paper layout. A still poster does not pass.

## Focus Tags

Use these focus tags in `media.focus`:
- `face-top`: talking-head or portrait footage. Preserves upper head and avoids center-cover crop.
- `center-top`: subject is slightly high but not a close face.
- `center`: balanced subject.
- `none`: scenery, abstract motion, or no face-critical crop.

## Dense Keyframes

HyperFrames seeking can freeze sparse-GOP footage. Prepare card clips with dense keyframes:
```bash
ffmpeg -i input.mp4 -an -c:v libx264 -crf 18 -preset medium \
  -g 12 -keyint_min 12 -sc_threshold 0 -pix_fmt yuv420p output.mp4
```

## Clip Windows

Pick 3-5s windows with:
- stable composition
- no flash cuts
- visible movement inside the first second
- loop-friendly start/end when possible
- no static first frame that makes entry look like a poster

## Well Alignment

The video well must align to the paper card's intended well. Do not paste a video as a floating rectangle over the layout.

Current accepted C-route well ratios:
- Single-video card: well height / card height = `0.315`.
- Triptych card: combined well height / card height = `0.342`.
- Dark full-bleed card: media coverage ratio = `1.0`.

QC should prove:
- media is inside bounds
- subject is not cropped
- movement exists inside the well
- motion does not overwhelm surrounding text

## Slot & Layer Rules (hard constraints, added 2026-07-04)

- Card slot aspect ratio is LOCKED to the card texture's native aspect (3:4). Readable-zone protection and stacking offsets may only translate slots, never resize/reshape them.
- Video texture fill must never crop text: use exact-aspect slots; `contain` if aspects ever mismatch; `cover` into non-native slots is forbidden.
- Fallback card face = first frame of the card video texture (extract via ffmpeg), or hidden. Never a differently-laid-out HTML face.
- Continuous drift = bounded oscillation around each slot's anchor (±6px, returns to anchor); opacity locked to 1 after settle; batch-swap crossfade ≤0.5s; no pre-end fade on the closing stack.
- C-route card faces use taller wells, optional right-side `aside` marginal notes, and looser feature-magazine spacing. Do not remove those to regain cramped earlier layouts.
