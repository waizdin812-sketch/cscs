extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func capture(path: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	if image.save_png(path)!=OK: push_error("截图写入失败 "+path)

func run() -> void:
	var filename := OS.get_executable_path().get_file().get_basename()
	var phase := int(filename.trim_prefix("CSCS-Phase"))
	var output := ""
	var section := ""
	var pictures := false
	for arg in OS.get_cmdline_user_args():
		if arg=="--screenshots": pictures=true
		if arg.begins_with("--output="): output = arg.trim_prefix("--output=")
		if arg.begins_with("--section="): section = arg.trim_prefix("--section=")
	var entry=load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	var game=entry.get_child(0)
	var failures := []
	if int(game.stage)!=phase or game.menu.stage!=phase or phase not in [6,7,8,9]: failures.append("filename/stage")
	if game.catalog.roles.size()!=54 or not game.menu.music: failures.append("roster/music")
	var expected := 63 if phase==6 else (132 if phase==7 else 133)
	if game.catalog.weapons.size()!=expected: failures.append("equipment count")
	var folder := output.path_join("phase%d" % phase)
	if pictures:
		game.menu.select_role("lciay")
		await capture(folder.path_join("lciay-lobby.png"))
	game.start_match("objective","lciay")
	await physics_frame
	if game.phase!="freeze" or game.state_by_body.size()!=(4 if phase==6 else 10): failures.append("team match")
	if pictures:
		var key := InputEventKey.new()
		key.keycode = KEY_B
		key.pressed = true
		game._unhandled_input(key)
		await capture(folder.path_join("shop.png"))
	game.return_lobby()
	game.start_match("infection","lciay")
	await physics_frame
	if game.state_by_body.size()!=(8 if phase>=8 else 4): failures.append("infection attendance")
	var report := {"platform":OS.get_name(),"section":section,"stage":game.stage,"roles":game.catalog.roles.size(),"weapons":game.catalog.weapons.size(),"failures":failures,"purchases":[]}
	var file := FileAccess.open(output.path_join("phase9/match-Windows-%s.json" % section),FileAccess.WRITE)
	file.store_string(JSON.stringify(report,"  "))
	print("PHASE ", report)
	entry.queue_free()
	await process_frame
	await process_frame
	quit(int(not failures.is_empty()))
