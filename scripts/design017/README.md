# Native design batch 017

Three original prototypes: robotics mounting plates with brackets, nested nursery tray choices and two articulated robot characters.

From repository root:

- `python scripts/design017/cad.py robotics work/017/robotics`
- `python scripts/design017/cad.py nursery work/017/nursery`
- `blender -b -t 4 --python scripts/design017/characters.py -- work/017/characters`
- `blender -b -t 4 --python scripts/design017/preview.py -- work/017/characters`
- Import the two GLBs into a temporary Godot 4.8 project and run the included `check_characters.gd` with the project root containing the GLBs. Preserve the native Blender output as work/017/characters.log and the Godot check output as work/017/godot-check.log.
- `python scripts/design017/package.py` checks native evidence and builds exact release-candidate ZIPs.

CadQuery 2.7, Blender 4.3.2, Godot 4.8 and Pillow are native developer tools. The neutral files do not depend on those generators for inspection. The character files use articulated object pivots, not a skinned skeleton; a combined Scan clip contains all three simultaneously animated objects. Native Blender and Godot imports and actual mid-clip rotations were checked. Rendered previews were inspected; render uses CPU Cycles without denoising because the available Blender build lacks OpenImageDenoise.

Designs are concept prototypes. No physical fit, safety, water retention, plant-growth, load-bearing, device/engine-wide or paid commercial qualification is claimed.
