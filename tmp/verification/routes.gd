extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var game=load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	var entities=JSON.parse_string(FileAccess.get_file_as_string("res://assets/maps/cf_dust_entities.json"))
	var checked:=0
	for e in entities:
		if e.get("classname") not in ["info_player_start","info_player_deathmatch"]:
			continue
		var v=String(e.origin).split_floats(" ")
		game.player.position=Vector3(v[0],v[2],-v[1])*game.GOLD_SRC_UNIT
		game.player.velocity=Vector3.ZERO
		for i in 50: await physics_frame
		var start:Vector3=game.player.position
		if not game.player.is_on_floor():
			push_error("ungrounded spawn "+str(e.origin))
			quit(1)
			return
		var moved:=false
		for direction in ["move_forward","move_right","move_back","move_left"]:
			Input.action_press(direction)
			for i in 14: await physics_frame
			Input.action_release(direction)
			if game.player.position.distance_to(start)>0.35:
				moved=true
				break
		if not moved:
			push_error("blocked spawn "+str(e.origin))
			quit(1)
			return
		checked+=1
	print("Walked from ",checked," grounded CT/T spawn locations")
	quit(0)
