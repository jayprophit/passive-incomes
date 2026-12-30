# OP-443 — Audio production plugins

**Build stage: prototype · original artifact**

Original stereo LV2 saturation effect, compiled Linux x86-64 bundle, portable C source and three manual drive/mix/level settings.

[Original artifact](OP-443_FieldContour_LV2_Saturation_Effect.zip)

## First use

Extract the bundle and follow your Linux LV2 host's plugin-path instructions. Select FieldContour (urn:fieldlab:contour:1), keep monitoring level low and adjust Drive, Wet mix and Output level. Use build.py output-dir to rebuild on Linux.

Start with the Gentle setting from settings.json; the dry mix at level 1 preserves finite input samples, and level 0 mutes output.

## Evidence and boundaries

Exact Linux x86-64 binary loaded through the LV2 descriptor and native FFmpeg LV2 host; measured stereo output against the original formula. No other host, Windows/macOS binary, mobile or hearing-safety qualification. No musical samples bundled. Product-specific rights, customer and commercial delivery qualification outstanding.

Original SHA-256: `f938e7603529cf13b1c565e2d74326c7f95f258f48d5e0c4cf9ae61ef02c140d`

[Artifact manifest](../evidence/batch-design019-manifest.json) · [Recorded tests](../evidence/batch-design019-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
