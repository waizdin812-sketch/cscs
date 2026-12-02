extends SceneTree

# The --free scenario uses the public lobby and unchanged timers. Controlled
# fixtures isolate rare roles, carried gear, skill lifetimes and simultaneous touches.
var game
var failed := PackedStringArray()
var ledger := []
var free_run := false
var frames_done := 0
var output := "res://tmp/phase8"
var screenshots := false

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg == "--free": free_run = true
		if arg == "--screenshots": screenshots = true
		if arg.begins_with("--output="): output = arg.trim_prefix("--output=")
	call_deferred("run")

func check(ok: bool, note: String) -> void:
	if not ok:
		failed.append(note)
		printerr("FAIL ",note)

func frame(n := 1) -> void:
	for i in n: await physics_frame

func capture(id: String) -> void:
	if not screenshots: return
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(output.path_join(id+".png"))

func begin(players: int, arena: String, identity := "") -> void:
	if game.phase != "lobby": game.return_lobby()
	game.menu.select_mode("infection")
	game.menu.infection_players = players
	game.menu.arena = arena
	game.menu.custom_identity = identity
	game.menu.round_limit = 3
	for b in game.menu.footer.get_children():
		if b is Button and b.text == "开始比赛": b.pressed.emit()
	await frame(2)
	check(game.state_by_body.size() == players and game.mode == "infection","lobby %d %s" % [players,arena])

func actors(faction: String) -> Array:
	return game.state_by_body.keys().filter(func(b): return game.state_by_body[b].faction == faction and game.state_by_body[b].hp > 0)

func start_infection() -> void:
	game.phase = "active"
	game.elapsed = 20
	game._tick_rules(0.001)

func run() -> void:
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await frame(2)
	game = entry.get_child(0)
	game.rng.seed = 163804
	if free_run: await free_match()
	else: await fixtures()
	var name := "normal" if free_run else "controlled"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	var file := FileAccess.open(output.path_join("infection-%s-%s.json" % [OS.get_name(),name]),FileAccess.WRITE)
	file.store_string(JSON.stringify({"stage":game.stage,"platform":OS.get_name(),"seed":163804,"scenario":name,"failures":Array(failed),"events":ledger}, "  "))
	print("BIO ",name," ",OS.get_name()," failures=",failed.size()," events=",ledger.size())
	entry.queue_free()
	await process_frame
	await process_frame
	quit(1 if failed.size() else 0)

func free_match() -> void:
	await begin(8,"de_dust2")
	var seen := ""
	while game.phase != "results" and frames_done < 60000:
		await frame()
		frames_done += 1
		var status: String = "%d/%s/%s/%s/%d/%d/%d" % [game.round_number,game.phase,game.local.faction,game.local.hero,actors("infected").size(),actors("human").size(),game.bio.supply_count]
		if status != seen:
			ledger.append({"frame":frames_done,"state":status,"reason":game.reason,"score":game.score.duplicate()})
			seen = status
		if game.menu.screen == "infection_class":
			# Normal input selects the first displayed class and keeps playing.
			game.menu.grid.get_child(0).pressed.emit()
		if game.local.infected and game.phase == "active" and frames_done%120 == 0:
			game.bio.use_skill(game.player)
	check(game.phase == "results","three autonomous rounds reach results")
	if game.phase == "results": await capture("normal-results")

func fixtures() -> void:
	for count in [4,8,16]:
		await begin(count,"cf_dust")
		start_infection()
		var z: Array = actors("infected")
		var heroes: Array = actors("human").filter(func(b): return game.state_by_body[b].hero)
		check(z.size() == ceili(count/8.0) and heroes.size() == (0 if count==4 else 1),"founder/hero thresholds %d" % count)
		for b in z:
			check(game.state_by_body[b].hp == (3000 if count==4 else 7000),"founder HP")
		for b in heroes:
			var f = game.state_by_body[b]
			check(f.slots.primary == "svdex" and f.slots.secondary == "ddeagle","hero weapons")
		ledger.append({"players":count,"founders":z.size(),"heroes":heroes.size(),"founder_hp":game.state_by_body[z[0]].hp})
	await begin(8,"de_dust2")
	start_infection()
	if not game.local.infected: game._infect(game.player,false,actors("infected")[0])
	game.menu.close()
	for id in game.bio.data.classes:
		var f = game.local
		f.bio_level = 2
		f.hp = 2000
		f.bio_max_hp = 3000
		f.skill_time = 0
		f.skill_wait = 0
		f.equip("knife")
		game.menu.choose_infection_class(game.bio.data.classes,game.bio.choose_class)
		for choice in game.menu.grid.get_children():
			if choice.text.begins_with(game.bio.data.classes[id].name): choice.pressed.emit(); break
		check(f.zombie_class == id and game.viewmodel.scene_file_path == game.bio.hands(f).view,"local class hands "+id)
		var bot = actors("human")[0]
		game._infect(bot,false,game.player)
		var ai = game.state_by_body[bot]
		ai.zombie_class = id
		ai.bio_level = 1
		ai.hp = 2000
		ai.bio_max_hp = 3000
		game.bio.refresh(bot)
		check(bot.model.scene_file_path == game.bio.data.classes[id].host.model,"host AI model "+id)
		var target = actors("human")[0]
		check(game.bio.use_skill(bot,target),"AI skill "+id)
		check(game.bio.use_skill(game.player,target),"player skill "+id)
		check(not game.bio.use_skill(game.player,target),"skill cooldown "+id)
		var before: float = f.skill_wait
		match id:
			"speed": check(f.skill_time==10 and game.bio.speed(f)==215 and game.viewmodel.scene_file_path==game.bio.data.classes.speed.invisible.view,"invisibility parameters")
			"tank": check(f.hp==1500 and game.bio.speed(f)==340,"fastrun cost and speed")
			"pc": check(not game.effects.is_empty() and game.effects.back().kind=="smoke","smoke field")
			"heavy":
				target.position = game.player.position
				game.bio.tick_traps(2.1)
				check(game.state_by_body[target].trapped>0,"trap holds human")
			"heal": check(f.hp==2600,"heals current HP by configured percentage")
		ledger.append({"player_class":id,"ai_class":id,"ai_form":bot.model.scene_file_path,"skill_cooldown":before,"view":game.viewmodel.scene_file_path})
		await capture("skill-"+id)
		game.bio.tick(30)
		check(f.skill_wait==0 and f.skill_time==0,"skill expires "+id)
		# Free one more human for the following controlled case.
		ai.spawn(false)
		ai.faction = "human"
		game._bot_visual(bot)
		game.bio.reset()
	game.local.equip("zombibomb")
	game._refresh_weapon()
	check(game.viewmodel.scene_file_path == game.bio.hands(game.local).view,"class bomb hands")
	game._shoot(game.player,Vector3.UP)
	check(not game.local.slots.has("grenade"),"bomb consumed")
	game.local.bio_level=1
	game.local.evolution=9
	game.bio.evolve(game.player,3)
	check(game.local.bio_level==2 and game.local.hp==7000,"level 2 evolution")
	game.bio.evolve(game.player,10)
	check(game.local.bio_level==3 and game.local.hp==14000,"level 3 evolution")
	game._damage(actors("human")[0],game.player,40000,false)
	check(game.revive_queue.has(game.player),"normal death queues a revive")
	game._tick_rules(5.1)
	check(game.local.hp==7000 and not game.revive_queue.has(game.player),"level 3 first revive")
	game._damage(actors("human")[0],game.player,40000,true)
	check(not game.revive_queue.has(game.player),"headshot suppresses revive")
	await begin(8,"de_dust2")
	start_infection()
	var recipients := actors("human")
	for id in game.bio.data.supply.items:
		game.bio.reset()
		game.bio.spawn_supply(game.bio.data.supply.points.de_dust2)
		check(game.bio.supplies.size()==2,"two crates per arrival")
		var box: Dictionary = game.bio.supplies[0]
		box.id = id
		var b = recipients[0]
		var f = game.state_by_body[b]
		recipients[1].position = box.node.position
		b.position = box.node.position
		check(game.bio.pickup(b),"pickup "+id)
		check(not game.bio.pickup(recipients[1]),"single claim "+id)
		check(f.slots.values().has(id) if id!="item_ammonade" else f.slots.has("grenade"),"grant "+id)
		ledger.append({"supply":id,"slots":f.slots.duplicate(),"magazines":f.clips.duplicate()})
		await capture("supply-"+id)
	if game.stage == "9":
		for id in game.bio.data.custom:
			await begin(4,"cf_dust",id)
			start_infection()
			check(game.local.custom_id==id and game.local.hp>0,"custom entry "+id)
			check(game.role_character.scene_file_path==game.bio.entry(game.local).model,"custom model "+id)
			ledger.append({"custom":id,"hp":game.local.hp,"model":game.role_character.scene_file_path,"equipped":game.local.active})
	game.return_lobby()
	check(game.bio.supplies.is_empty() and game.bio.traps.is_empty() and game.revive_queue.is_empty(),"return cleans entities and timers")
