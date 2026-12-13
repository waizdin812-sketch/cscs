extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game = load("res://scenes/match.tscn").instantiate()
	game.stage = "36"
	root.add_child(game)
	game.menu.arena = "cf_dust"
	game.menu.ct_players = 3
	game.menu.t_players = 2
	await game._load_match("objective","nina")
	assert(game.tally() == {"CT":3,"T":2})
	for side in game.spawns:
		for site in game.sites:
			assert(not game.routes.path(game.spawns[side][0].feet,site.get_center()).is_empty())
	game.set_physics_process(false)
	await physics_frame
	game.phase = "active"
	game.elapsed = 22
	var actors = game.state_by_body.keys()
	var bot = actors[1]
	var ally = actors[-1]
	game._damage(ally,game.player,12,false)
	assert(game.local.hp == 100)
	game.friendly_fire = true
	game._damage(ally,game.player,12,false)
	assert(game.local.hp < 100 and game.hud.damage_time > 0)
	game.device_status = "planted"
	game.device_time = 30
	game.device_position = bot.position
	assert(game._destination(bot).is_finite())
	game.ai_paused = true
	game._tick_bots(0.1)
	game._tick_objective(0.1)
	assert(game.interacting == null)
	game.ai_paused = false
	for b in actors.slice(1):
		game.state_by_body[b].cash = 10000
		game._bot_buy(b)
		assert(game.state_by_body[b].slots.has("primary"))
	game._tick_bots(0.016)
	var stride = game.Poses.stride(game.role_animation,"run","ref_aim_onehanded")
	assert(stride == "run_ref_aim_onehanded")
	for choice in game.Poses.NORMAL + ["head","crouch_die"]:
		assert(game.Poses.fall(game.role_animation,choice) == choice)
	game.carrier = null
	game._damage(game.player,bot,1000,true)
	bot.animation.advance(1)
	var sk = bot.model.find_child("Skeleton3D",true,false)
	var center = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Bip01 Pelvis")).origin
	game._trace_corpses(center+Vector3.UP,center-Vector3.UP,Vector3.DOWN)
	assert(game.effects.any(func(f):return f.kind == "blood"))
	game.device_time = 0.001
	game._tick_objective(0.05)
	assert(game.winner == "T" and game.effects.any(func(f):return f.kind == "blast"))
	game.start_round()
	game.return_lobby()
	game.menu.arena = "cf_dust"
	game.menu.infection_players = 4
	game.start_match("infection","gsg9")
	game.bio_started = true
	var zombie = game.state_by_body.keys()[1]
	game._infect(zombie,true)
	game.bio.knockback(zombie,Vector3.RIGHT,game.catalog.weapons.usp)
	assert(game.state_by_body[zombie].stagger > 0 and zombie.impact_velocity.x > 0)
	print("MATCH UPDATES PASS")
	game.queue_free()
	await process_frame
	quit()
