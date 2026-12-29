extends SceneTree
const Inventory = preload("res://addons/field_inventory/inventory.gd")
func _initialize() -> void:
	var root := Node3D.new()
	var instance := MeshInstance3D.new()
	var box := BoxMesh.new()
	instance.mesh = box
	root.add_child(instance)
	var child := MeshInstance3D.new()
	child.mesh = box
	instance.add_child(child)
	var empty := MeshInstance3D.new()
	root.add_child(empty)
	var actual := Inventory.summarise(root)
	var expected: int = box.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size()
	var ok: bool = actual.nodes == 4 and actual.mesh_instances == 2 and actual.surfaces == 2 and actual.vertices == expected*2
	ok = ok and Inventory.summarise(null).nodes == 0 and root.get_child_count() == 2 and instance.get_child_count() == 1
	print("FIELD_INVENTORY_CORE ", JSON.stringify(actual), " ", "PASS" if ok else "FAIL")
	root.free()
	quit(0 if ok else 1)
