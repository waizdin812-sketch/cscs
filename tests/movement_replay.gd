extends SceneTree

# Replay recorded GoldSrc inputs on fixed 60 Hz physics; both traces use engine units.
const SCALE := 0.0254
const FIELDS := ["run","t","world_t","buttons","x","y","z","vx","vy","vz","ground","eye","anim","weapon","clip","reserve","punch","team","cash","buyzone","hp","armor","model","fov"]

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var src := FileAccess.open("res://tmp/phase2/cscs-trace.csv",FileAccess.READ)
	if src == null:
		push_error("Missing original phase 2 telemetry")
		quit(1)
		return
	var sequence := {}
	var keyframes := {}
	var marks := FileAccess.open("res://tmp/phase2/original-keyframes.csv",FileAccess.READ)
	if marks:
		while not marks.eof_reached():
			var row := marks.get_csv_line()
			if row.size() < 4: continue
			var trial := int(row[0])
			if not keyframes.has(trial): keyframes[trial] = {}
			keyframes[trial][row[1]] = float(row[3])
	var indices := {}
	var header := src.get_csv_line()
	for i in header.size(): indices[header[i]] = i
	while not src.eof_reached():
		var row := src.get_csv_line()
		if row.size() != header.size(): continue
		var trial := int(row[indices.run])
		if trial not in [11,12,13,21,22,23]: continue
		if not sequence.has(trial): sequence[trial] = []
		sequence[trial].append(row)
	var render := "--frames" in OS.get_cmdline_user_args()
	var out := FileAccess.open("res://tmp/phase2/godot-frames-trace.csv" if render else "res://tmp/phase2/godot-trace.csv",FileAccess.WRITE)
	out.store_csv_line(PackedStringArray(FIELDS))
	var game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	if render:
		RenderingServer.render_loop_enabled = false
	for trial in sequence:
		if render and not keyframes.has(trial): continue
		var data: Array = sequence[trial]
		var first: PackedStringArray = data[0]
		game._set_role("anna" if trial >= 20 else "gsg9")
		game._set_weapon("m4a1")
		game.player.position = Vector3(float(first[indices.x]),float(first[indices.z])-36,-float(first[indices.y]))*SCALE
		game.player.rotation.y = deg_to_rad(255.0)-PI/2
		game.camera.rotation.x = 0
		game.player.velocity = Vector3.ZERO
		game.practice.clips["m4a1"] = 30
		game.practice.reserve[game.practice.ammo_type("m4a1")] = 90
		game.practice.cancel_action()
		game.recoil_angle = 0
		game.applied_recoil = 0
		game.gait_time = 0
		for wait in 90: await physics_frame
		var start := float(first[indices.t])
		var end := float(data.back()[indices.t])
		var index := 0
		var keys := {"move_forward":8,"move_back":16,"move_left":512,"move_right":1024,"jump":2,"fire":1,"reload":8192}
		var snapshots := {}
		for frame in range(ceili((end-start)*60)+1):
			var t := start+frame/60.0
			while index+1 < data.size() and float(data[index+1][indices.t]) <= t: index += 1
			var sample: PackedStringArray = data[index]
			var buttons := int(sample[indices.buttons])
			var equipped := "knife" if int(sample[indices.weapon]) == 29 else "m4a1"
			game._set_weapon(equipped)
			for key in keys:
				if buttons & int(keys[key]):
					if not Input.is_action_pressed(key): Input.action_press(key)
				else: Input.action_release(key)
			await physics_frame
			var body: CharacterBody3D = game.player
			var pos := body.position/SCALE
			var v := body.velocity/SCALE
			out.store_csv_line(PackedStringArray([trial,t,t,buttons,pos.x,-pos.z,pos.y+36,v.x,-v.z,v.y,int(body.is_on_floor()),game.camera.position.y/SCALE-36,game.viewmodel_animation.current_animation,29 if equipped=="knife" else 22,game.ammo,game.reserve_ammo,game.recoil_angle,0,0,0,100,0,game.role,90]))
			if render:
				for tag in keyframes[trial]:
					if snapshots.has(tag) or t < keyframes[trial][tag]: continue
					snapshots[tag] = true
					RenderingServer.force_draw(false)
					root.get_texture().get_image().save_png("res://tmp/phase2/godot-%s.png" % tag)

		for key in keys: Input.action_release(key)
		out.flush()
	game.queue_free()
	await process_frame
	await process_frame
	print("Replayed original movement and weapon trials: ",sequence.keys())
	quit(0 if sequence.size()==6 else 1)
