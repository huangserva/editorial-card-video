# Editorial Card Video Examples

The skill keeps portable `content-spec.json` files locally and indexes large accepted videos by path.

## Family AI Assistant

- Spec: `examples/family-ai-assistant.content-spec.json`
- Final accepted C-route sample: `(internal-path-removed)`
- MD5: `5c3f8af9ba59112aa36b0398e3a9d09b`
- ffprobe summary: 1920x1080, 24fps, 24.0s, AAC stereo 48kHz
- Accepted layoutfix sample: `(internal-path-removed)`
- MD5: `9a6607e4af33e47a05c2a76174d26d5d`
- ffprobe summary: 1920x1080, 24fps, 20.0s
- Accepted focusfix sample: `(internal-path-removed)`
- MD5: `7446b7ea94d5f94bf337d6f3e50a121b`
- ffprobe summary: 1920x1080, 24fps, 20.0s

## AI Video Template Library

- Spec: `examples/template-library.content-spec.json`
- Accepted real-BGM sample: `(internal-path-removed)`
- MD5: `00aaed3e483f090202660c0b0a9d2530`
- ffprobe summary: 1920x1080, 24fps, 20.8s

The final Family AI Assistant spec includes the accepted `external-window` BGM fields. For portable smoke tests on machines without that BGM file, switch `meta.bgm.mode` to `generated-ambient`.
