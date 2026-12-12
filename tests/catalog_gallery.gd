extends SceneTree

# Render the exported game. Freeze time, money and rare identities are controlled
# to keep the subject visible. Catalog acceptance is tested by the match driver.
var game
var dest := ""
var files: Array[String] = []
var failures: Array[String] = []

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): dest=arg.trim_prefix("--output=")
	call_deferred("run")

func photo(relative: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var path := dest.path_join("phase9/catalog").path_join(relative+".png")
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if root.get_texture().get_image().save_png(path)==OK: files.append(relative)
	else: failures.append(relative)

func lobby_match(mode: String,id: String) -> void:
	if game.phase!="lobby": game.return_lobby()
	game.menu.select_mode(mode)
	game.menu.select_team(game.catalog.roles[id].team)
	game.menu.select_role(id)
	game.start_match(mode,id)
	game.elapsed=-50
	await physics_frame

func idle_pose() -> void:
	if game.viewmodel_animation:
		game._play_viewmodel_animation(game._idle_clip())
		game.viewmodel_animation.advance(0.2)
	game._update_hud()

func settle_spawns() -> void:
	for body: CharacterBody3D in game.state_by_body:
		var ray := PhysicsRayQueryParameters3D.create(body.position+Vector3.UP*0.15,body.position+Vector3.DOWN*4,1)
		var floor_hit := body.get_world_3d().direct_space_state.intersect_ray(ray)
		if not floor_hit.is_empty():
			body.position = floor_hit.position+Vector3.UP*0.002
			body.velocity = Vector3.ZERO

func body_photo(path: String) -> void:
	settle_spawns()
	game.third_person_camera.fov=43
	game._set_camera_mode(true)
	game._position_inspection_camera()
	await photo(path)
	game.third_person_camera.fov=75
	game._set_camera_mode(false)

func role_photos() -> void:
	for id: String in game.catalog.roles:
		game.return_lobby()
		var r: Dictionary=game.catalog.roles[id]
		game.menu.select_team(r.team)
		for choice in game.menu.grid.get_children():
			if choice.get_meta("role_id","")==id:
				game.menu.scroll.ensure_control_visible(choice)
				choice.pressed.emit()
				break
		if game.menu.selected_role!=id or game.menu.preview.texture.resource_path!=r.preview: failures.append(id+" portrait")
		await photo("roles/"+id+"/menu")
		game.start_match("objective",id)
		await physics_frame
		if game.role_character.scene_file_path!=r.model: failures.append(id+" body")
		await body_photo("roles/"+id+"/body")

func weapon_photos() -> void:
	for side in ["CT","T"]:
		await lobby_match("objective","lciay" if side=="CT" else "leet")
		for id: String in game.catalog.weapons:
			var w: Dictionary=game.catalog.weapons[id]
			if w.get("infected_only",false) or (w.slot=="objective" and side!="T"): continue
			if w.slot!="objective" and (w.team=="T" if side=="CT" else w.team!="T"): continue
			game.elapsed=-2
			game.local.cash=16000
			if not id in game.local.slots.values():
				var result: String=game.purchase(id)
				if not result.begins_with("已购买"):
					failures.append(id+" "+result)
					continue
			game.local.equip(id)
			game._refresh_weapon()
			idle_pose()
			if game.weapon!=id or game.viewmodel.scene_file_path!=w.view[str(int(game.catalog.roles[game.role].hand))]: failures.append(id+" model")
			await photo("weapons/"+id)
			if w.has("alternate"):
				game.local.alternate=true
				game._refresh_weapon()
				idle_pose()
				await photo("weapons/"+id+"-alternate")
				game.local.alternate=false
		if side=="CT":
			game.local.cash=16000
			game.local.give("usp")
			game.purchase("@helmet")
			game.purchase("@night")
			game.purchase("@shield")
			game.local.shield_up=true
			idle_pose()
			await photo("equipment/shield")
			game.local.shield_up=false
			game.night_enabled=true
			game._tick_effects(0)
			await photo("equipment/night-vision")

func special_photos() -> void:
	game.menu.infection_players=8
	await lobby_match("infection","gsg9")
	for attempt in 120:
		game.phase="active"
		game.bio_started=true
		game.bio.start()
		if game.local.hero: break
		game.start_round()
	if not game.local.hero: failures.append("hero selection")
	game.menu.close()
	idle_pose()
	await photo("special/hero-hands")
	await body_photo("special/hero-body")
	game.bio.infect_actor(game.player,true,null,7000)
	game.menu.close()
	for id: String in game.bio.data.classes:
		game.local.zombie_class=id
		for level in [1,2]:
			game.local.bio_level=level
			game.local.equip("knife")
			game.bio.refresh(game.player)
			idle_pose()
			var stem := "special/"+id+("-host" if level==1 else "-origin")
			await photo(stem+"-hands")
			await body_photo(stem+"-body")
	game.local.equip("zombibomb")
	game._refresh_weapon()
	idle_pose()
	await photo("weapons/zombibomb")
	for id: String in game.bio.data.custom:
		game.menu.custom_identity=id
		await lobby_match("infection","gsg9")
		game.phase="active"
		game.bio_started=true
		game.bio.start()
		game.menu.close()
		idle_pose()
		if game.local.custom_id!=id: failures.append("identity "+id)
		await photo("special/"+id+"-hands")
		await body_photo("special/"+id+"-body")

func run() -> void:
	var entry=load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	game=entry.get_child(0)
	game.rng.seed=20861
	game.menu.team_size=2
	game.menu.select_mode("objective")
	await role_photos()
	await weapon_photos()
	await special_photos()
	var report=FileAccess.open(dest.path_join("phase9/match-Windows-catalog-gallery.json"),FileAccess.WRITE)
	report.store_string(JSON.stringify({"section":"catalog-gallery","platform":OS.get_name(),"failures":failures,"files":files,"purchases":[]},"  "))
	print("CATALOG GALLERY ",files.size()," screenshots, failures ",failures)
	entry.queue_free()
	await process_frame
	quit(int(not failures.is_empty()))
