extends SceneTree
func _initialize() -> void:
	call_deferred("qualify")
func qualify() -> void:
	var demo = load("res://main.tscn").instantiate()
	root.add_child(demo)
	await process_frame
	var sizes = {"button-normal":Vector2i(300,80),"button-hover":Vector2i(300,80),"button-pressed":Vector2i(300,80),"panel":Vector2i(320,180),"slot":Vector2i(80,80),"slot-selected":Vector2i(80,80),"bar-frame":Vector2i(240,32),"bar-fill":Vector2i(224,16),"icon-compass":Vector2i(64,64),"icon-crate":Vector2i(64,64),"icon-spark":Vector2i(64,64),"icon-leaf":Vector2i(64,64)}
	var count = 0
	for skin in demo.SKINS:
		for part in sizes:
			var t = demo.texture_for(skin,part)
			if t == null or Vector2i(t.get_size()) != sizes[part]:
				printerr("Texture missing or wrong size: ",skin,"/",part)
				quit(1)
				return
			count += 1
	if demo.built.size()!=3:
		quit(2)
		return
	for btn in demo.built:
		if btn.texture_normal==null or btn.texture_pressed==null or btn.texture_hover==null or btn.texture_normal==btn.texture_hover:
			quit(3)
			return
		btn.pressed.emit()
	if demo.pressed_count!=3:
		quit(4)
		return
	print("FIELDHUD_NATIVE textures=",count," buttons=",demo.built.size()," pressed_signals=",demo.pressed_count)
	quit(0)
