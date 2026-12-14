extends RefCounted

const Inventory=preload("res://scripts/survival_inventory.gd")

const Weather = preload("res://scripts/foundry/weather.gd")
var weather: Weather
var blink_at := 0.0
var landing := Vector3.INF
var blink_note := ""
var light: SpotLight3D
var spawn_pool: Array[Vector3] = []
var scans := {}
var ready_at := {}
var bot_scan := {}
var spots: Array[Vector3] = []
var next_wave := 30.0
const Cargo = preload("res://scripts/survival_cargo.gd")
var allies := preload("res://scripts/survival_allies.gd").new()
var radio := preload("res://scripts/survival_radio.gd").new()
var events:=preload("res://scripts/survival_events.gd").new()
var story:=preload("res://scripts/survival_story.gd").new()
var raid := preload("res://scripts/survival_raid.gd").new()
var horde := preload("res://scripts/survival_horde.gd").new()
var homes := preload("res://scripts/survival_homes.gd").new()
var cargo := Cargo.new()
# 0 关闭；1 近光：照射范围比原来大，距离不变；2 远光：距离 5 倍，范围小一圈。
const LIGHT_MODES := [
	{"range": 128.0, "angle": 24.0, "energy": 10.0, "attenuation": 1.15},
	{"range": 128.0, "angle": 34.0, "energy": 10.0, "attenuation": 1.15},
	{"range": 640.0, "angle": 18.0, "energy": 16.0, "attenuation": 0.6},
]
var light_mode := 0
# 缩圈规则：整局 15 分钟；前 5 分钟自由搜索，之后必须进圈，圈逐渐缩小，14 分钟时缩到 100 米以内。
const MATCH_SECONDS := 900.0
const ZONE_SAFE_SECONDS := 300.0
const ZONE_FINAL_SECONDS := 840.0
const ZONE_START_RADIUS := 520.0
const ZONE_FINAL_RADIUS := 45.0
const ZONE_DAMAGE := 30.0
var zone_center := Vector3.ZERO
var zone_origin := Vector3.ZERO
var zone_end := Vector3.ZERO
var ground: ShaderMaterial
var zone_radius := ZONE_START_RADIUS
var zone_active := false
var start_radius := ZONE_START_RADIUS
var outside_time := {}
# 夜间亮度调节：只改这三个常量（都是相对白天的比例）。
const BRIGHTNESS_DAY := 1.0     # 白天，也是最大值
const BRIGHTNESS_DUSK := 0.10   # 傍晚/黎明结束时的亮度
const BRIGHTNESS_NIGHT := 0.0   # 黑夜最暗时的亮度，也是最小值
const INTERVAL := 60.0
const LIFETIME := 120.0
const WAVE := {"fieldpack":2,"primary":12,"secondary":4,"grenade":4,"armor":3,"helmet":2,"medkit":4,"ammo":3}
var valuables:=preload("res://scripts/survival_valuables.gd").new()
var LABEL := {"fieldpack":"已装备背包","helmet":"已装备头盔","armor":"已装备护甲","medkit":"已恢复生命","ammo":"备弹已补满"}
var equipment := {"primary":[],"secondary":[],"grenade":[]}

var district: Node
var architecture: Node
var sun_energy := 0.0
var ambient := 0.0
var sky_energy := 0.0
var world: Environment
var drop_points: Array[Vector3] = []
var respawn_rng := RandomNumberGenerator.new()
var claims := {}

func _init() -> void:
	for id in Inventory.TREASURE: LABEL[id]=Inventory.Collection.label(id)

func begin(game) -> void:
	district = game.get_node("OriginalMap").district if game.map_id == "winter" else null
	architecture = game.foundry_architecture if game.map_id == "foundry" else null
	if district:
		ground = game.get_node("OriginalMap").shaders.get("Ground")
		weather = preload("res://scripts/foundry/weather.gd").new()
		district.add_child(weather)
		weather.setup(game,district,null)
		weather.forecast(0)
	elif is_instance_valid(game.foundry_weather):
		weather=game.foundry_weather
		weather.change_at=0
		weather.forecast(0)
	world = game.get_node("WorldLighting").environment
	sun_energy = game.get_node("Daylight").light_energy
	ambient = world.ambient_light_energy
	sky_energy = world.background_energy_multiplier
	light = SpotLight3D.new()
	# 手电筒不投影：照射距离很长时阴影贴图精度不够，地面会整片自遮挡变黑，墙面出现条纹。
	light.shadow_enabled = false
	light.light_specular = 0.0
	light.light_cull_mask = 1 | 2
	light.position = Vector3(0,.05,-.15)
	light.light_color = Color("#fff3df")
	game.camera.add_child(light)
	light_mode = 0
	apply_light()
	for pool in equipment.values(): pool.clear()
	for id in game.catalog.weapons:
		var w: Dictionary = game.catalog.weapons[id]
		if id not in Cargo.PREMIUM and w.buyable and w.slot in ["primary","secondary","grenade"] and w.world != "" and ResourceLoader.exists(w.world):
			equipment[w.slot].append(id)

func stop(game) -> void:
	valuables.clear()
	events.stop(game)
	radio.stop()
	RenderingServer.global_shader_parameter_set("survival_daylight",1.0)
	if ground: ground.set_shader_parameter("torch_origin",Vector4.ZERO)
	ground=null
	if is_instance_valid(district): district.running = false
	district = null
	architecture = null
	horde.reset()
	raid.reset()
	cargo.reset()
	if world:
		world.ambient_light_energy = ambient
		world.background_energy_multiplier = sky_energy
		game.get_node("Daylight").light_energy = sun_energy
		world = null
	if is_instance_valid(weather):
		weather.stop()
		if weather!=game.foundry_weather: weather.queue_free()
		weather = null
	if is_instance_valid(light): light.queue_free()

func cycle_light() -> void:
	light_mode = (light_mode + 1) % LIGHT_MODES.size()
	apply_light()

func apply_light() -> void:
	if not is_instance_valid(light): return
	var mode: Dictionary = LIGHT_MODES[light_mode]
	light.visible = light_mode != 0
	light.spot_range = mode.range
	light.spot_angle = mode.angle
	light.light_energy = float(mode.energy)*.48
	light.spot_angle_attenuation = 1.5
	light.spot_attenuation = .65 if light_mode==1 else .8

func reset(game) -> void:
	if not world: begin(game)
	events.begin(game)
	story.reset()
	radio.stop()
	allies.reset(game)
	horde.reset()
	raid.reset()
	cargo.reset()
	light_mode = 0
	apply_light()
	if is_instance_valid(district): district.city.reset()
	blink_at = 0.0
	landing = Vector3.INF
	if weather and game.round_number>1: weather.change_at = 0
	next_wave = 0.0
	scans.clear()
	ready_at.clear()
	bot_scan.clear()
	claims.clear()
	spawn_pool.clear()
	spots.clear()
	var graph: AStar3D = game.routes.graph
	for id in graph.get_point_ids():
		if not game.routes.transit_only.has(id) and graph.get_point_connections(id).size() >= 2:
			spots.append(graph.get_point_position(id)+Vector3.UP*.08)
	spots.shuffle()
	outside_time.clear()
	var low := Vector2(INF,INF)
	var high := -low
	for pos in spots:
		var planar := Vector2(pos.x,pos.z)
		low=low.min(planar)
		high=high.max(planar)
	var mid := (low+high)*.5
	var half := (high-low)*.5
	start_radius=minf(ZONE_START_RADIUS,minf(half.x,half.y)*.85)
	var margin := half-Vector2.ONE*start_radius
	var candidates := spots.filter(func(p): return absf(p.x-mid.x)<=margin.x and absf(p.z-mid.y)<=margin.y)
	zone_center=candidates.pick_random() if not candidates.is_empty() else Vector3(mid.x,0,mid.y)
	zone_origin=zone_center
	# A disk interpolated between two contained disks stays inside the bounds.
	var destinations := spots.filter(func(p): return absf(p.x-mid.x)<=half.x-ZONE_FINAL_RADIUS and absf(p.z-mid.y)<=half.y-ZONE_FINAL_RADIUS and Vector2(p.x-zone_origin.x,p.z-zone_origin.z).length()<=start_radius-ZONE_FINAL_RADIUS)
	zone_end=destinations.pick_random() if not destinations.is_empty() else zone_origin
	zone_radius=start_radius
	zone_active = false
	respawn_rng.seed = game.rng.randi()
	# One random candidate per cell prevents high-density road samples dominating the draw.
	var cells := {}
	for point in spots:
		var cell := Vector2i(floori(point.x/12),floori(point.z/12))
		if not cells.has(cell): cells[cell] = point
	spawn_pool.assign(cells.values())
	spawn_pool.shuffle()
	drop_points.clear()
	var drop_cells := {}
	for point in spots:
		var cell := Vector2i(floori(point.x/8),floori(point.z/8))
		if not drop_cells.has(cell): drop_cells[cell]=point
	drop_points.assign(drop_cells.values())
	for b in game.state_by_body:
		for key in ["agreed_truce","bot_target","bot_destination","threat","think_at","last_attacker","under_attack_until","retaliate_until","progress_at","progress_origin","last_safe_position","safe_point_at"]:
			if b.has_meta(key): b.remove_meta(key)
		bot_scan[b] = 0.0
		b.set_meta("wander_until",-1.0)
		b.set_meta("loot_check",-1.0)
		b.set_meta("next_resident_check",-1.0)
	raid.begin(game,self)
	_daylight(game,0.0)

func player_spawn(region: String) -> Vector3:
	if region=="大厦出生点":
		if is_instance_valid(district):
			return district.landmarks["世贸大厦"]+Vector3(0, .08+3.6*randi_range(0,9),0)
		if is_instance_valid(architecture) and not architecture.floors.is_empty():
			return architecture.floors.pick_random()+Vector3.UP*.08
	if region=="荒野出生点":
		for point in spawn_pool:
			if is_instance_valid(district):
				if maxf(absf(point.x),absf(point.z))<430: continue
				var clear := true
				for box in district.roofs:
					if box.grow(30).has_point(point):
						clear=false
						break
				if not clear: continue
			elif point.length()<140: continue
			return point
	return spawn_pool.pop_back()

func spawn_point(occupied: Array[Vector3]) -> Vector3:
	if occupied.is_empty(): return spawn_pool.pop_back()
	var best := -1.0
	var pick := 0
	for i in spawn_pool.size():
		var point := spawn_pool[i]
		var separation := INF
		for other in occupied:
			var d := point-other
			separation = minf(separation,d.x*d.x+d.z*d.z)
			if separation<best: break
		if separation>best:
			best = separation
			pick = i
	var chosen := spawn_pool[pick]
	spawn_pool[pick] = spawn_pool.back()
	spawn_pool.pop_back()
	return chosen

func strength(game,f) -> int:
	var value := int(f.armor)
	for slot in f.slots:
		var w: Dictionary = game.catalog.weapons[f.slots[slot]]
		value += int(w.price)+int({"primary":3000,"secondary":800,"grenade":100}.get(slot,0))
	return value

func scan(game,body: CharacterBody3D) -> bool:
	if game.phase!="active" or game.state_by_body[body].hp<=0 or game.elapsed<ready_at.get(body,0.0): return false
	var nearest: CharacterBody3D
	var distance := INF
	for other: CharacterBody3D in game.state_by_body:
		if story.peaceful(game,body,other) or story.down.has(other): continue
		if game.state_by_body[body].faction==game.state_by_body[other].faction or game.state_by_body[other].hp<=0: continue
		var d := body.position.distance_squared_to(other.position)
		if d<distance:
			nearest = other
			distance = d
	if not nearest: return false
	var f = game.state_by_body[body]
	var rival = game.state_by_body[nearest]
	var diff := strength(game,f)-strength(game,rival)
	var chance := .60 if diff>0 else (.10 if diff<0 else .30)
	var hunt: bool = body!=game.player and f.faction!=rival.faction and game.rng.randf()<chance*(.4+.2*allies.traits[body].courage)
	scans[body] = {"target":nearest,"end":game.elapsed+30.0,"hunt":hunt}
	ready_at[body] = game.elapsed+60.0
	return true

func tracked(game,body: CharacterBody3D) -> CharacterBody3D:
	if not scans.has(body): return null
	var data: Dictionary = scans[body]
	if game.phase!="active" or game.elapsed>=data.end or not game.state_by_body.has(data.target) or story.peaceful(game,body,data.target) or story.down.has(data.target) or game.state_by_body[data.target].faction==game.state_by_body[body].faction or game.state_by_body[data.target].hp<=0 or game.state_by_body[body].hp<=0:
		scans.erase(body)
		return null
	return data.target

func scan_label(game) -> String:
	var target := tracked(game,game.player)
	if target:
		var gear := PackedStringArray()
		var f = game.state_by_body[target]
		for id in f.slots.values(): gear.append(game.catalog.weapons[id].name)
		return "追踪 %ds　%s　%s　护甲 %d" % [ceili(scans[game.player].end-game.elapsed),f.team," / ".join(gear),f.armor]
	var wait := ceili(ready_at.get(game.player,0.0)-game.elapsed)
	return "[C] 侦测" if wait<=0 else "侦测冷却 %ds" % wait

func brightness(hour: float) -> float:
	if hour<4 or hour>=20: return BRIGHTNESS_NIGHT
	if hour<12: return lerpf(BRIGHTNESS_NIGHT,BRIGHTNESS_DAY,(hour-4)/8)
	if hour<18: return lerpf(BRIGHTNESS_DAY,BRIGHTNESS_DUSK,(hour-12)/6)
	return lerpf(BRIGHTNESS_DUSK,BRIGHTNESS_NIGHT,(hour-18)/2)

func _daylight(game, t: float) -> void:
	var tint := Color.WHITE
	if weather:
		weather.forecast(t)
		ambient = weather.blended[8]
		sun_energy = weather.blended[6]
		tint = weather.blended[5]
	var hour := fposmod(12+t*24/420,24)
	var level := BRIGHTNESS_DAY if game.map_open else maxf(events.night_level,brightness(hour))
	RenderingServer.global_shader_parameter_set("survival_daylight",level)
	if ground:
		var axis := -light.global_basis.z
		var pos := light.global_position
		ground.set_shader_parameter("torch_origin",Vector4(pos.x,pos.y,pos.z,light.spot_range if light.visible and not game.map_open else 0.0))
		ground.set_shader_parameter("torch_axis",Vector4(axis.x,axis.y,axis.z,cos(deg_to_rad(light.spot_angle))))
	world.ambient_light_energy = ambient*level
	world.background_energy_multiplier = sky_energy*maxf(level,events.aurora*.38)
	game.get_node("Daylight").light_energy = sun_energy*level
	game.get_node("Daylight").light_color=tint.lerp(Color("#f39a69"),0.0 if game.map_open else clampf(1-absf(hour-18)/3,0,1))
	if weather:
		weather.set_brightness(level)
		weather._sky.set_shader_parameter("aurora",events.aurora)
		if events.storm>0:
			weather._contact.set_shader_parameter("haze_density",lerpf(weather.blended[9],.029,events.storm))

func _update_zone(game) -> void:
	var t: float = game.elapsed
	zone_active = t >= ZONE_SAFE_SECONDS
	if not zone_active:
		zone_radius = start_radius
	elif t >= ZONE_FINAL_SECONDS:
		zone_radius = ZONE_FINAL_RADIUS
	else:
		zone_radius = lerpf(start_radius, ZONE_FINAL_RADIUS, (t - ZONE_SAFE_SECONDS) / (ZONE_FINAL_SECONDS - ZONE_SAFE_SECONDS))
	zone_center=zone_origin.lerp(zone_end,clampf((t-ZONE_SAFE_SECONDS)/(ZONE_FINAL_SECONDS-ZONE_SAFE_SECONDS),0,1))
	if not zone_active: return
	var delta: float = game.get_physics_process_delta_time()
	for body in game.state_by_body:
		var f = game.state_by_body[body]
		if f.hp <= 0: continue
		var offset := Vector2(body.position.x - zone_center.x, body.position.z - zone_center.z)
		if offset.length() <= zone_radius:
			outside_time.erase(body)
			continue
		outside_time[body]=float(outside_time.get(body,0.0))+delta
		if body==game.player and game.notice_time<=0: game.say("圈外持续掉血，请尽快进入安全圈")
		if outside_time[body]>=1.0:
			outside_time[body]-=1.0
			game._damage(body,body,int(ZONE_DAMAGE),false,Vector3.INF,Vector3.ZERO,"zone")
			if game.phase!="active": return

func tick(game) -> void:
	_daylight(game,game.elapsed)
	_update_zone(game)
	if game.phase!="active": return
	if game.local.hp <= 0 and light_mode != 0:
		light_mode = 0
		apply_light()
	valuables.tick(game)
	cargo.tick(game,drop_points)
	if game.elapsed < next_wave: return
	for i in range(game.drops.size()-1,-1,-1):
		var item: Dictionary = game.drops[i]
		if item.get("supply",false) and item.expires_at <= game.elapsed:
			if game.opened_crate.get("node")==item.node and game.bag_panel.visible: game._toggle_bag()
			item.node.queue_free()
			game.drops.remove_at(i)
	while next_wave <= game.elapsed:
		if next_wave + LIFETIME > game.elapsed:
			_wave(game,next_wave + LIFETIME)
		next_wave += INTERVAL
	game.say("补给已刷新")

func _wave(game, expiry: float) -> void:
	var first: int=game.drops.size()
	var kinds := []
	for kind in WAVE:
		for i in WAVE[kind]: kinds.append(kind)
	kinds.shuffle()
	var buildings := district if is_instance_valid(district) else architecture
	if is_instance_valid(buildings):
		var floors: Array = buildings.floors.duplicate()
		floors.shuffle()
		var indoor := 0
		for point in floors:
			if indoor >= 10: break
			if _place(game,point+Vector3.UP*.15,kinds.back(),expiry,true):
				kinds.pop_back()
				indoor += 1
	var round_points := drop_points.duplicate()
	round_points.shuffle()
	for point in round_points:
		if kinds.is_empty(): break
		if _place(game,point+Vector3.UP*.08,kinds.back(),expiry,false):
			kinds.pop_back()

	if events.vault.get("locked",false):
		var count:=0
		for i in range(first,game.drops.size()):
			var drop: Dictionary=game.drops[i]
			if drop.node.position.distance_to(events.chest_point)<24: continue
			drop.key=true
			count+=1
			if count==3: break

func _place(game, point: Vector3, kind: String, expiry: float, indoor: bool) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(point+Vector3.UP*.55,point-Vector3.UP*1.2,1)
	var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty() or hit.normal.y<.65 or not hit.collider is StaticBody3D: return false
	point=hit.position+Vector3.UP*.1
	for pile in valuables.piles:
		if pile.node.global_position.distance_squared_to(point)<1.44: return false
	for d in game.drops:
		if d.node.position.distance_squared_to(point)<2.0: return false
	for b in game.state_by_body:
		if b.position.distance_squared_to(point)<4.0: return false
	var id: String = equipment[kind].pick_random() if equipment.has(kind) else kind
	var clip := 0
	if kind=="fieldpack":
		var traits:=[1,2,4,8,16]
		traits.shuffle()
		for i in [1,1,1,2,2,3,4].pick_random(): clip|=traits[i]
	if kind=="armor": clip=[100,100,200,200,300,1000].pick_random()
	if kind=="helmet": clip=[100,200,300,500].pick_random()
	if equipment.has(kind):
		var w: Dictionary = game.catalog.weapons[id]
		clip = int(w.clip)
	var node := Cargo.box(game,point-Vector3.UP*.1,"supply")
	game.drops.append({"node":node,"id":id,"kind":kind,"blocked":false,"clip":clip,
		"items":[{"id":id,"clip":clip}],"owner":"补给箱",
		"supply":true,"expires_at":expiry,"floor_item":indoor})
	return true

func ammo_target(f) -> String:
	for id in [f.active,f.slots.get("primary",""),f.slots.get("primary2",""),f.slots.get("secondary","")]:
		if id!="" and Inventory.needs_ammo(f.catalog,Inventory.weapon_entry(f,id)): return id
	return ""

func pack_name(id: String, points: int) -> String:
	if Inventory.TREASURE.has(id): return LABEL[id]
	if id=="fieldpack":
		if Inventory.frame(points)>0: return Inventory.PRODUCTS[Inventory.frame(points)].name
		if not points: return "标准背包"
		var names:=[]
		for i in 5:
			if points & (1<<i): names.append(["轻盈","保温","急救","外交","富足"][i])
		return ["普通","优良","稀有","史诗","传奇","特殊"][names.size()]+"背包 · "+" / ".join(names)
	if id=="helmet": return "头盔 · %d"%maxi(1,points)
	if id=="armor": return "护甲 · %d"%(points if points>0 else 100)
	return "医疗包" if id=="medkit" else "弹药包"

func useful(f, kind: String, points:=0) -> bool:
	match kind:
		"fieldpack": return f.pack_perks==0
		"medkit": return f.hp < 1000
		"armor": return f.armor < (points if points>0 else 100)
		"helmet": return f.helmet_hp < points
		"ammo": return ammo_target(f)!=""
	return false

func consume(f, kind: String, points:=0) -> void:
	match kind:
		"fieldpack": f.pack_perks=points
		"medkit": f.hp = mini(1000,f.hp+(120 if f.pack_perks & 4 else 100))
		"armor": f.armor = maxi(f.armor,points if points>0 else 100)
		"helmet":
			f.helmet_hp=maxi(f.helmet_hp,points)
			f.helmet=f.helmet_hp>0
		"ammo": Inventory.refill(f,ammo_target(f))

func destination(game, body: CharacterBody3D, f) -> Vector3:
	if is_instance_valid(district): district.assist(body)
	if is_instance_valid(architecture):
		for door in architecture.doors:
			var offset: Vector3 = door.global_position+Vector3.RIGHT*.75-body.global_position
			if not door.opened and offset.length_squared()<6.25 and offset.dot(-body.global_basis.z)>0:
				door.toggle()
				break
	if game.phase=="active" and game.elapsed>=bot_scan.get(body,INF):
		scan(game,body)
		bot_scan[body] = game.elapsed+60
	if allies.requests.has(body): return Vector3.INF
	var target := tracked(game,body)
	if target and story.peaceful(game,body,target): target=null
	var threat: CharacterBody3D=body.get_meta("threat") if body.has_meta("threat") else target
	var style: Dictionary=allies.traits.get(body,{"patience":3,"courage":3,"exploration":3})
	var unarmed := str(f.definition().slot)=="melee"
	if not unarmed and game.elapsed<body.get_meta("under_attack_until",-1.0):
		return body.get_meta("attack_origin",body.position)
	if target and not unarmed and (body==game.player or scans[body].hunt):
		if game.elapsed>=scans[body].get("refresh",-1.0):
			scans[body].goal = target.position
			scans[body].refresh = game.elapsed+.7
		return scans[body].goal
	if game.elapsed < body.get_meta("loot_check",-1.0) and (not unarmed or is_instance_valid(claims.get(body))):
		var cached: Vector3 = body.get_meta("loot_point",Vector3.INF)
		if cached.is_finite(): return cached
	body.set_meta("loot_check",game.elapsed+.2+.09*style.patience)
	if game.phase == "active" and game._pickup(body,true):
		var best := "knife"
		for slot in ["primary","primary2","secondary"]:
			var weapon: String = f.slots.get(slot,"")
			if weapon != "" and (f.clips[weapon] > 0 or f.reserve.get(f.ammo_type(weapon),0)>0):
				best = weapon
				break
		if f.active != best:
			f.equip(best)
			game._bot_visual(body)
	unarmed=f.definition().slot=="melee"
	var nearest := INF
	var goal := Vector3.INF
	var choice: Node3D
	var old = claims.get(body)
	if is_instance_valid(old) and old.has_meta("claimant") and old.get_meta("claimant")==body: old.remove_meta("claimant")
	claims.erase(body)
	for item in game.drops:
		var distance := body.position.distance_squared_to(item.node.position)
		if unarmed:
			if item.get("kind","") not in ["primary","secondary"] and not (game.catalog.weapons.has(item.id) and game.catalog.weapons[item.id].slot in ["primary","secondary"]): continue
			var owner = item.node.get_meta("claimant") if item.node.has_meta("claimant") else null
			if is_instance_valid(owner) and game.state_by_body.has(owner) and game.state_by_body[owner].hp>0 and game.elapsed<item.node.get_meta("claim_end",0.0) and owner.position.distance_squared_to(item.node.position)<=distance: continue
			if threat:
				var rival := threat.position.distance_squared_to(item.node.position)
				if rival<distance and rival<225: continue
			if is_instance_valid(old) and item.node==old: distance*=.65
		if distance >= nearest: continue
		var kind: String = item.get("kind","")
		if LABEL.has(kind):
			if not useful(f,kind,item.clip): continue
		elif f.slots.has(game.catalog.weapons[item.id].slot):
			if game.catalog.weapons[item.id].slot!="primary" or f.slots.has("primary2") or item.id in f.slots.values(): continue
		if distance < nearest:
			nearest = distance
			goal = item.node.position
			choice = item.node
	for crate in game.crates:
		if not crate.get("air",false): continue
		var d := body.position.distance_squared_to(crate.node.position)
		if d>nearest or d>14400: continue
		var gun: Dictionary={}
		for entry in crate.items:
			if entry.get("full",false) and entry.id not in f.slots.values() and not f.slots.has("primary2" if game.catalog.weapons[entry.id].slot=="primary" else "secondary"):
				gun=entry
				break
		if gun.is_empty(): continue
		if d<3:
			var ray := PhysicsRayQueryParameters3D.create(body.position+Vector3.UP,crate.node.position+Vector3.UP,1)
			ray.exclude=[body.get_rid()]
			if not game.get_world_3d().direct_space_state.intersect_ray(ray).is_empty(): continue
			if not game._accept_item(f,gun.id,gun.clip): continue
			Cargo.animate(game,crate.node,body)
			f.reserve[f.ammo_type(gun.id)]=game.catalog.weapons[gun.id].reserve
			crate.items.erase(gun)
			f.scavenged+=1
			unarmed=false
			game._bot_visual(body)
			if game.opened_crate.get("node")==crate.node: game._refresh_bag()
			break
		nearest=d
		choice=crate.node
		goal=choice.position
	if unarmed and threat and body.position.distance_to(threat.position)<28-style.courage*3:
		if not choice or threat.position.distance_squared_to(goal)<body.position.distance_squared_to(goal):
			if game.elapsed>=body.get_meta("avoid_until",-1.0):
				var away: Vector3=(body.position-threat.position).normalized()
				var graph: AStar3D=game.routes.graph
				body.set_meta("avoid_point",graph.get_point_position(graph.get_closest_point(body.position+away*24)))
				body.set_meta("avoid_until",game.elapsed+1.6)
			return body.get_meta("avoid_point")
	if choice and unarmed:
		claims[body]=choice
		choice.set_meta("claimant",body)
		choice.set_meta("claim_end",game.elapsed+1.0)
	if goal.is_finite():
		body.set_meta("loot_point",goal)
		return goal
	goal = body.get_meta("wander",Vector3.INF)
	if game.elapsed >= body.get_meta("wander_until",-1.0) or body.position.distance_squared_to(goal)<2.0:
		goal = spots.pick_random()
		body.set_meta("wander",goal)
		body.set_meta("wander_until",game.elapsed+10+style.exploration*4)
	body.set_meta("loot_point",goal)
	return goal

func landmarks() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if is_instance_valid(district):
		for title: String in district.landmarks:
			result.append({"name":title,"position":district.landmarks[title]})
		for ramp in district.ramps:
			result.append({"name":"立交入口","position":ramp})
		for area in [{"name":"荒原","position":Vector3(-480,0,-480)},{"name":"公路","position":Vector3(-180,0,-80)},{"name":"居民区","position":Vector3(-340,0,210)},{"name":"草地","position":Vector3(0,0,330)},{"name":"工厂","position":Vector3(360,0,-160)},{"name":"河岸","position":Vector3(-20,0,450)}]:
			result.append(area)
	return result

func select_point(game, pixel: Vector2) -> void:
	landing = Vector3.INF
	var from: Vector3 = game.map_camera.project_ray_origin(pixel)
	var ray := PhysicsRayQueryParameters3D.create(from,from+Vector3.DOWN*900,1)
	var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(ray)
	blink_note = "请选择可站立的地面"
	if hit.is_empty() or hit.normal.y < .8: return
	var point: Vector3 = hit.position
	var graph: AStar3D = game.routes.graph
	var id := graph.get_closest_point(point)
	if id<0 or graph.get_point_position(id).distance_to(point)>7: return
	if game.map_id=="winter" and maxf(absf(point.x),absf(point.z))>616: return
	landing = point+Vector3.UP*.09
	if not clear_landing(game): landing = Vector3.INF
	else: blink_note = "已选定落点"

func clear_landing(game) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	var hull := CapsuleShape3D.new()
	hull.height = 1.85
	hull.radius = .39
	query.shape = hull
	query.transform.origin = landing+Vector3.UP*.93
	query.exclude = [game.player.get_rid()]
	return game.get_world_3d().direct_space_state.intersect_shape(query,1).is_empty()

func blink(game) -> void:
	if game.elapsed<blink_at or not landing.is_finite(): return
	if not clear_landing(game):
		blink_note = "落点已被占用"
		landing = Vector3.INF
		return
	game.player.global_position = landing
	game.player.velocity = Vector3.ZERO
	game.player.reset_physics_interpolation()
	blink_at = game.elapsed+60.0
	game._set_map_view(false)
