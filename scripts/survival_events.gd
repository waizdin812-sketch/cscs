extends RefCounted

const Cargo=preload("res://scripts/survival_cargo.gd")
const TYPES=["停电","黑市","医疗援助","赏金","暴风雪","紧急空投","公路列车","飞机迫降"]
var transport:=preload("res://scripts/survival_transport.gd").new()
const TIME=90.0
var warm:=false
var rested:=false
var player_id:=0
var current:=""
var ends:=0.0
var next:=125.0
var deck:=[]
var point:=Vector3.INF
var actor: Node3D
var lights:=[]
var stock:=0
var stored:=0
var delivered:={}
var keys:={}
var vault:={}
var door: Node3D
var chest_point:=Vector3.INF
var next_check:=0.0
var temperature:={}
var stamina:={}
var load_kg:={}
var shelter:={}
var night:=""
var cycle:=-1
var aurora:=0.0
var night_level:=0.0
var repaired:=false
var storm:=0.0
var kills:={}
var completed:={}
var forced_weather:=""
var marked_loot:=false

func power(game,active: bool) -> void:
	var s=game.survival
	if active:
		for light in lights:
			if is_instance_valid(light): light.show()
		lights.clear()
	else:
		var buildings=s.district if is_instance_valid(s.district) else s.architecture
		if is_instance_valid(buildings):
			for lamp in buildings.find_children("*","Light3D",true,false):
				if lamp.visible:
					lights.append(lamp)
					lamp.hide()
	if is_instance_valid(s.district):
		s.district.city.powered=active
		if not active: s.district.city.selecting=false

func close(game) -> void:
	transport.reset(game)
	power(game,true)
	if is_instance_valid(actor): actor.queue_free()
	actor=null
	if forced_weather!="" and is_instance_valid(game.survival.weather):
		game.survival.weather.change_at=game.elapsed
	forced_weather=""
	current=""
	point=Vector3.INF
	stock=0
	repaired=false

func stop(game) -> void:
	close(game)
	if is_instance_valid(door): door.locked=false
	door=null
	vault={}
	if is_instance_valid(game.survival.weather):
		game.survival.weather._sky.set_shader_parameter("aurora",0.0)

func begin(game) -> void:
	stop(game)
	player_id=game.player.get_instance_id()
	warm=false
	rested=false
	deck=TYPES.duplicate()
	deck.shuffle()
	next=game.rng.randf_range(120,150)
	next_check=0
	stored=0
	night=""
	cycle=-1
	night_level=0
	aurora=0
	storm=0
	marked_loot=false
	chest_point=Vector3.INF
	for table in [keys,temperature,stamina,load_kg,shelter,kills,completed,delivered]: table.clear()
	for b in game.state_by_body: temperature[b]=100.0

func visible(game,a: Vector3,b: Vector3) -> bool:
	var ray:=PhysicsRayQueryParameters3D.create(a+Vector3.UP,b+Vector3.UP,1)
	return game.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()

func site(game,around: Vector3,max_distance: float) -> Vector3:
	var s=game.survival
	for p in s.drop_points:
		var d: float=p.distance_to(around)
		if d<12 or d>max_distance or not s.raid.available(s,p): continue
		if p.y>12 or s.raid.exits.any(func(exit): return exit.distance_to(p)<8): continue
		var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
		var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP,p-Vector3.UP*2,1))
		if hit.is_empty() or hit.normal.y<.95: continue
		var query:=PhysicsShapeQueryParameters3D.new()
		var shape:=BoxShape3D.new()
		shape.size=Vector3(2,2,2)
		query.shape=shape
		query.transform.origin=hit.position+Vector3.UP*1.1
		if space.intersect_shape(query,1).is_empty(): return hit.position
	return Vector3.INF

func crate(game,p: Vector3,label: String,items: Array) -> Dictionary:
	var box:=Cargo.box(game,p,"supply")
	var record:={"node":box,"owner":label,"items":items}
	game.crates.append(record)
	return record

func secure_room(game) -> void:
	var s=game.survival
	var winter:=is_instance_valid(s.district)
	var buildings=s.district if winter else s.architecture
	if not is_instance_valid(buildings): return
	var options: Array=buildings.doors.duplicate()
	options.shuffle()
	for entry in options:
		var center: Vector3=entry.global_position+Vector3.RIGHT*(1.0 if winter else .75)
		if center.distance_to(s.zone_origin)>s.start_radius*.79: continue
		var inside:=center+Vector3.FORWARD*2.8
		if game.state_by_body.keys().any(func(b):return b.position.distance_to(inside)<22): continue
		var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
		var floor_hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(inside+Vector3.UP,inside-Vector3.UP,1))
		if floor_hit.is_empty() or floor_hit.normal.y<.96 or not visible(game,inside,center+Vector3.FORWARD*.4): continue
		var room: Vector3=floor_hit.position
		var roof:=space.intersect_ray(PhysicsRayQueryParameters3D.create(room+Vector3.UP,room+Vector3.UP*7,1))
		if roof.is_empty(): continue
		door=entry
		door.locked=true
		chest_point=room
		vault=crate(game,room,"封存物资 · 1408",[{"id":"armor","clip":1000},{"id":"helmet","clip":500},{"id":"medkit","clip":0},{"id":"ammo","clip":0}])
		vault.locked=true
		break

func unlock(game) -> bool:
	if not is_instance_valid(door) or not door.locked: return false
	var p=game.player
	var entrance: Vector3=door.global_position+Vector3.RIGHT*.9
	if entrance.distance_to(p.position)>3.2: return false
	if p.position.z<entrance.z:
		# Never trap someone who entered via a second entrance or a map jump.
		door.locked=false
		door.toggle()
		return true
	if not keys.has(p):
		game.say("门牌 1408 · 在补给箱寻找铜钥匙")
		return true
	door.locked=false
	door.toggle()
	return true

func unseal(game,box: Dictionary) -> bool:
	if box.get("transport",false) and transport.path and not transport.stopped:
		game.say("停车后可取货")
		return false
	if not box.get("locked",false): return true
	if not keys.has(game.player):
		game.say("需要 1408 铜钥匙")
		return false
	box.locked=false
	keys.erase(game.player)
	if is_instance_valid(door): door.locked=false
	reward(game,game.player,"开启 1408 储藏室",350)
	return true

func loot(game,b,box: Dictionary) -> void:
	if box.get("key",false):
		box.erase("key")
		keys[b]=true
		if b==game.player:
			game.say("发现 1408 铜钥匙 · M 查看储藏室")
			game.survival.story.log_event(game,"找到 1408 铜钥匙")
	if b==game.player and not marked_loot:
		marked_loot=true
		game.survival.story.log_event(game,"首次搜集 · "+box.get("owner","物资"))
	if b==game.player and box.get("air",false) and not box.has("claimed"):
		box.claimed=true
		game.survival.story.log_event(game,"获得空投物资")

func reward(game,b,reason: String,cash: int) -> void:
	if game.state_by_body[b].pack_perks & 16: cash+=cash/10
	game.state_by_body[b].cash+=cash
	completed[b]=completed.get(b,0)+1
	if b==game.player:
		var text:="%s · +$%d"%[reason,cash]
		game.survival.story.log_event(game,text)
		game.say(text)

func start(game,kind: String,p: Vector3) -> void:
	close(game)
	current=kind
	ends=game.elapsed+TIME
	var s=game.survival
	var line: String=kind
	delivered.clear()
	kills.clear()
	match kind:
		"停电","黑市","医疗援助":
			point=p
			actor=game._world_item("",p)
			if kind=="停电":
				power(game,false)
				var terminal:=Cargo.box(game,p,"supply")
				terminal.reparent(actor)
				line="power"
			else:
				var model: Node3D=load("res://assets/maps/winter/npc/Male_Adult_01.scn").instantiate()
				actor.add_child(model)
				var animator: AnimationPlayer=model.find_children("*","AnimationPlayer",true,false)[0]
				animator.play("stroll")
				animator.seek(.25,true)
				animator.pause()
				var counter:=Cargo.box(game,p+Vector3.RIGHT*.75,"supply")
				counter.reparent(actor)
				stock=6
				line="market" if kind=="黑市" else "medic"
		"赏金": line="bounty"
		"暴风雪":
			line="snow"
			if is_instance_valid(s.weather):
				forced_weather="snow"
				s.weather.previous=s.weather.current
				s.weather.transition=game.elapsed
				s.weather.apply("snow")
				s.weather.change_at=ends
		"公路列车":
			if not transport.convoy(game,self):
				start(game,"黑市" if p.is_finite() else "赏金",p)
				return
			line="convoy"
		"飞机迫降":
			if not transport.airfield(game,self):
				start(game,"医疗援助" if p.is_finite() else "赏金",p)
				return
			line="landing"
		"紧急空投":
			if not s.cargo.flight.is_empty() or not s.cargo.launch(game,s.drop_points):
				start(game,"赏金",p)
				return
			line="cargo"
	s.story.log_event(game,kind+" 开始")
	s.radio.play_clip(game,"调度台",line)

func plan(game) -> void:
	var s=game.survival
	next=game.elapsed+game.rng.randf_range(136,170)
	if deck.is_empty(): return
	var kind: String=deck.back()
	var survivors:=0
	for f in game.state_by_body.values():
		if f.hp>0: survivors+=1
	if game.menu.survival_rule=="末日委托" and "赏金" in deck: kind="赏金"
	elif "医疗援助" in deck and (game.local.hp<350 or survivors*2<game.state_by_body.size()): kind="医疗援助"
	elif "赏金" in deck and s.horde.living.size()>=20: kind="赏金"
	if kind=="紧急空投" and s.cargo.next-game.elapsed<65: kind="黑市" if "黑市" in deck else "赏金"
	if kind not in deck: deck.pop_back()
	else: deck.erase(kind)
	var p:=site(game,game.player.position,155)
	if not p.is_finite(): p=site(game,s.zone_center,220)
	if not p.is_finite() and kind in ["黑市","停电","医疗援助"]: kind="赏金"
	start(game,kind,p)

func interact(game,b,key: int) -> bool:
	if not point.is_finite() or b.position.distance_to(point)>3.2 or not visible(game,b.position,point): return false
	var f=game.state_by_body[b]
	if current=="停电" and key==KEY_F and not repaired:
		repaired=true
		power(game,true)
		reward(game,b,"恢复供电",400)
		ends=game.elapsed+1
		return true
	if current not in ["医疗援助","黑市"]: return false
	var bag: Array=game.survival_bag if b==game.player else game.bot_bags.get_or_add(f,[])
	if current=="黑市" and b==game.player:
		if key==KEY_I and f.cash>=100:
			f.cash-=100
			stored+=100
			return true
		if key==KEY_O and stored>=100:
			f.cash+=100
			stored-=100
			return true
		if key==KEY_K and not delivered.has(b):
			for e in bag:
				if e.id=="medkit":
					bag.erase(e)
					delivered[b]=true
					var income:=preload("res://scripts/survival_inventory.gd").sale(game.catalog,e)
					f.cash+=income
					game.say("出售医疗包 · +$%d"%income)
					return true
			game.say("背包中需要一个医疗包")
			return true
	if key!=KEY_F: return false
	if delivered.get(b,false) and current=="医疗援助": return true
	var cost:=200 if current=="黑市" else 0
	var e:={"id":"armor" if cost else "medkit","clip":300 if cost else 0,"value":0}
	var auto_use: bool=b!=game.player and game.survival.useful(f,e.id,e.clip)
	if stock<=0 or f.cash<cost or (not auto_use and not game._store_entry(f,e)):
		if b==game.player: game.say("库存不足、现金不足或背包空间不足")
		return true
	if auto_use: game.survival.consume(f,e.id,e.clip)
	f.cash-=cost
	stock-=1
	if current=="医疗援助":
		f.scavenged+=1
		delivered[b]=true
	if b==game.player: game.say("已获得 "+game.survival.pack_name(e.id,e.clip))
	return true

func kill(game,b) -> void:
	if current!="赏金": return
	kills[b]=kills.get(b,0)+1
	if kills[b]==2: reward(game,b,"完成赏金委托",500)

func mass(game,b) -> float:
	var f=game.state_by_body[b]
	var bag: Array=game.survival_bag if b==game.player else game.bot_bags.get(f,[])
	var total:=float(f.armor>0)*4+float(f.helmet_hp>0)*1.5
	var items: Array=f.slots.values()
	for e in bag: items.append(e.id)
	var db=game.survival.homes
	for e in db.home(db.key_for(game,b)).get("safe",[]): items.append(e.id)
	for id in items:
		if id=="knife": continue
		var w: Dictionary=game.catalog.weapons.get(id,{})
		if w.get("slot")=="primary": total+=10 if id in ["m249","m134","mg3","m134_xmas"] else 3
		else: total+={"armor":4,"helmet":1.5,"ammo":1,"medkit":.5}.get(id,1)
	return total*.85 if f.pack_perks & 1 else total

func limit(b) -> int:
	return 25 if rested and b.get_instance_id()==player_id else 20

func speed(b) -> float:
	var overload:=clampf((load_kg.get(b,0)-limit(b))*.008,0,.22)
	var cold:=clampf((30-temperature.get(b,100))*.004,0,.12)
	return (1-overload)*(1-cold)

func check(game) -> void:
	var s=game.survival
	var cold_night: bool=s.brightness(fposmod(12+game.elapsed*24/420,24))<.11
	for b in game.state_by_body:
		var f=game.state_by_body[b]
		if f.hp<=0: continue
		load_kg[b]=mass(game,b)
		var temp: float=temperature.get(b,100)
		var running: bool=Vector2(b.velocity.x,b.velocity.z).length()>3.5
		var drain: float=1.0+load_kg[b]/limit(b)+maxf(30-temp,0)/30
		stamina[b]=clampf(stamina.get(b,100)+(-drain if running else 5.0),0,100)
		var inside:=false
		if cold_night or storm>0 or temp<100:
			var ray:=PhysicsRayQueryParameters3D.create(b.position+Vector3.UP*1.6,b.position+Vector3.UP*9,1)
			inside=not game.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
		var rate:=2.0 if inside else (1.0 if not cold_night else -.27)-storm*1.7
		if rate<0 and warm and b==game.player: rate*=.5
		if rate<0 and f.pack_perks & 2: rate*=.7
		temperature[b]=clampf(temp+rate,0,100)
		if inside or temperature[b]>65: shelter.erase(b)
		elif b!=game.player and temperature[b]<35 and not shelter.has(b):
			var buildings=s.district if is_instance_valid(s.district) else s.architecture
			if is_instance_valid(buildings):
				var best:=175.0
				for entry in buildings.doors:
					var d: float=b.position.distance_to(entry.global_position)
					if d<best and not entry.locked:
						best=d
						shelter[b]=entry.global_position+Vector3(.8,0,-2)
		if b==game.player or game.ai_paused or s.story.down.has(b) or s.allies.requests.has(b): continue
		if point.is_finite() and b.position.distance_to(point)<3 and (current!="黑市" or f.armor<300): interact(game,b,KEY_F)

func destination(game,b,goal: Vector3) -> Vector3:
	var s=game.survival
	if s.allies.requests.has(b) or s.allies.leaders.has(b): return goal
	if shelter.has(b): return shelter[b]
	if not point.is_finite() or b.position.distance_to(point)>150: return goal
	if current=="停电" and not repaired and s.story.objectives.get(b)=="探索": return point
	if stock<=0: return goal
	var f=game.state_by_body[b]
	if current=="医疗援助" and f.hp<650 and not delivered.has(b): return point
	if current=="黑市" and f.armor<300 and f.cash>=200: return point
	return goal

func tick(game,dt: float) -> void:
	if game.elapsed>=300:
		rested=false
		warm=false
	if current!="" and game.elapsed>=ends: close(game)
	if current!="": transport.tick(game,self)
	if game.elapsed>=next and game.elapsed<840: plan(game)
	storm=move_toward(storm,1.0 if current=="暴风雪" else (.58 if game.menu.survival_rule=="极限寒冬" else 0.0),dt/12)
	var hour:=fposmod(12+game.elapsed*24/420,24)
	var day:=floori((game.elapsed+210)/420)
	if hour>=18 and cycle!=day:
		cycle=day
		night=["普通","满月","极光","普通","满月","普通","极光"].pick_random()
		if night!="普通": game.survival.story.log_event(game,night+"之夜")
	if hour>=5 and hour<17: night=""
	var weight:=smoothstep(18,20,hour) if hour>=12 else 1.0-smoothstep(4,5,hour)
	aurora=weight if night=="极光" else 0
	night_level=weight*(.065 if night=="满月" else (.045 if night=="极光" else 0.0))
	if game.elapsed>=next_check:
		next_check=game.elapsed+1
		check(game)

func hint(game) -> String:
	var b=game.player
	var text:=""
	if current!="":
		text="%s %ds"%[current,maxi(0,ceili(ends-game.elapsed))]
		if current=="公路列车":
			text+=" · "+("停靠中 · L 上下车" if transport.stopped else "行驶中")
			if transport.riding: text+=" · 已搭乘"
		if current=="赏金": text+=" · 击败 %d/2"%mini(2,kills.get(b,0))
		if point.is_finite():
			var d: float=b.position.distance_to(point)
			text+="  [M] %.0fm"%d
			if d<=3.2:
				match current:
					"停电": text+="　F 恢复供电"
					"黑市": text+="　F 买护甲 $200 ×%d　K 卖医疗包　I 存 O 取 $100 · 余额 $%d"%[stock,stored]
					"医疗援助": text+="　F 领取医疗包 · 余 %d"%stock
	if stored>0: text+="　暂存 $%d · 撤离点 O 取回"%stored
	if keys.has(b): text+="　铜钥匙 1408 [M]"
	if temperature.get(b,100)<65: text+="　体温 %d"%temperature[b]
	if load_kg.get(b,0)>limit(b): text+="　超重 %.1fkg"%load_kg[b]
	return text
