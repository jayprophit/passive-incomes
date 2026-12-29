# OP-453 — Game engine plugins

**Build stage: prototype · original artifact**

Read-only Godot editor scene-inventory plugin with a runnable synthetic scene.

[Original artifact](OP-453_Field_Scene_Inventory_Godot.zip)

## First use

Open project.godot in Godot 4; select the example scene, enable Field Scene Inventory if necessary, and click Inspect edited scene in its dock. To integrate, copy addons/field_inventory into your project and enable it under Project Settings > Plugins.

Native Godot 4.8 headless core test and editor activation passed. GUI button interaction, other Godot versions, Unity, Unreal and device compatibility not verified. Counts vertex entries per mesh instance, not draw calls, GPU memory or rendered triangles.

## Evidence and boundaries

Native Godot 4.8 headless core test and editor activation passed. GUI button interaction, other Godot versions, Unity, Unreal and device compatibility not verified. Counts vertex entries per mesh instance, not draw calls, GPU memory or rendered triangles. Product-specific rights, customer and commercial-delivery qualification outstanding.

Original SHA-256: `8e553ac89f00bf10180a225ac8ed3811c801f70f1bd97b20589e74c5c072da12`

[Artifact manifest](../evidence/batch-creative012-manifest.json) · [Recorded tests](../evidence/batch-creative012-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
