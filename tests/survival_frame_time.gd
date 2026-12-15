extends SceneTree

# Sample the whole match physics callback, including the first zombie wave.
# Render and physics server times are outside this measurement.
class SampleGame extends "res://scripts/match_game.gd":
	var timings:={}
	func _tick_bots(dt: float) -> void:
		var start:=Time.get_ticks_usec()
		super(dt)
		timings.bots=Time.get_ticks_usec()-start
	func _tick_footsteps(dt: float) -> void:
		var start:=Time.get_ticks_usec()
		super(dt)
		timings.footsteps=Time.get_ticks_usec()-start
	func _tick_rules(dt: float) -> void:
		var start:=Time.get_ticks_usec()
		super(dt)
		timings.rules=Time.get_ticks_usec()-start
	func _update_hud() -> void:
		var start:=Time.get_ticks_usec()
		super()
		timings.hud=Time.get_ticks_usec()-start

func _initialize():
	call_deferred("run")

func run():
	var game:=SampleGame.new()
	game.stage="36"
	seed(124)
	root.add_child(game)
	var db=game.survival.homes
	db.path="user://frame_time_%d.json"%Time.get_ticks_usec()
	db.read_save()
	game.menu.select_mode("survival")
	game.menu.survival_players=50
	game.menu.arena="winter"
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	game.phase="active"
	game.elapsed=58
	game.local.hp=99999
	assert(game.state_by_body.size()==50 and game.survival.long_paths!=null)
	var samples:={}
	for i in 480:
		await physics_frame
		game.timings.clear()
		var start:=Time.get_ticks_usec()
		game._physics_process(1.0/60)
		game.timings.total=Time.get_ticks_usec()-start
		if i<30: continue
		for key in game.timings:
			samples.get_or_add(key,[]).append(game.timings[key])
		if game.timings.total>32000: print("SPIKE ",game.elapsed," ",game.timings)
	assert(game.phase=="active" and not game.survival.horde.living.is_empty())
	for key in samples:
		var a:Array=samples[key]
		a.sort()
		print(key," us mean/p95/p99/max ",roundi(a.reduce(func(x,y):return x+y)/float(a.size()))," ",a[int(a.size()*.95)]," ",a[int(a.size()*.99)]," ",a.back())
	game.return_lobby()
	if game.menu.music: game.menu.music.stop()
	assert(game.survival.long_paths==null and game.survival.loading.is_empty())
	game.queue_free()
	await process_frame
	await create_timer(1.5).timeout
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	quit()
