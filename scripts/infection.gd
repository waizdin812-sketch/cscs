extends RefCounted

var game
var data: Dictionary
var supplies: Array[Dictionary] = []
var traps: Array[Dictionary] = []
var bolts: Array[Dictionary] = []
var frames_cache := {}
var supply_clock := 0.0
var supply_count := 0
var announced_second := 0

func configure(match_node, settings: Dictionary) -> void:
	game = match_node
	data = settings

func enabled() -> bool:
	return game != null and game.mode == "infection" and game.stage.to_int() >= 8 and not data.is_empty()

func reset() -> void:
	announced_second = 0
	for list in [supplies,traps,bolts]:
		for item in list:
			if is_instance_valid(item.node): item.node.queue_free()
		list.clear()
	supply_count = 0
	supply_clock = 0

func custom_mode() -> bool:
	return enabled() and game.stage.to_int() >= 9 and game.menu.custom_identity != ""

func entry(f) -> Dictionary:
	if f.custom_id == "survivor": return game.catalog.roles[f.custom_model]
	if f.custom_id != "":
		var custom: Dictionary = data.custom[f.custom_id].duplicate(false)
		custom.model = f.custom_model
		return custom
	if f.infected:
		var c: Dictionary = data.classes[f.zombie_class]
		return c.host if f.bio_level == 1 else c
	if f.hero: return data.hero
	return game.catalog.roles[f.role_id]

func hands(f) -> Dictionary:
	if f.custom_id != "": return data.custom[f.custom_id]
	var c: Dictionary = data.classes[f.zombie_class]
	if f.definition().slot == "grenade": return entry(f).get("bomb",c.bomb)
	if f.zombie_class == "speed" and f.skill_time > 0: return c.invisible
	return entry(f) if entry(f).has("view") else c

func announce(path: Variant) -> void:
	if path is Array:
		if path.is_empty(): return
		path = path[game.rng.randi_range(0,path.size()-1)]
	var sound := AudioStreamPlayer.new()
	game.add_child(sound)
	sound.add_to_group("match_one_shots")
	sound.stream = load(path)
	sound.finished.connect(sound.queue_free)
	sound.play()

func countdown(seconds_left: float) -> void:
	var second := ceili(seconds_left)
	if second == announced_second or not data.countdown.has(str(second)): return
	announced_second = second
	announce(data.countdown[str(second)])

func start() -> void:
	var actors: Array = game.state_by_body.keys().filter(func(body): return game.state_by_body[body].hp > 0)
	if actors.is_empty(): return
	if custom_mode():
		start_custom(actors)
		return
	var founders := ceili(actors.size()/8.0)
	var humans := actors.size()-founders
	var hp := clampi(int(humans*1000.0/founders),int(data.config.min_health_zombie_random),int(data.config.max_health_zombie_random))
	for i in founders:
		var body = actors.pop_at(game.rng.randi_range(0,actors.size()-1))
		infect_actor(body,true,null,hp)
	for i in floori((humans+5)/10.0):
		var body = actors.pop_at(game.rng.randi_range(0,actors.size()-1))
		var f = game.state_by_body[body]
		f.hero = true
		f.hp = int(data.hero.health)
		f.armor = int(data.hero.armor)
		for id in data.hero.weapons:
			if game.catalog.weapons.has(id): f.give(id)
		f.equip(f.slots.primary)
		refresh(body)
		game.say("%s 成为英雄" % game.catalog.roles[f.role_id].name)
	supply_clock = float(data.supply.interval)
	announce(data.coming)

func sprite(id: String, parent: Node3D, position: Vector3, width: float, duration: float = 0) -> AnimatedSprite3D:
	var spec: Dictionary = data.sprites[id]
	if not frames_cache.has(id):
		var frames := SpriteFrames.new()
		var atlas := load(spec.texture) as Texture2D
		var columns := int(spec.columns)
		for index in int(spec.count):
			var tile := AtlasTexture.new()
			tile.atlas = atlas
			tile.region = Rect2((index % columns)*int(spec.width),floori(float(index)/columns)*int(spec.height),spec.width,spec.height)
			frames.add_frame("default",tile)
		frames.set_animation_speed("default",14)
		frames_cache[id] = frames
	var fx := AnimatedSprite3D.new()
	fx.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	fx.pixel_size = width/float(spec.width)
	fx.sprite_frames = frames_cache[id]
	parent.add_child(fx)
	fx.position = position
	fx.play("default")
	if duration > 0: game.effects.append({"kind":"bio_fx","node":fx,"time":duration})
	return fx

func refresh(body) -> void:
	if body == game.player:
		game._load_role_character()
		game._refresh_weapon()
	else:
		game._bot_visual(body)
	var f = game.state_by_body[body]
	var model: Node3D = game.role_character if body == game.player else body.model
	if f.hero and model and not model.has_node("HeroIcon"):
		var icon := sprite("icon_hero",model,Vector3.UP*1.55,0.55)
		icon.name = "HeroIcon"
		if body == game.player: icon.layers = 2

func infect_actor(body, founder: bool, attacker = null, initial_hp := 3000) -> void:
	var f = game.state_by_body[body]
	if f.infected and f.hp > 0: return
	if custom_mode():
		custom_actor(body,"classic")
		return
	var revive: bool = f.infected
	if revive:
		f.bio_deaths += 1
		var base := int(data.config.get("zb_lv%d_health" % f.bio_level,f.bio_max_hp))
		f.hp = maxi(int(data.config.min_health_zombie),int(base/(2.0 if f.bio_level == 1 else 2.0*f.bio_deaths)))
	else:
		if attacker:
			var a = game.state_by_body[attacker]
			evolve(attacker,(4 if f.hero else 1)*(3 if a.bio_level == 1 else 2 if a.bio_level == 2 else 0))
			initial_hp = maxi(int(data.config.min_health_zombie),int(a.hp*0.5))
			f.armor = maxi(int(data.config.min_armor_zombie),int(a.armor*0.5))
		else:
			if not founder: initial_hp = 1500
			f.armor = maxi(int(data.config.min_armor_zombie),int(initial_hp*0.5))
		f.hp = initial_hp
		f.bio_level = 2 if founder else 1
		var ids: Array = data.classes.keys()
		f.zombie_class = ids[game.rng.randi_range(0,ids.size()-1)]
	f.hero = false
	f.infected = true
	f.faction = "infected"
	f.bio_max_hp = f.hp
	f.skill_wait = 0
	f.skill_time = 0
	f.trapped = 0
	f.recovery_time = 0
	f.helmet = false
	f.shield = false
	f.shield_up = false
	f.night_vision = false
	f.kit = false
	f.launcher_rounds.clear()
	f.blind = 0
	f.frozen_time = 0
	f.burn_time = 0
	f.evolution_damage = 0
	f.slots.clear()
	f.clips.clear()
	f.reserve.clear()
	f.give("knife")
	f.store_item("zombibomb")
	game._set_alive_collision(body,true)
	if body == game.player:
		game.menu.close()
		game._clear_death_view()
		game._set_camera_mode(false)
	refresh(body)
	game._play_sound(body,data.comeback if revive else data.classes[f.zombie_class].sounds.hurt)
	if revive: sprite("zb_respawn",game,body.position+Vector3.UP,1.8,1.5)
	game.say("%s　%s" % [game.catalog.roles[f.role_id].name,data.classes[f.zombie_class].name])
	if body == game.player and not revive:
		game.menu.choose_infection_class(data.classes,choose_class)

func choose_class(id: String) -> void:
	if game.phase == "active" and game.local and game.local.hp > 0 and game.local.infected and data.classes.has(id):
		game.local.zombie_class = id
		refresh(game.player)
	game.menu.close()

func evolve(body, points: int) -> void:
	var f = game.state_by_body[body]
	if f.bio_level >= 3: return
	f.evolution += points
	if f.evolution < 10: return
	f.bio_level = mini(3,f.bio_level+floori(f.evolution/10.0))
	f.evolution %= 10
	f.bio_deaths = 0
	f.bio_max_hp = int(data.config["zb_lv%d_health" % f.bio_level])
	f.hp = f.bio_max_hp
	f.armor = int(data.config["zb_lv%d_armor" % f.bio_level])
	game._play_sound(body,data.classes[f.zombie_class].sounds.sound_evolution)
	sprite("levelup",game,body.position+Vector3.UP*2,0.6,1.2)
	refresh(body)

func hurt(body, amount: int) -> void:
	var f = game.state_by_body[body]
	if f.custom_id != "" or not f.infected or f.hp <= 0: return
	f.recovery_time = 0
	if f.damage_window <= 0: f.evolution_damage = 0
	f.damage_window = 3.0
	f.evolution_damage += amount
	var threshold := int(data.config.zombie_damage_level)*int(f.bio_level)
	if f.evolution_damage >= threshold:
		var points := floori(float(f.evolution_damage)/threshold)
		f.evolution_damage %= threshold
		evolve(body,points)

func speed(f) -> float:
	if f.trapped > 0: return 0
	if f.custom_id != "": return data.custom[f.custom_id].speed
	var c: Dictionary = data.classes[f.zombie_class]
	if f.skill_time > 0:
		if f.zombie_class == "speed": return c.params.invisible_speed
		if f.zombie_class == "tank": return c.params.fastrun_speed
	return c.speed

func gravity(f) -> float:
	if f.custom_id != "": return data.custom[f.custom_id].gravity
	if not f.infected: return 1 if f.hero else data.config.human_gravity
	var c: Dictionary = data.classes[f.zombie_class]
	return c.params.invisible_gravity if f.skill_time > 0 and f.zombie_class == "speed" else c.gravity

func tick(delta: float) -> void:
	if custom_mode():
		for f in game.state_by_body.values():
			f.skill_wait = maxf(0,f.skill_wait-delta)
			if f.custom_id == "survivor" and f.active == "m249":
				f.clips.m249 = int(game.catalog.weapons.m249.clip)
		return
	for body in game.state_by_body:
		var f = game.state_by_body[body]
		if f.hp <= 0: continue
		f.trapped = maxf(0,f.trapped-delta)
		if not f.infected: continue
		f.damage_window = maxf(0,f.damage_window-delta)
		f.skill_wait = maxf(0,f.skill_wait-delta)
		if f.skill_time > 0:
			f.skill_time = maxf(0,f.skill_time-delta)
			if f.skill_time <= 0: update_skill_visual(body)
		if Vector2(body.velocity.x,body.velocity.z).length() > 0.1:
			f.recovery_time = 0
		else:
			f.recovery_time += delta
			if f.recovery_time >= 3 and f.hp < f.bio_max_hp:
				f.recovery_time = 0
				f.hp = mini(f.bio_max_hp,f.hp+(200 if f.bio_level == 1 else 500))
				game._play_sound(body,data.classes[f.zombie_class].sounds.sound_heal)
	tick_traps(delta)
	tick_bolts(delta)
	var coords: Array = data.supply.points.get(game.map_id,[])
	if coords.is_empty(): return
	supply_clock -= delta
	if supply_clock <= 0:
		supply_clock = float(data.supply.interval)
		spawn_supply(coords)
	for body in game.state_by_body:
		if body == game.player or not game.ai_paused: pickup(body)

func spawn_supply(coords: Array) -> void:
	var supply: Dictionary = data.supply
	var available := coords.duplicate()
	for box in supplies: available.erase(box.coord)
	for i in int(supply.amount):
		if supply_count >= int(supply.limit) or supplies.size() >= int(supply.concurrent) or available.is_empty(): break
		var xyz: Array = available.pop_at(game.rng.randi_range(0,available.size()-1))
		var pos: Vector3 = Vector3(xyz[0],xyz[2],-xyz[1])*game.GOLD_SRC_UNIT
		var ray := PhysicsRayQueryParameters3D.create(pos+Vector3.UP*0.15,pos-Vector3.UP*6,1)
		var hit: Dictionary = game.player.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.has("position"): pos = hit.position+Vector3.UP*0.05
		var node = game._world_item(supply.models[game.rng.randi_range(0,supply.models.size()-1)],pos)
		sprite("icon_supplybox",node,Vector3.UP*1.25,0.55)
		supplies.append({"node":node,"coord":xyz,"id":supply.items[game.rng.randi_range(0,supply.items.size()-1)]})
		supply_count += 1
		game._world_sound(pos,supply.drop)
	if not supplies.is_empty(): game.say("补给箱已到达")

func nearest_box(body) -> Vector3:
	var dest := Vector3.INF
	var best := INF
	for box in supplies:
		var distance: float = body.position.distance_squared_to(box.node.position)
		if distance < best:
			best = distance
			dest = box.node.position
	return dest

func pickup(body) -> bool:
	var f = game.state_by_body[body]
	if f.infected or f.hp <= 0: return false
	for i in supplies.size():
		var box := supplies[i]
		if body.position.distance_to(box.node.position) > 1.7: continue
		var id: String = box.id
		if id == "item_ammonade":
			for gun in f.slots.values():
				if game.catalog.weapons[gun].slot in ["primary","secondary"]:
					f.reserve[f.ammo_type(gun)] = int(game.catalog.weapons[gun].reserve)
			f.store_item("hegrenade")
		elif game.catalog.weapons.has(id):
			f.give(id)
		else: continue
		supplies.remove_at(i)
		box.node.queue_free()
		game._play_sound(body,data.supply.pickup)
		if body == game.player: game._refresh_weapon()
		else: game._bot_visual(body)
		game.say("%s 领取了 %s" % [game.catalog.roles[f.role_id].name,"弹药手雷" if id == "item_ammonade" else game.catalog.weapons[id].name])
		return true
	return false

func use_skill(body, target = null) -> bool:
	var f = game.state_by_body[body]
	if game.phase != "active" or not f.infected or f.hp <= 0 or f.skill_wait > 0 or f.skill_time > 0: return false
	if f.custom_id != "":
		if f.custom_id != "nemesis" or not body.is_on_floor(): return false
		var dir: Vector3 = -body.global_basis.z
		body.velocity = (dir*500.0+Vector3.UP*300.0)*game.GOLD_SRC_UNIT
		f.skill_wait = 5.0
		return true
	var c: Dictionary = data.classes[f.zombie_class]
	var p: Dictionary = c.params
	var factor := 0.5 if f.bio_level == 1 else 1.0
	var snd := ""
	match f.zombie_class:
		"deimos":
			var origin: Vector3 = game.camera.global_position if body == game.player else body.position+Vector3.UP*1.35
			var aim: Vector3 = (target.position+Vector3.UP-origin).normalized() if target else -game.camera.global_basis.z
			var bolt := sprite("deimosexp",game,origin,0.27)
			bolts.append({"node":bolt,"owner":body,"velocity":aim*2000*game.GOLD_SRC_UNIT,"time":1.5})
			f.skill_wait = p.skill_time_wait/factor
			snd = c.sounds.skill_sound_start
		"speed":
			f.skill_time = p.invisible_time*factor
			f.skill_wait = p.invisible_time_wait+f.skill_time
			snd = c.sounds.sound_invisible
		"tank":
			if f.hp <= p.fastrun_damage: return false
			f.hp -= int(p.fastrun_damage)
			f.skill_time = p.fastrun_time*factor
			f.skill_wait = p.fastrun_time_wait+f.skill_time
			snd = c.sounds.sound_fastrun_start
		"heavy":
			var active := 0
			for trap in traps:
				if trap.owner == body: active += 1
			if active >= maxi(1,int(p.trap_total*factor)): return false
			var node = game._world_item(data.trap,body.position)
			sprite("trap",node,Vector3.UP*0.25,0.35)
			traps.append({"node":node,"owner":body,"setup":float(p.trap_time_setup),"duration":float(p.trapped_time)})
			f.skill_wait = p.trap_time_wait+p.trap_time_setup
			snd = c.sounds.sound_trapsetup
		"pc":
			var smoke := sprite("zb_smoke",game,body.position+Vector3.UP,p.smoke_size)
			game.effects.append({"node":smoke,"kind":"smoke","time":p.smoke_time*factor})
			f.skill_wait = p.smoke_time_wait+p.smoke_time*factor
			snd = c.sounds.sound_smoke
		"heal":
			f.hp = mini(f.bio_max_hp,f.hp+maxi(int(p.heal_damage_team),roundi(float(f.hp)*p.heal_damage*factor)))
			if f.bio_level == 3:
				for other in game.state_by_body:
					var ally = game.state_by_body[other]
					if other != body and ally.infected and ally.hp > 0:
						ally.hp = mini(ally.bio_max_hp,ally.hp+int(p.heal_damage_team))
			sprite("zb_restore_health",game,body.position+Vector3.UP,1.4,1.5)
			f.skill_wait = p.heal_time_wait
			snd = c.sounds.sound_healteam
	game._play_sound(body,snd)
	update_skill_visual(body)
	if body == game.player and game._clips().has("skill"):
		game._play_viewmodel_animation(game._clips().skill)
	return true

func tick_traps(delta: float) -> void:
	for i in range(traps.size()-1,-1,-1):
		var trap := traps[i]
		trap.setup -= delta
		if trap.setup > 0: continue
		for body in game.state_by_body:
			var f = game.state_by_body[body]
			if f.infected or f.hp <= 0 or body.position.distance_to(trap.node.position) > 1.0: continue
			f.trapped = trap.duration
			game._play_sound(body,data.classes.heavy.sounds.sound_trapped)
			trap.node.queue_free()
			traps.remove_at(i)
			break

func update_skill_visual(body) -> void:
	var f = game.state_by_body[body]
	var model: Node3D
	if body == game.player:
		model = game.role_character
		if f.zombie_class == "speed": game._refresh_weapon()
		if f.zombie_class == "tank": game.camera.fov = 105 if f.skill_time > 0 else 90
	else:
		body.movement_speed = speed(f)*game.GOLD_SRC_UNIT
		body.gravity_factor = gravity(f)
		model = body.model
	if model:
		var hidden: bool = f.zombie_class == "speed" and f.skill_time > 0
		for mesh in model.find_children("*","GeometryInstance3D",true,false):
			mesh.transparency = 0.95 if hidden else 0.0

func bomb_explode(point: Vector3) -> void:
	game._world_sound(point,data.bomb_sound)
	sprite("zombiebomb_exp",game,point,2.3,0.7)
	var radius: float = 250*game.GOLD_SRC_UNIT
	for body in game.state_by_body:
		if game.state_by_body[body].hp <= 0: continue
		var offset: Vector3 = body.position+Vector3.UP-point
		if offset.length() >= radius: continue
		var impulse: Vector3 = (offset.normalized()+Vector3.UP)*100*game.GOLD_SRC_UNIT
		if body == game.player: body.velocity += impulse
		else:
			body.impact_velocity += Vector3(impulse.x,0,impulse.z)
			body.velocity.y += impulse.y

func start_custom(actors: Array) -> void:
	var id: String = game.menu.custom_identity
	custom_actor(game.player,id)
	for body in actors:
		if body == game.player: continue
		var f = game.state_by_body[body]
		if id == "survivor": custom_actor(body,"classic")
		else:
			f.hp = 100
			f.armor = 0
	game.say("Zombie Plague 自定义身份 · "+str(data.custom[id].name_label))

func custom_actor(body, id: String) -> void:
	var spec: Dictionary = data.custom[id]
	var f = game.state_by_body[body]
	f.custom_id = id
	f.hero = false
	f.infected = id != "survivor"
	f.faction = "infected" if f.infected else "human"
	f.armor = 0
	f.helmet = false
	f.kit = false
	f.shield = false
	f.shield_up = false
	f.night_vision = false
	f.slots.clear()
	f.clips.clear()
	f.reserve.clear()
	f.launcher_rounds.clear()
	f.give("knife")
	f.hp = int(spec.health)
	if id in ["survivor","nemesis"]:
		f.hp *= maxi(1,game.state_by_body.size()-1)
		f.custom_model = spec.models[game.rng.randi_range(0,spec.models.size()-1)]
	else: f.custom_model = spec.model
	f.bio_max_hp = f.hp
	if id == "survivor":
		f.give("m249")
		f.reserve[f.ammo_type("m249")] = int(game.catalog.weapons.m249.reserve)
	refresh(body)

func tick_bolts(delta: float) -> void:
	for i in range(bolts.size()-1,-1,-1):
		var bolt := bolts[i]
		var origin: Vector3 = bolt.node.position
		var ray := PhysicsRayQueryParameters3D.create(origin,origin+bolt.velocity*delta)
		ray.exclude = [bolt.owner.get_rid()]
		var hit: Dictionary = game.player.get_world_3d().direct_space_state.intersect_ray(ray)
		bolt.time -= delta
		if hit.is_empty() and bolt.time > 0:
			bolt.node.position = ray.to
			continue
		if hit.has("position"):
			sprite("deimosexp",game,hit.position,1.5,0.65)
			var victim = hit.collider
			if game.state_by_body.has(victim):
				var f = game.state_by_body[victim]
				if f.hp > 0 and not f.infected and not f.hero and f.definition().droppable:
					game._drop_item(victim,f.active)
					refresh(victim)
					game._play_sound(victim,data.classes.deimos.sounds.skill_sound_hit)
		bolt.node.queue_free()
		bolts.remove_at(i)

func knockback(body, direction: Vector3, weapon: Dictionary) -> void:
	var f = game.state_by_body[body]
	var multiplier: float = data.custom[f.custom_id].knockback if f.custom_id != "" else data.classes[f.zombie_class].knockback
	var push := impact_push(direction,weapon,multiplier)
	if push.is_zero_approx(): return
	f.stagger = impact_time(push)
	if body == game.player:
		body.velocity = push + Vector3.UP * body.velocity.y
	else: body.impact_velocity = (body.impact_velocity + push).limit_length(6.0)

func impact_push(direction: Vector3, weapon: Dictionary, multiplier: float) -> Vector3:
	var force: float = data.knockback.get(weapon.get("base",""),1.0)
	if force <= 0 or multiplier <= 0: return Vector3.ZERO
	return Vector3(direction.x,0,direction.z).normalized() * clampf(sqrt(force*multiplier),1.2,5.5)

func impact_time(push: Vector3) -> float:
	return clampf(0.06 + push.length()*0.025,0.08,0.19)
