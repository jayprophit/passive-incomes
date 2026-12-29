# OP-142 — Original motion, animation and video templates

**Build stage: prototype · original artifact**

Animated SVG and CSS/HTML motion template pack.

[Original artifact](OP-142_Motion_Animation_and_Video_Templates.zip)

## First use

Extract the ZIP and open `html/title_card.html` or `svg_loops/loop_pulse.svg` in a modern browser; use `storyboard.md` to plan a clip.

Animated SVG/CSS templates only; no encoded MP4/WebM is included because this environment has no video encoder. Browser support varies.

## Evidence and boundaries

Cross-platform motion templates: 4 animated SVG loops, 3 HTML/CSS motion templates, storyboard; ZIP/SVG/JSON checks pass. No encoded MP4/WebM because this environment lacks a video encoder; browser-tested work outstanding. v3.2.0 native FFmpeg encode: added video/op142_original_geometric_loop.mp4 and .webm (640x360, 24 fps, 60 frames, no audio); ffprobe checks passed; human visual/browser playback qualification outstanding.

Original SHA-256: `f78a47db1e6d7cec3e3da1eaee6363b844644d91f9b1044e17d975c8d814f5c4`

[Artifact manifest](../evidence/batch-007-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)

## Review flags

HTML semantic review: op-142-motion-templates/html/loading_spinner.html; HTML semantic review: op-142-motion-templates/html/lower_third.html; HTML semantic review: op-142-motion-templates/html/title_card.html
