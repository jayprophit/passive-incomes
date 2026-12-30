extends Control
const SKINS = ["moss", "ember", "tidal"]
var built: Array[TextureButton] = []
var pressed_count = 0

func texture_for(skin: String, part: String) -> Texture2D:
	return load("res://assets/%s/%s.png" % [skin,part]) as Texture2D

func add_texture(parent: Control, skin: String, part: String, size: Vector2) -> void:
	var image := TextureRect.new()
	image.texture = texture_for(skin,part)
	image.custom_minimum_size = size
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	parent.add_child(image)

func _ready() -> void:
	var scroll := ScrollContainer.new()
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(scroll)
	var rows := HBoxContainer.new()
	scroll.add_child(rows)
	for skin in SKINS:
		var panel := VBoxContainer.new()
		panel.custom_minimum_size = Vector2(280,0)
		rows.add_child(panel)
		var title := Label.new()
		title.text = skin.capitalize()
		panel.add_child(title)
		add_texture(panel,skin,"panel",Vector2(280,157))
		var button := TextureButton.new()
		button.texture_normal = texture_for(skin,"button-normal")
		button.texture_hover = texture_for(skin,"button-hover")
		button.texture_pressed = texture_for(skin,"button-pressed")
		button.ignore_texture_size = true
		button.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		button.custom_minimum_size = Vector2(280,75)
		button.pressed.connect(func(): pressed_count += 1)
		panel.add_child(button)
		built.append(button)
		var label := Label.new()
		label.text = "Press the button to test"
		panel.add_child(label)
		add_texture(panel,skin,"bar-frame",Vector2(240,32))
		add_texture(panel,skin,"bar-fill",Vector2(224,16))
		var slots := HBoxContainer.new()
		panel.add_child(slots)
		add_texture(slots,skin,"slot",Vector2(80,80))
		add_texture(slots,skin,"slot-selected",Vector2(80,80))
		var icons := HBoxContainer.new()
		panel.add_child(icons)
		for icon in ["compass","crate","spark","leaf"]:
			add_texture(icons,skin,"icon-"+icon,Vector2(62,62))
