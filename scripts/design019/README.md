# Native design batch 019

Original laser profiles, three game UI themes, material area estimator and stereo LV2 effect.

From repository root:

- `python scripts/design019/tiles.py work/019/tiles` — requires Python, CadQuery, ezdxf, Inkscape, Pillow. Native import, planar extrusion and preview render.
- `python scripts/design019/game/make.py work/019/game` — uses Inkscape and Pillow. Copy game/{project.godot,main.tscn,demo.gd,check.gd} into work/019/game/demo. Run `godot --headless --editor --path work/019/game/demo --import`, then `godot --headless --path work/019/game/demo --script check.gd >work/019/game-test.log`.
- `python scripts/design019/material/test_material.py -v` — local HTTP SQLite lifecycle and Python/Node parity.
- `python scripts/design019/plugin/build.py work/019/plugin`, then `python scripts/design019/plugin/test_plugin.py work/019/plugin/FieldContour.lv2` — requires Linux, C compiler and FFmpeg with LV2 support. Actual descriptor and host sample checks.
- `python scripts/design019/package.py` — exact ZIPs, manifest and recorded native checks.

The laser profiles deliberately omit kerf compensation. Game textures are original standalone icons and widgets, not copied game assets. The surface app uses integer mm² and whole-pack rounding; no structural or installation calculation. The audio effect includes no music or copyrighted media. Linux x86-64 binary only; additional hosts, OS and devices still need tests.
