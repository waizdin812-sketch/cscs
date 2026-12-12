extends SceneTree

var game

func _initialize() -> void:
	run.call_deferred()

func press(code: Key) -> void:
	var key := InputEventKey.new()
	key.keycode = code
	key.pressed = true
	game._unhandled_input(key)

func run() -> void:
	var entry: Node = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await process_frame
	game = entry.get_child(0)
	assert(game.viewmodel == null)
	game.menu.objective_players = 30
	game.menu.bot_difficulty = "简单"
	game.rng.seed = 3467
	game.start_match("objective","lciay")
	assert(game.state_by_body.size() == 30)
	for body in game.bot_assignments:
		assert(body.easy and not body.profile.is_empty())
	print("30 players ready")
	for i in 20: await physics_frame
	var gun = game.local.active
	press(KEY_V)
	var ik = game.player.find_child("LciayFloorIK",true,false)
	assert(ik != null)
	for i in 10: await physics_frame
	print("Idle ",ik.sampled_clip," planted ",ik.planted.size())
	assert(not ik.planted.is_empty())
	var pose = ik.planted.duplicate()
	for i in 10:
		await physics_frame
		assert(pose == ik.planted and ik.animation.is_playing())
	press(KEY_G)
	assert(game.third_person_mode and game.local.active == gun)
	press(KEY_V)
	press(KEY_G)
	assert(game.local.active != gun and not game._pickup(game.player,true))
	press(KEY_E)
	assert(game.local.active == gun)
	game.phase = "active"
	game.elapsed = 4
	for i in 80: await physics_frame
	var moving := 0
	for body in game.bot_assignments:
		if body.position.distance_to(game.bot_assignments[body].home) > .5: moving += 1
	print("Moving bots ", moving)
	assert(moving > 20)
	for body in game.bot_assignments:
		var enemy = game.state_by_body[body]
		if enemy.team == game.local.team: continue
		body.position = game.player.position
		enemy.give("ak47")
		enemy.equip("knife")
		game._damage(game.player, body, 5000, true)
		assert(game._pickup(game.player,true))
		assert(game.local.slots.primary == "ak47")
		break
	game.local.hp = 0
	game._spectate()
	var first = game.watched_bot
	assert(first != null and not game.third_person_mode)
	var bob := false
	for i in 12:
		await physics_frame
		if absf(game.gait_bob) > .0001: bob = true
	assert(bob)
	press(KEY_SPACE)
	assert(game.third_person_mode and first.model.visible)
	press(KEY_SPACE)
	assert(game.spectator_mode == 2)
	var click := InputEventMouseButton.new()
	click.pressed = true
	click.button_index = MOUSE_BUTTON_LEFT
	game._unhandled_input(click)
	assert(first != game.watched_bot)
	press(KEY_SPACE)
	assert(not game.third_person_mode)
	print("PASS match controls")
	quit()
