# Replica QC Live-Media Lesson

Date: 2026-07-04
Related dispatch: `1d953628-f155-426f-a6c1-4c75c276a495`, `56414aa3-3885-4d6e-acb9-f194e525f2f6`, `a6b76b43-26e7-499d-a38d-5c713e879e63`

## Lesson

Static scene contacts can miss the most expensive part of a reference style: media regions that are alive inside a still-looking card.

In the editorial-card reference, the right-side poster/card area looked like a static card stack in sparse frame review. Dense sampling showed the card internals were moving video/live-photo wells, and the first scene also swaps the whole card batch around 4s.

Sparse card previews can also miss subject-crop failures. A 3:4 person clip may look fine as a standalone asset, but become unusable when inserted into a near-square media well with center `cover` cropping. Face-heavy clips need explicit focus metadata and object-position control.

Another failure mode is using only the live-media well while skipping the card-face system around it. The reference cards are full editorial mini-pages: issue labels, kicker, masthead, serif title, lead copy, media well, numbered rows, and footer metadata. A card with only a title plus video well can have correct motion but still read as too simple.

## New QC Rule

For future reference-video replica analysis:

1. Identify every apparent image/photo/poster/card media region.
2. Extract a dense crop strip at 8fps or higher for each region.
3. Compute frame-to-frame MAD for each crop.
4. Treat `mean MAD > 5` or clear crop-strip internal motion as a live-media requirement.
5. For every live-media asset, record subject focus (`face-top`, `center-top`, `center`, or `none`) and verify the rendered card midframe, not just the source clip.
6. For every source card shape, compare a full rendered card midframe against a reference crop and check layout density, not only media crop.
7. Extract the first card entrance window at dense FPS and tune entrance duration/stagger from the observed curve.
8. Record the live-media behavior in `style-language.md`, `component-inventory.md`, and scene blueprints before implementation.

## Evidence From This Repair

- Reference card-region window `0.8-4.8s`, crop `x=1110,y=124,w=690,h=500`: MAD mean `14.1705`, max `50.6017`.
- Latest full-layout sample same window/crop: MAD mean `14.6713`, max `28.9705`.
- Dynamic strip: `(internal evidence)`
- Six-card focus contact: `(internal evidence)`
- Six-card layout density contact: `(internal evidence)`
- Card entrance strip: `(internal evidence)`

## Implementation Outcome

The repair uses `guizang-social-card-skill` as a live-card subsystem. Each guizang 3:4 card is rendered as a short seek-safe MP4 with video-as-image-well, then embedded in the main HyperFrames editorial scene as a root-level video texture. The card generator maps media focus metadata to object-position so person cards preserve full faces and landscape/back-view cards remain centered. The current layout repair also rebuilds every card as a full guizang magazine mini-page and softens main-scene entrance timing to roughly `0.94s` with `0.30s` stagger.
