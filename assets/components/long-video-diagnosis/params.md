# long-video-diagnosis / 编号诊断列表+缩略图组

## Props

- `title`
- `body`
- `rows[].number`
- `rows[].label`
- `thumbs[]`

## Contract

- Single component root: `.edicard-component[data-component-id]`.
- No inline script in the component fragment.
- Motion is owned by the host HyperFrames GSAP timeline.
- Image slots in this implementation use owned local assets, not reference-video assets.
