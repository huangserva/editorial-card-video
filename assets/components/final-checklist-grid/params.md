# final-checklist-grid / 结尾四格回写清单

## Props

- `title`
- `body`
- `cells[4]`
- `stackCards[]`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
