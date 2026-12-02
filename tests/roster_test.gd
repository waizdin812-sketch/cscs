extends SceneTree

var game
var failures := []
var players := {}
var bots := {}
var ai_animators := {}
var hand_samples := {}
var output := ""

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): output = arg.trim_prefix("--output=")
	call_deferred("run")

func check(condition: bool, label: String) -> void:
	if not condition:
		printerr("FAIL ", label)
		failures.append(label)

func press(container, caption: String) -> void:
	for child in container.get_children():
		if child is Button and child.text == caption:
			if not child.disabled: child.pressed.emit()
			return
	check(false, "menu " + caption)

func launch(id: String) -> void:
	if game.phase != "lobby":
		game.menu.pause_menu()
		press(game.menu.footer,"返回本地游戏")
	var role: Dictionary = game.catalog.roles[id]
	press(game.menu.top,role.team)
	for btn in game.menu.grid.get_children():
		if btn.get_meta("role_id","") == id:
			game.menu.scroll.ensure_control_visible(btn)
			btn.pressed.emit()
			break
	check(game.menu.selected_role == id and game.menu.preview.texture.resource_path == role.preview,id+" preview")
	press(game.menu.footer,"开始比赛")
	await physics_frame
	check(game.local.role_id == id and game.role_character.scene_file_path == role.model,id+" player")
	check(game.local.team == role.team,id+" team")
	for body in game.state_by_body:
		if body == game.player: continue
		var state = game.state_by_body[body]
		var model: String = game.catalog.roles[state.role_id].model
		check(body.model.scene_file_path == model and body.held.pairs.size() > 0,state.role_id+" AI body and equipped skeleton")
		bots[state.role_id] = model

func switch_slot(key: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = key
	event.keycode = key
	event.pressed = true
	game._unhandled_input(event)

func hand_sample(id: String, role: Dictionary) -> void:
	var hand: String = str(int(role.hand))
	switch_slot(KEY_3)
	check(game.viewmodel.scene_file_path == game.catalog.weapons.knife.view[hand],id+" knife")
	if hand_samples.has(hand): return
	var samples := {}
	game.local.cash = 16000
	for weapon: String in ["m4a1" if role.team == "CT" else "ak47","hegrenade"]:
		var result: String = game.purchase(weapon)
		check(result.begins_with("已购买 "),id+" purchase "+weapon)
	for slot in [KEY_1,KEY_2,KEY_3,KEY_4]:
		switch_slot(slot)
		var w: Dictionary = game.local.definition()
		check(game.viewmodel.scene_file_path == w.view[hand],id+" "+w.id+" hand")
		samples[w.slot] = game.viewmodel.scene_file_path
	check(samples.size() == 4,id+" four hand checks")
	hand_samples[hand] = samples

func ai_damage() -> void:
	for body in game.state_by_body:
		if body == game.player: continue
		var f = game.state_by_body[body]
		if ai_animators.has(f.role_id): continue
		var role: Dictionary = game.catalog.roles[f.role_id]
		game._damage(game.player,body,1,false)
		check(body.animation.current_animation == role.animations.hurt,f.role_id+" AI hurt")
		game._damage(game.player,body,9999,false)
		check(body.animation.current_animation == role.animations.death and body.visible,f.role_id+" AI death")
		ai_animators[f.role_id] = true

func run() -> void:
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	game = entry.get_child(0)
	var sides := {"CT":[],"T":[]}
	for id in game.catalog.roles:
		sides[game.catalog.roles[id].team].append(id)
	check(sides.CT.size() == 18 and sides.T.size() == 36,"team counts")
	game.rng.seed = 654
	for id: String in game.catalog.roles:
		await launch(id)
		var role: Dictionary = game.catalog.roles[id]
		var state = game.local
		var view: String = state.definition().view[str(int(role.hand))]
		check(game.viewmodel.scene_file_path == view,id+" hands")
		check(game.held.pairs.size() > 0,id+" third person weapon")
		hand_sample(id,role)
		var opponent
		for body in game.state_by_body:
			if game.state_by_body[body].team != role.team:
				opponent = body
				break
		game._damage(opponent,game.player,1,false)
		check(game.role_animation.current_animation == role.animations.hurt,id+" hurt")
		game._damage(opponent,game.player,9999,false)
		check(game.role_animation.current_animation == role.animations.death and game.local.hp == 0,id+" death")
		game._spectate()
		check(game.third_person_camera.current,id+" spectate")
		ai_damage()
		players[id] = {"model":role.model,"team":role.team,"hand":role.hand,"view":view}
	for id: String in game.catalog.roles:
		if bots.has(id): continue
		var team: String = game.catalog.roles[id].team
		var first_bot_same_team: bool = game.stage.to_int() == 6
		var side: String = team if first_bot_same_team else ("T" if team == "CT" else "CT")
		var player_id: String = sides[side][1] if sides[side][0] == id else sides[side][0]
		var options: Array = sides[team].duplicate()
		options.erase(player_id)
		var probe := RandomNumberGenerator.new()
		for seed_value in 8192:
			probe.seed = seed_value
			if options[probe.randi_range(0,options.size()-1)] == id:
				game.rng.seed = seed_value
				break
		await launch(player_id)
		check(bots.has(id),id+" AI")
		ai_damage()
	check(players.size() == 54 and bots.size() == 54 and ai_animators.size() == 54,"full roster")
	var report := {"stage":game.stage,"platform":OS.get_name(),"players":players,"bots":bots,"ai_animations":ai_animators,"hands":hand_samples,"failures":failures}
	if output != "":
		var f := FileAccess.open(output,FileAccess.WRITE)
		if f: f.store_string(JSON.stringify(report,"  "))
		else: check(false,"report write")
	print("Roster ",OS.get_name()," players=",players.size()," AI=",bots.size()," failures=",failures.size())
	entry.queue_free()
	await process_frame
	quit(1 if failures.size() else 0)
