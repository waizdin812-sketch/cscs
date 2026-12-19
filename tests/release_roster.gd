extends SceneTree

func _initialize() -> void:
	call_deferred("_check")

func _check() -> void:
	var main: PackedScene = load(ProjectSettings.get_setting("application/run/main_scene"))
	var entry := main.instantiate()
	root.add_child(entry)
	await physics_frame
	var game = entry.get_child(0)
	var registry := preload("res://assets/catalog/characters/character_models.gd")
	if game.menu.stage < 36:
		quit(1)
		return
	var selected := OS.get_cmdline_user_args()
	for mapping: Array in registry.RELEASE_ROLES:
		var id: String = mapping[0]
		if not selected.is_empty() and id not in selected:
			continue
		var asset: String = mapping[1]
		var expected := "res://assets/catalog/characters/%s/%s_v3.scn" % [asset, asset]
		if not game.catalog.roles.has(id) or game.catalog.roles[id].model != expected:
			push_error("Incorrect catalog entry for " + id)
			quit(2)
			return
		var role: Dictionary = game.catalog.roles[id]
		game.menu.select_team(role.team)
		game.menu.select_role(id)
		game.menu.team_size = 5
		game.menu.start_requested.emit("objective", id)
		while game.phase == "loading":
			await process_frame
		var mesh := game.role_character.find_child(asset + "Body", true, false) as MeshInstance3D
		if mesh == null or mesh.skin == null or game.role_character.scene_file_path != expected or game.state_by_body.size() != 10:
			push_error("Player failed to load " + id)
			quit(3)
			return
		var lod := mesh.get_node("Distance")
		var previous := 1000000
		for distance: float in [2.,9.,17.]:
			lod.update_distance(distance)
			var count: int = mesh.mesh.surface_get_array_index_len(0) / 3
			if count <= 0 or count >= previous:
				push_error("Invalid LOD for " + id)
				quit(4)
				return
			previous = count
		for actor in game.state_by_body:
			if actor != game.player and game.state_by_body[actor].team == role.team:
				game.state_by_body[actor].role_id = id
				game._bot_visual(actor)
				if actor.model.scene_file_path != expected:
					push_error("Bot loaded wrong model for " + id)
					quit(5)
					return
				break
		if game.role_animation.get_animation_list().size() != 73:
			push_error("Incomplete animation set for " + id)
			quit(6)
			return
		print("PACKAGED_ROLE ", id)
		game.return_lobby()
		await process_frame
		await process_frame
	entry.queue_free()
	await process_frame
	print("PACKAGED_ROSTER_PASS")
	quit()
