extends SceneTree

const FOLDER := "res://tmp/phase2/reference-gait/"
const SCALE := 0.0254

func _initialize() -> void:
	call_deferred("run")

func read_table(path: String) -> Array:
	var file := FileAccess.open(FOLDER+path,FileAccess.READ)
	var header := file.get_csv_line()
	var result := []
	while not file.eof_reached():
		var cells := file.get_csv_line()
		if cells.size()!=header.size(): continue
		var data := {}
		for i in header.size(): data[header[i]] = cells[i]
		result.append(data)
	return result

func run() -> void:
	var states := read_table("cscs-trace.csv")
	var marks := read_table("original-gait-frames.csv")
	var file := FileAccess.open(FOLDER+"godot-gait-frames.csv",FileAccess.WRITE)
	file.store_csv_line(PackedStringArray(["run","role","frame","t","speed_units_s","ground","x","y","z"]))
	var game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	RenderingServer.render_loop_enabled = false
	var count := 0
	for id in ["301","302"]:
		var trace := states.filter(func(row):return row.run==id)
		var targets := marks.filter(func(row):return row.run==id)
		var role := "gsg9" if id=="301" else "anna"
		game._set_role(role)
		game._set_weapon("m4a1" if id=="301" else "knife")
		var first: Dictionary = trace.front()
		game.player.position = Vector3(float(first.x),float(first.z)-36,-float(first.y))*SCALE
		game.player.rotation.y = deg_to_rad(255.0)-PI/2
		game.player.velocity = Vector3.ZERO
		game.camera.rotation.x = 0
		game.recoil_angle = 0
		game.applied_recoil = 0
		game.gait_time = 0
		for wait in 90: await physics_frame
		var next_mark := 0
		var index := 0
		for tick in range(ceil((float(trace.back().t)-float(first.t))*60)+1):
			var t := float(first.t)+tick/60.0
			while index+1<trace.size() and float(trace[index+1].t)<=t: index+=1
			if int(trace[index].buttons)&8: Input.action_press("move_forward")
			else: Input.action_release("move_forward")
			await physics_frame
			while next_mark<targets.size() and float(targets[next_mark].actual_t)<=t:
				var target: Dictionary = targets[next_mark]
				RenderingServer.force_draw(false)
				assert(root.get_texture().get_image().save_png(FOLDER+"godot-"+target.frame+".png")==OK)
				var pos: Vector3 = game.player.position/SCALE
				var vel: Vector3 = game.player.velocity/SCALE
				file.store_csv_line(PackedStringArray([id,role,target.frame,t,Vector2(vel.x,vel.z).length(),int(game.player.is_on_floor()),pos.x,-pos.z,pos.y+36]))
				next_mark+=1
				count+=1
		Input.action_release("move_forward")
	file.flush()
	game.queue_free()
	await process_frame
	await process_frame
	print("Gait frames saved: ",count)
	quit(0 if count==34 else 1)
