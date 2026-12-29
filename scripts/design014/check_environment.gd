extends SceneTree
func _initialize() -> void:
	var failed := false
	for name in ["tile","louvre_wall","shade_frame","garden_bed","rain_tank","bench","rain-court"]:
		var resource = load("res://"+name+".glb")
		if not resource is PackedScene:
			failed = true
			continue
		var root = resource.instantiate()
		var meshes = root.find_children("*","MeshInstance3D",true,false)
		if meshes.is_empty(): failed = true
		print("RAIN_COURT_IMPORT ", name, " meshes=", meshes.size())
		root.free()
	quit(1 if failed else 0)
