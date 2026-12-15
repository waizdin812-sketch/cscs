extends SceneTree
func _initialize(): call_deferred("run")
func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	seed(124)
	root.add_child(game)
	game.survival.homes.path="user://benchmark_%d.json"%Time.get_ticks_usec()
	game.survival.homes.read_save()
	game.menu.select_mode("survival")
	game.menu.survival_players=50
	game.menu.arena="winter"
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	game.elapsed=75
	game.survival.horde.wave(game)
	await physics_frame
	var samples=[]
	for i in 180:
		game.elapsed+=1.0/60
		var start=Time.get_ticks_usec()
		game._tick_bots(1.0/60)
		game._update_hud()
		if i>=30:samples.append(Time.get_ticks_usec()-start)
		await physics_frame
	samples.sort()
	print("BENCH ",game.state_by_body.size()," mean ",samples.reduce(func(a,b):return a+b)/150.0," us P95 ",samples[142])
	game.return_lobby()
	game.queue_free()
	await process_frame
	quit()
