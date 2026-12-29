# OP-142 — Original motion, animation and video templates

**Build stage: prototype · original artifact**

Animated SVG and CSS/HTML motion template pack.

[Original artifact](OP-142_Motion_Animation_and_Video_Templates.zip)

## First use

Extract the ZIP and open `html/title_card.html` or `svg_loops/loop_pulse.svg` in a modern browser; use `storyboard.md` to plan a clip.

Animated SVG/CSS templates only; no encoded MP4/WebM is included because this environment has no video encoder. Browser support varies.

## Evidence and boundaries

Cross-platform motion templates: 4 animated SVG loops, 3 HTML/CSS motion templates, storyboard; ZIP/SVG/JSON checks pass. No encoded MP4/WebM because this environment lacks a video encoder; browser-tested work outstanding.

Original SHA-256: `a40f554eb0d86a323282b58120d3a8cee8b0bb82be505f2414c49493188a1ffe`

[Artifact manifest](../evidence/batch-007-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)

## Review flags

HTML semantic review: op-142-motion-templates/html/loading_spinner.html; HTML semantic review: op-142-motion-templates/html/lower_third.html; HTML semantic review: op-142-motion-templates/html/title_card.html


## v3.2.0 native MP4/WebM

Added `video/op142_original_geometric_loop.mp4` (H.264) and `.webm` (VP9), 640x360, 24 fps, 60 frames, no audio, encoded with FFmpeg. ffprobe checks passed; human visual and browser playback review remain open.
