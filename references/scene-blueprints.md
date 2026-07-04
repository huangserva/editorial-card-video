# Editorial Card Infographic Scene Blueprints

Reference family: `(internal-path-removed)`

Fidelity mode: style-level. These blueprints preserve the reference video's paper editorial language, scene density, component roles, and transition rhythm. They are not frame-exact timing targets.

Global canvas:

- Size: `1920x1080`, `24fps`.
- Background: persistent warm paper board with faint grid, grain, top/bottom rules.
- Outer margin: `95-115px`; left text column `~760-950px`; right media/card column `~760-880px`.
- Typography: fixed local font stack, Songti-style Chinese display, Hiragino/PingFang-style body, Menlo monospace English labels.
- Motion grammar: opacity + `y=18-34px` rise, right-side card groups slide in lightly, paper-wash crossfades between chapters. Card stack entrance should be a soft `0.8-1.2s` fade/slide with `power2`-like easing and about `0.3s` layer stagger; avoid short pop-in.
- Right-side poster/reference cards: use the `guizang-social-card-skill` card system as a live-card subsystem. Generate 3:4 card videos with "Video As Image-Well Replacement", transcode to seek-safe all-I-frame MP4, then place those MP4s as root-level HyperFrames media tracks over the editorial card positions. Every live-card media item declares `focus=face-top|center-top|center|none`; the guizang media well maps this to `object-position` to avoid cutting off top-heavy faces. For live-card review samples, render each guizang card to `5.8s` by looping the owned 4s clip once; this lets the outer scene hold the card long enough for the internal media motion to read.
- Live-card stack anchoring: root-level live-card videos must remain locked to their fallback paper-card slots. Continuous drift is allowed only as bounded oscillation around each card's anchor, normally within `+-6px`, and it must return to the anchor instead of accumulating displacement. After entrance or swap settle, opacity must be `1`; do not animate opacity during the hold drift. Final-scene live cards must not pre-fade before the video ends.
- Stack readability: compute diagonal card offsets from the card dimensions and a title/kicker safe zone. Upper cards may cover lower card secondary media/footer areas, but must not cover a lower card's title/kicker header. Apply the same stack slot and z-index to fallback card faces and root-level live-card video overlays.
- Batch swaps: when a scene intentionally swaps card batches, keep crossfade/transition `<=0.5s`. Avoid long periods where two batches are both semi-transparent and stacked in the same area.
- Card-face density is mandatory: guizang card videos should be complete magazine mini-pages, with issue/VOL metadata, mono kicker, masthead mark, serif title/subtitle, lead copy, media well, numbered rows or triptych captions, and footer meta. Do not use a simplified title-plus-video card except for quick internal probes.
- Card-face integrity is mandatory after any layout tuning: the outer card slot remains native `3:4`; readable-zone protection may translate cards but must not change card aspect ratio. Use matching first-frame fallbacks from the guizang video asset, not a separate simplified fallback layout.
- C-route guizang card style: when the card stack is the hero, prefer taller media wells, optional right-side marginal notes generated from card description copy, and looser feature-magazine typography. This should move the script cards closer to native guizang card proportions while preserving the scene-level editorial blue accent system.
- Default scene transition: outgoing scene fades to empty paper during the last `0.45-0.70s`; incoming scene fades up during `0.45-0.60s`.
- Audio: BGM-only by default. No TTS is required because the reference has no meaningful narration. Preferred BGM mode is `external-window` with file path, start/end seconds, fade in/out, and target LUFS; generated lavfi audio is only a fallback when no licensed/local BGM is supplied.

## 1. `intro` / 开场主张

Purpose: establish the product/category and create the strongest first-frame resemblance.

Duration range: `2.8-7.8s`. Use the short end for static editorial chapters; use `6.8-7.8s` when the right-side live-card stack is the hero and the viewer needs to see one full internal-media loop.

Components:

- `paper-grid-background`
- `kicker-label`
- `hero-title-block`
- `blue-highlight-bar`
- `photo-card-stack`
- `bottom-step-strip`

Layout:

- Left: kicker at `(95,90)`, title at `(95,150)`, support copy below title, blue highlight bar around `y=520-600`.
- Right: poster/photo stack centered in the right column, `x=1080-1780`, `y=90-740`.
- Bottom: four-column step strip from `x=95` to `x=1825`, around `y=855-1000`.

Timing:

- `+0.15s`: kicker fades/rises in.
- `+0.35s`: title fades/rises in.
- `+0.75s`: body fades/rises in.
- `+1.05s`: right poster cards enter one by one from the right with slight rotation; use `0.8-1.2s` fade/slide and `~0.3s` stagger.
- `+1.25s`: blue highlight bar scales from left.
- `+1.55s`: bottom step strip fades/rises in.
  - Optional in-scene card batch swap: around `+3.2s` to `+4.1s`, fade the first guizang card batch down while fading a second batch in. This recreates the reference's "alive card stack" behavior. If the review target is card-internal motion clarity, set `holdPrimaryBatch: true` and skip the swap so the first batch holds for at least one 4s media loop.
- End: hold at least `0.7s` before paper wash.

Content inputs:

- `kicker`
- `titleLines`
- `accentText`
- `body`
- `highlight`
- `steps[4]`
- `cards[3]` and optional `swapCards[3]`; each card accepts `media.type=image|video`, `media.role=guizang-card`, `src`, `poster`, and `focus`. `holdPrimaryBatch: true` keeps `swapCards` available in the content file but suppresses the in-scene swap for longer dwell.

## 2. `platform-rules` / 平台规则

Purpose: summarize hard constraints or scope as a bold stat spread.

Duration range: `2.8-3.4s`.

Components:

- `kicker-label`
- `hero-title-block`
- `stat-pair`
- `reference-card-pair`

Layout:

- Left top: kicker and a concise title.
- Left lower: two large stats, each with top rule, `150px+` number scale.
- Right: two tall reference cards, equal height, thin border, small internal image/text.

Timing:

- Title group enters first.
- `+0.55s`: stat pair rises in with a slight stagger.
- `+0.85s`: two cards fade/slide from right.
- Stable hold for reading.

Content inputs:

- `kicker`
- `titleLines`
- `body`
- `stats[2]`
- `cards[2]`; prefer guizang-card video media for the right column when a living-card feel is required.

## 3. `information-budget` / 信息预算

Purpose: turn a broad explanation into four editable buckets and one selected black reverse block.

Duration range: `2.8-3.5s`.

Components:

- `hero-title-block`
- `blue-left-border-list-item`
- `black-reverse-block`
- `reference-card-pair`

Layout:

- Left: large title/body on top, 2x2 blue-left-border grid beneath.
- One grid item can be `active`, rendered as the black reverse block.
- Right: compact reference-card pair or small proof cards; keep paper negative space visible.

Timing:

- Title/body enter.
- `+0.65s`: list cells stagger in left-to-right.
- `+0.90s`: active black reverse tile appears as the anchor.
- `+1.05s`: right cards settle.

Content inputs:

- `titleLines`
- `body`
- `items[4]` with one optional `active`
- `cards[2]`; may reuse guizang-card MP4s or static poster cards depending on scene density.

## 4. `material-layouts` / 素材版式

Purpose: show concrete visual material and layout variants, not abstract claims.

Duration range: `3.0-3.6s`.

Components:

- `kicker-label`
- `hero-title-block`
- `layout-showcase-strip`

Layout:

- Top-left: title/body, smaller than intro.
- Bottom/right wide band: four layout columns spanning almost the full board.
- Each column contains a visual arrangement and monospace uppercase label.

Timing:

- Title/body enter first.
- `+0.65s`: four layout columns fade/rise in a left-to-right stagger.
- Hold long enough for all four labels to read.

Content inputs:

- `kicker`
- `titleLines`
- `body`
- `layouts[4]`

## 5. `long-video-diagnosis` / 长视频诊断

Purpose: present a process/checklist with visual evidence thumbnails.

Duration range: `2.8-3.4s`.

Components:

- `kicker-label`
- `hero-title-block`
- `diagnostic-numbered-list`
- thumbnail/card group

Layout:

- Left: title/body and numbered rows with horizontal dividers.
- Right: three offset thumbnail cards, varied sizes.
- Keep the right group analytical and calmer than the intro poster stack.

Timing:

- Title/body enter.
- `+0.60s`: numbered rows stagger.
- `+0.85s`: thumbnails fade/slide in with small offsets.
- Hold until transition.

Content inputs:

- `kicker`
- `titleLines`
- `body`
- `rows[3]`
- `thumbs[3]`; thumbnails support static image, Ken Burns image, or guizang-card video texture.

## 6. `closing-principles` / 收束原则

Purpose: close by mapping the system back into reusable rules.

Duration range: `3.2-4.0s`.

Components:

- `kicker-label`
- `final-checklist-grid`
- `photo-card-stack`

Layout:

- Left: big final title and short body.
- Lower-left: 2x2 checklist grid with blue top rules.
- Right: poster/card stack repeats the opening motif to create closure.

Timing:

- Kicker/title/body enter.
- `+0.70s`: checklist cells fade/rise with small stagger.
- `+0.95s`: right card stack enters one by one.
- Final hold at least `1.0s`; no hard outro.

Content inputs:

- `kicker`
- `titleLines`
- `body`
- `cells[4]`
- `cards[3]`; repeat guizang-card video stack for closure when matching the reference's living poster-card motif.

## Reusable Generation Rule

The generator should map `content-spec.scenes[].blueprint` to one of these six blueprint ids, fill props, render scenes in the provided order, and derive timing from each scene's `duration`. To create a new video in the same style, change `sample/content-spec.json` only; the scene layout, component selection, transitions, and BGM pipeline remain fixed.

Live-card generation is a dependency, not a one-off asset trick: `recipe/generate_guizang_live_cards.mjs` reads owned clips from `card_media_pack/`, renders guizang-style 3:4 cards with focus-aware media wells, extracts poster images, and writes seek-safe MP4s into `sample/guizang_cards/output/`. The main generator then consumes those paths from `content-spec.json`.
