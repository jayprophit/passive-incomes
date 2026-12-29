@tool
extends EditorPlugin
const Inventory = preload("res://addons/field_inventory/inventory.gd")
var dock: VBoxContainer
var label: RichTextLabel

func _enter_tree() -> void:
	dock = VBoxContainer.new()
	dock.name = "Field Inventory"
	var button := Button.new()
	button.text = "Inspect edited scene"
	button.pressed.connect(_inspect)
	dock.add_child(button)
	label = RichTextLabel.new()
	label.fit_content = true
	label.selection_enabled = true
	label.text = "Open a scene and inspect it. No scene changes are made."
	dock.add_child(label)
	add_control_to_dock(DOCK_SLOT_RIGHT_UL, dock)
	print("FIELD_INVENTORY_EDITOR_READY")

func _inspect() -> void:
	var root := get_editor_interface().get_edited_scene_root()
	if root == null:
		label.text = "No scene open."
		return
	var s := Inventory.summarise(root)
	label.text = "Nodes: %d\nMesh instances: %d\nSurfaces: %d\nVertex entries: %d" % [s.nodes, s.mesh_instances, s.surfaces, s.vertices]

func _exit_tree() -> void:
	if is_instance_valid(dock):
		remove_control_from_docks(dock)
		dock.queue_free()
