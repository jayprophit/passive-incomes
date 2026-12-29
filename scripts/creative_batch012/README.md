# Creative Batch 012 — original creative products

Build sources for six independent downloadable products, not replacements for Aetherius OS creative engines. These standalone original asset sources and a read-only Godot plugin do not copy the historical AGPL-3.0 Poietek recipe implementation or recordings. OP-009 and OP-467 remain separately scoped canonical work. No third-party creative data is embedded.

Native tools observed: CadQuery 2.7.0, Blender 4.3.2, Godot 4.8, Inkscape, FFmpeg 7.1.6 and Python with Pillow. The generator writes output files. To avoid overwriting a published package, work in a disposable checkout; do not change the original published bytes as part of compatibility testing.

From repository root, prepare outputs:

```sh
mkdir -p work/{cad,game,art,motion,sfx,plugin,godot-import}
python3 scripts/creative_batch012/cad.py work/cad
blender -b -t 2 -P scripts/creative_batch012/game.py -- "$PWD/work/game" > work/game.log
blender -b work/game/field-station.blend -t 3 -P scripts/creative_batch012/preview_scene.py
python3 scripts/creative_batch012/illustrations.py work/art
python3 scripts/creative_batch012/media.py motion work/motion
python3 scripts/creative_batch012/media.py sfx work/sfx
cp -R scripts/creative_batch012/plugin/. work/plugin/
godot --headless --path work/plugin --script res://test_inventory.gd > work/plugin-core-v2.log
godot --headless --editor --path work/plugin --quit-after 30 > work/plugin-editor-v2.log
cp work/game/*.glb work/godot-import/
cp scripts/creative_batch012/check_game_import.gd work/godot-import/check.gd
printf 'config_version=5\n[application]\nconfig/name="Field props import"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n' > work/godot-import/project.godot
godot --headless --editor --path work/godot-import --import > work/godot-glb-import.log
godot --headless --path work/godot-import --script res://check.gd > work/godot-glb-check.log
python3 scripts/creative_batch012/package.py
python3 scripts/verify_creative_batch012.py
```

The exact published ZIP hashes, native observations and per-member hashes are recorded in the product manifest and native test report. Native exports may differ by tool version, font or codec, so rerendered bytes are not assumed identical. The standard-library verifier checks the actual published packages; it does not pretend to re-run all native tools. Preserve old versions when creating new editions. Blender preview render initially failed because its build lacked a denoiser; the render was repeated with denoising disabled. Godot initial type-inference compile error was fixed and re-tested.

Cross-platform claim: the listed interchange formats and package source are available. Real Windows/macOS/iPad/Android, printer, additional hosts and commercial qualification are outstanding.
