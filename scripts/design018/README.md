# Native design batch 018

Three original prototypes: FieldEnergy, FieldPrint and FieldCut.

- `python scripts/design018/energy/test_energy.py -v` — Python/JS parity and actual HTTP/SQLite lifecycle; Node is required for the parity check.
- `python scripts/design018/video/test_video.py -v` — actual HTTP, FFmpeg import, H.264 MP4 and VP9 WebM trim, exact downloaded-file decode, persistence and deletion; FFmpeg/FFprobe need both encoders.
- `python scripts/design018/posters.py work/018/posters` — editable SVG and native Inkscape/Poppler print exports; requires Pillow.
- `python scripts/design018/package.py` — reproduce exact package contents and execute local tests.

The energy app includes a standalone browser edition and a separate local SQLite edition. The video app requires a loopback Python server and native FFmpeg. Both have responsive UI source; local backend and model tests do not establish physical-device or browser compatibility. The poster designs have native PDF and raster evidence, not physical print qualification. Only supplied, authorised video files may be edited; no bundled protected media or remote media-fetching service.
