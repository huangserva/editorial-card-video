# layout-showcase-strip / 四版式展示条

## Props

- `layouts[4].label`
- `layouts[4].imageSlots`
- `columnGap`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
