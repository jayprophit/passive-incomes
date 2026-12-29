extends SceneTree
func _initialize() -> void:
	var failed := false
	for name in ["cargo_crate","signal_beacon","planting_pod","solar_station"]:
		var resource = load("res://"+name+".glb")
		if not resource is PackedScene:
			failed = true
			continue
		var node = resource.instantiate()
		var meshes = node.find_children("*","MeshInstance3D",true,false)
		if meshes.is_empty(): failed = true
		print("FIELD_PROP_IMPORT ", name, " meshes=", meshes.size())
		node.free()
	quit(1 if failed else 0)
