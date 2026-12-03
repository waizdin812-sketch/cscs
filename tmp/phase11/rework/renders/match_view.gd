extends SceneTree

const OUT := "res://tmp/phase11/rework/renders/match"
const RELEASE_SHA := "4032c4bd6929e6ef0648fee4a19eb5bfa965ede47842031dc5b1e7deab178d31"
const NEAR := "res://assets/hd/lciay_full_near.glb"

var game
var stage_point: Vector3
var toward: Vector3
var cam := Camera3D.new()
var failures := []

func _initialize():
	call_deferred("run")

func check(ok: bool, info: String):
	if not ok:
		failures.append(info)
		push_error(info)

func place_actor():
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var graph: AStar3D = game.routes.graph
	for area in graph.get_point_ids():
		var p := graph.get_point_position(area)
		var floor_hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*1.5,p-Vector3.UP*1.8,1))
		if floor_hit.is_empty() or floor_hit.normal.y < .96: continue
		var ground: Vector3 = floor_hit.position + Vector3.UP*.015
		for angle in range(0,360,30):
			var dir := Vector3.FORWARD.rotated(Vector3.UP,deg_to_rad(angle))
			var clear := true
			for h in [.3,1.2,1.9]:
				var a: Vector3 = ground+Vector3.UP*h
				if not space.intersect_ray(PhysicsRayQueryParameters3D.create(a,a+dir*3.6,1)).is_empty():
					clear=false
			if clear:
				stage_point=ground
				toward=dir
				return
	check(false,"No clear camera lane")

func take(view_id: String, distance: float, y: float, fov: float, variant: String):
	var focus := stage_point+Vector3.UP*y
	var side := toward.cross(Vector3.UP).normalized()
	var view := (toward+side*.39+Vector3.UP*.075).normalized()
	cam.fov = fov
	cam.look_at_from_position(focus+view*distance, focus)
	cam.current=true
	var ctrl = game.role_character.get_node_or_null("BodyLOD")
	if ctrl:
		ctrl._process(1.0)
	for _i in 3:
		await process_frame
		await RenderingServer.frame_post_draw
	if ctrl:
		ctrl._process(1.0)
		var expected_stream := 3 if view_id == "body" else 0
		check(ctrl.tier == 0 and ctrl.active_mesh == expected_stream, "Game near tier and stream for " + view_id)
	print(variant," ",view_id," ",game.role_character.scene_file_path," active mesh ",ctrl.active_mesh if ctrl else "original",
		" camera ",cam.global_transform," focal ",focus)
	var im := root.get_texture().get_image()
	check(im.get_size()==Vector2i(1600,900),"Unexpected game window dimensions")
	check(im.save_png(OUT.path_join(variant+"_"+view_id+".png"))==OK,"PNG write")

func run():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	check(FileAccess.get_sha256(NEAR)==RELEASE_SHA,"Wrong game asset hash")
	var entry=load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	game=entry.get_child(0)
	await process_frame
	game.menu.select_mode("objective")
	game.menu.select_team("CT")
	game.menu.arena="cf_dust"
	game.menu.select_role("lciay")
	game.menu.team_size=2
	game.menu.detailed_hands=true
	game.rng.seed=1331
	game.menu.start_requested.emit("objective","lciay")
	check(game.phase == "freeze","Match start")
	game.set_physics_process(false)
	game.phase="active"
	game.menu.close()
	game.hud.hide()
	game.banner.hide()
	game.weapon_icon.hide()
	await physics_frame
	place_actor()
	game.player.look_at_from_position(stage_point,stage_point+toward)
	game._set_camera_mode(true)
	game.local.give("m4a1")
	game.local.equip("m4a1")
	game.add_child(cam)
	cam.current=true
	cam.cull_mask=3
	for hd in [false,true]:
		game.menu.detailed_hands=hd
		game._load_role_character()
		game._refresh_weapon()
		await process_frame
		var expected: String = NEAR if hd else "res://assets/catalog/players/lciay.glb"
		check(game.role_character.scene_file_path==expected,"Game model path")
		var anim: AnimationPlayer = game.role_animation
		anim.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		anim.play("ref_aim_carbine",0)
		anim.seek(0,true)
		anim.advance(0)
		var skeletons=game.role_character.find_children("*","Skeleton3D",true,false)
		skeletons[0].force_update_all_bone_transforms()
		game.held._process(0)
		var name_: String="current" if hd else "original"
		await take("body",2.64,.835,38.0,name_)
		await take("face",.73,1.425,52.0,name_)
	print("Native game asset SHA256 ",FileAccess.get_sha256(NEAR)," compact near SHA256 ",FileAccess.get_sha256("res://assets/hd/lciay_near_mesh.res")," stage ",stage_point," facing ",toward," failures ",failures)
	entry.free()
	quit(0 if failures.is_empty() else 1)
