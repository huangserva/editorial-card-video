# paper-wash-transition / 章节纸感淡入淡出

## Props

- `outgoingScene`
- `incomingScene`
- `durationSec`
- `washOpacity`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
