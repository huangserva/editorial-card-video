# Card Anatomy

The right-side "live media" system uses three accepted card shapes. Keep these shapes unless a task explicitly asks for a new one.

## 1. Single Video Card

Purpose: one dominant live well plus editorial context.

Hierarchy:
- issue line: volume/topic label
- kicker: narrow uppercase cue
- masthead/stat mark
- title: 4-7 Chinese chars preferred
- subtitle: short English or compact Chinese support
- lead: one readable idea
- live well: one 3:4 or horizontal clip, focus-aware
- numbered list: three rows
- footer: publication-style metadata

Well rule:
- The video well is content, not decoration. It should occupy enough area to read motion and subject.
- Final accepted C-route ratio: media well height / full card height = `0.315`.
- Use `face-top` for talking-head media so center-cover does not crop the head.
- Prefer a right-side vertical `aside` note when the card is used as a hero stack page; keep it short and secondary.

## 2. Triptych Card

Purpose: three related signals in parallel.

Hierarchy:
- issue/kicker/title/lead at top
- three live wells in one row
- three captions below, numbered 01/02/03
- footer

Well rule:
- All three wells need matching height and edge alignment.
- Final accepted C-route ratio: three-well union height / full card height = `0.342`.
- If using landscape footage, choose stable scenic windows and `focus=none`.
- Keep the right-side `aside` note aligned to the header/lead zone; do not compete with the three captions.

## 3. Dark Full-Bleed Card

Purpose: diagnosis/action beat with a more dramatic page.

Hierarchy:
- full-bleed live video background
- dark overlay for text contrast
- issue/kicker/title/lead
- three-row action list
- footer

Well rule:
- The live media can cover the full card, but text must remain legible.
- Final accepted C-route ratio: full-bleed media / full card = `1.0`.
- Avoid busy clips behind dense text; choose slower motion or darker footage.

## Scale And Proportion

Current accepted card render size:
- Guizang live cards: `720x960`, 24fps, `5.8s` render with owned 4s clip looped once, intra re-encode.
- Final editorial video: `1920x1080`, 24fps, `24s` accepted sample.

Final C-route additions:
- Well height is larger than the original repair route: single `0.315`, triptych `0.342`, dark full-bleed `1.0`.
- Cards may carry a right-side vertical marginal note via the `aside` field.
- Typography is looser and more feature-magazine-like: roomier lead/list spacing, less cramped video-well surroundings, and preserved card-face metadata hierarchy.

Current values come from the production recipe. If the active recipe changes card dwell, well size, or entrance timing, update the scripts and this reference together.
