# reference-card-pair / 双实拍卡片对照

## Props

- `cards[2].image`
- `cards[2].title`
- `gap`
- `cardSize`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
