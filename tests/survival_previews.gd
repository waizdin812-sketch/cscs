extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	var menu=game.menu
	menu.select_mode("survival")
	menu.select_role("lciay")
	assert(menu.model_path==game.CHARACTERS.LCIAY)
	assert(menu.model_pivot.get_child(0).scene_file_path==menu.model_path)
	menu.base_choice.button_pressed=true
	assert(menu.model_path==preload("res://scripts/lciay_lod.gd").PHASE15_BASE)
	menu.base_choice.button_pressed=false
	assert(menu.model_path==game.CHARACTERS.LCIAY)
	var db=game.survival.homes
	db.path="user://preview_%d.json"%Time.get_ticks_usec()
	db.read_save()
	menu.survival_players=2
	menu.arena="foundry"
	await game._load_match("survival","lciay")
	game.set_physics_process(false)
	await physics_frame
	game._toggle_bag()
	await process_frame
	var v=game.bag_view
	assert(game.bag_model_path==game.CHARACTERS.LCIAY)
	assert(v.portrait.get_global_rect().size.round()==Vector2(game.bag_viewport.size))
	var overrides:=0
	for mesh in game.bag_pivot.find_children("*","MeshInstance3D",true,false):
		for i in mesh.get_surface_override_material_count():
			var mat=mesh.get_surface_override_material(i)
			if mat is ShaderMaterial and mat.get_shader_parameter("studio_preview"):
				overrides+=1
				assert(not mesh.mesh.surface_get_material(i).get_shader_parameter("studio_preview"))
	assert(overrides>0)
	var event:=InputEventMouseButton.new()
	event.pressed=true
	event.position=v.portrait.get_global_rect().get_center()
	event.button_index=MOUSE_BUTTON_WHEEL_UP
	root.push_input(event,true)
	assert(game.bag_camera.fov<29)
	event.button_index=MOUSE_BUTTON_RIGHT
	root.push_input(event,true)
	assert(is_equal_approx(game.bag_camera.fov,29))
	print("PREVIEW PASS ",game.bag_model_path," ",overrides)
	game.return_lobby()
	if game.menu.music: game.menu.music.stop()
	game.queue_free()
	await process_frame
	await create_timer(.5).timeout
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	quit()
