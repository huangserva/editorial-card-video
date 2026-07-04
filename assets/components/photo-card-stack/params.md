# photo-card-stack / 实拍卡片堆叠

## Props

- `cards[].image`
- `cards[].title`
- `cards[].theme`
- `offsets[].x/y/rotation`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
