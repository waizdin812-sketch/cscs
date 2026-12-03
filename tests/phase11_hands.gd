extends SceneTree

# Pose the actual imported character and its p_ weapon with the game's bone sync.
const Held = preload("res://scripts/held_model.gd")
var world := Node3D.new()
var camera := Camera3D.new()
var folder := "res://tmp/phase11/rework"
var role: Node3D
var skeleton: Skeleton3D
var player: AnimationPlayer
var held: Held
var rig_checks := 0
var failures := []
var camera_up := Vector3.UP

func check(condition: bool, message: String) -> void:
	if not condition:
		failures.append(message)
		push_error(message)

func _initialize() -> void:
	call_deferred("sample")

func shot(file: String, focus: Vector3, offset: Vector3, span: float) -> void:
	camera.size = span
	camera.far = offset.length()+span*1.8
	camera.position = focus + offset
	camera.look_at(focus,camera_up)
	await process_frame
	await RenderingServer.frame_post_draw
	var output := folder.path_join(file + ".png")
	if root.get_texture().get_image().save_png(output) != OK:
		push_error(output)
		quit(1)

func model(path: String) -> void:
	if role:
		role.free()
	role = load(path).instantiate()
	world.add_child(role)
	skeleton = role.find_children("*","Skeleton3D",true,false)[0]
	player = role.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	held = Held.new()
	role.add_child(held)

func pose(clip: String, fraction: float = 0.0) -> void:
	player.play(clip)
	player.seek(player.current_animation_length*fraction,true)
	player.advance(0)
	skeleton.force_update_all_bone_transforms()
	held._process(0)

func wrist(side: String) -> Transform3D:
	return skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone("Bip01 "+side+" Hand"))

func motion_study() -> void:
	model("res://assets/hd/lciay_hands.glb")
	pose("hand_open")
	var lamp:DirectionalLight3D=world.get_node("Key")
	for side in ["L","R"]:
		var w:=wrist(side)
		camera_up=w.basis.x
		var focus:=w*Vector3(.105,0,-.018)
		var view:=w.basis*Vector3(.11,.045,-.32)
		lamp.position=focus+view+w.basis.y*.24
		lamp.look_at(focus,camera_up)
		for digit in ["Thumb","Index","Middle","Ring","Little"]:
			pose("hand_open")
			for other in ["Thumb","Index","Middle","Ring","Little"]:
				for joint in range(1,4):
					skeleton.reset_bone_pose(skeleton.find_bone("%s_%s_%d"%[side,other,joint]))
			for k in range(1,4):
				var idx:=skeleton.find_bone("%s_%s_%d"%[side,digit,k])
				var sign_y:=1 if side=="L" else -1
				var axis:=Vector3(-.22*sign_y,.62,.78*sign_y).normalized() if digit=="Thumb" else Vector3.UP
				skeleton.set_bone_pose_rotation(idx,Quaternion(axis,deg_to_rad(50 if k==2 else 35)))
			skeleton.force_update_all_bone_transforms()
			await shot(side+"-"+digit,focus,view,.24)
		for clip in ["hand_open","hand_half","hand_fist"]:
			pose(clip)
			await shot(side+"-"+clip,focus,view,.24)
	var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/catalog.json"))
	held.equip(role,catalog.weapons.m4a1.held)
	var clay:=StandardMaterial3D.new()
	clay.albedo_color=Color("#bcc0c6")
	clay.roughness=.75
	var gun:=clay.duplicate() as StandardMaterial3D
	gun.albedo_color=Color("#515963")
	for geometry:MeshInstance3D in role.find_children("*","MeshInstance3D",true,false):
		geometry.material_override=gun if held.is_ancestor_of(geometry) else clay
	lamp.rotation_degrees=Vector3(-42,-31,0)
	camera_up=Vector3.UP
	pose("ref_aim_carbine")
	var focus:Vector3=(wrist("R").origin+wrist("L").origin)/2+Vector3.UP*.06
	pose("idle1")
	player.play("ref_aim_carbine",.42)
	for i in 60:
		if i==18: player.play("ref_shoot_carbine",.04)
		if i==26: player.play("ref_reload_carbine",.10)
		player.advance(1./24.)
		skeleton.force_update_all_bone_transforms()
		held._process(0)
		await shot("M4A1-%03d"%i,focus,Vector3(.62,.23,.52),.65)
	world.free()
	quit()

func proof(tag: String) -> void:
	pose("hand_open")
	var lines:=ImmediateMesh.new()
	var joints:=ImmediateMesh.new()
	var outline:=MeshInstance3D.new()
	var bones:=MeshInstance3D.new()
	var ink:=StandardMaterial3D.new()
	ink.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.albedo_color=Color("#35556d")
	var highlight:=ink.duplicate() as StandardMaterial3D
	highlight.albedo_color=Color("#f5ab54")
	highlight.no_depth_test=true
	var hide_surface:=ShaderMaterial.new()
	hide_surface.shader=Shader.new()
	hide_surface.shader.code="shader_type spatial; void fragment(){discard;}"
	var clay:=StandardMaterial3D.new()
	clay.albedo_color=Color("#b4b7bf")
	clay.roughness=.72
	var hand_basis:=wrist("R")
	var focus:=hand_basis*Vector3(.104,0,-.005)
	camera_up=hand_basis.basis.x
	lines.surface_begin(Mesh.PRIMITIVE_LINES,ink)
	for mesh: MeshInstance3D in role.find_children("*","MeshInstance3D",true,false):
		for surface in mesh.mesh.get_surface_count():
			var source=mesh.mesh.surface_get_material(surface)
			var hand_surface:bool=source.resource_name in ["Hand","Nail"]
			mesh.set_surface_override_material(surface,clay if hand_surface else hide_surface)
			if not hand_surface: continue
			var arrays=mesh.mesh.surface_get_arrays(surface)
			var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			for t in range(0,indices.size(),3):
				for k in 3:
					var a:Vector3=mesh.global_transform*points[indices[t+k]]
					var b:Vector3=mesh.global_transform*points[indices[t+(k+1)%3]]
					lines.surface_add_vertex(a+hand_basis.basis.z*.00035)
					lines.surface_add_vertex(b+hand_basis.basis.z*.00035)
	lines.surface_end()
	for view in [["dorsal",Vector3(.12,-.12,.37)],["palmar",Vector3(.1,.06,-.38)]]:
		var direction:Vector3=hand_basis.basis*view[1]
		var lamp=world.get_node("Key")
		lamp.position=focus+direction+hand_basis.basis.y*.20
		lamp.look_at(focus,camera_up)
		await shot(tag+"clay-"+view[0],focus,direction,.228)
	outline.mesh=lines
	world.add_child(outline)
	joints.surface_begin(Mesh.PRIMITIVE_LINES,highlight)
	for digit in ["Thumb","Index","Middle","Ring","Little"]:
		var previous:=hand_basis.origin
		for k in range(1,4):
			var bone:=skeleton.find_bone("R_%s_%d"%[digit,k])
			var point:=skeleton.global_transform*skeleton.get_bone_global_pose(bone).origin
			joints.surface_add_vertex(previous)
			joints.surface_add_vertex(point)
			previous=point
	joints.surface_end()
	bones.mesh=joints
	world.add_child(bones)
	await shot(tag+"topology-rig",focus,hand_basis.basis*Vector3(.02,-.03,.36),.225)
	outline.free()
	bones.free()
	# Reuse the imported weights (four influences per vertex) for a bind-pose overlay.
	var colors_material:=StandardMaterial3D.new()
	colors_material.vertex_color_use_as_albedo=true
	colors_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	var palette=[Color("#f39372"),Color("#6da9de"),Color("#8ac996"),Color("#d4ac62"),Color("#bd96c5")]
	var weights_overlay:=MeshInstance3D.new()
	var painted:=ArrayMesh.new()
	for mesh: MeshInstance3D in role.find_children("*","MeshInstance3D",true,false):
		for surface in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(surface).resource_name not in ["Hand","Nail"]: continue
			var a=mesh.mesh.surface_get_arrays(surface)
			var color:=PackedColorArray()
			for v in a[Mesh.ARRAY_VERTEX].size():
				var tint:=Vector3.ZERO
				for n in 4:
					var idx:int=a[Mesh.ARRAY_BONES][v*4+n]
					var factor:float=a[Mesh.ARRAY_WEIGHTS][v*4+n]
					var joint:=str(mesh.skin.get_bind_name(idx))
					var c:=Color("#526477")
					for digit in ["Thumb","Index","Middle","Ring","Little"]:
						if digit in joint:
							c=palette[["Thumb","Index","Middle","Ring","Little"].find(digit)]
							c=c.darkened(.14*(3-joint.right(1).to_int()))
					tint+=Vector3(c.r,c.g,c.b)*factor
				color.append(Color(tint.x,tint.y,tint.z))
			a[Mesh.ARRAY_COLOR]=color
			a[Mesh.ARRAY_WEIGHTS]=null
			a[Mesh.ARRAY_BONES]=null
			painted.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
			var wtransform:=mesh.global_transform
			weights_overlay.transform=wtransform
			mesh.set_surface_override_material(surface,hide_surface)
	weights_overlay.mesh=painted
	weights_overlay.material_override=colors_material
	world.add_child(weights_overlay)
	await shot(tag+"skin-weights",focus,hand_basis.basis*Vector3(.02,-.03,.36),.225)
	weights_overlay.free()
	for mesh: MeshInstance3D in role.find_children("*","MeshInstance3D",true,false):
		for surface in mesh.mesh.get_surface_count():
			mesh.set_surface_override_material(surface,null)

func sample() -> void:
	var lciay_only := "--section=phase11-lciay" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): folder=arg.trim_prefix("--output=")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder))
	root.add_child(world)
	world.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_HEIGHT
	camera.near=.005
	var env:=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("#364452")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color.WHITE
	env.ambient_light_energy=.52
	var environment:=WorldEnvironment.new()
	environment.environment=env
	world.add_child(environment)
	var light:=DirectionalLight3D.new()
	light.name="Key"
	world.add_child(light)
	light.rotation_degrees=Vector3(-40,-28,0)
	light.light_energy=.95
	if "--motion" in OS.get_cmdline_user_args():
		await motion_study()
		return
	var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/catalog.json"))
	for id in (["lciay"] if lciay_only else ["lciay","gsg9","jennifer"]):
		for quality in ["original","study"]:
			var hd:bool=quality=="study"
			var path:String="res://assets/hd/%s_hands.glb"%id if hd else catalog.roles[id].model
			if hd and lciay_only: path=preload("res://scripts/lciay_lod.gd").NEAR
			model(path)
			if hd:
				for side in ["L","R"]:
					for digit in ["Thumb","Index","Middle","Ring","Little"]:
						check(skeleton.find_bone(side+"_"+digit+"_3")>=0,id+" "+digit)
						rig_checks+=1
			var tag:String=id+"-"+quality+"-"
			if not hd:
				camera_up=Vector3.UP
				for yaw in [0,90,180]:
					var angle:=deg_to_rad(float(yaw))
					await shot(tag+"rest-body-"+str(yaw),Vector3(0,.89,0),Vector3(sin(angle),0,cos(angle))*2.3,1.92)
				var head:=skeleton.global_transform*skeleton.get_bone_global_pose(skeleton.find_bone("Bip01 Head")).origin+Vector3(0,.058,.028)
				var ankle:=skeleton.global_transform*skeleton.get_bone_global_pose(skeleton.find_bone("Bip01 R Foot")).origin
				await shot(tag+"rest-face",head,Vector3(.14,.045,.64),.365)
				await shot(tag+"rest-foot",ankle+Vector3(0,-.058,.023),Vector3(-.27,.1,.32),.31)
			for clip in (["hand_open","hand_half","hand_fist"] if hd else ["rest"]):
				if hd: pose(clip)
				var w:=wrist("R")
				camera_up=w.basis.x
				light.global_transform.basis=w.basis*Basis.from_euler(Vector3(.35,-.65,.0))
				var focus:=w*Vector3(.108,0,-.01)
				await shot(tag+clip+"-back",focus,w.basis*Vector3(.02,-.03,.36),.225)
				if hd:
					# Camera stays between the palm and the body.
					light.global_transform.basis=w.basis*Basis.from_euler(Vector3(.4,2.45,.0))
					await shot(tag+clip+"-palm",focus,w.basis*Vector3(.010,.01,-.14),.225)
			if hd: await proof(tag)
			light.rotation_degrees=Vector3(-40,-28,0)
			for pair in [["m4a1","carbine"],["deagle","onehanded"],["elite","dualpistols"],["knife","knife"],["ak47","ak47"],["mp5navy","mp5"],["m3","shotgun"],["m249","m249"],["awp","rifle"]]:
				held.equip(role,catalog.weapons[pair[0]].held)
				var aim: String="ref_aim_"+str(pair[1])
				pose(aim if player.has_animation(aim) else "ref_aim_rifle")
				var w:=wrist("R")
				camera_up=Vector3.UP
				await shot(tag+pair[0],w.origin+Vector3(0,0,.035),Vector3(.35,.14,.42),.42)
				if hd and id!="gsg9":
					var left:=wrist("L")
					await shot(tag+pair[0]+"-support",left*Vector3(.09,0,0),Vector3(-.35,.18,.4),.32)
				if pair[0]=="m4a1":
					await shot(tag+"body",w.origin+Vector3(0,-.35,0),Vector3(1,.3,2.3),1.96)
					pose("ref_aim_carbine")
					for phase in [0.0,.22,.55,.92]:
						pose("ref_shoot_carbine",phase)
						await shot(tag+"fire-%02d"%int(phase*100),wrist("R").origin,Vector3(.32,.15,.4),.44)
					for frame in [0.0,.22,.44,.7,.99]:
						pose("ref_reload_carbine",frame)
						await shot(tag+"reload-%02d"%int(frame*100),wrist("L").origin,Vector3(.32,.15,.4),.44)
	world.free()
	var entry=load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	var game=entry.get_child(0)
	check(game.stage=="11","default stage from entry scene")
	await process_frame
	var match_checks := []
	for id in (["lciay"] if lciay_only else ["lciay", "jennifer"]):
		for detailed in [false, true]:
			game.menu.select_team(catalog.roles[id].team)
			var toggle = game.menu.top.find_children("*", "CheckButton", true, false)[0]
			toggle.button_pressed = detailed
			check(game.menu.detailed_hands == detailed, "lobby checkbox")
			game.menu.select_role(id)
			game.menu.start_requested.emit("objective", id)
			await physics_frame
			var rig: Skeleton3D = game.role_character.find_children("*", "Skeleton3D", true, false)[0]
			var expected: String = "res://assets/hd/%s_hands.glb" % id if detailed else catalog.roles[id].model
			if detailed and id == "lciay": expected = preload("res://scripts/lciay_lod.gd").NEAR
			check(game.role_character.scene_file_path == expected, id + " player model")
			check((rig.find_bone("R_Index_3") >= 0) == detailed, id + " player finger chain")
			check(game.phase == "freeze" or game.phase == "active", "start match")
			game.local.give("m4a1")
			game.local.equip("m4a1")
			game._refresh_weapon()
			var aim: String = game._body_animations(game.local).aim
			if detailed:
				check(aim == "ref_aim_carbine", id + " M4A1 grip")
			game._set_camera_mode(true)
			await process_frame
			await RenderingServer.frame_post_draw
			var file := "match-%s-%s.png" % [id, "study" if detailed else "original"]
			check(root.get_texture().get_image().save_png(folder.path_join(file)) == OK, file)
			match_checks.append({"model": expected, "aim": aim, "image":file})
			if detailed:
				game.local.give("elite")
				game.local.equip("elite")
				game._refresh_weapon()
				var dual_aim: String = game._body_animations(game.local).aim
				check(dual_aim == "ref_aim_dualpistols" and game.role_animation.has_animation(dual_aim), id + " dual-pistol grip")
			game.return_lobby()
			await process_frame
	entry.free()
	var section := "phase11-lciay" if lciay_only else "phase11-hands"
	var report=FileAccess.open(folder.path_join("match-"+OS.get_name()+"-"+section+".json"),FileAccess.WRITE)
	report.store_string(JSON.stringify({"section":section,"platform":OS.get_name(),"digit_checks":rig_checks,"lobby_checks":match_checks,"failures":failures},"  "))
	print("Completed phase11 hand gallery")
	quit(1 if failures else 0)
