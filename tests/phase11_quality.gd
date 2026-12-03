extends SceneTree

var folder := "res://tmp/phase11/rework"
var game
var failures := []
var cases := []
var map_shape: Shape3D
var original_spawn := Vector3.ZERO
var baseline := {}
var lod_only := false

func check(ok: bool, label: String) -> void:
	if not ok:
		failures.append(label)
		push_error(label)

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg == "--lciay-lod-only": lod_only = true
		if arg.begins_with("--output="):
			folder = arg.trim_prefix("--output=")
	call_deferred("run")

func capture(label: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(folder.path_join(label+".png")) == OK, label)

# Keep the whole approach/return sequence for inspecting temporal shimmer or
# an abrupt silhouette change at a tier boundary. The key stills stay full size.
func route_frame(path: String, index: int) -> void:
	var dir:=folder.path_join("motion").path_join(path)
	if index==0: DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	await RenderingServer.frame_post_draw
	var frame:=root.get_texture().get_image()
	frame.resize(640,360,Image.INTERPOLATE_LANCZOS)
	check(frame.save_jpg(dir.path_join("%03d.jpg"%index),.91)==OK,"write route frame")

func start(mode: String, hd: bool) -> void:
	game.menu.select_mode(mode)
	game.menu.select_team("CT")
	game.menu.arena = "cf_dust"
	game.menu.select_role("lciay")
	game.menu.team_size = 2
	game.menu.infection_players = 4
	var toggle = game.menu.top.find_children("*", "CheckButton", true, false)[0]
	toggle.button_pressed = hd
	game.rng.seed = 1331
	game.menu.start_requested.emit(mode, "lciay")
	check(game.phase == "freeze", "lobby starts " + mode)
	game.set_physics_process(false)
	game.phase = "active"
	game.elapsed = 1
	game._update_hud()
	await physics_frame

func view_and_map(hd: bool) -> void:
	var tag := "hd" if hd else "original"
	await start("objective", hd)
	var collision: CollisionShape3D = game.get_node("MapCollision").get_child(0)
	if not hd:
		map_shape = collision.shape
		original_spawn = game.player.position
	else:
		check(collision.shape == map_shape and game.player.position.is_equal_approx(original_spawn), "identical collision and spawn")
	var patch: Node3D = game.get_node_or_null("OriginalMap/PassageDetail")
	check((patch != null and patch.visible) == hd, tag+" map quality")
	if hd and patch:
		var changed := 0
		for m: MeshInstance3D in patch.find_children("*","MeshInstance3D",true,false):
			for i in m.mesh.get_surface_count():
				var material := m.get_surface_override_material(i) as ShaderMaterial
				if material and material.get_shader_parameter("diffuse_map").resource_path.begins_with("res://assets/hd/cf_dust/"):
					changed += 1
		check(changed == 9, "nine detailed map materials")
	game._set_camera_mode(false)
	game.local.give("m4a1")
	game.local.equip("m4a1")
	game._refresh_weapon()
	game._update_hud()
	var source: String = game._studio_model_path()
	var visual: String = game.viewmodel.scene_file_path
	check(source.ends_with("catalog/view/m4a1_1.glb"),tag + " Studio attachment source")
	check(visual == ("res://assets/hd/view/m4a1_1.glb" if hd else source),tag + " first-person asset")
	game._play_viewmodel_animation("idle_unsil")
	var eye := Vector3(-33.7,-8.47,-21.0)
	var doors := Vector3(-33.55,-8.12,-15.62)
	var crate := Vector3(-36.16,-8.85,-20.61)
	game.hud.hide()
	game.weapon_overlay.hide()
	# Walk from the timber crates to the recessed door; compare the same world-space samples.
	for frame in 49:
		var i := 24 - absi(24-frame)
		var t := i/24.0
		game.camera.global_position = eye.lerp(Vector3(-32.7,-8.52,-17.82), t)
		game.camera.look_at(crate.lerp(doors, t))
		if frame in [0,12,24]:
			await capture(tag+"-passage-"+str(i/3))
		else:
			await process_frame
		await route_frame(tag+"-passage",frame)
	game.weapon_overlay.show()
	game.camera.global_position = eye
	game.camera.look_at(doors)
	game.viewmodel_animation.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var enemy
	for other in game.state_by_body:
		if game.state_by_body[other].team == "T":
			enemy = other
			break
	var enemy_start: Vector3 = enemy.position
	var aim: Vector3 = -game.camera.global_basis.z
	var marker := eye+aim*3.5
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var ground := space.intersect_ray(PhysicsRayQueryParameters3D.create(marker+Vector3.UP*1.7,marker-Vector3.UP*4,1))
	check(not ground.is_empty(),"target stands on BSP ground")
	if ground.is_empty(): return
	enemy.position = ground.position+Vector3.UP*.015
	var target: Vector3 = enemy.position+Vector3.UP*1.16
	game.camera.look_at(target)
	await physics_frame
	game.local.reserve[game.local.ammo_type("m4a1")] = 30
	for silenced in [false,true]:
		var variant := "silenced" if silenced else "open"
		game.local.tick(game.local.action_time)
		if game.local.suppressed != silenced:
			game._secondary()
			game.local.tick(game.local.action_time)
		check(game.local.suppressed == silenced, tag+" toggles silencer")
		game._play_viewmodel_animation(game._idle_clip())
		game.viewmodel_animation.advance(0)
		await capture(tag+"-m4a1-"+variant+"-idle")
		var before: int = game.local.clips.m4a1
		var hp: int = game.state_by_body[enemy].hp
		check(game._shoot(game.player,-game.camera.global_basis.z),tag+" "+variant+" fires")
		check(game.local.clips.m4a1 == before-1,tag+" "+variant+" spends one round")
		game.viewmodel_animation.advance(.012)
		await process_frame
		await RenderingServer.frame_post_draw
		var emitters: Array = game.viewmodel.find_children("*","Sprite3D",true,false)
		check(not emitters.is_empty(),tag+" "+variant+" visible muzzle sprite")
		check(root.get_texture().get_image().save_png(folder.path_join(tag+"-m4a1-"+variant+"-fire.png")) == OK, "save flash")
		for frame in 7: await process_frame
		var damage: int = hp-game.state_by_body[enemy].hp
		check(damage > 0, tag+" hits enemy collider")
		var interval: float = game.local.action_time
		game.local.tick(interval)
		Input.action_press("reload")
		game._physics_process(0)
		Input.action_release("reload")
		check(game.local.reloading,tag+" starts gameplay reload")
		var reload_time: float = game.local.action_time
		var elapsed := 0
		while game.local.reloading and elapsed < 240:
			game.local.tick(1./60.)
			elapsed+=1
			if elapsed==87:
				game.viewmodel_animation.advance(87./60.)
		check(game.local.clips.m4a1 == before and elapsed == 183, tag+" reload refills at 3.05 s")
		var values := [damage,interval,reload_time,elapsed]
		if hd: check(baseline[variant] == values, "same damage and weapon timing "+variant)
		else: baseline[variant] = values
		game.camera.global_position = eye
		game.camera.look_at(target)
		await capture(tag+"-m4a1-"+variant+"-reload")
		cases.append({"hd":hd,"silenced":silenced,"model":visual,"flash_sprites":emitters.size(),"damage":damage,"shot_interval":interval,"reload_seconds":reload_time,"reload_ticks":elapsed})
	enemy.position = enemy_start
	if hd: await inspect_lods()
	var site: Vector3 = game._site_center(0)
	game.carrier.position = site
	game._tick_objective(3.1)
	check(game.device_status == "planted", tag+" bomb planted")
	for body in game.state_by_body:
		if body != game.player and game.state_by_body[body].team == "CT":
			body.position = site
	game._tick_objective(10.1)
	check(game.winner == "CT" and game.score.CT == 1,tag+" defuse round scored")
	game.hud.show()
	game._update_hud()
	await capture(tag+"-objective-result")
	game.return_lobby()
	await process_frame

func inspect_lods() -> void:
	game._set_camera_mode(true)
	var ctr = game.role_character.get_node_or_null("BodyLOD")
	check(ctr != null, "normal match creates authored LOD control")
	if not ctr: return
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var axis := Vector3.ZERO
	var actor_pos := Vector3.ZERO
	for area in game.routes.graph.get_point_ids():
		var point: Vector3 = game.routes.graph.get_point_position(area)
		var ground := space.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP*1.7,point-Vector3.UP*2,1))
		if ground.is_empty() or ground.normal.y<.9: continue
		actor_pos = ground.position+Vector3.UP*.03
		for yaw in range(0,360,30):
			var candidate := Vector3.FORWARD.rotated(Vector3.UP,deg_to_rad(yaw))
			var right := candidate.cross(Vector3.UP)
			var clear := true
			for width: float in [-.65,0.,.65]:
				for height: float in [.22,1.,1.85]:
					var p := actor_pos+Vector3.UP*height+right*width
					if not space.intersect_ray(PhysicsRayQueryParameters3D.create(p,p+candidate*16,1)).is_empty():
						clear = false
						break
				if not clear: break
			if clear:
				axis = candidate
				break
		if axis != Vector3.ZERO: break
	check(axis != Vector3.ZERO, "camera has clear approach to character")
	if axis == Vector3.ZERO: return
	var focus := actor_pos+Vector3.UP*1.1
	game.player.look_at_from_position(actor_pos,actor_pos+axis,Vector3.UP)
	game.role_animation.play("ref_aim_carbine")
	game.role_animation.advance(0)
	var skeleton = game.role_character.find_children("*","Skeleton3D",true,false)[0]
	var samples := []
	var last := -1
	var route := []
	for index in 105:
		var distance := 1.8 + .255*float(52-absi(52-index))
		var camera_pos := focus+axis*distance+Vector3.UP*.19
		game.third_person_camera.global_position = camera_pos
		game.third_person_camera.look_at(focus)
		ctr._process(.25)
		check(skeleton == game.role_character.find_children("*","Skeleton3D",true,false)[0], "LOD retains skeleton")
		if ctr.tier != last:
			last = ctr.tier
			route.append(last)
			samples.append([snappedf(distance,.01),ctr.LABELS[last]])
		if index in [0,16,52,70,104]:
			await capture("hd-distance-"+str(index))
		else: await process_frame
		await route_frame("hd-distance",index)
	check(route==[0,1,2,1,0], "continuous approach and retreat select all three tiers")
	cases.append({"lod_route":samples,"route_frames":105})
	var authored := {}
	var material_ids := {}
	for part: MeshInstance3D in ctr.parts:
		authored[str(part.name)] = [part.mesh,part.skin]
		for surface in part.mesh.get_surface_count():
			var mat := part.mesh.surface_get_material(surface)
			material_ids[mat.resource_name] = mat
	for required in ["Skin", "Uniform", "Footwear", "Headwear", "Hair", "Hands", "Face", "Eyes_L", "Eyes_R", "Eyelashes", "Brows", "UpperLip", "LowerLip"]:
		check(authored.has(required), "near scene contains " + required)
	var close_streams := []
	for distance: float in [.45, 1.8, 8.0, 15.0, .45]:
		game.third_person_camera.global_position = focus + axis * distance
		game.third_person_camera.look_at(focus)
		ctr._process(.25)
		close_streams.append(ctr.active_mesh)
		var inspection: bool = ctr.active_mesh == 0
		check(ctr.batch.visible != inspection, "inspection and merged meshes are mutually exclusive")
		for part: MeshInstance3D in ctr.parts:
			check(part.visible == inspection, "correct visibility of " + str(part.name))
			check(part.mesh == authored[str(part.name)][0] and part.skin == authored[str(part.name)][1], "preserve editable mesh and bind for " + str(part.name))
		if not inspection:
			var merged: ArrayMesh = ctr.batch.mesh
			var names: PackedStringArray = merged.get_meta("parts")
			var labels := {}
			for surface in merged.get_surface_count():
				var label := merged.surface_get_name(surface)
				labels[label] = true
				check(material_ids.has(label) and merged.surface_get_material(surface) == material_ids.get(label), "batch reuses near material " + label)
			for required in ["Skin", "Uniform", "Footwear", "Face", "Hands", "Eyes_L", "Eyes_R"]:
				check(required in names, "distance batch includes " + required)
			if ctr.active_mesh == ctr.NEAR_PLAY:
				check(names.size() == authored.size() and labels.size() == material_ids.size(), "gameplay near merges all parts and materials")
			check(ctr.batch.get_node(ctr.batch.skeleton) == skeleton and ctr.batch.skin != null, "batch follows the animated skeleton")
		check(skeleton == game.role_character.find_children("*","Skeleton3D",true,false)[0], "distance changes preserve the animated rig")
	check(close_streams == [0, ctr.NEAR_PLAY, 1, 2, 0], "returning from all gameplay tiers restores all near parts")
	cases.append({"streams":close_streams,"distances_m":[.45,1.8,8.,15.,.45],"restored_parts":authored.keys(),"near_materials":material_ids.keys()})
	var ally
	for actor in game.state_by_body:
		if actor!=game.player and game.state_by_body[actor].team=="CT": ally=actor
	if ally:
		var f = game.state_by_body[ally]
		f.role_id="lciay"
		f.give("m4a1")
		f.equip("m4a1")
		game._bot_visual(ally)
		ally.look_at_from_position(actor_pos+axis*3,actor_pos+axis*4)
		game.third_person_camera.global_position=ally.position+axis*.35+axis.cross(Vector3.UP)*1.9+Vector3.UP*1.3
		game.third_person_camera.look_at(ally.position+Vector3.UP*1.12)
		check(ally.model.scene_file_path==ctr.NEAR and ally.held!=null,"normal teammate wears HD body and M4A1")
		await capture("hd-teammate-m4a1")
		f.tick(f.action_time)
		check(game._shoot(ally,axis),"teammate fires with equipped M4A1")
		await capture("hd-teammate-m4a1-fire")

func infection_round() -> void:
	await start("infection", true)
	var former: String = game.role_character.scene_file_path
	game.elapsed = 20
	game._tick_rules(.01)
	var source
	for actor in game.state_by_body:
		if game.state_by_body[actor].infected: source = actor
	check(source != null,"standard NST initial infection")
	if not game.local.infected: game._infect(game.player,false,source)
	check(game.local.infected and game.role_character.scene_file_path != former, "local infection changes skin")
	game._set_camera_mode(true)
	game.menu.close()
	game._update_hud()
	game._position_inspection_camera()
	await capture("hd-bio-infection")
	for actor in game.state_by_body:
		if not game.state_by_body[actor].infected: game._infect(actor,false,game.player)
	game._tick_rules(.01)
	check(game.winner == "infected" and game.score.infected == 1, "standard NST all-infected result")
	game._update_hud()
	await capture("hd-bio-result")
	game.return_lobby()

func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder))
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	game = entry.get_child(0)
	await process_frame
	if lod_only:
		await start("objective", true)
		await inspect_lods()
		game.return_lobby()
	else:
		await view_and_map(false)
		await view_and_map(true)
		await infection_round()
	entry.free()
	var file = FileAccess.open(folder.path_join("match-"+OS.get_name()+"-phase11-quality.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"section":"phase11-quality","platform":OS.get_name(),"cases":cases,"failures":failures},"  "))
	quit(1 if failures else 0)
