# Editorial card infographic style language

Measured reference: historical editorial-card source video `20260704-124904.mp4` from the production workstation. This path is provenance, not a runtime dependency.

Mode: Style-level + Analysis-only. This document extracts the design language and reusable rules. It is not an implementation spec and does not include renderer code.

## Source Facts

- MD5: `a91d440d98025d52355e378533368698`
- Video: H.264, `1920x1080`, `24fps`, `528` frames, video duration `22.000000s`
- Audio: AAC stereo, `48kHz`, `22.058667s`
- Frame evidence: `analysis/frames_halfsec_contact.jpg`
- Component evidence: `analysis/annotated/component_inventory_contact.jpg`
- Color sample data: `analysis/data/color_samples.json`

## Palette

All values below were sampled from decoded frames. Use them as target anchors rather than a strict single-pixel palette, because the source has paper texture, compression, and mild warm/cool lighting variation.

| Token | Hex | Evidence |
|---|---:|---|
| Paper background, warm field | `#EBE5D7` | `2.00s`, box `(1600,820)-(1840,1010)`, empty lower-right paper field |
| Paper background, cool field | `#F3F0E7` | `8.50s`, box `(1040,100)-(1280,260)`, empty upper-center field |
| Pale tile fill | `#E9E5D9` | `8.50s`, box `(134,662)-(480,763)`, list tile fill |
| Main title black | `#091418` | `2.00s`, dark glyph pixels in title box `(110,120)-(850,320)` |
| Body text black | `#252321` | `2.00s`, dark glyph pixels in body copy `(110,374)-(980,450)` |
| Kicker blue | `#2D42A5` | `2.00s`, blue glyph pixels in kicker `(110,86)-(520,110)` |
| Primary blue fill | `#002EA6` | `2.00s`, opening highlight bar `(115,520)-(1030,590)` |
| Blue accent stroke | `#022EA7` | `8.50s`, vertical rule `(112,656)-(122,918)` |
| Black reverse block | `#0C0B0A` | `8.50s`, reverse tile `(124,790)-(490,918)` |
| Reverse white text | `#EFEEE9` | `8.50s`, light glyph pixels in reverse tile `(150,822)-(405,877)` |
| Thin grey divider | `#B9B3A7` | `2.00s`, horizontal rule `(94,858)-(1840,862)` |
| Card outline grey | `#BCBBB7` | `8.50s`, dark low-percentile pixels on card border `(1376,291)-(1770,296)` |
| Caption grey | `#66645A` | `12.00s`, `SINGLE + TEXT` label glyphs `(110,1010)-(525,1035)` |
| Muted orange accent | `#D09778` | `8.50s`, orange emphasis on right card `(1405,375)-(1535,435)` |

### Color Rules

- Background is not pure white. Use a warm paper base around `#EBE5D7` to `#F3F0E7`, with subtle grain and grid lines.
- Primary text uses a near-black serif color, not flat CSS black. Target `#091418` for large titles and `#252321` for body copy.
- Blue is the only strong brand accent: `#002EA6` for bars/rules and a slightly lighter `#2D42A5` for small uppercase kicker labels.
- Black reverse tiles are nearly black (`#0C0B0A`) with off-white text (`#EFEEE9`).
- Lines are low-contrast warm grey (`#B9B3A7` / `#BCBBB7`). Avoid high-contrast chrome UI lines.

## Typography Behavior

Measurements are estimated from 1080p decoded frames and crop boxes. The likely visual language is high-contrast Songti/serif Chinese plus monospaced English micro-labels.

| Role | Size Estimate | Weight / Face | Behavior | Evidence |
|---|---:|---|---|---|
| English kicker | `20-24px`, all caps | Monospace, bold, wide tracking | Uppercase English, blue, letter-spaced `6-10px`; placed near top-left margin | `kicker-label_crop_2p0s.png`; glyph band about `18px` high |
| Hero Chinese title | `78-96px`, sometimes `110px+` | High-contrast Songti/serif, regular to semibold | Large black title, 1-2 lines, generous line-height; sometimes mixed with large blue English words | `hero-title-block_crop_2p0s.png`, `stat-pair_crop_5p5s.png` |
| Hero blue title word | `86-96px` | Serif, blue | Used as semantic highlight in title line, not decorative gradient | `2.00s` opening title, `Live Photo 更新` |
| Scene body copy | `30-38px` | Sans/Hei or low-contrast serif; medium weight | Short explanatory paragraph, 1-3 lines, `1.35-1.5` line-height | `2.00s`, box `(110,374)-(980,450)` |
| Stat digit | `150-170px` | Thin serif/sans numeric | Very large single number, paired with unit at baseline | `stat-pair_crop_5p5s.png` |
| Stat label | `26-32px` | Bold sans | Under number, black, direct and compact | `5.50s` stat pair |
| Layout caption | `26-30px` | Monospace, bold, all caps | English layout names, grey, tracking `6-10px` | `layout-showcase-strip_crop_12p0s.png` |
| Micro card copy | `8-14px` rendered inside screenshots | Light mono/sans | Kept as visual texture, not primary reading target | photo cards in `2.00s`, `16.00s` |

### Typography Rules

- Use a strong size contrast: kicker < body < title < stat digit.
- Titles have editorial confidence: no outlines, no glow, no drop shadow.
- English micro labels are uppercase and letter-spaced; Chinese titles are not tracked.
- Keep copy terse. Most scenes use one large thought and one supporting paragraph or component group.

## Layout Grid

The video uses a fixed 16:9 editorial board. At 1920x1080:

- Outer visual margin: about `95-115px` left/right and `70-75px` top.
- Content width: about `1740px` (`90%` of canvas), bounded by subtle top/bottom horizontal rules.
- Grid: faint vertical columns spaced roughly `150-165px`, with horizontal rules at the top and lower thirds.
- Primary text column: usually left `x=110`, width `760-920px`.
- Media/card area: usually right `x=960-1830`, with card stacks or comparison cards.
- Bottom strip: `y=858-995`, four equal columns with `~465px` width, separated by thin rules.

### Alignment Rules

- Top-left kicker aligns to the left margin and anchors each scene.
- Big titles sit under kicker with no card container.
- Media cards align to right grid columns, never centered as a hero image.
- Horizontal rules and blue strokes give structure; avoid rounded pills and shadows except in source-card screenshots.
- Leave large empty paper zones. The style depends on negative space, not full-bleed density.

## Motion Grammar

Evidence: `analysis/frames_dense/*_contact.jpg`

- Scene transitions are paper-wash fades: outgoing scene fades to near-empty paper, incoming scene fades up. Typical transition window is `0.6-1.0s`.
- Components enter by opacity and slight translation, not bouncy motion. Title and text fade up first, then supporting card/media groups appear.
- Stacked cards appear as staggered layers, usually right side first with overlap. The movement is subtle: fade/slide/settle, not springy. The 1.0-2.25s reference-card entrance samples support a `0.8-1.2s` entrance window with synchronized opacity and position, soft `power2`-style easing, and about `0.3s` stagger between layers.
- The right-side editorial cards are not static screenshots. Their image wells contain live video or live-photo style motion, and the first scene swaps the card group in-scene around the `4s` beat. Static frame comparison misses this signature.
- The right-side cards are full magazine mini-pages, not simple media tiles. A matching card face needs issue/VOL metadata, mono kicker, corner masthead, serif title/subtitle, lead paragraph, video/image well, numbered rows, and footer meta. Using only a video well produces the right motion but misses the reference density.
- Lists and black reverse blocks appear by cell-level fades, with blue rules present as structural accents.
- No camera push, no parallax, no 3D. The background grid remains static.
- The timing is calm but not static: each scene reaches a stable state quickly, then holds for reading.

### Live Media QC Addendum

Stage C repair measured the source and generated sample with an 8fps dense crop over the right-side card media-well region (`x=1110,y=124,w=690,h=500`, window `0.8-4.8s`). The reference card region frame-to-frame MAD is `14.17` mean / `50.60` max; the current full-layout repaired sample is `14.67` mean / `28.97` max. Future replica analysis must include dense sampling for every apparent photo/media region before declaring it static.

Subject-aware crop is part of the live-media style rule. When 3:4 live clips are placed into the near-square guizang media well, default center crop can cut off face-heavy footage. Media entries must declare `focus=face-top|center-top|center|none`, and the card video well must map that focus to `object-position` so top-heavy faces remain intact while landscape/back-view clips stay centered.

## Scene Rhythm

22 seconds are split into six content scenes plus wash transitions:

| Scene | Approx Time | Information Density | Dominant Components |
|---|---:|---|---|
| Intro / Live Photo update | `0.45-2.70s` | High | kicker, title, body, blue highlight bar, card stack, bottom step strip |
| Platform limits | `3.35-6.20s` | Medium | kicker, title, stat pair, two reference cards |
| Information budget | `6.95-9.95s` | High | title, body, blue-edge list, black reverse tile, two reference cards |
| Material-first puzzle | `10.45-13.75s` | High visual | title, body, four layout showcase strip |
| Long video intake | `14.40-17.30s` | Medium-high | title, body, numbered diagnostic list, grid and cards |
| Written back to skills | `18.05-22.00s` | Medium | title, body, four-cell checklist grid, card stack |

Rule of thumb for a template: allocate `2.5-4.0s` per editorial scene, and put only one main claim per scene.

## Audio

The source has an AAC stereo audio track, but it does not behave like a normal narrated explainer.

- Whisper `small` Chinese produced only: `字幕by索兰娅` over `0-22s`.
- `volumedetect`: mean volume `-20.5 dB`, max `-2.2 dB`.
- The waveform is continuous and music-like: `analysis/audio/waveform.png`.
- No meaningful timed narration was detected. The sample recipe should default to BGM + on-screen editorial text. TTS should be optional only if a future template explicitly asks for narration.
- Current sample recipe supports external BGM windows. The gate sample used a Huang-provided instrumental window `34.0-54.0s`, `0.5s` fade-in, `1.0s` fade-out, and about `-18 LUFS`; lavfi synthetic audio is fallback only.

## Do Not Copy As Requirements

- Do not promise pixel-level alignment; this stage is style-level only.
- Do not import source screenshots as product assets unless licensing/ownership is resolved.
- Do not make the future component library a slide deck: the source relies on transition cadence, staggered component reveals, and stable reading holds.
