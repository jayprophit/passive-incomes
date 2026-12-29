extends SceneTree

func _initialize():
    for filename in ["moss-scout", "dune-courier"]:
        var packed = load("res://" + filename + ".glb")
        if not packed is PackedScene:
            printerr("No scene: ", filename)
            quit(1)
            return
        var robot = packed.instantiate()
        root.add_child(robot)
        var players = robot.find_children("*", "AnimationPlayer", true, false)
        var meshes = robot.find_children("*", "MeshInstance3D", true, false)
        if players.size() == 0 or meshes.size() != 21:
            printerr("Missing playable animation or meshes: ", filename, " ", meshes.size())
            quit(1)
            return
        var player: AnimationPlayer = players[0]
        var clips = player.get_animation_list()
        var found = false
        for clip in clips:
            if clip != "Scan":
                continue
            var animation = player.get_animation(clip)
            if animation.length >= 1.9 and animation.get_track_count() >= 3:
                player.play(clip)
                var pivots = []
                for name in ["HeadYaw","Shoulder_L","Shoulder_R"]:
                    var pivot = robot.find_child(name, true, false)
                    if not pivot is Node3D:
                        printerr("Missing pivot ", name)
                        quit(1)
                        return
                    pivots.append(pivot)
                player.seek(0.0, true)
                var initial = []
                for pivot in pivots:
                    initial.append(pivot.quaternion)
                player.seek(0.5, true)
                for index in range(pivots.size()):
                    if absf(initial[index].dot(pivots[index].quaternion)) > 0.9999:
                        printerr("Pivot did not animate at mid-clip: ", pivots[index].name)
                        quit(1)
                        return
                found = true
                print("CHARACTER_GODOT ", filename, " meshes=", meshes.size(), " clip=", clip, " duration=", animation.length, " tracks=", animation.get_track_count())
        if not found:
            printerr("Missing usable animation clip: ", filename)
            quit(1)
            return
        root.remove_child(robot)
        robot.free()
    quit(0)
