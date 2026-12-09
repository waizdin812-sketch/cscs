extends SceneTree

var failures: Array[String] = []


func _initialize() -> void:
	run.call_deferred()


func check(condition: bool, label: String) -> void:
	print("PASS " if condition else "FAIL ", label)
	if not condition:
		failures.append(label)


func run() -> void:
	var entry := (load("res://scenes/entry.tscn") as PackedScene).instantiate()
	root.add_child(entry)
	await process_frame
	var game = entry.get_child(0)
	game.menu.select_mode("objective")
	game.menu.select_team("T")
	game.menu.select_role("terror")
	game.menu.team_size = 2
	game.menu.arena = "de_dust2"
	game.start_match("objective", "terror")
	game.elapsed = -0.001
	for frame in 20:
		await physics_frame
		if game.phase == "active":
			break
	check(game.phase == "active", "match reaches active phase")
	game.set_physics_process(false)
	game.local.action_time = 0.0
	check(game._shoot(game.player, -game.camera.global_basis.z), "Glock shot accepted")
	await RenderingServer.frame_post_draw
	var visible_flashes := 0
	for sprite: Sprite3D in game.viewmodel.find_children("*", "Sprite3D", true, false):
		if sprite.layers == 4 and sprite.texture != null and sprite.texture.resource_path.contains("studio_flash") and sprite.visible:
			visible_flashes += 1
	check(visible_flashes == 1, "view flash survives to first rendered frame")
	check(not game.view_flash_attachments.is_empty(), "flash attachment remains during its event")
	game._play_viewmodel_animation(game._idle_clip())
	check(game.view_flash_attachments.is_empty(), "animation switch immediately clears pending flash attachments")
	for frame in 5:
		await RenderingServer.frame_post_draw
	var remaining_flashes := 0
	for sprite: Sprite3D in game.viewmodel.find_children("*", "Sprite3D", true, false):
		if sprite.layers == 4 and sprite.texture != null and sprite.texture.resource_path.contains("studio_flash"):
			remaining_flashes += 1
	check(remaining_flashes == 0, "stale flash cannot survive a replacement animation")
	game.local.action_time = 0.0
	check(game._shoot(game.player, -game.camera.global_basis.z), "second Glock shot accepted")
	for frame in 5:
		await RenderingServer.frame_post_draw
	check(game.view_flash_attachments.is_empty(), "completed flash releases its attachment")
	game.local.burst = true
	game.local.burst_left = 3
	game.local.action_time = 0.0
	check(game._shoot(game.player, -game.camera.global_basis.z), "Glock burst accepted")
	check(game.view_flash_attachments.size() == 3, "burst schedules three model events")
	var old_attachments: Array = game.view_flash_attachments.duplicate()
	game.local.equip("knife")
	game._refresh_weapon()
	check(game.view_flash_attachments.is_empty(), "switching weapons cancels delayed burst events")
	for frame in 8:
		await RenderingServer.frame_post_draw
	for attachment in old_attachments:
		check(not is_instance_valid(attachment), "switched weapon releases its flash attachment")
	entry.queue_free()
	await process_frame
	print("PHASE13 MUZZLE failures=", failures.size())
	quit(0 if failures.is_empty() else 1)
