extends "series_test.gd"

var walks := []

func fire_sample(id: String, variant := "") -> void:
	game.local.give(id)
	game.local.equip(id)
	game._refresh_weapon()
	for i in 90: await physics_frame
	if variant=="silenced":
		game.local.suppressed=true
	if variant=="right" and int(game.local.clips[id]) % 2 == 0:
		game.local.clips[id]-=1
	if variant=="scope":
		game._secondary()
		await picture(id+"-scope")
	var stem := id+("-"+variant if variant!="" else "")
	await picture(stem+"-idle")
	var before: int = game.local.clips[id]
	Input.action_press("fire")
	for i in 12:
		await physics_frame
		if game.local.clips[id] < before or (id=="knife" and game.local.action_time>0): break
	Input.action_release("fire")
	check(game.phase == "active" and (game.local.clips[id] < before or id=="knife"), "active input "+id)
	for i in 3:
		await RenderingServer.frame_post_draw
		var path := output.path_join("phase9/%s-fire-%d.png" % [stem,i])
		check(root.get_texture().get_image().save_png(path)==OK, "save "+id)
	await physics_frame

func burst_replay() -> void:
	for sample in [["m4a1",41],["ak47",36],["deagle",40],["elite",37],["awp",33],["knife",35]]:
		var id: String=sample[0]
		game.local.give(id)
		game._refresh_weapon()
		for i in 90: await physics_frame
		var initial: int=game.local.clips[id]
		Input.action_press("fire")
		for i in int(sample[1]): await physics_frame
		Input.action_release("fire")
		await physics_frame
		rounds.append({"replay":id,"held_frames":sample[1],"spent":initial-int(game.local.clips[id]),"animation":game.viewmodel_animation.current_animation})

func bot_photo() -> void:
	var actor
	for body in game.state_by_body:
		if body != game.player and game.state_by_body[body].team == "CT": actor=body
	var f = game.state_by_body[actor]
	actor.position=game.player.position-game.player.global_basis.z*3.5
	actor.look_at(game.player.position,Vector3.UP)
	for i in 2: await physics_frame
	check(actor.has_sight(game.player),"front visual contact")
	actor.tick(0.45,game.player,Vector3.INF,false)
	actor.rotation.y+=PI
	check(not actor.has_sight(game.player),"back outside sight cone")
	actor.tick(0.017,game.player,Vector3.INF,false)
	check(actor.state=="investigate","lost target search")
	f.give("m4a1")
	f.equip("m4a1")
	game._bot_visual(actor)
	actor.position=game.player.position-game.player.global_basis.z*3.5
	actor.rotation.y=game.player.rotation.y+PI*0.6
	game.camera.look_at(actor.position+Vector3.UP*1.3)
	for i in 3: await physics_frame
	f.action_time=0
	check(game._shoot(actor,-actor.global_basis.z),"bot render shot")
	await picture("bot-m4a1")
	await physics_frame

func objective_sites(arena: String) -> void:
	for index in game.sites.size():
		if index > 0: game.start_round()
		game.phase="active"
		game.elapsed=0
		var attacker = game.carrier
		var defenders := []
		var taker
		for body in game.state_by_body:
			if game.state_by_body[body].team == "CT" and body != game.player: defenders.append(body)
			if game.state_by_body[body].team == "T" and body != attacker: taker=body
		var site: Vector3 = game._site_center(index)
		attacker.position = site
		game._drop_device(attacker)
		attacker.position += Vector3.RIGHT * 5
		taker.position = site
		game._tick_objective(0.01)
		check(game.carrier==taker,arena+" pickup")
		game._tick_objective(3.1)
		check(game.device_status=="planted",arena+" plant "+str(index))
		var site_area: int=game.routes.area_at(site)
		var neighbor: PackedInt64Array=game.routes.graph.get_point_connections(site_area)
		if not neighbor.is_empty():
			game.player.position=game.routes.graph.get_point_position(neighbor[0])+Vector3.UP*0.05
			game.camera.look_at(site+Vector3.UP*0.2)
		await picture(arena+"-planted-"+str(index+1))
		for defender in defenders: defender.position=site
		game._tick_objective(10.1)
		check(game.winner=="CT",arena+" defuse "+str(index))
		await picture(arena+"-site-"+str(index+1))
		await physics_frame

func abyss_fixture() -> void:
	game.phase="active"
	game.elapsed=20
	game.bio_started=true
	game.bio.start()
	var zombies := []
	var humans := []
	for body in game.state_by_body:
		if game.state_by_body[body].infected: zombies.append(body)
		else: humans.append(body)
	check(zombies.size()==1 and humans.size()==3,"abyss initial infection")
	game.bio.tick(60)
	check(game.bio.supplies.is_empty(),"abyss has no configured supplies")
	game._infect(humans[0],false,zombies[0])
	await picture("abyss-infection")
	game._damage(humans[1],humans[0],50000,false)
	check(game.revive_queue.has(humans[0]),"abyss respawn queued")
	game._tick_rules(5.1)
	check(game.state_by_body[humans[0]].hp>0,"abyss revived")
	game._damage(humans[1],humans[0],50000,true)
	check(not game.revive_queue.has(humans[0]),"abyss headshot")
	game.time_left=0
	game._tick_rules(0.02)
	check(game.winner=="infected","abyss original timeout winner")
	await picture("abyss-result")

func all_guns() -> void:
	await open_match("objective","CT","cf_dust",2,3)
	while game.phase=="freeze": await physics_frame
	for body in game.state_by_body:
		if body!=game.player: game.state_by_body[body].frozen_time=300
	var path := output.path_join("phase9/guns")
	DirAccess.make_dir_recursive_absolute(path)
	for id in game.catalog.weapons:
		var w: Dictionary=game.catalog.weapons[id]
		if not w.slot in ["primary","secondary"]: continue
		game.local.give(id)
		game.local.equip(id)
		game._refresh_weapon()
		game._play_viewmodel_animation(game._idle_clip())
		await physics_frame
		await physics_frame
		game.local.action_time=0
		if w.special=="spin": game.local.spun_up=true
		var before: int=game.local.clips[id]
		Input.action_press("fire")
		for i in 12:
			await physics_frame
			if game.local.clips[id]<before: break
		Input.action_release("fire")
		check(game.phase=="active" and game.local.clips[id]<before,"fired "+id)
		# Select a frame using the source event offset, including delayed flashes.
		var data: Dictionary=game.muzzle_models.get(game._current_model_path(),{})
		var events: Array=data.get("events",{}).get(game.viewmodel_animation.current_animation,[])
		var delay: float=float(events[0][3]) if events.size() else 0.0
		for i in ceili(delay*60)+2: await RenderingServer.frame_post_draw
		check(root.get_texture().get_image().save_png(path.path_join(id+".png"))==OK,id+" photo")
		rounds.append({"gun":id,"before":before,"after":game.local.clips[id],"event":events})
		await physics_frame
	check(rounds.size()==106,"106 gun photos")

func route_picture(name: String) -> void:
	RenderingServer.render_loop_enabled=true
	await picture(name)
	RenderingServer.render_loop_enabled=false

func traverse_sites(arena: String) -> void:
	await open_match("objective","CT",arena,2,3)
	game.set_physics_process(false)
	for body in game.state_by_body: game._set_alive_collision(body,false)
	var actor=game.state_by_body.keys()[1]
	game._set_alive_collision(actor,true)
	for side in ["T","CT"]:
		for site in game.sites.size():
			actor.stop()
			actor.position=game.spawns[side][0].feet
			actor.velocity=Vector3.ZERO
			var destination: Vector3=game._site_center(site)
			var reached := false
			for tick in 7200:
				await physics_frame
				for brush in game.map_brushes: brush.tick_door(1.0/60,game.state_by_body)
				actor.tick(1.0/60,null,destination,false)
				if game.sites[site].has_point(actor.position+Vector3.UP*0.9):
					reached=true
					walks.append({"map":arena,"side":side,"site":site+1,"frames":tick+1})
					break
			check(reached,arena+" "+side+" reached site "+str(site+1))
	game.set_physics_process(true)
	game.return_lobby()

func route_game(arena: String) -> void:
	var infection := arena=="zm_abyss"
	await open_match("infection" if infection else "objective","CT",arena,4 if infection else 2,3)
	var traced := []
	var route_taken := false
	var fight := false
	var target_event := false
	for tick in 72000:
		await physics_frame
		if game.phase=="results": break
		if game.phase!="active": continue
		if tick%120==0 and game.round_number==1:
			for body in game.state_by_body:
				if body!=game.player and game.state_by_body[body].hp>0:
					traced.append([tick,str(body.position),body.state,body.waypoint])
			if not route_taken and game.elapsed>=3:
				route_taken=true
				await route_picture(arena+"-route")
		for bot in game.state_by_body:
			if not fight and bot!=game.player and bot.state=="engage" and game.state_by_body[bot].hp>0:
				fight=true
				var eye=bot.global_position+Vector3.UP*1.35
				game.third_person_camera.global_position=eye+bot.global_basis.z*1.6+Vector3.UP*0.45
				game.third_person_camera.look_at(eye-bot.global_basis.z*1.5)
				game.third_person_camera.current=true
				game.weapon_overlay.hide()
				await route_picture(arena+"-contact")
				game._set_camera_mode(false)
				break
		if not target_event and (game.bio_started if infection else game.device_status=="planted"):
			target_event=true
			await route_picture(arena+"-event")
	check(game.phase=="results",arena+" route series")
	await route_picture(arena+"-final")
	rounds.append({"arena":arena,"positions":traced,"contact":fight,"objective_event":target_event,"score":game.score.duplicate()})
	press(game.menu.footer,"返回本地游戏")

func run() -> void:
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await physics_frame
	game = entry.get_child(0)
	game.rng.seed = 9803
	if section=="phase10-routes":
		RenderingServer.render_loop_enabled=false
		for arena in ["de_inferno","de_nuke","zm_abyss"]: await route_game(arena)
		for arena in ["de_inferno","de_nuke"]: await traverse_sites(arena)
		RenderingServer.render_loop_enabled=true
	elif section == "phase10-guns":
		await all_guns()
	elif section == "phase10-gallery":
		await open_match("objective","CT","cf_dust",2,3)
		while game.phase=="freeze": await physics_frame
		for body in game.state_by_body:
			if body != game.player: game.state_by_body[body].frozen_time = 90
		game.player.position=Vector3(816,-504,-1488)*0.0254
		game.player.rotation.y=deg_to_rad(255.0)-PI/2
		game.camera.rotation.x=0
		for id in ["m4a1","ak47","deagle","elite","awp","knife","dmp7a1"]:
			await fire_sample(id)
		await fire_sample("m4a1","silenced")
		await fire_sample("elite","right")
		await fire_sample("awp","scope")
		await fire_sample("m4a1scope","scope")
		await bot_photo()
		await burst_replay()
		game.return_lobby()
		for arena in ["de_inferno","de_nuke","zm_abyss"]:
			var mode := "infection" if arena == "zm_abyss" else "objective"
			press(game.menu.top,"生化Ⅲ" if mode=="infection" else "爆破")
			select_value("地图",arena)
			await picture(arena+"-lobby")
			await open_match(mode,"CT",arena,4 if mode=="infection" else 2,3)
			await picture(arena+"-spawn")
			check(game._can_buy(game.player),arena+" spawn purchase")
			if mode=="objective": await objective_sites(arena)
			else: await abyss_fixture()
			game.return_lobby()
		await picture("lobby")
	else:
		for arena in ["cf_dust","zm_abyss","de_nuke","de_dust2","de_inferno"]:
			var infection: bool = arena in ["zm_abyss","de_dust2"]
			await play("infection" if infection else "objective","CT",arena,4 if infection else 2,3,false)
			if not errors.is_empty(): break
	print("PHASE10 ",section," outcomes=",rounds.size()," errors=",errors)
	var result := {"section":section,"platform":OS.get_name(),"failures":errors,"outcomes":rounds,"walks":walks,"purchases":[]}
	var file := FileAccess.open(output.path_join("phase9/match-Windows-"+section+".json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(result,"  "))
	file.close()
	entry.queue_free()
	await process_frame
	await process_frame
	quit(int(not errors.is_empty()))
