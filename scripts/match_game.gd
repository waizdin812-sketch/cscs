extends "res://scripts/main.gd"

const Fighter = preload("res://scripts/fighter.gd")
const Menu = preload("res://scripts/local_menu.gd")
const MODE_NAMES := {"duel": "歼灭", "objective": "爆破", "infection": "生化"}
const FREEZE_SECONDS := 6.0
const ROUND_SECONDS := 300.0
const BUY_SECONDS := 90.0
const DEVICE_SECONDS := 45.0
var catalog: Dictionary
var menu := Menu.new()
var night_filter := ColorRect.new()
var night_enabled := false
var shield_visual: Node3D
var banner := Label.new()
var sight := TextureRect.new()
var sight_top := ColorRect.new()
var sight_bottom := ColorRect.new()
var sight_back := ColorRect.new()
var sight_right := ColorRect.new()
var weapon_icon := TextureRect.new()
var body_action_time := 0.0
var state_by_body := {}
var local: Fighter
var stage := "5"
var mode := ""
var phase := "lobby"
var round_number := 0
var score := {}
var time_left := 0.0
var elapsed := 0.0
var spawns := {"T": [], "CT": []}
var sites: Array[AABB] = []
var routes
var drops: Array[Dictionary] = []
var carrier: CharacterBody3D
var device: Node3D
var device_position := Vector3.ZERO
var device_status := ""
var device_time := 0.0
var interacting: CharacterBody3D
var progress := 0.0
var prior_device_weapon := ""
var beep_at := 0.0
var bio := preload("res://scripts/infection.gd").new()
var bio_started := false
var revive_queue := {}
var winner := ""
var reason := ""
var notice := ""
var notice_time := 0.0
var held: Node3D
var muzzle_models: Dictionary
var effects: Array[Dictionary] = []
var flash_overlay := ColorRect.new()
var rng := RandomNumberGenerator.new()

func _is_practice() -> bool:
	return false

func _ready() -> void:
	catalog = JSON.parse_string(FileAccess.get_file_as_string("res://assets/catalog.json"))
	muzzle_models = JSON.parse_string(FileAccess.get_file_as_string("res://assets/effects/muzzles.json"))
	_apply_stage()
	bio.configure(self,catalog.get("bio",{}))
	super._ready()
	_read_arena()
	var overlay := CanvasLayer.new()
	add_child(overlay)
	for bar in [sight_back,sight_right,sight_top,sight_bottom]:
		overlay.add_child(bar)
		bar.color = Color.BLACK
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar.hide()
	overlay.add_child(sight)
	sight.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sight.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sight.hide()
	overlay.add_child(weapon_icon)
	weapon_icon.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	weapon_icon.position -= Vector2(232,104)
	weapon_icon.size = Vector2(175,48)
	weapon_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	weapon_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	weapon_icon.modulate = Color("#f1c463")
	weapon_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var night_shader := Shader.new()
	night_shader.code = "shader_type canvas_item; uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest; void fragment(){ vec3 src=texture(screen,SCREEN_UV).rgb; float l=dot(src,vec3(.299,.587,.114)); COLOR=vec4(vec3(.09,1.,.16)*min(1.,.12+l*2.8),1.); }"
	var night_material := ShaderMaterial.new()
	night_material.shader = night_shader
	night_filter.material = night_material
	overlay.add_child(night_filter)
	night_filter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	night_filter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	night_filter.hide()
	overlay.add_child(flash_overlay)
	flash_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	flash_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash_overlay.color = Color(1,1,1,0)
	overlay.add_child(banner)
	banner.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	banner.grow_horizontal = Control.GROW_DIRECTION_BOTH
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.position.y = 13
	banner.add_theme_constant_override("outline_size", 4)
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.catalog = catalog
	add_child(menu)
	if stage.to_int() >= 6:
		menu.enable_music()
	menu.start_requested.connect(start_match)
	menu.buy_requested.connect(_menu_buy)
	menu.resume_requested.connect(menu.close)
	menu.lobby_requested.connect(return_lobby)
	return_lobby()

func _read_arena() -> void:
	spawns = {"T": [], "CT": []}
	sites.clear()
	routes = load("res://scripts/map_routes.gd").new(map_asset("_routes.json"))
	for e in JSON.parse_string(FileAccess.get_file_as_string(map_asset("_entities.json"))):
		if e.classname == "ambient_generic" and e.get("message","") == "ambience/cricket.wav":
			var xyz := String(e.origin).split_floats(" ")
			var sound := AudioStreamPlayer3D.new()
			sound.stream = preload("res://assets/sounds/cricket.wav")
			sound.max_distance = 35
			sound.position = Vector3(xyz[0],xyz[2],-xyz[1])*GOLD_SRC_UNIT
			get_node("OriginalMap").add_child(sound)
			sound.add_to_group("arena_ambience")
			sound.finished.connect(func(): sound.play())
		if e.classname in ["info_player_start","info_player_deathmatch"]:
			var xyz := String(e.origin).split_floats(" ")
			var ang := String(e.get("angles","0 0 0")).split_floats(" ")
			var side := "CT" if e.classname == "info_player_start" else "T"
			spawns[side].append({"feet":Vector3(xyz[0],xyz[2],-xyz[1])*GOLD_SRC_UNIT, "yaw":deg_to_rad(ang[1])-PI/2})
		if e.classname == "func_bomb_target":
			var lo := Vector3(e.bounds_min[0],e.bounds_min[1],e.bounds_min[2])
			var hi := Vector3(e.bounds_max[0],e.bounds_max[1],e.bounds_max[2])
			sites.append(AABB(lo, hi-lo))

func _switch_arena(id: String) -> void:
	if id == map_id: return
	if is_instance_valid(foundry_weather): foundry_weather.stop()
	foundry_weather = null
	foundry_architecture = null
	for node_name in ["OriginalMap", "MapCollision"]:
		var part := get_node(node_name)
		remove_child(part)
		part.queue_free()
	map_id = id
	_load_map()
	_first_spawn()
	_read_arena()

func _apply_stage() -> void:
	menu.stage = stage.to_int()
	var original_roles := "gsg9 urban sas choijiyoon natasha lciay leet arctic yuri yuri2 jennifer ritsuka gign chngirl01 guerilla jpngirl01".split(" ")
	var phase_three := ["gsg9","choijiyoon","leet","yuri2"]
	var later := ["gign","chngirl01","guerilla","jpngirl01"]
	for id in catalog.roles.keys():
		if (menu.stage < 6 and id not in original_roles) or (stage == "3" and not id in phase_three) or (stage in ["4","5a"] and id in later):
			catalog.roles.erase(id)
	if menu.stage >= 7: catalog.weapons.knife.buyable = true
	for id in catalog.weapons.keys():
		if catalog.weapons[id].get("first_stage", 1) > menu.stage: catalog.weapons.erase(id)
	if stage == "3":
		for id in catalog.weapons.keys():
			if id not in ["usp","glock18","m4a1","ak47","knife"]: catalog.weapons.erase(id)
	if stage in ["3","4"]:
		menu.modes = ["duel"]
		menu.mode = "duel"
	elif stage in ["5a","5b"]:
		menu.modes = ["duel","objective"]

func return_lobby() -> void:
	if is_instance_valid(foundry_weather): foundry_weather.stop()
	if is_instance_valid(foundry_architecture): foundry_architecture.urban.traffic.set_running(false)
	for sound in get_tree().get_nodes_in_group("arena_ambience"): sound.stop()
	clear_round_objects()
	for body in state_by_body:
		if body != player:
			remove_child(body)
			body.queue_free()
	state_by_body.clear()
	local = null
	phase = "lobby"
	_set_camera_mode(false)
	var first: Dictionary = spawns.CT[0]
	player.position = first.feet
	player.rotation.y = first.yaw
	camera.rotation.x = 0
	player.velocity = Vector3.ZERO
	if is_instance_valid(role_character): role_character.hide()
	for control in [sight,sight_back,sight_right,sight_top,sight_bottom,weapon_icon]: control.hide()
	menu.lobby()
	hud.hide()
	banner.hide()
	crosshair.hide()
	weapon_overlay.hide()
	_set_alive_collision(player, true)

func clear_round_objects() -> void:
	bio.reset()
	weapon_audio.stop()
	for sound in get_tree().get_nodes_in_group("match_one_shots"):
		if is_ancestor_of(sound):
			sound.stop()
			sound.queue_free()
	for mark in impacts:
		if is_instance_valid(mark): mark.queue_free()
	impacts.clear()
	night_enabled = false
	night_filter.hide()
	if is_instance_valid(shield_visual): shield_visual.hide()
	prior_device_weapon = ""
	beep_at = 0.0
	for fx in effects:
		if is_instance_valid(fx.node): fx.node.queue_free()
	effects.clear()
	flash_overlay.color.a = 0
	for drop in drops:
		drop.node.queue_free()
	drops.clear()
	if is_instance_valid(device):
		device.queue_free()
	device = null
	carrier = null
	interacting = null
	progress = 0.0
	revive_queue.clear()
	device_status = ""
	bio_started = false
	notice = ""
	notice_time = 0

func start_match(selected_mode: String, id: String) -> void:
	if phase != "lobby" or not selected_mode in menu.modes or not catalog.roles.has(id):
		return
	_switch_arena(menu.arena if stage.to_int() >= 8 else "cf_dust")
	if is_instance_valid(foundry_weather): foundry_weather.start_random()
	if is_instance_valid(foundry_architecture): foundry_architecture.urban.traffic.set_running(true)
	if map_id == "cf_dust" and menu.stage >= 11:
		preload("res://scripts/dust_detail.gd").apply(get_node("OriginalMap"), menu.detailed_hands)
	for sound in get_tree().get_nodes_in_group("arena_ambience"): sound.play()
	mode = selected_mode
	if menu.music: menu.music.stop()
	local = Fighter.new(catalog,id)
	state_by_body[player] = local
	var own := local.team
	var other := "T" if own == "CT" else "CT"
	var members := [other] if mode == "duel" else [own, other, other]
	if mode == "objective" and stage.to_int() >= 7:
		members.clear()
		for i in menu.team_size:
			if i > 0: members.append(own)
			members.append(other)
	if mode == "infection" and stage.to_int() >= 8:
		members.clear()
		for i in menu.infection_players - 1:
			members.append(other if i % 2 == 0 else own)
	var used := [id]
	for side in members:
		var options: Array = catalog.roles.keys().filter(func(key): return catalog.roles[key].team == side and not key in used)
		var bot_role: String = options[rng.randi_range(0,options.size()-1)]
		used.append(bot_role)
		var bot = load("res://scripts/bot.gd").new()
		add_child(bot)
		state_by_body[bot] = Fighter.new(catalog,bot_role)
		bot.setup(routes, _role_mesh(state_by_body[bot]), "", rng.randi())
		bot.use_view_cone = stage.to_int() >= 10
		bot.ladder_volumes = ladders
	score = {"CT":0, "T":0, "human":0, "infected":0}
	round_number = 0
	menu.close()
	hud.show()
	banner.show()
	start_round()

func start_round() -> void:
	if is_instance_valid(foundry_architecture): foundry_architecture.reset_doors()
	for brush in map_brushes: brush.reset_brush()
	clear_round_objects()
	round_number += 1
	phase = "freeze"
	if bio.enabled() and not bio.custom_mode(): bio.announce(bio.data.preparation)
	time_left = ROUND_SECONDS
	elapsed = -FREEZE_SECONDS
	winner = ""
	reason = ""
	var used := {"CT":0,"T":0}
	for body in state_by_body:
		var f: Fighter = state_by_body[body]
		var keep := round_number > 1 and f.hp > 0 and mode != "infection"
		f.spawn(keep)
		if mode == "infection":
			f.faction = "human"
			f.hp = 1000
			f.armor = 500
			f.cash = 16000
			if not f.slots.has("primary"):
				f.give("m4a1" if f.team == "CT" else "ak47")
				f.reserve[f.ammo_type(f.active)] = int(f.definition().reserve)
		var spawn_team: String = f.team
		var spawn: Dictionary = spawns[spawn_team][(used[spawn_team]+(round_number-1)*3)%spawns[spawn_team].size()]
		used[spawn_team] += 1
		body.position = spawn.feet
		body.set_meta("step_distance",0.0)
		body.set_meta("step_index",0)
		body.rotation.y = spawn.yaw
		body.velocity = Vector3.ZERO
		_set_alive_collision(body,true)
		if body != player:
			body.stop()
			body.set_meta("patrol_waypoint",0)
			_bot_buy(body)
			_bot_visual(body)
		elif body == player:
			role = local.role_id
			camera.rotation.x = 0
			recoil_angle = 0
			applied_recoil = 0
			_set_camera_mode(false)
			_load_role_character()
			_refresh_weapon()
	if mode == "objective":
		var ts: Array = state_by_body.keys().filter(func(body): return state_by_body[body].team == "T")
		_give_device(ts[(round_number-1)%ts.size()])
	_update_hud()

func _bot_buy(body: CharacterBody3D) -> void:
	var f: Fighter = state_by_body[body]
	if f.slots.has("primary"):
		return
	for id in (["m4a1","mp5navy"] if f.team == "CT" else ["ak47","mp5navy"]):
		if catalog.weapons.has(id) and f.purchase_error(id, true) == "":
			f.cash -= int(catalog.weapons[id].price)
			f.give(id)
			var box := f.ammo_box()
			var count := mini(3,floori(float(f.cash)/int(box[1])))
			f.cash -= int(box[1])*count
			f.reserve[f.ammo_type(id)] = mini(int(f.definition().reserve),f.spare()+int(box[0])*count)
			return

func _bot_visual(body: CharacterBody3D) -> void:
	var f: Fighter = state_by_body[body]
	body.animations = _body_animations(f)
	body.movement_speed = float(catalog.infected.speed if f.infected else f.definition().get("speed_units",250))*GOLD_SRC_UNIT
	if bio.enabled():
		body.gravity_factor = bio.gravity(f)
		if f.infected: body.movement_speed = bio.speed(f)*GOLD_SRC_UNIT
	else: body.gravity_factor = 1
	body.set_visuals(_role_mesh(f), "" if f.infected and f.definition().slot != "grenade" else f.definition().held)

func _appearance(f: Fighter) -> Dictionary:
	if bio.enabled(): return bio.entry(f)
	return catalog.infected if f.infected else catalog.roles[f.role_id]

func _role_mesh(f: Fighter) -> String:
	var original: String = _appearance(f).model
	if menu.stage >= 11 and menu.detailed_hands and original == "res://assets/catalog/players/%s.glb" % f.role_id and f.role_id in ["lciay","jennifer","gsg9"]:
		if f.role_id == "lciay": return preload("res://scripts/lciay_lod.gd").NEAR
		return "res://assets/hd/%s_hands.glb" % f.role_id
	return original

func _body_animations(f: Fighter) -> Dictionary:
	var entry := _appearance(f)
	var w := f.definition()
	var key := str(w.base)
	if key == "m4a1" and _role_mesh(f) != entry.model: key = "carbine"
	if w.slot == "secondary": key = "dualpistols" if key == "elite" else "onehanded"
	elif w.category == "shotgun": key = "shotgun"
	elif w.category == "smg": key = "mp5"
	elif w.slot == "melee": key = "knife"
	elif w.slot == "grenade": key = "grenade"
	if key == "dualpistols" and f.role_id == "jennifer" and _role_mesh(f) != entry.model:
		var dual: Dictionary = entry.animations.duplicate()
		dual.merge(catalog.roles.lciay.weapon_animations.dualpistols, true)
		return dual
	var anims: Dictionary = entry.animations.duplicate()
	anims.merge(entry.get("weapon_animations",{}).get(key,{}),true)
	return anims

func _set_alive_collision(body: CharacterBody3D, alive: bool) -> void:
	body.collision_layer = 2 if alive else 0
	body.collision_mask = 3 if alive else 0
	body.visible = alive

func _character_path() -> String:
	if local == null:
		return super._character_path()
	return _role_mesh(local)

func _paired_shield() -> bool:
	return local != null and local.shield and not local.infected and local.active in ["usp","glock18","p228","deagle","fiveseven"]

func _current_model_path() -> String:
	if local != null and menu.stage >= 11 and menu.detailed_hands and not local.infected and local.active == "m4a1":
		return "res://assets/hd/view/m4a1_%d.glb" % int(_appearance(local).hand)
	return _studio_model_path()

func _studio_model_path() -> String:
	if local == null:
		return super._current_model_path()
	if local.infected:
		return bio.hands(local).view if bio.enabled() else catalog.infected.view
	if _paired_shield(): return "res://assets/equipment/v_shield_%s.glb" % local.active
	return local.definition().view[str(int(_appearance(local).hand))]

func _idle_clip() -> String:
	if local == null:
		return super._idle_clip()
	if local.spun_up and local.definition().special == "spin": return str(_clips().get("change","idle"))
	return str(_clips().get("silenced_idle" if local.suppressed else "idle","idle"))

func _clips() -> Dictionary:
	if _paired_shield(): return {"idle":"shield_idle" if local.shield_up else "idle1","shoot":"shoot1","draw":"draw","reload":"reload"}
	if bio.enabled() and local.infected: return bio.hands(local).view_animations
	return catalog.infected.get("view_animations",local.definition().animations) if local.infected else local.definition().animations

func _refresh_weapon() -> void:
	weapon = local.active
	_equip_current_weapon(str(_clips().get("draw",_idle_clip())))
	_attach_studio_events()
	if is_instance_valid(held):
		held.hide()
		held.queue_free()
	held = load("res://scripts/held_model.gd").new()
	role_character.add_child(held)
	var held_path: String = "" if local.infected else local.definition().held
	if _paired_shield(): held_path = "res://assets/equipment/p_shield_%s.glb" % local.active
	held.equip(role_character,held_path)
	for geometry in held.find_children("*","GeometryInstance3D",true,false):
		geometry.layers = 2
	camera.fov = 90.0
	var w := local.definition()
	sight.texture = load(w.scope_texture) if w.get("scope_texture","") != "" else null
	weapon_icon.texture = load(w.hud) if w.get("hud","") != "" else null
	body_action_time = 0.0
	_sync_ammo()

func _attach_studio_events() -> void:
	if local.infected or viewmodel_animation == null: return
	var clips: Dictionary = local.definition().events
	var root := viewmodel_animation.get_node(viewmodel_animation.root_node)
	if root.get_node_or_null("StudioAudio") == null:
		var audio := AudioStreamPlayer.new()
		audio.name = "StudioAudio"
		root.add_child(audio)
	for key in clips:
		if not viewmodel_animation.has_animation(key): continue
		var anim := viewmodel_animation.get_animation(key)
		if anim.find_track(^"StudioAudio",Animation.TYPE_AUDIO) >= 0: continue
		var track := anim.add_track(Animation.TYPE_AUDIO)
		anim.track_set_path(track,^"StudioAudio")
		for event in clips[key]:
			if event.sound != "":
				anim.audio_track_insert_key(track,event.time,load(event.sound))

func _sync_ammo() -> void:
	ammo = local.clips[local.active]
	reserve_ammo = local.spare()
	reloading = local.reloading

func _gravity() -> float:
	if local and mode == "infection":
		if bio.enabled(): return GRAVITY*bio.gravity(local)
		return GRAVITY * (0.7 if local.infected else 0.93)
	return GRAVITY

func _movement_speed() -> float:
	if local == null:
		return super._movement_speed()
	if local.frozen_time > 0: return 0
	if bio.enabled() and local.custom_id != "": return bio.speed(local)*GOLD_SRC_UNIT
	if bio.enabled() and local.trapped > 0: return 0
	var slowdown := float(catalog.weapons.grenade_fire.slowdown) if local.burn_time > 0 else 1.0
	if local.infected: return (bio.speed(local) if bio.enabled() else float(catalog.infected.speed))*GOLD_SRC_UNIT*slowdown
	return float(local.definition().get("speed_units", 250 if weapon == "knife" else 230)) * GOLD_SRC_UNIT*slowdown

func _update_role_animation(moving: bool) -> void:
	if local == null:
		super._update_role_animation(moving)
		return
	if not role_animation or body_action_time > 0: return
	var anims := _body_animations(local)
	var clip: String = anims.get("jump" if not player.is_on_floor() else ("run" if moving else "aim"),"idle1")
	if role_animation.current_animation != clip and role_animation.has_animation(clip):
		role_animation.play(clip)

func _body_action(kind: String) -> void:
	var clip: String = _body_animations(local).get(kind,"")
	if role_animation and role_animation.has_animation(clip):
		role_animation.stop()
		role_animation.play(clip)
		body_action_time = minf(role_animation.get_animation(clip).length,0.18 if kind == "shoot" else 1.0)

func _in_buy_zone(body: CharacterBody3D) -> bool:
	var side: String = state_by_body[body].team
	var zones: Array = buy_zones["gsg9" if side == "CT" else "anna"]
	if zones.is_empty():
		for spawn: Dictionary in spawns[side]:
			if body.position.distance_to(spawn.feet) <= 200 * GOLD_SRC_UNIT: return true
	for area: AABB in zones:
		if area.has_point(body.position + Vector3.UP * 0.9):
			return true
	return false

func _can_buy(body: CharacterBody3D) -> bool:
	return phase in ["freeze","active"] and elapsed <= BUY_SECONDS and _in_buy_zone(body) and (mode != "infection" or not bio_started or (bio.enabled() and state_by_body[body].infected))

func _menu_buy(id: String) -> void:
	var text := purchase(id)
	menu.shop(local, _can_buy(player), text)
	_update_hud()

func purchase(id: String) -> String:
	var allowed := _can_buy(player)
	if id in ["@helmet","@night","@shield"] and stage.to_int() >= 7:
		if not allowed or local.hp <= 0 or local.infected: return "当前无法购买"
		var cost := int({"@helmet":1000, "@night":1250, "@shield":2200}[id])
		if local.cash < cost: return "资金不足"
		match id:
			"@helmet":
				if local.helmet and local.armor >= 100: return "已装备"
				local.helmet = true
				local.armor = 100
			"@night":
				if local.night_vision: return "已装备"
				local.night_vision = true
			"@shield":
				if local.team != "CT" or local.shield: return "当前无法购买"
				local.shield = true
				_refresh_weapon()
		local.cash -= cost
		return "按 N 切换夜视" if id == "@night" else ("持副武器时右键举盾" if id == "@shield" else "购买成功")
	if id in ["@gas","@launcher"]:
		var gun := local.active
		if not allowed or local.hp <= 0 or local.infected or gun=="m79" or not local.definition().has("launcher"): return "当前无法购买"
		if id=="@gas" and gun!="m4a1_m203": return "当前无法购买"
		var pool := gun+".gas" if id=="@gas" else gun
		var price := 500 if id=="@gas" else 300
		if local.cash < price: return "资金不足"
		if local.launcher_rounds.get(pool,0) >= int(local.definition().launcher.nade): return "备弹已满"
		local.cash -= price
		local.launcher_rounds[pool] = int(local.launcher_rounds.get(pool,0))+1
		return "购买成功"
	if id in ["@armor","@ammo","@kit"]:
		if not allowed or local.hp <= 0 or local.infected:
			return "当前无法购买"
		var price := 650 if id == "@armor" else (200 if id == "@kit" else int(local.ammo_box()[1]))
		if local.cash < price:
			return "资金不足"
		if id == "@kit":
			if local.team != "CT" or mode != "objective" or local.kit: return "当前无法购买"
			local.kit = true
		elif id == "@armor":
			if local.armor >= 100: return "护甲已满"
			local.armor = 100
		else:
			if local.spare() >= int(local.definition().reserve): return "备弹已满"
			local.reserve[local.ammo_type(weapon)] = mini(int(local.definition().reserve), local.spare()+int(local.ammo_box()[0]))
		local.cash -= price
		return "购买成功"
	if not catalog.weapons.has(id) or catalog.weapons[id].slot == "objective":
		return "无法购买"
	var error := local.purchase_error(id, allowed)
	if error != "":
		return error
	var item: Dictionary = catalog.weapons[id]
	var keep_primary: bool = local.definition().slot == "primary" and item.slot == "secondary"
	if local.slots.has(item.slot):
		_drop_item(player,local.slots[item.slot])
	local.cash -= int(item.price)
	if keep_primary:
		local.store_item(id)
	else:
		local.give(id)
		_refresh_weapon()
	return "已购买 " + str(item.name)

func _drop_item(body: CharacterBody3D, id: String) -> void:
	if id == "knife":
		return
	var f: Fighter = state_by_body[body]
	var item: Dictionary = catalog.weapons[id]
	var p := body.position - body.global_basis.z * 0.55 + Vector3.UP*0.1
	if item.droppable:
		var node := _world_item(item.world,p)
		drops.append({"node":node,"id":id,"clip":int(f.clips[id]),"gas":f.launcher_rounds.get(id+".gas",0),"launcher_rounds":f.launcher_rounds.get(id,0)})
	f.slots.erase(item.slot)
	f.clips.erase(id)
	f.launcher_rounds.erase(id)
	f.launcher_rounds.erase(id+".gas")
	if item.slot == "melee": f.give("knife")
	if f.active == id:
		f.equip(f.slots.get("primary", f.slots.get("secondary", "knife")))

func _world_item(path: String, p: Vector3) -> Node3D:
	var obj := Node3D.new()
	add_child(obj)
	obj.global_position = p
	if path != "" and ResourceLoader.exists(path):
		obj.add_child(load(path).instantiate())
	return obj

func _pickup(body: CharacterBody3D) -> bool:
	var f: Fighter = state_by_body[body]
	if f.hp <= 0 or f.infected:
		return false
	for i in drops.size():
		var drop := drops[i]
		if body.position.distance_to(drop.node.position) > 1.7:
			continue
		var slot: String = catalog.weapons[drop.id].slot
		drops.remove_at(i)
		if f.slots.has(slot):
			_drop_item(body,f.slots[slot])
		f.give(drop.id,drop.clip)
		if drop.id=="m4a1_m203": f.launcher_rounds["m4a1_m203.gas"] = drop.get("gas",0)
		if f.definition().has("launcher") and drop.id != "m79": f.launcher_rounds[drop.id] = drop.get("launcher_rounds",0)
		drop.node.queue_free()
		if body == player: _refresh_weapon()
		else: _bot_visual(body)
		return true
	return false

func _unhandled_input(event: InputEvent) -> void:
	if phase in ["lobby","results"]:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			if menu.visible: menu.close()
			else: menu.pause_menu()
			return
		if event.keycode == KEY_B and local.hp > 0 and phase in ["active","freeze"]:
			if menu.visible and menu.screen == "shop": menu.close()
			elif not menu.visible: menu.shop(local,_can_buy(player))
			return
	if menu.visible or local.hp <= 0:
		return
	if event is InputEventMouseMotion:
		super._unhandled_input(event)
	if event is InputEventKey and event.pressed and not event.echo:
		var slots := {KEY_1:"primary", KEY_2:"secondary", KEY_3:"melee", KEY_4:"grenade", KEY_5:"objective"}
		if slots.has(event.keycode) and local.slots.get(slots[event.keycode],"") not in ["",local.active]:
			local.equip(local.slots[slots[event.keycode]])
			_refresh_weapon()
		elif event.keycode == KEY_G and phase in ["active","freeze"] and not local.infected:
			if mode == "objective" and carrier == player and weapon == "c4":
				_drop_device(player)
			elif weapon != "knife" and local.definition().droppable:
				_drop_item(player,weapon)
				_refresh_weapon()
		elif event.keycode in [KEY_F,KEY_G] and bio.enabled() and local.infected:
			bio.use_skill(player)
		elif event.keycode == KEY_E:
			if not is_instance_valid(foundry_architecture) or not foundry_architecture.use_door(camera):
				_pickup(player)
		elif event.keycode == KEY_N and local.night_vision and not local.infected:
			night_enabled = not night_enabled
		elif event.keycode == KEY_V:
			_set_camera_mode(not third_person_mode)
	if event is InputEventMouseButton and event.pressed and phase == "active":
		if event.button_index == MOUSE_BUTTON_RIGHT:
			_secondary()
		elif event.button_index == MOUSE_BUTTON_MIDDLE and local.definition().special in ["launcher","dual_mode"] and not local.reloading and not local.switching:
			if local.active=="m4a1_m203" and local.alternate: local.gas_selected = not local.gas_selected
			else: _cycle_optic()

func _optic_levels() -> Array:
	var item := local.definition()
	if item.special == "launcher":
		if local.alternate: return []
		if int(item.launcher.get("zoom",0)) and item.zoom.is_empty(): return [55]
	if local.alternate and local.active == "xm8": return [40]
	return item.zoom

func _cycle_optic() -> void:
	var levels := _optic_levels()
	if levels.is_empty(): return
	local.zoom_level = (local.zoom_level+1)%(levels.size()+1)
	camera.fov = 90.0 if local.zoom_level == 0 else float(levels[local.zoom_level-1])

func _secondary() -> void:
	var def := local.definition()
	if local.shield and not local.infected and def.slot == "secondary":
		local.shield_up = not local.shield_up
		if _paired_shield(): _play_viewmodel_animation("shield_up" if local.shield_up else "shield_down")
		return
	if local.reloading or local.action_time > 0.001: return
	if def.special == "spin":
		local.spun_up = not local.spun_up
		if local.spun_up:
			var clip := str(_clips().get("spin",""))
			_play_viewmodel_animation(clip)
			local.action_time = float(def.animation_times.get(clip,0.45))
		return
	if def.special in ["dual_mode","launcher"] and local.active != "m79":
		var change := str(_clips().get("change",""))
		_play_viewmodel_animation(change)
		local.switching = true
		local.action_time = float(def.get("launcher",{}).get("time_c",def.animation_times.get(change,1)))
		return
	if not _optic_levels().is_empty():
		_cycle_optic()
	elif def.special == "burst":
		local.burst = not local.burst
		say("三连发" if local.burst else "标准射击")
	elif def.special == "silencer":
		local.suppressed = not local.suppressed
		say("已安装消音器" if local.suppressed else "已卸下消音器")
		var anim := str(_clips().get("secondary" if local.suppressed else "unsilence",""))
		if viewmodel_animation and viewmodel_animation.has_animation(anim):
			_play_viewmodel_animation(anim)
			local.action_time = viewmodel_animation.get_animation(anim).length
	elif def.slot == "melee" or weapon == "ak47knife":
		_shoot(player, -camera.global_basis.z, true)

func _physics_process(delta: float) -> void:
	if phase in ["lobby","results"] or local == null:
		return
	if menu.visible and menu.screen == "pause":
		return
	body_action_time = maxf(0,body_action_time-delta)
	var alternate_before := local.alternate
	var shell_count: int = local.clips[local.active]
	for f: Fighter in state_by_body.values():
		f.tick(delta)
	if phase == "active":
		for body in state_by_body:
			var fighter: Fighter = state_by_body[body]
			if fighter.burn_time <= 0 or fighter.hp <= 0: continue
			fighter.burn_time -= delta
			fighter.burn_tick -= delta
			if fighter.burn_tick <= 0 and state_by_body.has(fighter.burn_source):
				fighter.burn_tick += 0.2
				_damage(fighter.burn_source,body,int(catalog.weapons.grenade_fire.tick_damage),false)
	if alternate_before != local.alternate: _refresh_weapon()
	if local.definition().special == "shell_reload" and shell_count < local.clips[local.active]:
		_play_viewmodel_animation(_clips().get("reload" if local.reloading else "reload_end","reload"))
	_tick_effects(delta)
	if local.hp > 0:
		if phase == "active" and not menu.visible:
			_update_movement(delta)
			_update_view_bob(delta)
			var semi: bool = not bool(local.definition().automatic) and local.definition().slot != "melee"
			if Input.is_action_just_pressed("fire") and local.burst:
				local.burst_left = 3
			var trigger := Input.is_action_just_pressed("fire") if semi or local.burst else Input.is_action_pressed("fire")
			if weapon == "m4a1":
				trigger = local.m4_trigger(Input.is_action_pressed("fire"))
			if trigger or local.burst_left > 0:
				if _shoot(player,-camera.global_basis.z): local.burst_left = maxi(0,local.burst_left-1)
			if not local.shield_up and Input.is_action_pressed("reload") and local.start_reload():
				camera.fov = 90
				_body_action("reload")
				var action := "silenced_reload" if local.suppressed else ("reload_start" if local.definition().special == "shell_reload" else "reload")
				_play_viewmodel_animation(_clips().get(action,"reload"))
		else:
			player.velocity = Vector3(0,player.velocity.y-GRAVITY*delta,0)
			player.move_and_slide()
			_update_role_animation(false)
		weapon_camera.global_transform = camera.global_transform
		if third_person_mode: _position_inspection_camera()
	else:
		_spectate()
	flash_time = maxf(0, flash_time-delta)
	if is_instance_valid(muzzle_flash): muzzle_flash.visible = flash_time > 0
	notice_time = maxf(0,notice_time-delta)
	if phase == "finished":
		elapsed += delta
		if elapsed >= 4:
			if stage.to_int() >= 7 and round_number >= menu.round_limit:
				phase = "results"
				var sides := ["human","infected"] if mode == "infection" else ["CT","T"]
				var names := ["人类","感染者"] if mode == "infection" else ["CT","T"]
				menu.results(names, int(score[sides[0]]), int(score[sides[1]]))
			else:
				start_round()
	elif phase == "freeze":
		for body in state_by_body:
			if body != player:
				body.velocity = Vector3(0,body.velocity.y-GRAVITY*delta,0)
				body.move_and_slide()
		elapsed += delta
		if elapsed >= 0:
			phase = "active"
			elapsed = 0
	else:
		elapsed += delta
		time_left = maxf(0,time_left-delta)
		_tick_bots(delta)
		if stage.to_int() >= 6: _tick_footsteps(delta)
		if phase == "active":
			_tick_rules(delta)
	_sync_ammo()
	_update_hud()

func _flash_sprite(parent: Node3D, point: Vector3, layer: int, style: int, scale_per_pixel: float) -> Sprite3D:
	var sprite := Sprite3D.new()
	sprite.top_level = true
	sprite.layers = layer
	sprite.texture = load("res://assets/effects/studio_flash%d.png" % clampi(style,1,4))
	sprite.pixel_size = scale_per_pixel
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.double_sided = true
	sprite.no_depth_test = false
	parent.add_child(sprite)
	sprite.global_position = point
	var timer := sprite.create_tween()
	timer.tween_interval(0.045)
	timer.tween_callback(sprite.queue_free)
	return sprite

func _view_flash(animation_name: String) -> void:
	var data: Dictionary = muzzle_models.get(_studio_model_path(), {})
	if data.is_empty(): return
	var events: Array = data.events.get(animation_name, [])
	if events.is_empty(): return
	var skeletons := viewmodel.find_children("*","Skeleton3D",true,false)
	if skeletons.is_empty(): return
	var skeleton := skeletons[0] as Skeleton3D
	for event: Array in events:
		var point: Array = data.attachments[int(event[0])]
		var bone := skeleton.find_bone(point[0])
		if bone < 0: continue
		var attachment := BoneAttachment3D.new()
		skeleton.add_child(attachment)
		attachment.bone_idx = bone
		var option := int(event[1])
		var delay := float(event[3]) if event.size()>3 else 0.0
		var sequence := attachment.create_tween()
		sequence.tween_interval(delay)
		sequence.tween_callback(func():
			var flash := _flash_sprite(attachment,Vector3.ZERO,4,1+option % 10,0.0033*maxf(1.0,floorf(option/10.0)))
			flash.top_level=false
			flash.position=Vector3(point[1],point[2],point[3])
			flash.rotation_degrees.z=24 if option%10==2 else 0
		)
		sequence.tween_interval(0.065)
		sequence.tween_callback(attachment.queue_free)

func _shoot(body: CharacterBody3D, direction: Vector3, secondary := false) -> bool:
	var f: Fighter = state_by_body[body]
	if f.shield_up or f.active == "c4" or interacting == body: return false
	if f.definition().special == "spin" and not f.spun_up:
		if f.action_time <= 0.001:
			f.spun_up = true
			var spin := str(f.definition().animations.get("spin",""))
			f.action_time = float(f.definition().animation_times.get(spin,0.45))
			if body == player: _play_viewmodel_animation(spin)
		return false
	if not f.attack(secondary):
		return false
	var w := f.definition()
	if body != player: body.action("shoot")
	var melee: bool = w.slot == "melee" or secondary or f.infected
	var origin: Vector3 = camera.global_position if body == player else body.position+Vector3.UP*1.35
	var launching: bool = w.special == "launcher" and (f.alternate or f.active == "m79")
	if body == player:
		_body_action("shoot")
		var anim: String = _clips().get("secondary" if secondary else "shoot", "")
		if f.active == "knife" and not f.infected:
			anim = "stab" if secondary else "midslash%d" % (slash_index+1)
			slash_index = 1-slash_index
		if launching: anim = str(_clips().get("launcher",anim))
		elif not secondary and _clips().has("shoot_alt") and (w.base == "elite" or f.active == "dmp7a1") and int(f.clips[f.active]) % 2 == 1:
			anim = str(_clips().shoot_alt)
		if f.suppressed: anim = str(_clips().get("silenced_shoot",anim))
		_play_viewmodel_animation(anim)
		if not melee:
			recoil_angle = minf(recoil_angle+0.65*float(w.get("nst",{}).get("recoil",1.0)),8)
			if w.slot in ["primary","secondary"]:
				_view_flash(anim)
			if f.zoom_level and f.active in ["awp","scout","m24"]:
				f.zoom_level = 0
				camera.fov = 90
	elif not melee and w.slot in ["primary","secondary"] and not f.suppressed:
		var flash := _flash_sprite(body,origin + direction * 0.68,1,3,0.0038)
		if is_instance_valid(body.held): body.held.attach_flash(flash,direction)
	var snd: Variant = w.sounds.get("secondary" if secondary else ("silenced_shoot" if f.suppressed else "shoot"),w.sounds.get("shoot",""))
	if f.infected:
		snd = catalog.infected.get("sounds",{}).get("shoot",snd)
	if launching:
		_play_sound(body,w.sounds.launch)
		_projectile(body,origin,direction,w)
		return true
	if w.slot != "grenade": _play_sound(body,snd)
	if w.slot == "grenade":
		_throw_grenade(body,direction)
		return true
	var pellets := int(w.pellets)
	for i in pellets:
		var aim := direction.normalized()
		if pellets > 1 or (body != player and not melee):
			var spread := 0.042 if pellets > 1 else 0.016
			aim = (aim+Vector3(rng.randf_range(-spread,spread),rng.randf_range(-spread,spread),rng.randf_range(-spread,spread))).normalized()
		var reach := (float(w.nst.k_radius)*GOLD_SRC_UNIT if secondary and w.special == "bayonet" else 1.85) if melee else 160.0
		var q := PhysicsRayQueryParameters3D.create(origin,origin+aim*reach)
		q.exclude = [body.get_rid()]
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty():
			continue
		if state_by_body.has(hit.collider):
			var victim: Fighter = state_by_body[hit.collider]
			if f.faction != victim.faction and victim.hp > 0:
				if f.infected:
					if bio.enabled() and (f.custom_id == "nemesis" or victim.custom_id == "survivor"):
						_damage(body,hit.collider,250 if f.custom_id == "nemesis" else int(w.damage),false)
					else:
						_infect(hit.collider,false,body)
						if f.custom_id != "": f.hp += 300 if f.custom_id == "leech" else 100
				else:
					var headshot: bool = hit.position.y - hit.collider.position.y >= 1.46
					var damage := (int(w.nst.k_damage) if secondary and w.special == "bayonet" else roundi(float(w.damage) * (1.8 if secondary and melee else 1.0))) * (3 if headshot and not melee else 1)
					var blocked: bool = not melee and state_by_body[hit.collider].shield_up and direction.dot(-hit.collider.global_basis.z) < -0.35
					if not blocked:
						if bio.enabled() and victim.infected and not melee: bio.knockback(hit.collider,aim,w)
						_damage(body,hit.collider, maxi(1,damage),headshot)
						if melee: _play_sound(body,w.sounds.get("stab" if secondary and w.slot == "melee" else "hit",""))
				if body == player: _crosshair_feedback()
		else:
			if hit.collider.has_method("damage"): hit.collider.damage(w.damage)
			if melee and not f.infected: _play_sound(body,w.sounds.get("wall",""))
			if body == player: _place_impact(hit)
	return true

func _projectile(body: CharacterBody3D, origin: Vector3, direction: Vector3, item: Dictionary) -> void:
	var aim := direction.normalized()
	var ray := PhysicsRayQueryParameters3D.create(origin,origin+aim*85)
	ray.exclude = [body.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	var end: Vector3 = ray.to if hit.is_empty() else hit.position-aim*0.08
	var model := _world_item(item.get("projectile",catalog.weapons.hegrenade.world),origin)
	var duration := maxf(0.05,origin.distance_to(end)/35.0)
	effects.append({"node":model,"kind":"flight","time":duration+0.15})
	var gas: bool = item.id=="m4a1_m203" and state_by_body[body].gas_selected
	var epoch := round_number
	var tween := model.create_tween()
	tween.tween_property(model,"position",end,duration)
	tween.tween_callback(func():
		if phase == "active" and round_number == epoch and state_by_body.has(body):
			_world_sound(end,item.sounds.explode)
			_effect_light(end,Color.ORANGE,5,0.15)
			if gas:
				_smoke(end)
				var cloud := effects.back() as Dictionary
				cloud.merge({"gas_owner":body,"pulse":0.0,"time":5.0},true)
			else:
				_blast(body,state_by_body[body],end,float(item.launcher.radius)*GOLD_SRC_UNIT,float(item.launcher.nade_dmg))
		model.queue_free())

func _tick_footsteps(delta: float) -> void:
	for body: CharacterBody3D in state_by_body:
		var f: Fighter = state_by_body[body]
		if f.hp <= 0 or f.infected or not body.is_on_floor(): continue
		var motion := body.get_real_velocity()
		var speed := Vector2(motion.x,motion.z).length()
		if speed < 1.0: continue
		var distance := float(body.get_meta("step_distance",0.0)) + delta*speed
		if distance >= 1.85:
			var index := int(body.get_meta("step_index",0))
			_world_sound(body.position+Vector3.UP*0.18,"res://assets/sounds/pl_step%d.wav" % (index+1),-12)
			body.set_meta("step_index",(index+1)%4)
			distance = fmod(distance,1.85)
		body.set_meta("step_distance",distance)

func _world_sound(point: Vector3, path: String, gain_db := 0.0) -> void:
	if path == "": return
	var sound := AudioStreamPlayer3D.new()
	sound.add_to_group("match_one_shots")
	add_child(sound)
	sound.position = point
	sound.volume_db = gain_db
	sound.stream = load(path)
	sound.finished.connect(sound.queue_free)
	sound.play()

func _play_sound(body: CharacterBody3D, path: Variant) -> void:
	if path is Array:
		if path.is_empty(): return
		path = path[rng.randi_range(0,path.size()-1)]
	if not path is String or path == "" or not ResourceLoader.exists(path):
		return
	var stream := load(path) as AudioStream
	if body == player:
		weapon_audio.stream = stream
		weapon_audio.play()
	else:
		var sound := AudioStreamPlayer3D.new()
		sound.add_to_group("match_one_shots")
		body.add_child(sound)
		sound.stream = stream
		sound.finished.connect(sound.queue_free)
		sound.play()

func _throw_grenade(body: CharacterBody3D, direction: Vector3) -> void:
	var f: Fighter = state_by_body[body]
	var id := f.active
	var obj := _world_item(f.definition().world,body.position+Vector3.UP*1.2)
	var q := PhysicsRayQueryParameters3D.create(obj.position,obj.position+direction*12)
	q.exclude = [body.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	var end: Vector3 = q.to if hit.is_empty() else hit.position-direction*0.12
	f.slots.erase("grenade")
	f.clips.erase(id)
	f.equip(f.slots.get("primary",f.slots.get("secondary","knife")))
	if body == player: _refresh_weapon()
	else: _bot_visual(body)
	effects.append({"node":obj,"kind":"flight","time":0.65})
	var epoch := round_number
	var tween := obj.create_tween()
	tween.tween_property(obj,"position",end,0.6)
	tween.tween_callback(func():
		if round_number == epoch and phase == "active" and state_by_body.has(body):
			_world_sound(end,str(catalog.weapons[id].sounds.get("explode","")))
			if id == "zombibomb" and bio.enabled():
				bio.bomb_explode(end)
			elif id == "smokegrenade":
				_smoke(end)
			elif id == "flashbang":
				for target in state_by_body:
					var d := end.distance_to(target.position+Vector3.UP)
					if d < 16:
						var sight := PhysicsRayQueryParameters3D.create(end,target.position+Vector3.UP)
						if get_world_3d().direct_space_state.intersect_ray(sight).get("collider") == target:
							state_by_body[target].blind = maxf(0.2,3.5*(1-d/16))
			elif id == "grenade_flare":
				_effect_light(end,Color.WHITE,float(catalog.weapons[id].light_size),float(catalog.weapons[id].duration))
			elif id == "grenade_fire":
				_effect_light(end,Color.ORANGE_RED,6,1)
				for target in state_by_body:
					var victim: Fighter = state_by_body[target]
					if victim.faction == f.faction or victim.hp <= 0 or target.position.distance_to(end) > 6: continue
					var sight := PhysicsRayQueryParameters3D.create(end,target.position+Vector3.UP)
					if get_world_3d().direct_space_state.intersect_ray(sight).get("collider") == target:
						victim.burn_source = body
						victim.burn_time = float(catalog.weapons[id].duration)
						victim.burn_tick = 0
			elif id in ["grenade_frost","grenade_infect"]:
				_effect_light(end, Color.AQUA if id == "grenade_frost" else Color.GREEN,6,0.65)
				for target in state_by_body:
					var victim: Fighter = state_by_body[target]
					if victim.hp <= 0 or victim.faction == f.faction or target.position.distance_to(end) > 6: continue
					if id == "grenade_frost": victim.frozen_time = float(catalog.weapons[id].duration)
					elif mode == "infection" and bio_started:
						if not victim.infected: _infect(target,false)
						else: _damage(body,target,80,false)
					else: _damage(body,target,80,false)
			else:
				_effect_light(end,Color.ORANGE_RED if id == "fgrenade" else Color.GOLD,4,0.2)
				_blast(body, f, end,6,float(catalog.weapons[id].damage)*0.75)
		obj.queue_free())

func _effect_light(point: Vector3, color: Color, radius: float, duration: float) -> void:
	var light := OmniLight3D.new()
	add_child(light)
	light.position = point+Vector3.UP*0.5
	light.light_color = color
	light.light_energy = 5
	light.omni_range = radius
	effects.append({"node":light,"kind":"light","time":duration})

func _blast(body: CharacterBody3D, f: Fighter, end: Vector3, radius := 6.0, damage := 75.0) -> void:
	for target in state_by_body:
		if target == body or state_by_body[target].faction == f.faction: continue
		var distance: float = target.position.distance_to(end)
		if distance < radius:
			var sight := PhysicsRayQueryParameters3D.create(end,target.position+Vector3.UP)
			if get_world_3d().direct_space_state.intersect_ray(sight).get("collider") == target:
				_damage(body,target,roundi(damage*(1-distance/radius)),false)

func _smoke(point: Vector3) -> void:
	var cloud := Node3D.new()
	add_child(cloud)
	cloud.position = point+Vector3.UP
	var frames: Array = catalog.weapons.smokegrenade.effect_frames
	for i in 14:
		var puff := Sprite3D.new()
		puff.texture = load(frames[i%frames.size()])
		puff.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		puff.modulate = Color(0.48,0.48,0.46,0.82)
		puff.pixel_size = 4.4/puff.texture.get_width()
		cloud.add_child(puff)
		puff.position = Vector3(rng.randf_range(-1.7,1.7),rng.randf_range(-0.4,1.4),rng.randf_range(-1.7,1.7))
	effects.append({"node":cloud,"kind":"smoke","time":12.0})

func _smoke_between(a: Vector3, b: Vector3) -> bool:
	if a.distance_squared_to(b) < 0.0001: return false
	for fx in effects:
		if fx.kind == "smoke" and is_instance_valid(fx.node):
			var nearest := Geometry3D.get_closest_point_to_segment(fx.node.position,a,b)
			if nearest.distance_squared_to(fx.node.position) < 9: return true
	return false

func _tick_effects(delta: float) -> void:
	night_filter.visible = night_enabled and local.night_vision and not local.infected and local.hp > 0
	if local.shield and not _paired_shield() and not is_instance_valid(shield_visual):
		shield_visual = load("res://assets/equipment/shield.glb").instantiate()
		weapon_camera.add_child(shield_visual)
		shield_visual.rotation_degrees = Vector3(90,0,0)
		shield_visual.scale = Vector3.ONE * 0.36
		for part: GeometryInstance3D in shield_visual.find_children("*","GeometryInstance3D",true,false):
			part.layers = 4
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if is_instance_valid(shield_visual):
		shield_visual.visible = local.shield and not _paired_shield() and not local.infected and local.hp > 0 and local.definition().slot == "secondary" and not third_person_mode
		shield_visual.position = Vector3(-0.08,-0.13,-0.42) if local.shield_up else Vector3(-0.36,-0.31,-0.38)
	flash_overlay.color.a = clampf(local.blind,0,1)
	for i in range(effects.size()-1,-1,-1):
		var fx := effects[i]
		if fx.has("gas_owner") and phase=="active" and state_by_body.has(fx.gas_owner):
			fx.pulse -= delta
			if fx.pulse <= 0:
				fx.pulse += 1.0
				_blast(fx.gas_owner,state_by_body[fx.gas_owner],fx.node.position,235*GOLD_SRC_UNIT,70)
		effects[i].time -= delta
		if effects[i].time <= 0 or not is_instance_valid(effects[i].node):
			if is_instance_valid(effects[i].node): effects[i].node.queue_free()
			effects.remove_at(i)

func _damage(attacker: CharacterBody3D, victim: CharacterBody3D, amount: int, headshot: bool) -> void:
	var f: Fighter = state_by_body[victim]
	if f.hp <= 0:
		return
	if not f.receive_damage(amount, headshot and stage.to_int() >= 7 and not f.helmet and not f.infected):
		if bio.enabled() and f.infected:
			bio.hurt(victim,amount)
			if f.custom_id == "": _play_sound(victim,bio.data.classes[f.zombie_class].sounds.hurt)
		if stage.to_int() >= 6 and not f.infected:
			if victim == player: _body_action("hurt")
			else: victim.action("hurt")
		return
	if bio.enabled() and f.infected and f.custom_id == "": _play_sound(victim,bio.data.classes[f.zombie_class].sounds.death)
	if carrier == victim: _drop_device(victim)
	if interacting == victim:
		interacting = null
		progress = 0
	if not f.infected and f.active != "knife":
		_drop_item(victim,f.active)
	_set_alive_collision(victim,false)
	if victim != player: victim.stop()
	else:
		menu.close()
		weapon_overlay.hide()
		third_person_camera.current = true
	if stage.to_int() >= 6 and not f.infected:
		victim.show()
		if victim == player:
			_body_action("death")
			if is_instance_valid(held): held.hide()
		else:
			victim.action("death")
			victim.held.equip(victim.model, "")
	if mode == "infection" and f.infected and not headshot and not bio.custom_mode():
		revive_queue[victim] = 5.0
	var killer: Fighter = state_by_body[attacker]
	killer.cash = mini(16000,killer.cash+300)
	say("%s 击败 %s" % [catalog.roles[killer.role_id].name,catalog.roles[f.role_id].name])

func _spectate() -> void:
	for body in state_by_body:
		var f: Fighter = state_by_body[body]
		if body != player and f.faction == local.faction and f.hp > 0:
			third_person_camera.current = true
			third_person_camera.global_transform = body.global_transform
			third_person_camera.global_position += Vector3.UP*1.55 + body.global_basis.z*0.2
			return

func _tick_bots(delta: float) -> void:
	for brush in map_brushes: brush.tick_door(delta,state_by_body)
	for body in state_by_body:
		if body == player: continue
		var f: Fighter = state_by_body[body]
		if f.hp <= 0 or f.frozen_time > 0: continue
		var target: CharacterBody3D
		var nearest := INF
		for other in state_by_body:
			var opponent: Fighter = state_by_body[other]
			if opponent.hp <= 0 or opponent.faction == f.faction: continue
			var distance: float = body.position.distance_squared_to(other.position)
			if bio.enabled() and opponent.zombie_class == "speed" and opponent.skill_time > 0 and distance > 4.0: continue
			if distance < nearest and f.blind <= 0 and not _smoke_between(body.position+Vector3.UP,other.position+Vector3.UP) and body.has_sight(other):
				target = other
				nearest = distance
		if bio.enabled():
			if f.infected and target: bio.use_skill(body,target)
			if not f.infected and f.definition().slot in ["primary","secondary"]:
				f.reserve[f.ammo_type(f.active)] = int(f.definition().reserve)
		if body == interacting or f.trapped > 0:
			body.velocity = Vector3(0,body.velocity.y-GRAVITY*delta,0)
			body.move_and_slide()
			continue
		var destination: Vector3 = _destination(body)
		# The four-role build repeats the same input route for damage/round regressions.
		if stage == "3":
			var points: Array = spawns[local.team]
			destination = points[0].feet
			if f.hp < 50: destination = points[1].feet
		var melee: bool = f.infected or f.definition().slot == "melee"
		if not melee and f.clips[f.active] == 0:
			if f.spare() > 0:
				if f.start_reload(): body.action("reload")
			elif not f.reloading:
				f.equip("knife")
				_bot_visual(body)
		var normal_speed: float = body.movement_speed
		if f.burn_time > 0: body.movement_speed *= float(catalog.weapons.grenade_fire.slowdown)
		var firing: bool = body.tick(delta,target,destination,melee)
		body.movement_speed = normal_speed
		if firing and is_instance_valid(target):
			var aim: Vector3 = (target.position+Vector3.UP-(body.position+Vector3.UP*1.35)).normalized()
			_shoot(body,aim)

func _destination(body: CharacterBody3D) -> Vector3:
	var f: Fighter = state_by_body[body]
	if bio.enabled() and not f.infected and not bio.supplies.is_empty(): return bio.nearest_box(body)
	if mode == "objective":
		if device_status == "planted":
			if f.team == "CT" and interacting != null and interacting != body:
				return Vector3.INF if body.position.distance_to(device_position) < 5 else device_position
			return device_position
		if f.team == "T" and device_status == "dropped": return device_position
		if carrier == body or f.team == "CT":
			return _site_center((round_number-1)%sites.size())
		if is_instance_valid(carrier):
			return Vector3.INF if body.position.distance_to(carrier.position) < 2.6 else carrier.position
	var other := "T" if f.team == "CT" else "CT"
	if mode == "infection" and bio_started:
		for rival in state_by_body:
			if state_by_body[rival].hp > 0 and state_by_body[rival].faction != f.faction:
				other = state_by_body[rival].team
				break
	# Search the opposing spawn first, then cross the two sites and own spawn.
	# Hidden enemies provide no coordinates to the route follower.
	var patrol: Array[Vector3] = [spawns[other][(round_number-1)%spawns[other].size()].feet]
	if not sites.is_empty(): patrol.append(_site_center(0))
	patrol.append(spawns[f.team][(round_number+1)%spawns[f.team].size()].feet)
	for index in range(1, sites.size()): patrol.append(_site_center(index))
	var step := int(body.get_meta("patrol_waypoint",0))
	var offset: Vector3 = patrol[step]-body.position
	if Vector2(offset.x,offset.z).length() < 1.4 and absf(offset.y) < 3.0:
		step = (step+1)%patrol.size()
		body.set_meta("patrol_waypoint",step)
	return patrol[step]

func _site_center(index: int) -> Vector3:
	var area := sites[index]
	var center := area.get_center()
	center.y = area.position.y+0.2
	return center

func _at_site(body: CharacterBody3D) -> bool:
	for site in sites:
		if site.has_point(body.position+Vector3.UP*0.9): return true
	return false

func _give_device(body: CharacterBody3D) -> void:
	carrier = body
	device_status = "carried"
	var f: Fighter = state_by_body[body]
	f.slots["objective"] = "c4"
	f.clips["c4"] = 1

func _put_away_device(body: CharacterBody3D, remove: bool) -> void:
	var f: Fighter = state_by_body[body]
	if f.active == "c4":
		var next_id: String = prior_device_weapon if prior_device_weapon in f.slots.values() and prior_device_weapon != "c4" else f.slots.get("primary",f.slots.get("secondary","knife"))
		f.equip(next_id)
		if body == player: _refresh_weapon()
		else: _bot_visual(body)
	if remove:
		f.slots.erase("objective")
		f.clips.erase("c4")
	prior_device_weapon = ""

func _drop_device(body: CharacterBody3D) -> void:
	_put_away_device(body,true)
	carrier = null
	interacting = null
	progress = 0
	device_status = "dropped"
	device_position = body.position+Vector3.UP*0.08
	_show_device()

func _show_device() -> void:
	if is_instance_valid(device): device.queue_free()
	device = _world_item(catalog.weapons.get("c4",{}).get("world",""),device_position)

func _tick_objective(delta: float) -> void:
	var candidate: CharacterBody3D
	for body in state_by_body:
		var f: Fighter = state_by_body[body]
		if f.hp <= 0: continue
		if device_status == "dropped" and f.team == "T" and body.position.distance_to(device_position) < 1.55:
			_give_device(body)
			device.queue_free()
			device = null
			break
		var pressing: bool = body != player or (not menu.visible and (Input.is_physical_key_pressed(KEY_E) or (f.active == "c4" and Input.is_action_pressed("fire"))))
		if not pressing: continue
		if (device_status == "carried" and carrier == body and _at_site(body)) or (device_status == "planted" and f.team == "CT" and body.position.distance_to(device_position) < 1.8):
			if not candidate or body == interacting: candidate = body
	if candidate != interacting:
		if interacting and device_status == "carried": _put_away_device(interacting,false)
		interacting = candidate
		if candidate and device_status == "carried":
			var f: Fighter = state_by_body[candidate]
			prior_device_weapon = f.active
			f.equip("c4")
			if candidate == player:
				_refresh_weapon()
				_play_viewmodel_animation(catalog.weapons.c4.animations.plant)
			else: _bot_visual(candidate)
			_play_sound(candidate,catalog.weapons.c4.sounds.shoot)
		elif candidate and device_status == "planted":
			_play_sound(candidate,catalog.weapons.c4.sounds.disarm)
		progress = 0
	if device_status == "planted":
		if interacting and _defuse_time()-progress <= delta and _defuse_time()-progress < device_time:
			_world_sound(device_position,catalog.weapons.c4.sounds.disarmed)
			finish_round("CT","目标已解除")
			return
		device_time = maxf(0,device_time-delta)
		beep_at -= delta
		if beep_at <= 0:
			_world_sound(device_position,catalog.weapons.c4.sounds.beep)
			beep_at = clampf(device_time/DEVICE_SECONDS,0.15,1.0)
		if device_time <= 0.0001:
			_world_sound(device_position,catalog.weapons.c4.sounds.explode)
			finish_round("T","目标倒计时结束")
			return
	if not interacting: return
	progress += delta
	if device_status == "carried" and progress >= 3:
		device_position = carrier.position+Vector3.UP*0.08
		_put_away_device(carrier,true)
		device_status = "planted"
		device_time = DEVICE_SECONDS
		carrier = null
		interacting = null
		progress = 0
		_show_device()
		say("目标已激活")
	elif device_status == "planted" and progress >= _defuse_time():
		_world_sound(device_position,catalog.weapons.c4.sounds.disarmed)
		finish_round("CT","目标已解除")

func _defuse_time() -> float:
	return 5.0 if interacting and state_by_body[interacting].kit else 10.0

func _infect(body: CharacterBody3D, first: bool, attacker: CharacterBody3D = null) -> void:
	if bio.enabled():
		bio.infect_actor(body,first,attacker)
		return
	var f: Fighter = state_by_body[body]
	if f.infected and f.hp > 0: return
	var reviving := f.infected
	f.faction = "infected"
	f.infected = true
	f.hp = int(catalog.infected.founder_health) if first else (int(catalog.infected.health) if reviving else 1500)
	f.armor = 100
	f.slots = {"melee":"knife"}
	f.clips = {"knife":0}
	f.reserve.clear()
	f.equip("knife")
	_set_alive_collision(body,true)
	if body == player:
		menu.close()
		_set_camera_mode(false)
		_load_role_character()
		_refresh_weapon()
	else:
		_bot_visual(body)
	_play_sound(body,catalog.infected.get("sounds",{}).get("hurt",""))
	say("%s 已感染" % catalog.roles[f.role_id].name)

func _tick_rules(delta: float) -> void:
	if mode == "infection":
		if not bio_started and bio.enabled() and not bio.custom_mode(): bio.countdown(20-elapsed)
		if not bio_started and elapsed >= 20:
			bio_started = true
			if bio.enabled(): bio.start()
			else: _infect(state_by_body.keys()[rng.randi_range(0,state_by_body.size()-1)],true)
		if bio_started:
			var living := tally()
			if living.get("human",0) == 0: finish_round("infected","全员感染")
			elif living.get("infected",0) == 0: finish_round("human","感染者全部倒下")
			elif time_left <= 0: finish_round(menu.Arenas.MAPS[map_id].timeout,"地图时限")
			if phase != "active": return
			if bio.enabled(): bio.tick(delta)
			for body in revive_queue.keys():
				revive_queue[body] -= delta
				if revive_queue[body] <= 0:
					body.position = spawns[state_by_body[body].team][rng.randi_range(0,spawns[state_by_body[body].team].size()-1)].feet
					_infect(body,false)
					revive_queue.erase(body)
		return
	if mode == "objective": _tick_objective(delta)
	if phase == "finished": return
	var alive := tally()
	if alive.get("CT",0) == 0: finish_round("T","警察全灭")
	elif alive.get("T",0) == 0 and device_status != "planted": finish_round("CT","匪徒全灭")
	elif time_left <= 0 and device_status != "planted": finish_round("CT","回合超时")

func tally() -> Dictionary:
	var alive := {}
	for f: Fighter in state_by_body.values():
		if f.hp > 0: alive[f.faction] = int(alive.get(f.faction,0))+1
	return alive

func finish_round(side: String, why: String) -> void:
	if phase != "active": return
	phase = "finished"
	winner = side
	reason = why
	score[side] += 1
	elapsed = 0
	for f: Fighter in state_by_body.values():
		f.losses = 0 if f.faction == side else f.losses+1
		var award := 3250 if f.faction == side else mini(3400,1400+500*(f.losses-1))
		f.cash = mini(16000,f.cash+award)
		f.cancel_action()
	if mode == "infection":
		var win_cue: String = catalog.infected.sounds["human_win" if side == "human" else "infected_win"]
		if bio.enabled(): bio.announce(win_cue)
		else: _play_sound(player,win_cue)
	if menu.screen in ["shop","infection_class"]: menu.close()

func say(text: String) -> void:
	notice = text
	notice_time = 2.5

func _update_hud() -> void:
	if local == null: return
	var seconds := device_time if device_status == "planted" else time_left
	if stage.to_int() >= 10:
		hud.contacts.clear()
		for other in state_by_body:
			if other != player and state_by_body[other].faction == local.faction and state_by_body[other].hp > 0:
				hud.add_contact(player.to_local(other.global_position),false)
		if mode == "objective":
			for site in sites: hud.add_contact(player.to_local(site.get_center()),true)
		hud.queue_redraw()
	hud.set_weapon_state(local.clips[local.active],local.spare(),local.definition().slot not in ["melee","grenade"],_can_buy(player),ceili(seconds),local.hp,local.armor,local.cash)
	var scoped := local.hp > 0 and local.zoom_level > 0 and sight.texture != null and not third_person_mode
	sight.visible = scoped
	sight_back.visible = scoped
	sight_right.visible = scoped
	sight_top.visible = scoped
	sight_bottom.visible = scoped
	weapon_overlay.visible = local.hp > 0 and not scoped and not third_person_mode
	weapon_icon.visible = local.hp > 0 and not menu.visible and not local.infected
	if scoped:
		var size := get_viewport().get_visible_rect().size
		var d := minf(size.x,size.y) * (0.875 if local.active=="awp" else 1.0)
		sight.size = Vector2(d,d)
		sight.position = (size-sight.size)/2
		sight_back.size = Vector2(sight.position.x,size.y)
		sight_right.size = sight_back.size
		sight_right.position = Vector2(size.x-sight_back.size.x,0)
		sight_top.size = Vector2(d,sight.position.y)
		sight_top.position = Vector2(sight.position.x,0)
		sight_bottom.size = sight_top.size
		sight_bottom.position = Vector2(sight.position.x,size.y-sight.position.y)
	crosshair.visible = local.hp > 0 and not scoped and not third_person_mode and not menu.visible
	var scoreline := "CT %d  :  %d T" % [score.CT,score.T]
	if mode == "infection": scoreline = "人类 %d  :  %d 感染者" % [score.human,score.infected]
	var hint := str(local.definition().name)
	if local.definition().has("launcher") and local.active != "m79":
		hint += "　榴弹 %d" % int(local.launcher_rounds.get(local.active,0))
		hint += "　右键切换枪弹／榴弹"
	if local.definition().special in ["launcher","dual_mode"] and not _optic_levels().is_empty(): hint += "　中键瞄准"
	if local.infected:
		hint = "感染者"
		if bio.enabled() and local.custom_id == "":
			hint = "%s Lv.%d　进化 %d/10　[G] 技能 %s" % [bio.entry(local).name,local.bio_level,local.evolution,("%d 秒" % ceili(local.skill_wait)) if local.skill_wait > 0 else "就绪"]
	elif bio.enabled() and local.hero: hint = "英雄　"+hint
	if bio.enabled() and local.custom_id != "":
		hint = "自定义 · ZP "+str(bio.data.custom[local.custom_id].name_label)+("　[G] 跃击" if local.custom_id == "nemesis" else "")
	if bio.enabled() and not local.infected and not bio.supplies.is_empty():
		hint += "　补给 %.0fm" % player.position.distance_to(bio.nearest_box(player))
	if phase == "freeze": hint += "　准备 %d 秒　[B] 购买" % ceili(-elapsed)
	elif phase == "finished": hint = "%s 胜  ·  %s" % [winner,reason]
	elif local.hp <= 0: hint = "已阵亡　观战中"
	elif mode == "infection" and not bio_started: hint += "　感染倒计时 %d" % ceili(20-elapsed)
	elif device_status == "planted": hint += "　目标已激活　CT 靠近后按住 E 解除"
	elif carrier == player: hint += "　携带任务道具　[5] 取出　到目标区按住 E"
	elif device_status == "dropped": hint += "　任务道具已掉落"
	if interacting == player:
		hint += "　%d%%" % clampi(roundi(100*progress/(_defuse_time() if device_status == "planted" else 3)),0,100)
	if mode == "objective" and phase == "active" and local.hp > 0:
		var poi := device_position if device_status in ["planted","dropped"] else _site_center(0)
		var offset := poi-player.position
		var angle := wrapf(rad_to_deg(atan2(-offset.x,-offset.z)-player.rotation.y),-180,180)
		if absf(offset.y) > 2.5: hint += "　上层" if offset.y > 0 else "　下层"
		hint += "　%s %.0fm" % ["←" if angle > 20 else ("→" if angle < -20 else "↑"),offset.length()]
	var round_label := "%d / %d" % [round_number,menu.round_limit] if stage.to_int() >= 7 else str(round_number)
	var text := "%s   /   第 %s 回合   /   %s\n%s" % [MODE_NAMES[mode],round_label,scoreline,hint]
	if notice_time > 0: text += "\n"+notice
	banner.text = text
