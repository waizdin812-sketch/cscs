extends SceneTree

const Bot = preload("res://scripts/bot.gd")
const Routes = preload("res://scripts/map_routes.gd")
var world := Node3D.new()
var routes := Routes.new()
var failures := 0


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	root.add_child(world)
	var map := (load("res://assets/maps/cf_dust.glb") as PackedScene).instantiate()
	world.add_child(map)
	var faces := PackedVector3Array()
	for mesh: MeshInstance3D in map.find_children("*", "MeshInstance3D", true, false):
		for vertex: Vector3 in mesh.mesh.get_faces():
			faces.append(mesh.global_transform * vertex)
	var body := StaticBody3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	var collider := CollisionShape3D.new()
	collider.shape = shape
	body.add_child(collider)
	world.add_child(body)
	await physics_frame
	var ct := []
	var t := []
	var sites := []
	var entities: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/maps/cf_dust_entities.json"))
	for entity: Dictionary in entities:
		match entity.classname:
			"info_player_start", "info_player_deathmatch":
				var raw := str(entity.origin).split_floats(" ")
				var list: Array = ct if entity.classname == "info_player_start" else t
				list.append(Vector3(raw[0], raw[2], -raw[1]) * 0.0254)
			"func_bomb_target":
				var lo: Array = entity.bounds_min
				var hi: Array = entity.bounds_max
				sites.append(Vector3((lo[0]+hi[0])*0.5, lo[1], (lo[2]+hi[2])*0.5))
	var cases := [
		["T-CT", t[0], ct[0]], ["CT-T", ct[1], t[1]],
		["T-site B", t[2], sites[0]], ["T-site A", t[3], sites[1]],
		["CT-site B", ct[4], sites[0]], ["CT-site A", ct[5], sites[1]],
		["alternate CT-T", ct[18], t[19]], ["alternate T-CT", t[17], ct[16]],
	]
	for entry: Array in cases:
		await _walk(entry[0], entry[1], entry[2])
	await _contact(t[0], ct[0])
	await _contact(ct[15], sites[1], true)
	print("nav failures=", failures)
	quit(1 if failures else 0)


func _bot(position: Vector3, seed_value := 42) -> Bot:
	var bot := Bot.new()
	world.add_child(bot)
	bot.position = position
	bot.setup(routes, "", "", seed_value)
	return bot


func _walk(label: String, from: Vector3, to: Vector3) -> void:
	var bot := _bot(from, label.hash())
	var waypoints := routes.path(from, to)
	var foot_goal := waypoints[waypoints.size()-1]
	var distance := 0.0
	var previous: Vector3 = from
	var low := from.y
	var high := from.y
	for frame in 3600:
		await physics_frame
		bot.tick(1.0/60.0, null, to, false)
		distance += previous.distance_to(bot.position)
		previous = bot.position
		low = minf(low, previous.y)
		high = maxf(high, previous.y)
		if bot.position.distance_to(foot_goal) < 0.55 and bot.is_on_floor():
			print(label, " start/end areas=", routes.area_at(from), "/", routes.area_at(to), " portals=", waypoints.size()-1, " walked_m=", snappedf(distance,0.01), " height_range_m=", snappedf(high-low,0.01), " frames=", frame+1)
			bot.free()
			return
	print("FAIL ", label, " at=", bot.position, " next=", bot.route[bot.waypoint] if bot.waypoint<bot.route.size() else Vector3.INF, " target=", foot_goal)
	failures += 1
	bot.free()


func _contact(from: Vector3, to: Vector3, melee := false) -> void:
	var seeker := _bot(from)
	var foot := routes.surface(routes.area_at(to), Vector2(to.x,to.z))
	var stationary := _bot(foot+Vector3.UP*0.15)
	for i in 60:
		await physics_frame
		stationary.tick(1.0/60.0, null, Vector3.INF, false)
		seeker.tick(1.0/60.0, null, Vector3.INF, false)
	if seeker.has_sight(stationary):
		print("FAIL opposing spawns should be occluded")
		failures += 1
	var visible_frames := 0
	for frame in 3600:
		await physics_frame
		var attack := seeker.tick(1.0/60.0, stationary, to, melee)
		if seeker.state in ["engage","pursue"]:
			visible_frames += 1
		if attack:
			print("stationary encounter melee=",melee," first_attack_frame=", frame+1, " visible_frames=", visible_frames, " distance_m=", snappedf(seeker.position.distance_to(stationary.position),0.01))
			if visible_frames < 24:
				failures += 1
			var memory := seeker.last_seen
			stationary.position = from + Vector3.UP*100
			await physics_frame
			seeker.tick(1.0/60.0, stationary, to, false)
			if seeker.state != "investigate" or not seeker.last_seen.is_equal_approx(memory):
				print("FAIL lost sight memory")
				failures += 1
			for hidden_frame in 190:
				await physics_frame
				seeker.tick(1.0/60.0, stationary, to, melee)
			if seeker.state != "search":
				print("FAIL did not resume search")
				failures += 1
			stationary.position = memory
			var reacquired := false
			for resumed_frame in 1200:
				await physics_frame
				if seeker.tick(1.0/60.0, stationary, to, melee):
					print("resumed attack after hiding: ",resumed_frame+1," frames")
					reacquired = true
					break
			if not reacquired:
				print("FAIL did not reacquire")
				failures += 1
			seeker.free()
			stationary.free()
			return
	failures += 1
	print("FAIL seeker never attacked, seeker=",seeker.position," target=",stationary.position," state=",seeker.state)
	seeker.free()
	stationary.free()
