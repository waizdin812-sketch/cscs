extends SceneTree

var game
var folder := ""
var capture_device := ""
var restart := false
var failures := []
var observations := []

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): folder = arg.trim_prefix("--output=")
		if arg.begins_with("--pcm="): capture_device = arg.trim_prefix("--pcm=")
		if arg == "--restart": restart = true
	call_deferred("run")

func check(condition: bool, label: String) -> void:
	if not condition:
		printerr("FAIL ",label)
		failures.append(label)

func volume(value: int) -> void:
	for child in game.menu.footer.get_children():
		if child is HSlider:
			child.value = value
			check(is_equal_approx(game.menu.music.level,value/100.0),"slider")
			return
	check(false,"missing volume control")

func sample(label: String, playing: bool, duration := 2.1) -> void:
	await create_timer(duration).timeout
	check(game.menu.music.playing == playing,label)
	observations.append({"scene":label,"music":game.menu.music.playing,"level":game.menu.music.level})
	if capture_device != "":
		var pcm := FileAccess.open(capture_device,FileAccess.READ)
		if pcm == null:
			check(false,"audio capture " + label)
			return
		pcm.seek(maxi(0,pcm.get_length()-192000))
		var chunk := pcm.get_buffer(192000)
		var wav := AudioStreamWAV.new()
		wav.stereo = true
		wav.mix_rate = 48000
		wav.format = AudioStreamWAV.FORMAT_16_BITS
		wav.data = chunk
		check(wav.save_to_wav(folder.path_join(label+".wav")) == OK,"save "+label)

func run() -> void:
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	game = entry.get_child(0)
	check(game.menu.music.stream.loop,"startup loop")
	check(is_equal_approx(game.menu.music.level,0.57 if restart else 0.42),"cold start volume")
	if restart:
		await sample("restart-57",true)
	else:
		await sample("menu-42",true)
		game.menu.select_team("T")
		await sample("choose-role",true)
		volume(0)
		await sample("menu-zero",true)
		volume(100)
		await sample("menu-max",true)
		volume(0)
		game.menu.start_requested.emit("objective",game.menu.selected_role)
		await sample("objective-freeze",false)
		game.menu.shop(game.local,true)
		await sample("objective-shop",false)
		game.menu.close()
		game.phase = "active"
		game.local.action_time = 0
		check(game._shoot(game.player,-game.camera.global_basis.z),"shot delivered")
		await sample("shot-music-zero",false,0.35)
		game.finish_round("CT","歼灭")
		await sample("objective-result",false)
		game.start_round()
		await sample("next-round",false)
		game.menu.pause_menu()
		volume(57)
		game.menu.lobby_requested.emit()
		await sample("return-from-objective",false)
		game.menu.start_requested.emit("infection",game.menu.selected_role)
		await sample("infection-preparation",false)
		game.phase = "active"
		game.elapsed = 19.2
		await sample("infection-countdown",false,0.35)
		game.elapsed = 20
		await sample("infection-first",false,0.6)
		game.finish_round("human","时间到")
		check(game.phase == "finished","infection result")
		await sample("infection-result",false,0.6)
		game.menu.lobby_requested.emit()
		await sample("return-from-infection",false)
	var path := folder.path_join("audio-"+("restart" if restart else "play")+".json")
	var f := FileAccess.open(path,FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({"platform":OS.get_name(),"device":AudioServer.get_output_device(),"events":observations,"failures":failures},"  "))
	else: check(false,"write report")
	print("Audio ",OS.get_name()," restart=",restart," failures=",failures.size())
	entry.queue_free()
	await process_frame
	quit(1 if failures.size() else 0)
