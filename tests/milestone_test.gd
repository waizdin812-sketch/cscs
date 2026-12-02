extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	var game = entry.get_child(0)
	var key := OS.get_executable_path().get_file().get_basename()
	var counts := {"CSCS-Phase3":4,"CSCS-Phase4":12,"CSCS-Phase5A":12,"CSCS-Phase5B":16,"CSCS-Phase5":16,"CSCS-Phase6":54,"CSCS-Phase7":54,"CSCS-Phase8":54,"CSCS-Phase9":54,"CSCS":54}
	var ok := true
	if key == "CSCS-Phase2":
		ok = game.get_script().resource_path == "res://scripts/main.gd" and game.ammo == 30
	else:
		ok = counts.has(key) and game.catalog.roles.size() == counts[key] and game.menu.visible
		if ok:
			var mode: String = game.menu.mode
			game.start_match(mode,"gsg9")
			await physics_frame
			ok = game.phase == "freeze" and game.state_by_body.size() == (2 if mode == "duel" else 10 if game.stage.to_int() >= 7 else 4)
	print("Milestone entry ",key," ", "PASS" if ok else "FAIL")
	entry.queue_free()
	await process_frame
	quit(0 if ok else 1)
