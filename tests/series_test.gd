extends SceneTree

# Real menu / real AI. Automated player stays at spawn. The controlled pass
# advances only the clocks to reproduce late-round boundaries on both maps.
var game
var errors: Array[String] = []
var rounds: Array = []
var output := ""
var capture := false
var section := "series"

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): output = arg.trim_prefix("--output=")
		if arg.begins_with("--section="): section = arg.trim_prefix("--section=")
		if arg == "--screenshots": capture = true
	if output.is_empty(): output = ProjectSettings.globalize_path("res://tmp")
	call_deferred("run")

func check(condition: bool, label: String) -> void:
	if not condition:
		errors.append(label)
		printerr("FAIL ",label)

func press(box: Node, caption: String) -> void:
	for item in box.get_children():
		if item is Button and item.text == caption:
			if not item.disabled: item.pressed.emit()
			return
	check(false,"button " + caption)

func select_value(label: String, value: String) -> void:
	var options: Node = game.menu.match_options
	for i in options.get_child_count()-1:
		if options.get_child(i) is Label and options.get_child(i).text == label:
			var picker: OptionButton = options.get_child(i+1)
			for j in picker.item_count:
				if picker.get_item_text(j) == value:
					picker.select(j)
					picker.item_selected.emit(j)
					return
	check(false,label + " " + value)

func picture(name: String) -> void:
	if not capture: return
	await process_frame
	await RenderingServer.frame_post_draw
	var path := output.path_join("phase9").path_join(name+".png")
	check(root.get_texture().get_image().save_png(path)==OK,"save "+name)

func open_match(mode: String, team: String, arena: String, count: int, length: int) -> void:
	press(game.menu.top,"爆破" if mode=="objective" else "生化Ⅲ")
	press(game.menu.top,team)
	select_value("地图",arena)
	select_value("局数",str(length))
	select_value("每队人数" if mode=="objective" else "总人数",str(count))
	press(game.menu.footer,"开始比赛")
	await physics_frame
	check(game.phase=="freeze" and game.map_id==arena and game.round_number==1,"fresh "+mode)
	check(game.state_by_body.size()==(count*2 if mode=="objective" else count),"participants")
	check(game.score.values().count(0)==4,"score reset")

func play(mode: String, team: String, arena: String, count: int, length: int, controlled: bool) -> void:
	await open_match(mode,team,arena,count,length)
	if not errors.is_empty(): return
	await picture(mode+"-"+team+"-spawn")
	var recorded := 0
	for tick in length*24000:
		if controlled:
			if game.phase=="freeze": game.elapsed = 0
			elif game.phase=="active":
				if mode=="infection" and not game.bio_started: game.elapsed = 20
				else: game.time_left = 0
			elif game.phase=="finished": game.elapsed = 4
		await physics_frame
		if game.phase=="finished" and recorded!=game.round_number:
			recorded = game.round_number
			var total := 0
			for score in game.score.values(): total+=int(score)
			check(total==recorded,"single point per round")
			rounds.append({"mode":mode,"arena":arena,"team":team,"round":recorded,"score":game.score.duplicate(),"reason":game.reason,"controlled_clocks":controlled})
		if game.phase=="results": break
	check(recorded==length and game.menu.screen=="results","completed series "+mode)
	await picture(mode+"-"+team+"-score")
	press(game.menu.footer,"返回本地游戏")
	check(game.phase=="lobby" and game.local==null and game.state_by_body.is_empty(),"lobby clears match")

func run() -> void:
	DirAccess.make_dir_recursive_absolute(output.path_join("phase9"))
	var entry=load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	game=entry.get_child(0)
	game.rng.seed=9803
	await picture("lobby")
	var regular := section=="series"
	await play("objective","CT","cf_dust",5,3,not regular)
	if errors.is_empty(): await play("infection","T","de_dust2",8,3,not regular)
	if errors.is_empty(): await play("objective","T","cf_dust",5,3,not regular)
	if regular and errors.is_empty():
		await play("infection","CT","cf_dust",16,10,true)
		await play("infection","T","de_dust2",4,3,true)
	if errors.is_empty():
		await open_match("objective","CT","de_dust2",2,3)
		game.menu.pause_menu()
		press(game.menu.footer,"返回本地游戏")
		await open_match("infection","T","cf_dust",4,3)
		check(game.carrier==null and game.device==null,"no objective persists")
	var result := {"section":section,"platform":OS.get_name(),"failures":errors,"outcomes":rounds,"purchases":[]}
	var file := FileAccess.open(output.path_join("phase9/match-%s-%s.json" % [OS.get_name(),section]),FileAccess.WRITE)
	file.store_string(JSON.stringify(result,"  "))
	print("SERIES ",rounds.size()," rounds, failures ",errors)
	entry.queue_free()
	await process_frame
	await process_frame
	quit(1 if errors.size() else 0)
