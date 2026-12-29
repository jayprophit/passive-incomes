# Format samples review (v3.1.0)

Added original unit-cube interchange samples to existing packs:
- OP-100: `game-assets/models/cube.glb`, `cube.gltf`, `cube.obj`
- OP-251: `cad/samples/cube.3mf`

`quality/format-samples-validation.json` records 4/4 offline structural checks (GLB header/chunks/accessors/indices, GLTF embedded buffer, OBJ counts, 3MF container/XML counts). This is **not** an engine import test, not Blender/Unity/Unreal validation, not slicer/print/manufacturing validation and not visual/design acceptance. Engine/device/slicer qualification remains open.
