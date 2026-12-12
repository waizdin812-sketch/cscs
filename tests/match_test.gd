extends SceneTree

# End-to-end scene driver. The same script also runs against the exported PCK.
# Wallet/time/positions are controlled only where a specific fixture needs them.
var game
var failures := PackedStringArray()
var purchases := []
var equipment := []
var roles_seen := {}
var bots_seen := {}
var outcomes := []
var screenshot_mode := false
var output := ""
var section := "all"


func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="): output = arg.trim_prefix("--output=")
		if arg.begins_with("--section="): section = arg.trim_prefix("--section=")
		if arg == "--screenshots": screenshot_mode = true
	if output.is_empty():
		output = ProjectSettings.globalize_path("res://tmp")
	call_deferred("_run")


func _run() -> void:
	var entry = load("res://scenes/entry.tscn").instantiate()
	root.add_child(entry)
	await frames(2)
	if entry.get_child_count() == 0 or not "menu" in entry.get_child(0):
		printerr("FAIL entry scene did not instantiate a match controller")
		quit(1)
		return
	game = entry.get_child(0)
	check(game.menu.screen == "lobby", "entry opens lobby")
	game.rng.seed = 490842
	game.menu.team_size = 2
	game.menu.infection_players = 4
	game.menu.round_limit = 20
	if section in ["all","roles"]: await roster()
	if section in ["all","guns"]: await shop_and_guns()
	if section in ["all","gear"]: await gear_cases()
	if section in ["all","rules"]: await rule_cases()
	if section == "infection-ai": await infection_contacts()
	if section == "bio-revive": await revive_case()
	if section in ["all","kit"]: await defuse_kit()
	if section in ["all","aux"] and game.menu.stage >= 7:
		await auxiliary()
		await objective_edges()
	if section in ["all","gallery"]: await gallery()
	if section in ["all","roles"]: check(roles_seen.size()==game.catalog.roles.size() and bots_seen.size()==game.catalog.roles.size(),"role ledger complete")
	if section in ["all","guns"]:
		var gun_ids := {}
		for row in purchases: gun_ids[row.id] = true
		check(gun_ids.size()==game.catalog.weapons.values().filter(func(w): return w.slot in ["primary","secondary"]).size(),"gun ledger complete")
	if section in ["all","gear"]:
		var gear_count: int = game.catalog.weapons.values().filter(func(w): return w.slot in ["melee","grenade"] and (not w.get("infected_only",false) or game.menu.stage >= 8)).size()
		check(equipment.size()==gear_count,"equipment ledger complete")
	if section in ["all","rules"]: check(outcomes.size()==(13 if section=="all" else 12),"round ledger complete")
	var result := {"section":section, "failures":Array(failures), "roles":roles_seen, "ai_roles":bots_seen, "purchases":purchases, "equipment":equipment, "outcomes":outcomes, "engine":Engine.get_version_info().string, "platform":OS.get_name()}
	var folder := output.path_join("phase" + str(game.stage))
	DirAccess.make_dir_recursive_absolute(folder)
	var file := FileAccess.open(folder.path_join("match-%s-%s.json" % [OS.get_name(),section]), FileAccess.WRITE)
	if file: file.store_string(JSON.stringify(result,"  "))
	print("MATCH ", section, " platform=",OS.get_name(), " failures=",failures.size()," purchases=",purchases.size()," roles=",roles_seen.size(), " bot_roles=",bots_seen.size()," outcomes=",outcomes)
	entry.queue_free()
	await process_frame
	# A fixed-fps headless run can finish before the audio mixer advances.
	var end := Time.get_ticks_msec()+350
	while Time.get_ticks_msec()<end:
		OS.delay_msec(10)
		await process_frame
	quit(1 if failures.size() else 0)


func check(value: bool, label: String) -> bool:
	if not value:
		print("FAIL ", label)
		failures.append(label)
	return value


func frames(n: int) -> void:
	for i in n:
		await physics_frame


func key(code: Key, down := true) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func tap_key(code: Key) -> void:
	key(code)
	key(code,false)


func click_right(mouse_button := MOUSE_BUTTON_RIGHT) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = mouse_button
	event.pressed = true
	Input.parse_input_event(event)
	Input.flush_buffered_events()
	event = event.duplicate()
	event.pressed = false
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func button(parent: Node, caption: String) -> Button:
	for child in parent.get_children():
		if child is Button and child.text == caption: return child
	return null


func footer_start(prefix: String) -> Button:
	for b in game.menu.footer.get_children():
		if b is Button and b.text.begins_with(prefix): return b
	return null


func press(parent: Node, caption: String) -> void:
	var b := button(parent, caption)
	if check(b != null, "menu button " + caption) and not b.disabled:
		b.pressed.emit()


func lobby() -> void:
	if game.phase == "lobby": return
	if game.menu.visible: tap_key(KEY_ESCAPE)
	tap_key(KEY_ESCAPE)
	if game.menu.screen == "pause":
		press(game.menu.footer,"返回本地游戏")
	check(game.phase == "lobby","return to lobby")
	await frames(1)


func choose(mode: String, id: String) -> void:
	await lobby()
	var captions := {"objective":"爆破 · 2 对 2","infection":"生化 · 4 人"}
	if game.menu.stage >= 7: captions.objective = "爆破"
	if game.menu.stage >= 8: captions.infection = "生化Ⅲ"
	press(game.menu.top,captions[mode])
	var role: Dictionary = game.catalog.roles[id]
	press(game.menu.top,role.team)
	for choice in game.menu.grid.get_children():
		if choice.get_meta("role_id","") == id: choice.pressed.emit(); break
	check(game.menu.selected_role == id and game.menu.preview.texture != null, id + " preview")
	game.menu.ct_players = 2
	game.menu.t_players = 2
	press(game.menu.footer,"开始比赛")
	for i in 900:
		await frames(1)
		if game.phase != "loading" and game.phase != "lobby": break
	check(game.local and game.local.role_id == id and game.mode == mode,id + " start")
	for body in game.state_by_body:
		if body == game.player: continue
		var bot_id: String = game.state_by_body[body].role_id
		var matches: bool = is_instance_valid(body.model) and body.model.scene_file_path == game._role_mesh(game.state_by_body[body])
		check(matches,bot_id + " bot identity")
		if matches: bots_seen[bot_id] = body.model.scene_file_path


func photograph(path: String) -> void:
	if not screenshot_mode: return
	await process_frame
	await RenderingServer.frame_post_draw
	var dest := output.path_join("phase9").path_join(path.get_file()) if game.menu.stage >= 6 else output.path_join(path)
	DirAccess.make_dir_recursive_absolute(dest.get_base_dir())
	check(root.get_texture().get_image().save_png(dest) == OK, "save " + path)


func roster() -> void:
	for id: String in game.catalog.roles:
		await choose("objective",id)
		var role: Dictionary = game.catalog.roles[id]
		var view: String = game.local.definition().view[str(int(role.hand))]
		check(game.role_character.scene_file_path == role.model and game.viewmodel.scene_file_path == view, id+" body/hand")
		roles_seen[id] = {"team":role.team,"hand":role.hand,"view":view, "body":game.role_character.scene_file_path}
		tap_key(KEY_3)
		check(game.local.active == "knife" and game.viewmodel.scene_file_path == game.catalog.weapons.knife.view[str(int(role.hand))],id+" knife")
		tap_key(KEY_V)
		check(game.third_person_mode, id+" third person")
	for trial in game.catalog.roles.size()*4:
		if bots_seen.size() == game.catalog.roles.size(): break
		await choose("objective","yuri" if trial % 2 else "gsg9")
	check(bots_seen.size() == game.catalog.roles.size(),"all catalog roles appeared as bots")
	await lobby()


func shop_and_guns() -> void:
	var passed := {}
	for side in ["CT","T"]:
		await choose("objective","lciay" if side == "CT" else "leet")
		tap_key(KEY_B)
		check(game.menu.screen == "shop" and game.menu.allowed, str(side)+" spawn shop")
		var forbidden: String = "ak47" if side=="CT" else "m4a1"
		check(button(game.menu.grid, caption(forbidden)) == null, str(side)+" opposing rifle filtered")
		var expensive := button(game.menu.grid,caption("awp"))
		check(expensive != null and expensive.disabled and expensive.tooltip_text == "资金不足", str(side)+" insufficient funds")
		var spawn: Vector3 = game.player.position
		game.player.position = game._site_center(0)
		tap_key(KEY_B)
		tap_key(KEY_B)
		check(not game.menu.allowed, str(side)+" outside buy zone")
		game.player.position = spawn
		tap_key(KEY_B)
		game.phase = "active"
		for id: String in game.catalog.weapons:
			var w: Dictionary = game.catalog.weapons[id]
			if w.slot not in ["primary","secondary"] or w.team not in ["both",side]: continue
			# Each side's starter is purchased on the other side or after a slot replacement.
			if game.local.slots.get(w.slot) == id: continue
			var before := failures.size()
			await verify_gun(id)
			if failures.size() == before: passed[id] = true
		await lobby()
	var expected: int = game.catalog.weapons.values().filter(func(w): return w.slot in ["primary","secondary"]).size()
	check(passed.size() == expected, "distinct guns %d/%d" % [passed.size(),expected])
	print("Distinct guns passed ",passed.size())


func caption(id: String) -> String:
	var w: Dictionary = game.catalog.weapons[id]
	return "%s  $%d" % [w.name,w.price]


func verify_gun(id: String) -> void:
	var w: Dictionary = game.catalog.weapons[id]
	# Independent funded shop transactions with the player in the team's buy zone.
	game.local.cash = 16000
	game.elapsed = 0.0
	for drop in game.drops: drop.node.position = Vector3(0,-200,0)
	tap_key(KEY_B)
	var buy := button(game.menu.grid,caption(id))
	if not check(buy and not buy.disabled,id+" selectable at spawn"):
		if game.menu.visible: tap_key(KEY_B)
		return
	var previous: String = game.local.slots.get(w.slot,"")
	var previous_active: String = game.local.active
	var ammo_key: String = game.local.ammo_type(id)
	var original_reserve: int = game.local.reserve.get(ammo_key,-1)
	var keep_primary: bool = w.slot=="secondary" and game.local.definition().slot=="primary"
	buy.pressed.emit()
	check(game.local.cash == 16000-int(w.price) and game.local.slots[w.slot]==id,id+" price and grant")
	check(game.local.active==(previous_active if keep_primary else id),id+" purchase draw rule")
	if keep_primary:
		tap_key(KEY_B)
		tap_key(KEY_2)
		tap_key(KEY_B)
	var fresh_reserve: int = game.local.spare()
	if original_reserve >= 0:
		check(fresh_reserve==original_reserve or w.has("nst") or w.get("first_stage",0) >= 7,id+" previous ammo pool")
	elif not w.has("nst") and w.get("first_stage",0) < 7:
		check(fresh_reserve==0,id+" new native ammo pool")
	var bought_ammo_cost := 0
	if fresh_reserve<2:
		var cash_before: int = game.local.cash
		var ammo_button := footer_start("补充弹药")
		if check(ammo_button!=null,id+" ammunition menu"):
			bought_ammo_cost=int(ammo_button.text.get_slice("$",1))
			ammo_button.pressed.emit()
			check(game.local.spare()>fresh_reserve and game.local.cash==cash_before-bought_ammo_cost,id+" ammunition purchase")
	check(game.viewmodel.scene_file_path == w.view[str(int(game.catalog.roles[game.role].hand))] and game.held.instance.scene_file_path == w.held,id+" hand and held model")
	check(game.viewmodel_animation.has_animation(w.animations.shoot),id+" shoot clip")
	# Leave only this item's future drop within reach.
	for drop in game.drops: drop.node.position = Vector3(0,-200,0)
	tap_key(KEY_B)
	game.local.tick(game.local.action_time+0.01) # complete this item's deploy action
	var target: CharacterBody3D = alive("T" if game.local.team == "CT" else "CT")[0]
	var origin: Vector3 = game.player.position+Vector3.UP
	for direction: Vector3 in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
		var ray := PhysicsRayQueryParameters3D.create(origin,origin+direction*2.4,1)
		ray.exclude = [game.player.get_rid(),target.get_rid()]
		if game.get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
			target.position = game.player.position+direction*1.8
			break
	game.state_by_body[target].hp = 20000
	game.state_by_body[target].frozen_time = 15
	target.velocity = Vector3.ZERO
	await frames(2)
	game.camera.look_at(target.position+Vector3.UP)
	if w.special in ["launcher","dual_mode"] and not game._optic_levels().is_empty():
		click_right(MOUSE_BUTTON_MIDDLE)
		check(game.local.zoom_level == 1,id+" auxiliary optic")
		click_right(MOUSE_BUTTON_MIDDLE)
		if game.local.zoom_level: click_right(MOUSE_BUTTON_MIDDLE)
	if w.special == "launcher" and id != "m79":
		click_right()
		game.local.action_time = 0.015
		await frames(3)
		check(game.local.alternate,id+" launcher switch")
		if id=="m4a1_m203":
			tap_key(KEY_B)
			var cash_before: int = game.local.cash
			press(game.menu.match_options,"气体弹  $500")
			tap_key(KEY_B)
			check(game.local.cash==cash_before-500 and game.local.launcher_rounds.get(id+".gas")==1,"purchase gas")
			click_right(MOUSE_BUTTON_MIDDLE)
			check(game.local.gas_selected,"select gas")
			Input.action_press("fire")
			await frames(2)
			Input.action_release("fire")
			await frames(8)
			check(game.effects.any(func(fx): return fx.has("gas_owner")) and game.local.launcher_rounds[id+".gas"]==0,"gas field and ammunition")
			click_right(MOUSE_BUTTON_MIDDLE)
			game.local.action_time = 0
		var loads: int = game.local.launcher_rounds[id]
		var magazine_before: int = game.local.clips[id]
		Input.action_press("fire")
		await frames(2)
		Input.action_release("fire")
		await frames(8)
		check(game.state_by_body[target].hp < 20000,id+" explosive hit")
		check(game.local.launcher_rounds[id] == loads-1 and game.local.clips[id] == magazine_before,id+" independent launcher ammunition")
		game.local.action_time = 0
		click_right()
		game.local.action_time = 0.015
		await frames(3)
		check(not game.local.alternate,id+" return to bullets")
	elif w.special == "spin":
		click_right()
		check(game.local.spun_up and game.local.action_time > 0,id+" barrel spin")
		game.local.action_time = 0
	elif w.zoom.size() and w.special != "dual_mode":
		click_right()
		check(game.local.zoom_level==1 and is_equal_approx(game.camera.fov,float(w.zoom[0])), id+" zoom")
	elif w.special == "dual_mode":
		click_right()
		check(game.local.switching,id+" mode switch started")
		game.local.action_time = 0.015
		await frames(3)
		check(game.local.alternate and game.viewmodel.scene_file_path==w.alternate.view[str(int(game.catalog.roles[game.role].hand))],id+" alternate model")
		click_right()
		game.local.action_time = 0.015
		await frames(3)
	elif w.special == "bayonet":
		var rounds: int = game.local.clips[id]
		click_right()
		check(game.local.action_time>0 and game.local.clips[id]==rounds,id+" bayonet")
		game.local.action_time=0
	elif w.special in ["silencer","burst"]:
		click_right()
		check(game.local.suppressed if w.special == "silencer" else game.local.burst, id+" secondary toggle")
		game.local.action_time = 0
		click_right()
		game.local.action_time = 0
	var target_health: int = game.state_by_body[target].hp
	game.camera.look_at(target.position+Vector3.UP)
	var magazine := int(game.local.clips[id])
	Input.action_press("fire")
	await frames(2)
	Input.action_release("fire")
	if id == "m4a1": await frames(2)
	if id == "m79": await frames(8)
	var target_damage := target_health-int(game.state_by_body[target].hp)
	check(target_damage>0,id+" target received damage")
	var post_shot := int(game.local.clips[id])
	check(post_shot < magazine, id+" trigger consumed ammo")
	game.local.action_time = 0
	Input.action_press("reload")
	await frames(2)
	Input.action_release("reload")
	check(game.local.reloading,id+" reload input")
	tap_key(KEY_3)
	check(game.local.active == "knife" and not game.local.reloading,id+" switch interrupts reload")
	tap_key(KEY_1 if w.slot=="primary" else KEY_2)
	check(game.local.active==id and int(game.local.clips[id])==post_shot,id+" magazine after switching")
	game.local.tick(game.local.action_time+0.01)
	Input.action_press("reload")
	await frames(2)
	Input.action_release("reload")
	var spare := int(game.local.spare())
	# Advance the actual reload completion timer without waiting several seconds per gun.
	game.local.tick(float(w.reload_time)+0.1)
	check(int(game.local.clips[id])==magazine and game.local.spare()==spare-(magazine-post_shot),id+" reload accounting")
	tap_key(KEY_G)
	check(game.local.active != id and game.drops[-1].node.get_child(0).scene_file_path == w.world,id+" drop model")
	tap_key(KEY_E)
	check(game.local.active==id and int(game.local.clips[id])==magazine,id+" pickup")
	purchases.append({"id":id,"team":game.local.team,"price":w.price,"cash":game.local.cash,"replaced":previous,"target_damage":target_damage,"reserve_on_purchase":fresh_reserve,"ammo_spent":bought_ammo_cost,"shot_clip":post_shot,"restored_clip":game.local.clips.get(id),"reserve":game.local.spare()})
	# Reset distant competitors for the next independent shop test.
	for body in game.state_by_body:
		if body != game.player:
			body.position = game.spawns[game.state_by_body[body].team][0].feet
			body.stop()


func gear_cases() -> void:
	await choose("objective","gign")
	await active()
	var foe: CharacterBody3D = alive("T")[0]
	var center: Vector3 = game.routes.graph.get_point_position(game.routes.area_at(game.player.position))
	game.player.position = center+Vector3.UP*0.03
	game.player.velocity = Vector3.ZERO
	await frames(10)
	for id: String in game.catalog.weapons:
		var w: Dictionary = game.catalog.weapons[id]
		if w.slot not in ["melee","grenade"] or w.get("infected_only",false): continue
		game.local.cash = 16000
		game.elapsed = 0
		if id == "knife" and w.buyable:
			game.local.give("katana")
		if w.buyable:
			tap_key(KEY_B)
			press(game.menu.grid,caption(id))
			tap_key(KEY_B)
		else:
			tap_key(KEY_3)
		check(game.local.active==id and game.viewmodel.scene_file_path==w.view["0"],id+" equip")
		check(game.local.cash == 16000 - (int(w.price) if w.buyable else 0),id+" price")
		tap_key(KEY_G)
		check(game.local.active==id,id+" nondroppable")
		foe.position = game.player.position+Vector3(0,0,1.1)
		game.player.rotation.y = PI
		game.camera.rotation.x = 0
		game.state_by_body[foe].hp = 10000
		game.state_by_body[foe].burn_time = 0
		game.state_by_body[foe].frozen_time = 0
		game.state_by_body[foe].blind = 20.0
		await frames(2)
		game.local.tick(game.local.action_time+0.01)
		game.camera.look_at(foe.position+Vector3.UP)
		var hp: int = game.state_by_body[foe].hp
		Input.action_press("fire")
		await frames(2)
		Input.action_release("fire")
		if w.slot == "melee":
			check(game.local.action_time>0 and game.state_by_body[foe].hp<hp,id+" swing/hit")
			game.local.action_time = 0
			click_right()
			check(game.local.action_time>0,id+" alternate swing")
		else:
			check(not game.local.slots.has("grenade"),id+" thrown/consumed")
			await frames(45)
			if id == "grenade_flare":
				check(game.effects.any(func(fx): return fx.kind=="light"),id+" illumination")
			elif id == "grenade_frost":
				check(game.state_by_body[foe].frozen_time>0,id+" freeze")
			elif w.special == "smokegrenade":
				check(game.effects.any(func(fx): return fx.kind=="smoke"),id+" smoke")
			elif w.special == "flashbang":
				check(game.local.blind>0,id+" flash")
			else:
				check(game.state_by_body[foe].hp<hp,id+" blast")
		equipment.append({"id":id,"kind":w.special,"target_damage":hp-game.state_by_body[foe].hp,"cash":game.local.cash,"price":w.price})
		foe.position = game.spawns.T[0].feet
	if game.menu.stage >= 8 and game.catalog.weapons.has("zombibomb"):
		await choose("infection","gsg9")
		await active()
		game.bio_started = true
		game._infect(game.player,true)
		game.bio.choose_class("tank")
		tap_key(KEY_4)
		check(game.local.active == "zombibomb","infected bomb allocated")
		game.camera.rotation.x = -1.2
		Input.action_press("fire")
		await frames(2)
		Input.action_release("fire")
		check(not game.local.slots.has("grenade"),"infected bomb consumed")
		await frames(45)
		game.player.position = game.spawns.CT[0].feet
		game.local.cash = 16000
		tap_key(KEY_B)
		var purchase_button := button(game.menu.grid,caption("zombibomb"))
		if check(purchase_button != null and not purchase_button.disabled,"infected bomb can be purchased"):
			purchase_button.pressed.emit()
		tap_key(KEY_B)
		var price := int(game.catalog.weapons.zombibomb.price)
		check(game.local.active=="zombibomb" and game.local.cash==16000-price,"infected bomb purchase, debit and equip")
		Input.action_press("fire")
		await frames(2)
		Input.action_release("fire")
		await frames(40)
		check(not game.local.slots.has("grenade") and game.effects.any(func(fx): return fx.kind=="bio_fx" and fx.node.sprite_frames==game.bio.frames_cache.get("zombiebomb_exp")),"shop bomb detonates")
		equipment.append({"id":"zombibomb","kind":"knockback","source":"infection shop","price":price,"cash":game.local.cash})
	await lobby()


func site_floor(index: int) -> Vector3:
	var center: Vector3 = game._site_center(index)
	return game.routes.surface(game.routes.area_at(center),Vector2(center.x,center.z))+Vector3.UP*0.09


func alive(side: String) -> Array:
	var result := []
	for body in game.state_by_body:
		if game.state_by_body[body].faction == side and game.state_by_body[body].hp > 0:
			result.append(body)
	return result


func expect_finish(side: String, why: String) -> void:
	check(game.phase == "finished" and game.winner == side and game.reason == why, "%s/%s actual %s %s %s" % [side,why,game.phase,game.winner,game.reason])
	outcomes.append({"mode":game.mode,"round":game.round_number,"winner":game.winner,"reason":game.reason,"scores":game.score.duplicate()})


func active() -> void:
	game.elapsed = -0.02
	await frames(4)
	check(game.phase=="active","freeze ends")


func next_round() -> void:
	var round_id: int = game.round_number
	game.elapsed = 3.98
	await frames(4)
	check(game.round_number == round_id+1,"next round")
	await active()


func player_wins(other_team: String) -> void:
	# Use earned loss cash to buy a Desert Eagle. Place the opponent across a
	# verified open sightline in the player's spawn and aim the camera at it.
	tap_key(KEY_B)
	press(game.menu.grid,caption("deagle"))
	tap_key(KEY_B)
	var foe: CharacterBody3D = alive(other_team)[0]
	var p: Vector3 = game.player.position
	var center: Vector3 = game.routes.graph.get_point_position(game.routes.area_at(p))
	game.player.position = center+Vector3.UP*0.03
	var best_distance := 0.0
	var offset := Vector3.ZERO
	for axis: Vector3 in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
		var q := PhysicsRayQueryParameters3D.create(center+Vector3.UP,center+Vector3.UP+axis*4,1)
		var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(q)
		var d := 4.0 if hit.is_empty() else center.distance_to(hit.position)
		if d > best_distance:
			offset = axis*2.0
			best_distance = d
	foe.position = game.player.position+offset
	foe.velocity = Vector3.ZERO
	await frames(1)
	game.local.tick(game.local.action_time+0.01)
	for i in 16:
		game.camera.look_at(foe.position+Vector3.UP*1.55)
		Input.action_press("fire")
		await frames(2)
		Input.action_release("fire")
		await frames(15)
		if game.phase=="finished": break


func rule_cases() -> void:
	await choose("objective","gsg9")
	await active()
	for i in 5500:
		if game.phase == "finished": break
		await frames(1)
	expect_finish("T","警察全灭")
	await next_round()
	await player_wins("T")
	expect_finish("CT","匪徒全灭")
	await choose("objective","leet")
	await active()
	var policeman: CharacterBody3D = alive("CT")[0]
	var health_before: int = game.state_by_body[policeman].hp
	var direction: Vector3 = (policeman.position+Vector3.UP-game.camera.global_position).normalized()
	game._shoot(game.player,direction)
	check(game.state_by_body[policeman].hp==health_before,"spawn wall blocks player hitscan")
	for i in 5500:
		if game.phase=="finished": break
		await frames(1)
	expect_finish("CT","匪徒全灭")
	await next_round()
	await player_wins("CT")
	expect_finish("T","警察全灭")
	await choose("objective","yuri")
	await active()
	# Elimination fixtures enter via the common fatal hit handler.
	for body in alive("CT"): game._damage(game.player,body,9999,false)
	await frames(2)
	expect_finish("T","警察全灭")
	await next_round()
	for body in alive("T"): game._damage(alive("CT")[0],body,9999,false)
	await frames(2)
	expect_finish("CT","匪徒全灭")
	await next_round()
	game.time_left = 0.01
	await frames(2)
	expect_finish("CT","回合超时")
	await next_round()
	# Player dies first; teammate autonomously retrieves, plants and wins after
	# the original activation. CT positions are held away from this site.
	var friend_body: CharacterBody3D
	for body in alive("T"):
		if body != game.player: friend_body = body
	if game.carrier != game.player:
		game._drop_device(game.carrier)
		if is_instance_valid(game.device):
			game.device.queue_free()
			game.device = null
		game._give_device(game.player)
	game.player.position = site_floor(0)
	friend_body.position = game.player.position+Vector3(0.8,0,0)
	game._damage(alive("CT")[0],game.player,9999,false)
	await frames(3)
	check(game.device_status == "carried" and game.carrier==friend_body and game.third_person_camera.current,"spectate/AI device handoff")
	await frames(195)
	check(game.device_status == "planted","AI planted after player death")
	for body in alive("T"): game._damage(alive("CT")[0],body,9999,false)
	await frames(2)
	check(game.phase=="active","planted objective survives final T death")
	game.device_time = 0.01
	await frames(2)
	expect_finish("T","目标倒计时结束")
	await next_round()
	if game.carrier != game.player:
		game._drop_device(game.carrier)
		if is_instance_valid(game.device):
			game.device.queue_free()
			game.device = null
		game._give_device(game.player)
	game.player.position = site_floor(1)
	key(KEY_E)
	await frames(70)
	check(game.interacting==game.player and game.progress>0.5,"player plant in progress")
	game.player.position = game.spawns.T[0].feet
	await frames(2)
	check(game.progress<0.1 and game.device_status=="carried","leaving site interrupts")
	game.player.position = site_floor(1)
	await frames(195)
	key(KEY_E,false)
	check(game.device_status=="planted","player planted at second site")
	var defender: CharacterBody3D = alive("CT")[0]
	game.player.position = game.spawns.T[0].feet
	defender.position = game.device_position+Vector3.UP*0.05
	defender.velocity = Vector3.ZERO
	# Leave a single defender alive at the planted site, with both T
	# eliminated after activation. The objective clock must drive resolution.
	for b in alive("CT"):
		if b != defender: game._damage(game.player,b,9999,false)
	for b in alive("T"): game._damage(defender,b,9999,false)
	for i in 1650:
		await frames(1)
		if game.phase=="finished": break
	if game.phase != "finished": print("defuse fixture: ",game.progress," distance ",defender.position.distance_to(game.device_position)," device ",game.device_position," defender ",defender.position," hp ",game.state_by_body[defender].hp)
	expect_finish("CT","目标已解除")
	await choose("infection","gign")
	await active()
	game.elapsed = 19.99
	await frames(3)
	check(alive("infected").size()==1 and alive("human").size()==3,"one founder after delay")
	var founder: CharacterBody3D = alive("infected")[0]
	if founder != game.player:
		var origin := founder.position
		game.player.position = origin+Vector3(0,0,1)
		await frames(4)
		var aim: Vector3 = (game.player.position+Vector3.UP-founder.position-Vector3.UP*1.35).normalized()
		game._shoot(founder,aim)
	var claw_path: String = game.bio.hands(game.local).view if game.bio.enabled() and game.local.infected else game.catalog.infected.view
	check(game.local.infected and game.viewmodel.scene_file_path==claw_path,"local first person infection")
	for body in alive("human"): game._infect(body,false)
	await frames(2)
	expect_finish("infected","全员感染")
	await next_round()
	game.elapsed = 19.99
	await frames(3)
	game.time_left = 0.01
	await frames(3)
	expect_finish("infected","地图时限")
	await next_round()
	game.elapsed=19.99
	await frames(3)
	for infected in alive("infected"):
		game._damage(alive("human")[0],infected,9000,true)
	await frames(2)
	expect_finish("human","感染者全部倒下")
	await choose("objective","gsg9")
	check(not game.bio_started and not game.local.infected and game.local.team=="CT" and game.device_status=="carried" and game.drops.is_empty(),"fresh objective after infection")
	await lobby()


func objective_edges() -> void:
	game.menu.team_size = 5
	await choose("objective","gsg9")
	await active()
	var carrying: CharacterBody3D = game.carrier
	game._drop_device(carrying)
	carrying.position += Vector3(0,0,8)
	var claimants: Array = alive("T").filter(func(body): return body != carrying)
	for claimant in claimants: claimant.position = game.device_position
	game._tick_objective(0.01)
	var holders: Array = alive("T").filter(func(body): return game.state_by_body[body].slots.has("objective"))
	check(holders.size()==1 and game.carrier==holders[0] and game.device==null,"one carrier after simultaneous touches")
	game.carrier.position = site_floor(0)
	game._tick_objective(3.01)
	check(game.device_status=="planted","edge fixture planted")
	var defender: CharacterBody3D = alive("CT")[1]
	defender.position = game.device_position
	game._tick_objective(0.01)
	check(game.interacting==defender,"edge fixture defusing")
	game.progress = game._defuse_time()-0.125
	game.device_time = 0.125
	game._tick_objective(0.125)
	check(game.phase=="finished" and game.winner=="T","exact tie uses device deadline")
	game.finish_round("CT","late duplicate")
	check(game.score.T==1 and game.score.CT==0,"no duplicate point")
	game.menu.team_size = 2
	await lobby()


func auxiliary() -> void:
	await choose("objective","gsg9")
	game.local.cash = 16000
	tap_key(KEY_B)
	press(game.menu.match_options,"防弹衣与头盔  $1000")
	press(game.menu.match_options,"夜视镜  $1250")
	press(game.menu.match_options,"战术盾牌  $2200")
	check(game.local.helmet and game.local.armor==100 and game.local.shield and game.local.night_vision and game.local.cash==11550,"aux equipment debited")
	tap_key(KEY_B)
	await active()
	tap_key(KEY_N)
	await frames(1)
	check(game.night_filter.visible,"night filter")
	click_right()
	await frames(2)
	check(game.local.shield_up and game.viewmodel.scene_file_path.ends_with("v_shield_usp.glb") and not game._shoot(game.player,-game.camera.global_basis.z),"raised shield")
	tap_key(KEY_3)
	check(not game.local.shield_up,"switch lowers shield")
	await choose("objective","leet")
	check(not game.night_enabled and not game.local.helmet and not game.local.shield,"fresh equipment")
	game.local.cash = 16000
	var wallet: int = game.local.cash
	check(game.purchase("@shield")=="当前无法购买","shield refused")
	check(wallet==game.local.cash and not game.local.shield,"no charge on rejection")
	await lobby()


func defuse_kit() -> void:
	await choose("objective","urban")
	tap_key(KEY_B)
	var kit := footer_start("拆除")
	if kit == null: kit = footer_start("解除")
	if not check(kit!=null,"CT kit offered in normal shop"): return
	var start_cash: int = game.local.cash
	kit.pressed.emit()
	check(game.local.cash==start_cash-200,"kit price")
	tap_key(KEY_B)
	await active()
	var planter: CharacterBody3D = game.carrier
	for ct in alive("CT"):
		if ct!=game.player: game._damage(planter,ct,9999,false)
	planter.position=site_floor(0)
	planter.velocity=Vector3.ZERO
	for i in 330:
		await frames(1)
		if game.device_status=="planted": break
	check(game.device_status=="planted","kit fixture plant")
	for t in alive("T"): game._damage(game.player,t,9999,false)
	game.player.position=game.device_position+Vector3.UP*0.04
	game.player.velocity=Vector3.ZERO
	key(KEY_E)
	await frames(272)
	check(game.phase=="active" and game.interacting==game.player and game.progress>=4.4,"kit progressing at 4.5 seconds")
	await frames(38)
	key(KEY_E,false)
	expect_finish("CT","目标已解除")
	await lobby()


func infection_contacts() -> void:
	await choose("infection","chngirl01")
	await active()
	# Select a repeatable seed under which a bot is the founder, then leave all
	# transfers and attacks to normal physics. Bring the combatants into an
	# open spawn courtyard before the countdown ends.
	var generator := RandomNumberGenerator.new()
	for seed_value in 64:
		generator.seed = seed_value
		if generator.randi_range(0,3)==1:
			game.rng.seed = seed_value
			break
	var center: Vector3 = game.routes.graph.get_point_position(6)
	var offsets := [Vector3(0,0,1), Vector3.ZERO, Vector3(1.2,0,0), Vector3(-1.2,0,0)]
	for i in game.state_by_body.size():
		var body: CharacterBody3D = game.state_by_body.keys()[i]
		body.position = center + offsets[i] + Vector3.UP*0.05
		body.velocity = Vector3.ZERO
		if body != game.player: body.stop()
	game.elapsed = 19.99
	await frames(3)
	check(alive("infected").size()==1 and not game.local.infected,"human player observes AI founder")
	var count := 1
	for frame in 1200:
		await frames(1)
		if alive("infected").size() != count:
			count = alive("infected").size()
			print("infection contact frame=",frame+1," infected=",count," player=",game.local.infected)
		if game.phase=="finished": break
	var expected_view: String = game.bio.hands(game.local).view if game.bio.enabled() and game.local.infected else game.catalog.infected.view
	check(game.local.infected and game.viewmodel.scene_file_path==expected_view,"AI infected local player with physical melee")
	expect_finish("infected","全员感染")
	await lobby()


func revive_case() -> void:
	await choose("infection","sas")
	await active()
	game.elapsed=19.99
	await frames(3)
	var founder: CharacterBody3D=alive("infected")[0]
	check(game.state_by_body[founder].hp==3000,"founder 3000 HP")
	var host: CharacterBody3D=alive("human")[0]
	game._infect(host,false)
	check(game.state_by_body[host].hp==1500,"newly infected 1500 HP")
	var human: CharacterBody3D=alive("human")[0]
	# Keep the founder out of sight while measuring the original five-second wait.
	founder.position=game.spawns.T[0].feet
	for b in alive("human"): b.position=game.spawns.CT[alive("human").find(b)].feet
	game._damage(human,host,9000,false)
	check(game.revive_queue.has(host) and game.state_by_body[host].hp==0,"body-shot death schedules revive")
	await frames(288)
	check(game.revive_queue.has(host) and game.state_by_body[host].hp==0,"still down at 4.8s")
	await frames(23)
	check(not game.revive_queue.has(host) and game.state_by_body[host].hp==1000,"revived at five seconds with 1000 HP")
	game._damage(human,host,9000,true)
	check(not game.revive_queue.has(host) and game.state_by_body[host].hp==0,"headshot suppresses revive")
	game._damage(human,founder,9000,true)
	await frames(2)
	expect_finish("human","感染者全部倒下")
	await lobby()


func gallery() -> void:
	if not screenshot_mode: return
	for id in ["gsg9","choijiyoon","leet","yuri2","yuri","lciay","chngirl01","jpngirl01"]:
		await choose("objective",id)
		await active()
		await frames(90)
		var phase := "phase3" if id in ["gsg9","choijiyoon","leet","yuri2"] else ("phase4" if id in ["yuri","lciay"] else "phase5")
		await photograph(phase+"/"+id+"-entry.png")
		tap_key(KEY_V)
		await frames(2)
		await photograph(phase+"/"+id+"-body.png")
		await lobby()
		press(game.menu.top,game.catalog.roles[id].team)
		press(game.menu.grid,game.catalog.roles[id].name)
		await photograph(phase+"/"+id+"-menu.png")
	await choose("objective","lciay")
	tap_key(KEY_B)
	await photograph("phase4/shop.png")
	tap_key(KEY_B)
	game.local.cash = 16000
	tap_key(KEY_B)
	press(game.menu.grid,caption("m4a1scope"))
	tap_key(KEY_B)
	await active()
	click_right()
	await frames(90)
	await photograph("phase5/m4a1scope-zoom.png")
	await choose("objective","yuri")
	await active()
	game.player.position = site_floor(0)
	game.player.rotation.y = 0
	key(KEY_E)
	await frames(72)
	await photograph("phase5/site-b-planting.png")
	await frames(125)
	key(KEY_E,false)
	await photograph("phase5/site-b-planted.png")
	game._damage(alive("CT")[0],game.player,9900,false)
	await frames(2)
	await photograph("phase5/teammate-spectator.png")
	game.device_time = 0.01
	await frames(2)
	await photograph("phase5/objective-result.png")
	await choose("infection","gign")
	await active()
	game.elapsed = 19.99
	await frames(3)
	game._infect(game.player,false)
	await frames(105)
	await photograph("phase5/infected-hands.png")
	for body in alive("human"): game._infect(body,false)
	await frames(2)
	await photograph("phase5/infected-result.png")
