# OP-446 — Video editing applications

**Build stage: prototype · original artifact**

Local video application for user-supplied MP4 or WebM imports, start/end trim, native MP4/WebM exports, project archive and deletion.

[Original artifact](OP-446_FieldCut_Local_Video_Trimmer.zip)

## First use

Install Python 3.10+ plus FFmpeg/FFprobe on PATH (with H.264 and VP9 encoders), run python server.py --port 8767 and open http://127.0.0.1:8767 in a modern browser. Import a file you may edit; select seconds and export format. Stop with Ctrl+C.

Try a permitted short clip and a 0.5 to 2.0 second trim. Export MP4 or WebM, download and replay the generated file. The app stores the latest export for each project.

## Evidence and boundaries

Actual Linux HTTP import and trim; silent synthetic 3s video yielded two decoded 1.5s exports. Files limited to 32 MiB, 120 seconds and 1920x1080 equivalent pixel count. Audio handling, other operating systems and real device-browser interactions not qualified; local trusted media only, not an internet service. Product-specific rights, customer and commercial-delivery qualification outstanding.

Original SHA-256: `7ee56412246518da1ad62050ed12ac5794bd4227ad860da8e4ea587d051cd2d0`

[Artifact manifest](../evidence/batch-design018-manifest.json) · [Recorded tests](../evidence/batch-design018-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
