extends SceneTree

func _initialize():
	run.call_deferred()

func press(code):
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	root.push_input(event)
	await process_frame

func run():
	change_scene_to_file("res://scenes/entry.tscn")
	await scene_changed
	for i in 5:
		await process_frame
	var entry: Button
	for button in current_scene.find_children("*", "Button", true, false):
		if button.text.begins_with("XXXX"):
			entry = button
	if not entry or not entry.is_visible_in_tree():
		push_error("Island button missing")
		quit(1)
		return
	print("Lobby ", entry.get_global_rect(), " footer ", entry.get_parent().get_global_rect())
	entry.pressed.emit()
	await scene_changed
	var game = current_scene
	assert(game.scene_file_path == "res://island/scenes/island.tscn")
	assert(game.loaded.size() > 0 and game.db.sites.size() == 2084)
	await press(KEY_TAB)
	assert(game.hero.locked)
	await press(KEY_ESCAPE)
	assert(not game.hero.locked)
	await press(KEY_M)
	assert(game.survey and game.hero.atlas)
	await press(KEY_1)
	assert(not game.survey and abs(game.hero.position.x) < 1)
	await press(KEY_ESCAPE)
	for i in 5:
		await process_frame
	assert(current_scene.scene_file_path == "res://scenes/entry.tscn")
	print("ISLAND_SMOKE_OK")
	quit()
