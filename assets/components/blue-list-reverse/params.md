# blue-list-reverse / 蓝左边框列表+黑色反白块

## Props

- `items[].label`
- `items[].active`
- `tileWidth`
- `tileHeight`
- `activeColor`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
