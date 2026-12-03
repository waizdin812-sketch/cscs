extends SceneTree

# In-match controlled rendering benchmark. Freeze the rules so infection and
# changing weapon effects do not confound the cost of the character geometry.
var folder := "res://tmp/phase11/rework"
var game
var camera := Camera3D.new()
var samples := []
var failures := []

func _initialize() -> void:
	call_deferred("run")

func staging_positions() -> Array:
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var graph: AStar3D = game.routes.graph
	for area in graph.get_point_ids():
		var origin := graph.get_point_position(area) + Vector3.UP * .04
		for angle in range(0,360,30):
			var forward := Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(angle))
			var right := forward.cross(Vector3.UP)
			var feet := []
			for depth: float in [3.4,5.9,9.3,14.6]:
				for lane in 4:
					var pos := origin + forward*depth + right*(lane-1.5)*(depth*.19)
					var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(pos+Vector3.UP*1.8,pos-Vector3.UP*2.0,1))
					if hit.is_empty() or hit.normal.y < .85: break
					pos = hit.position + Vector3.UP*.02
					var clear := true
					for h in [.32,1.55]:
						if not space.intersect_ray(PhysicsRayQueryParameters3D.create(origin+Vector3.UP*2.24,pos+Vector3.UP*h,1)).is_empty():
							clear=false
							break
					if not clear: break
					feet.append(pos)
				if feet.size() != ([3.4,5.9,9.3,14.6].find(depth)+1)*4: break
			if feet.size()==16:
				return [origin,forward,right,feet]
	return []

func run() -> void:
	var section := "phase11-bench"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): folder=arg.trim_prefix("--output=")
		if arg.begins_with("--section="): section=arg.trim_prefix("--section=")
	if section in ["phase11-load-original","phase11-load-hd"]:
		await cold_load(section)
		return
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	game=load("res://scenes/match.tscn").instantiate()
	game.stage="11"
	root.add_child(game)
	game.menu.infection_players=16
	game.rng.seed=11
	game.start_match("infection","lciay")
	game.set_physics_process(false)
	game._set_camera_mode(true)
	game.menu.close()
	game.hud.hide()
	game.banner.hide()
	game.weapon_icon.hide()
	game.add_child(camera)
	camera.current=true
	camera.cull_mask=3
	camera.fov=57
	var actors:Array=game.state_by_body.keys()
	await physics_frame
	var stage_positions := staging_positions()
	if stage_positions.is_empty():
		push_error("No visible 16-actor route layout")
		quit(1)
		return
	var origin: Vector3 = stage_positions[0]
	var forward: Vector3 = stage_positions[1]
	var right: Vector3 = stage_positions[2]
	var feet: Array = stage_positions[3]
	for crowd in [false,true]:
		for repeat in 3:
			for step in 2:
				var detailed:bool=(repeat+step)%2==1
				game.menu.detailed_hands=detailed
				var load_start:=Time.get_ticks_usec()
				game._load_role_character()
				# Keep the first-person overlay and map at the same quality in both runs.
				game.local.give("m4a1")
				game.local.equip("m4a1")
				game.menu.detailed_hands=true
				game._refresh_weapon()
				game.menu.detailed_hands=detailed
				var positions:=[]
				for i in actors.size():
					var actor:CharacterBody3D=actors[i]
					var local_actor:bool=actor==game.player
					# The solo route contains one animated character. Frozen bench
					# fixtures for the 16-person route stay outside this sample.
					if not crowd and not local_actor:
						actor.hide()
						actor.process_mode=Node.PROCESS_MODE_DISABLED
						positions.append(actor.position)
						continue
					actor.process_mode=Node.PROCESS_MODE_INHERIT
					var pos:Vector3=feet[0]
					if crowd:
						pos=feet[i]
					actor.position=pos
					actor.collision_mask=1
					actor.velocity=Vector3.DOWN*3
					actor.move_and_slide()
					pos=actor.position
					actor.look_at_from_position(pos,pos-forward,Vector3.UP)
					actor.visible=crowd or local_actor
					positions.append(pos)
					if local_actor:
						game.role_animation.play("ref_aim_carbine")
						game.role_animation.advance(0.0)
					else:
						var id:String="lciay" if section=="phase11-lciay-bench" else ["lciay","jennifer","gsg9"][i%3]
						var path:String="res://assets/hd/%s_hands.glb"%id if detailed else game.catalog.roles[id].model
						if detailed and id=="lciay": path=preload("res://scripts/lciay_lod.gd").NEAR
						actor.set_visuals(path,game.catalog.weapons.m4a1.held)
						actor.animation.play("run")
				var load_ms:=float(Time.get_ticks_usec()-load_start)/1000
				await process_frame
				await RenderingServer.frame_post_draw
				var target:Vector3=origin+forward*8+Vector3.UP*1.23 if crowd else feet[0]+Vector3.UP*1.4
				var view:Vector3=origin+Vector3.UP*2.24 if crowd else target-forward*1.22+right*.30+Vector3.UP*.09
				var motion := -1
				var draws:Array=[]
				var primitives:Array=[]
				var durations:Array=[]
				# Finish deferred uploads and shader setup before the wall-clock warmup.
				camera.global_position=view
				camera.look_at(target)
				for settle in 4: await process_frame
				var begin:=Time.get_ticks_usec()
				var previous:=begin
				while Time.get_ticks_usec()-begin < 32500000:
					var now:=Time.get_ticks_usec()
					var t:float=float(now-begin)/1e6
					camera.global_position=view+right*sin(t)*.12
					camera.look_at(target)
					for i in actors.size():
						if not actors[i].visible: continue
						actors[i].position=positions[i]+right*.13*sin(t+i)
						actors[i].rotation.y=atan2(forward.x,forward.z)+.36*sin(t*.8+i)
					var action := floori(t/2)%2
					if action!=motion:
						motion=action
						game.role_animation.play("ref_reload_carbine" if action else "ref_aim_carbine")
					await process_frame
					var end:=Time.get_ticks_usec()
					if now-begin >= 2500000:
						durations.append(float(end-previous)/1000)
						draws.append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
						primitives.append(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
					previous=end
				durations.sort()
				draws.sort()
				primitives.sort()
				if durations.is_empty():
					failures.append("no samples")
					continue
				var lods := {"near":0,"mid":0,"far":0}
				var visible_count := 0
				var hd_count := 0
				var grounded_count := 0
				for actor in actors:
					if not actor.visible or not camera.is_position_in_frustum(actor.position+Vector3.UP*1.2): continue
					visible_count += 1
					if actor.is_on_floor(): grounded_count+=1
					var model:Node3D=game.role_character if actor==game.player else actor.model
					if model.scene_file_path.begins_with("res://assets/hd/"): hd_count+=1
					var controller=model.get_node_or_null("BodyLOD")
					if controller: lods[controller.LABELS[controller.tier]]+=1
				if visible_count!=(16 if crowd else 1): failures.append("unexpected visible actor count")
				if grounded_count!=visible_count: failures.append("a visible test actor is not grounded")
				var record={"grounded":grounded_count,"visible_hd":hd_count,"lciay_lods":lods,"crowd":crowd,"detailed":detailed,"repeat":repeat+1,"actors_visible":visible_count,
					"frames":durations.size(),"p50_ms":durations[durations.size()/2],"p95_ms":durations[ceili(durations.size()*.95)-1],
					"draw_calls":draws[draws.size()/2],"primitives_submitted":primitives[primitives.size()/2],"texture_bytes":Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED),"setup_ms":load_ms}
				samples.append(record)
				print(record)
				var suffix:="%s-%s"%["crowd" if crowd else "near","study" if detailed else "original"]
				if repeat==0:
					await RenderingServer.frame_post_draw
					root.get_texture().get_image().save_png(folder.path_join("bench-"+suffix+".png"))
				var report:=FileAccess.open(folder.path_join("match-"+OS.get_name()+"-"+section+".json"),FileAccess.WRITE)
				report.store_string(JSON.stringify({"section":section,"platform":OS.get_name(),
					"renderer":RenderingServer.get_video_adapter_name(),"resolution":str(root.size),"samples":samples,"failures":failures},"  "))
	game.free()
	quit(1 if failures else 0)

# Measure the first role selection in a new engine process. Keep the map and
# first-person view out of the timing; fresh-process traces include OS caching.
func cold_load(section: String) -> void:
	var stage := Node3D.new()
	root.add_child(stage)
	stage.add_child(camera)
	camera.current = true
	var hd := section.ends_with("-hd")
	var path := "res://assets/hd/lciay_full_near.glb" if hd else "res://assets/catalog/players/lciay.glb"
	var before := Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)
	var start := Time.get_ticks_usec()
	var scene := load(path) as PackedScene
	var character := scene.instantiate()
	stage.add_child(character)
	preload("res://scripts/lciay_lod.gd").attach(character,path)
	var samples := []
	for distance in [1.8,6.0,15.0]:
		var step := start if samples.is_empty() else Time.get_ticks_usec()
		camera.global_position=Vector3(0,1.12,distance)
		camera.look_at(Vector3(0,1.12,0))
		var control=character.get_node_or_null("BodyLOD")
		if control: control._process(.25)
		await process_frame
		await RenderingServer.frame_post_draw
		var response: float=(Time.get_ticks_usec()-step)/1000.0
		var desired := 0 if distance<4 else (1 if distance<12 else 2)
		var deadline:=Time.get_ticks_msec()+15000
		while control and control.tier!=desired and Time.get_ticks_msec()<deadline:
			control._process(.25)
			await process_frame
		if control and control.tier!=desired: failures.append("load timeout at "+str(distance))
		await RenderingServer.frame_post_draw
		samples.append({"first_response_ms":response,"distance_m":distance,"lod":control.LABELS[control.tier] if control else "original",
			"through_first_draw_ms":(Time.get_ticks_usec()-step)/1000.0,
			"texture_bytes_above_empty":Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)-before})
	var path_out:=folder.path_join("match-"+OS.get_name()+"-"+section+".json")
	var report:=FileAccess.open(path_out,FileAccess.WRITE)
	report.store_string(JSON.stringify({"section":section,"platform":OS.get_name(),"samples":samples,"failures":failures}, "  "))
	stage.free()
	quit()
