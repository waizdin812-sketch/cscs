extends RefCounted

# Separate from state_by_body: never occupies a survivor seat or runs infection rules.
const Bot=preload("res://scripts/bot.gd")
const GRACE := 60.0
# First forward sweep in each model's ref_shoot_knife animation, in seconds.
const CONTACT := {"deimos":.16,"speed":.25,"tank":.20,"heavy":.25,"pc":.36,"heal":.35}
var pending:=0
var next_wave := GRACE
var living := {}
var fallen := {}
const NO_TEAM: Array[CharacterBody3D]=[]

func reset() -> void:
	for b in living.keys()+fallen.keys():
		if is_instance_valid(b): b.queue_free()
	living.clear()
	fallen.clear()
	next_wave=GRACE
	pending=0

func spawn(game,position: Vector3,kind: String) -> CharacterBody3D:
	var c: Dictionary=game.catalog.bio.classes[kind]
	var b:=Bot.new()
	game.add_child(b)
	b.position=position
	b.set_meta("survival_zombie",c.name)
	b.animations=c.animations.duplicate()
	b.setup(game.routes,c.model,"",game.rng.randi())
	b.movement_speed=float(c.speed)*game.GOLD_SRC_UNIT
	b.collision_mask=3
	b.reaction_time=.25
	if b.animation: b.animation.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
	living[b]={"contact":CONTACT.get(kind,.25),"swing":null,"stagger":0.0,"multiplier":c.knockback,"hp":450 if kind=="heavy" else 260,"target":null,"next":0.0,"attack":0.0,"sounds":c.sounds,"idle":game.elapsed}
	return b

func wave(game,stagger:=false) -> void:
	var humans: Array=game.state_by_body.keys().filter(func(b):return game.state_by_body[b].hp>0)
	if humans.is_empty(): return
	var count:=mini(32-living.size(),clampi(ceili(humans.size()/4.0),3,10))
	if stagger:
		if pending==0: pending=count
		count=mini(1,pending)
		pending-=count
	var graph: AStar3D=game.routes.graph
	var types: Array=game.catalog.bio.classes.keys()
	for i in count:
		for attempt in 32:
			var anchor: Vector3=humans.pick_random().position
			var guess: Vector3=anchor+Vector3.RIGHT.rotated(Vector3.UP,game.rng.randf()*TAU)*game.rng.randf_range(22,55)
			var id:int=game.routes.area_at(guess)
			if id<0 or game.routes.transit_only.has(id) or graph.get_point_connections(id).size()<2: continue
			var p:=graph.get_point_position(id)+Vector3.UP*.1
			var cam: Camera3D=game.third_person_camera if game.third_person_mode else game.camera
			if cam.is_position_in_frustum(p) or cam.is_position_in_frustum(p+Vector3.UP) or cam.is_position_in_frustum(p+Vector3.UP*1.9): continue
			if p.distance_to(anchor)>68 or humans.any(func(b):return b.position.distance_squared_to(p)<196): continue
			if living.keys().any(func(b):return b.position.distance_squared_to(p)<4): continue
			var test:=PhysicsShapeQueryParameters3D.new()
			var hull:=CapsuleShape3D.new()
			hull.radius=.32
			hull.height=1.8
			test.shape=hull
			test.transform.origin=p+Vector3.UP*.91
			if not game.get_world_3d().direct_space_state.intersect_shape(test,1).is_empty(): continue
			spawn(game,p,types.pick_random())
			break

func hurt(game,b,attacker,amount: int,direction:=Vector3.ZERO,weapon: Dictionary={},point:=Vector3.INF) -> void:
	if not living.has(b): return
	var data: Dictionary=living[b]
	if amount>0 and b.position.distance_squared_to(game.camera.global_position)<14400:
		game._spray(point if point.is_finite() else b.position+Vector3.UP*1.25,direction,true)
	data.hp-=amount
	if data.hp>0:
		data.swing=null
		if not weapon.is_empty():
			var push: Vector3=game.bio.impact_push(direction,weapon,data.multiplier)
			if not push.is_zero_approx():
				data.stagger=maxf(data.stagger,game.bio.impact_time(push))
				b.impact_velocity=(b.impact_velocity+push).limit_length(6.0)
		b.action("hurt")
		game._play_sound(b,data.sounds.hurt)
		return
	b.stop()
	b.collision_layer=0
	b.collision_mask=0
	b.action("death")
	game._play_sound(b,data.sounds.death)
	living.erase(b)
	fallen[b]=game.elapsed+4
	if game.state_by_body.has(attacker):
		var f=game.state_by_body[attacker]
		var review=game.survival.story.review
		review.add(game,"尸群",attacker,null,"击败僵尸 · +$200")
		if review.people.has(review.key(game,attacker)): review.people[review.key(game,attacker)].zombies+=1
		game.survival.events.kill(game,attacker)
		f.cash+=200
		f.kills+=1
		if attacker==game.player: game.say("击败僵尸 · +$200")

func tick(game,dt: float) -> void:
	if game.ai_paused or game.elapsed<GRACE: return
	if game.elapsed>=next_wave:
		wave(game,true)
		if next_wave==GRACE: game.say("僵尸已出现 · 不会感染，注意生命值")
		next_wave=game.elapsed+24
	elif pending>0: wave(game,true)
	for b in fallen.keys():
		if game.elapsed>=fallen[b]:
			fallen.erase(b)
			b.queue_free()
	for b in living.keys():
		var data: Dictionary=living[b]
		if not data.swing and game.elapsed>=data.next:
			data.next=game.elapsed+.45
			data.target=null
			var best:=75.0*75.0
			for human in game.state_by_body:
				if game.state_by_body[human].hp<=0 or game.survival.story.down.has(human): continue
				var d: float=b.position.distance_squared_to(human.position)
				if d<best:
					best=d
					data.target=human
			if data.target: data.idle=game.elapsed
			elif game.elapsed-data.idle>40:
				living.erase(b)
				b.queue_free()
				continue
		var victim: CharacterBody3D=data.target
		if victim and (game.state_by_body[victim].hp<=0 or game.survival.story.down.has(victim)): victim=null
		if victim and b.position.distance_to(victim.position)<2:
			b._face(victim.position-b.position,dt)
		b.staggered=data.stagger>0
		data.stagger=maxf(0,data.stagger-dt)
		var far: bool=b.position.distance_squared_to(game.camera.global_position)>14400
		if b.animation and (Engine.get_physics_frames()+b.get_instance_id())%6==0:
			b.animation.active=not far or game.live_watch or game.camera.is_position_in_frustum(b.position+Vector3.UP)
		if far and b.is_on_floor() and not data.swing and not b.staggered and (not victim or b.position.distance_squared_to(victim.position)>144) and b.deferred_move<.04 and (Engine.get_physics_frames()+b.get_instance_id())%3!=0:
			b.deferred_move+=dt
			continue
		var step: float=dt+b.deferred_move
		b.deferred_move=0
		var attack: bool=b.tick(step,victim,victim.position if victim else Vector3.INF,true,NO_TEAM,step/maxf(.0001,dt))
		if data.swing:
			if b.staggered or victim!=data.swing or b.last_action!="shoot":
				data.swing=null
			elif game.elapsed>=data.hit_at:
				data.swing=null
				if b.position.distance_to(victim.position)<=Bot.MELEE_RANGE and b.has_sight(victim):
					game._play_sound(b,data.sounds.hit)
					game._damage(b,victim,100,false)
					if game.phase!="active": return
		elif attack and victim and game.elapsed>=data.attack:
			data.attack=game.elapsed+1.1
			data.swing=victim
			data.hit_at=game.elapsed+data.contact
			b.action("shoot",data.contact+.30)

# Separate locomotion from aim. Keep backing up through a reload or a turn.
func respond(game,body,f,nearest_rival: float) -> void:
	var previous: Vector3=body.retreat_direction
	body.retreat_direction=Vector3.ZERO
	if living.is_empty() or f.blind>0: return
	var target: CharacterBody3D
	var closest:=3600.0
	var pressure:=Vector3.ZERO
	for z in living:
		var diff: Vector3=body.position-z.position
		var d:=diff.length_squared()
		if d>=closest and d>256: continue
		if d>256 and d>=nearest_rival: continue
		if not body.point_visible(z.position+Vector3.UP,z,d<100): continue
		if game._smoke_between(body.position+Vector3.UP,z.position+Vector3.UP): continue
		diff.y=0
		if d<=256: pressure+=diff/maxf(d,1)
		if d<closest:
			target=z
			closest=d
	if not target: return
	var fleeing: bool=game.survival.allies.requests.has(body)
	if not fleeing and (not f.reloading or closest<100):
		var best:=0.0
		var choice: String=""
		for slot in ["primary","primary2","secondary"]:
			var id: String=f.slots.get(slot,"")
			if id=="": continue
			var rounds: int=f.clips.get(id,0)
			if rounds<=0 and f.reserve.get(f.ammo_type(id),0)<=0: continue
			var w: Dictionary=game.catalog.weapons[id]
			var score: float=game.bio.impact_push(Vector3.RIGHT,w,living[target].multiplier).length()
			if rounds<=0:
				if f.reloading: continue
				score=.1
			if id==f.active: score*=1.15
			if score>best:
				best=score
				choice=id
		if choice!="" and choice!=f.active:
			f.equip(choice)
			game._bot_visual(body)
	var armed: bool=not fleeing and f.definition().slot in ["primary","secondary"]
	if closest<256:
		var away: Vector3=body.position-target.position
		away.y=0
		body.retreat_direction=escape_direction(game,body,(away.normalized()+pressure.normalized()*.6).normalized(),previous)
	if armed or (not fleeing and closest<3.3):
		body.set_meta("bot_target",target)
	elif closest<256:
		body.remove_meta("bot_target")

func escape_direction(game,body,away: Vector3,previous: Vector3) -> Vector3:
	var space: PhysicsDirectSpaceState3D=body.get_world_3d().direct_space_state
	var best:=-INF
	var result:=Vector3.ZERO
	for angle in [0,45,-45,85,-85,120,-120]:
		var dir:=away.rotated(Vector3.UP,deg_to_rad(angle))
		if body.test_move(body.global_transform,dir*1.6): continue
		var p: Vector3=body.position+dir*1.6
		var floor_check:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.45,p-Vector3.UP*1.3,1)
		if space.intersect_ray(floor_check).is_empty(): continue
		var score:=dir.dot(away)+.3*dir.dot(previous)
		if score>best:
			best=score
			result=dir
	return result
