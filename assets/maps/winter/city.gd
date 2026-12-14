extends Node3D

const Traffic = preload("res://scripts/foundry/traffic.gd")
const REPORT_CHANCE := .5
const STOREY := 3.6
var traffic := Traffic.new()
var streets: Array[Curve3D] = []
var powered:=true
var lifts := []
var decks := {}
var cabin: Node3D
var selecting := false
var riding := false
var lift_base := Vector3.ZERO
var destination := 0
var wanted := 0.0
var patrol: Node3D
var officer: CharacterBody3D
var suspect: CharacterBody3D
var officer_hp := 30
var calls := []
var encounters := {}
var search_point := Vector3.ZERO
var cooldown := 0.0
const AI_CHANCE := .10
# 车辆总数上限：车越多每帧移动和碰撞越多。
const MAX_VEHICLES := 5
var spawned := 0
var path: Curve3D
var distance := 0.0
var stop_at := 0.0
var beacons := []
var active := false
var district: Node

func build(parent: Node) -> void:
	district = parent
	add_child(traffic)
	for id in ["van","viper","truck","viper"]:
		var car := Node3D.new()
		var geometry: Node3D = load("res://assets/maps/winter/library/"+id+".scn").instantiate()
		car.add_child(geometry)
		geometry.owner = car
		match id:
			"van":
				geometry.rotation.y = PI/2
				geometry.scale = Vector3.ONE*.82
			"viper": geometry.position = Vector3(0,.5,1.6)
			"truck":
				geometry.scale = Vector3.ONE*.81
				geometry.position.y = 1.3
		var packed := PackedScene.new()
		packed.pack(car)
		traffic.models.append(packed)
		car.free()
	for road in parent.PLAN.data.roads:
		var line: Array = road[1]
		var curve := Curve3D.new()
		curve.up_vector_enabled = false
		var lanes := PackedVector3Array()
		for i in line.size():
			var row: Array = line[i]
			var p := Vector3(row[0],row[1],row[2])
			curve.add_point(p)
			var prev: Array = line[maxi(0,i-1)]
			var next: Array = line[mini(line.size()-1,i+1)]
			var side := Vector3(next[2]-prev[2],0,prev[0]-next[0]).normalized()
			lanes.append(p+side*1.53)
		streets.append(curve)
		for i in range(line.size()-1,-1,-1):
			lanes.append(curve.get_point_position(i)*2-lanes[i])
		# 车辆总数有上限，超出预算的路不再登记车队。
		var count := mini(clampi(roundi(curve.get_baked_length()/58),2,22), MAX_VEHICLES - spawned)
		if count > 0:
			traffic.add_route(lanes,count,9+streets.size()%5,streets.size())
			spawned += count
	traffic.set_running(false)
	cabin = Node3D.new()
	add_child(cabin)
	traffic._box(cabin,traffic._finish_material("#4e6377",.4),Vector3(0,-.08,0),Vector3(2.6,.16,2.6))
	traffic._box(cabin,traffic._finish_material("#fff1bb",.4),Vector3(0,2.63,0),Vector3(2.6,.1,2.6))
	for side in [-1,1]:
		traffic._box(cabin,traffic._finish_material("#445665",.5),Vector3(0,1.29,side*1.12),Vector3(2.4,2.62,.12))
		traffic._box(cabin,traffic._finish_material("#384e5c",.4),Vector3(side*1.19,1.29,0),Vector3(.1,2.62,2.4))
		traffic._box(cabin,traffic._finish_material("#dbb067",.25),Vector3(0,1.05,side*1.02),Vector3(2.32,.06,.06))
	close_cabin()

func add_lift(base: Vector3, levels: int) -> void:
	lifts.append([base,levels])
	decks[base] = []
	for floor_index in levels+1:
		var p := base+Vector3.UP*STOREY*floor_index
		if floor_index>0:
			var deck := MeshInstance3D.new()
			var floor_mesh := BoxMesh.new()
			floor_mesh.size = Vector3(3.1,.24,3.1)
			floor_mesh.material = district._material(6)
			deck.mesh = floor_mesh
			deck.position = p-Vector3.UP*.12
			add_child(deck)
			deck.create_trimesh_collision()
			decks[base].append(deck)
		for side in [-1,1]:
			district._box(p+Vector3(side*1.45,1.75,0),Vector3(.16,3.5,3),9)
			district._box(p+Vector3(side*.66,1.32,1.32),Vector3(1.3,2.64,.12),1,false)
		district._box(p+Vector3(0,1.77,1.45),Vector3(3,3.54,.14),9)

		district._box(p+Vector3(0,2.86,1.31),Vector3(2.75,.32,.14),10,false)
		district._box(p+Vector3(1.1,1.24,1.22),Vector3(.16,.34,.12),13,false)
		var signboard := Label3D.new()
		signboard.rotation.y = PI
		signboard.text = "LIFT   •   %02d   [F]" % (floor_index+1) if floor_index<levels else "ROOF   [F]"
		signboard.pixel_size = .008
		signboard.font_size = 32
		signboard.position = p+Vector3(0,2.85,1.21)
		add_child(signboard)

func nearby(pos: Vector3) -> Array:
	for lift in lifts:
		var delta: Vector3 = pos-lift[0]
		var level := roundi(delta.y/STOREY)
		if level>=0 and level<=lift[1] and absf(delta.y-level*STOREY)<.6 and absf(delta.x)<1.36 and absf(delta.z)<1.35:
			return [lift[0],lift[1],level]
	return []

func interact(player: CharacterBody3D,key: int) -> bool:
	if riding: return true
	if not selecting and key != KEY_F: return false
	var lift := nearby(player.position)
	if lift.is_empty():
		selecting = false
		return false
	if not powered: return true
	if not selecting:
		selecting = true
		destination = (lift[2]+1)%(lift[1]+1)
	elif key == KEY_ESCAPE: selecting = false
	elif key in [KEY_UP,KEY_DOWN]:
		destination = posmod(destination+(1 if key==KEY_UP else -1),lift[1]+1)
	elif key == KEY_F:
		selecting = false
		if destination != lift[2]:
			lift_base = lift[0]
			cabin.position = lift_base+Vector3.UP*(lift[2]*STOREY)
			for deck in decks[lift_base]: deck.hide()
			cabin.show()
			player.velocity = Vector3.ZERO
			riding = true
	return true

func hint(pos: Vector3,player: CharacterBody3D) -> String:
	var text := "　★ 通缉 %d 秒" % ceili(wanted) if wanted>0 and suspect == player else ""
	if selecting or riding:
		var lift := nearby(pos)
		var label := "屋顶" if not lift.is_empty() and destination==lift[1] else "%d 层" % (destination+1)
		return text+("　电梯运行中" if riding else "　↑↓ 选层　%s　[F] 确认　Esc 取消" % label)
	if not nearby(pos).is_empty(): return text+("　[F] 乘电梯" if powered else "　电梯停电 · 请走楼梯")
	return text+"　[F] 门 / 手电筒"

func reset() -> void:
	selecting = false
	riding = false
	close_cabin()
	calls.clear()
	encounters.clear()
	for walker in district.walkers:
		walker.hp = 100
		walker.body.collision_layer = 4
		walker.actor.rotation.x = 0
		walker.actor.show()
	for door in district.doors: door.reset_door()
	clear_report()

func clear_report() -> void:
	wanted = 0
	for actor in [patrol,officer]:
		if is_instance_valid(actor): actor.queue_free()
	patrol = null
	officer = null
	beacons.clear()
	suspect = null

func consider(game,bot: CharacterBody3D,melee: bool) -> void:
	if game.elapsed < bot.get_meta("next_resident_check",-1.0): return
	bot.set_meta("next_resident_check",game.elapsed+.25)
	if not encounters.has(bot): encounters[bot] = {}
	var seen: Dictionary = encounters[bot]
	for walker in district.walkers:
		var npc: CharacterBody3D = walker.body
		var dist := bot.position.distance_squared_to(npc.position)
		if dist>625 or walker.hp<=0:
			seen.erase(npc)
			continue
		if dist>400 or (seen.has(npc) and not seen[npc]): continue
		if not bot.has_sight(npc): continue
		if not seen.has(npc): seen[npc] = game.rng.randf()<AI_CHANCE
		if not seen[npc]: continue
		if melee and dist>2.5: continue
		game._shoot(bot,(npc.position+Vector3.UP*.93-bot.position-Vector3.UP*1.35).normalized())
		return

func hurt(game,body: Node,amount: int,attacker: CharacterBody3D) -> void:
	if body==officer:
		officer_hp -= amount
		if officer_hp<=0:
			officer.collision_layer = 0
			officer.action("death")
			game.effects.append({"node":officer,"kind":"patrol","time":5.0})
			officer = null
			clear_report()
			report(game,attacker)
		else: officer.action("hurt")
		return
	var walker: Dictionary = district.walkers[body.get_meta("resident")]
	if walker.hp<=0: return
	walker.hp -= amount
	if walker.hp>0: return
	body.collision_layer = 0
	walker.anim.speed_scale = 0
	walker.actor.rotation.x = PI*.5
	report(game,attacker)

func report(game,attacker: CharacterBody3D) -> void:
	if game.rng.randf()>=REPORT_CHANCE: return
	if suspect==attacker:
		wanted = 60
		search_point = attacker.position
	elif not calls.has(attacker):
		if attacker==game.player:
			if is_instance_valid(suspect): calls.append(suspect)
			clear_report()
			suspect = attacker
			dispatch(attacker.position)
			game.say("目击者报警，警车正在赶来")
		else:
			calls.append(attacker)

func dispatch(pos: Vector3) -> void:
	wanted = 60
	search_point = pos
	if is_instance_valid(patrol): return
	var nearest := INF
	for street in streets:
		var point := street.get_closest_point(pos)
		var cost := point.distance_squared_to(pos)
		if cost < nearest:
			path = street
			nearest = cost
			stop_at = street.get_closest_offset(pos)
	distance = stop_at-95 if stop_at>=95 else minf(stop_at+95,path.get_baked_length())
	patrol = preload("res://assets/maps/winter/library/patrol.scn").instantiate()
	add_child(patrol)
	for side in [-1,1]:
		var lamp := traffic._finish_material("#167aff" if side==1 else "#ff3525",.2)
		lamp.emission_enabled = true
		lamp.emission = lamp.albedo_color
		beacons.append(lamp)
		var flash := OmniLight3D.new()
		flash.light_color = lamp.albedo_color
		flash.position = Vector3(.43*side,1.8,0)
		flash.omni_range = 3
		patrol.add_child(flash)
		flash.set_meta("beacon",beacons.size()-1)
	patrol.position = path.sample_baked(distance)

func tick(game,delta: float) -> void:
	if game.local.hp<=0:
		if suspect == game.player: clear_report()
		selecting = false
		riding = false
		close_cabin()
	if riding:
		var goal_y := lift_base.y+destination*STOREY
		cabin.position.y = move_toward(cabin.position.y,goal_y,4.5*delta)
		game.player.position = cabin.position+Vector3.UP*.045
		if is_equal_approx(cabin.position.y,goal_y):
			riding = false
			close_cabin()
	if game.ai_paused: return
	if not is_instance_valid(suspect) and not calls.is_empty():
		var next = calls.pop_front()
		if game.state_by_body.has(next) and game.state_by_body[next].hp>0:
			suspect = next
			dispatch(suspect.position)
	if wanted<=0: return
	if not game.state_by_body.has(suspect) or game.state_by_body[suspect].hp<=0:
		clear_report()
		return
	wanted -= delta
	if wanted<=0:
		if suspect==game.player: game.say("通缉解除")
		clear_report()
		return
	for i in 2: beacons[i].emission_energy_multiplier = 5 if int(wanted*6)%2==i else .1
	for node in patrol.get_children():
		if node is OmniLight3D: node.light_energy = beacons[node.get_meta("beacon")].emission_energy_multiplier
	if not is_instance_valid(officer):
		distance = move_toward(distance,stop_at,15*delta)
		var point := path.sample_baked(distance)
		if patrol.position.distance_squared_to(point)>.00001: patrol.look_at(point,Vector3.UP,true)
		patrol.position = point
		if is_equal_approx(distance,stop_at):
			officer = preload("res://scripts/bot.gd").new()
			add_child(officer)
			officer_hp = 30
			officer.position = point+patrol.basis.x*1.6+Vector3.UP*.15
			officer.animations = {"idle":"aim","aim":"aim","run":"run","death":"death","hurt":"hurt","shoot":"shoot"}
			officer.setup(game.routes,"res://assets/maps/winter/npc/Police_Male_01.scn",game.catalog.weapons.usp.held,game.rng.randi())
			officer.model.position = Vector3.ZERO
			officer.model.rotation.y = PI
			_attach_patrol_prop(officer.held)
			officer.set_meta("patrol",true)
			officer.easy = true
			officer.profile = {"skill":20}
			officer.reaction_time = .8
			officer.movement_speed = 3.7
			cooldown = .8
			var tag := Label3D.new()
			tag.text = "POLICE"
			tag.position.y = 2
			tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			officer.add_child(tag)
		return
	district.assist(officer)
	cooldown -= delta
	if officer.has_sight(suspect):
		search_point = suspect.position
	elif officer.position.distance_to(search_point)<2:
		var neighbors = game.routes.graph.get_point_connections(game.routes.area_at(search_point))
		if neighbors.size()>0: search_point = game.routes.graph.get_point_position(neighbors[game.rng.randi()%neighbors.size()])
	if not officer.tick(delta,suspect,search_point,false): return
	if officer.position.distance_to(suspect.position)<1.2:
		game._damage(officer,suspect,10000,false)
		if suspect==game.player: game.say("被捕，本回合出局")
		clear_report()
		return
	if cooldown>0: return
	cooldown = 1.15
	officer.action("shoot")
	game._play_sound(officer,game.catalog.weapons.usp.sounds.shoot)
	var eye := officer.position+Vector3.UP*1.35
	var aim: Vector3 = (suspect.position+Vector3.UP-eye).normalized()+officer.basis.x*officer.aim_error.x+Vector3.UP*officer.aim_error.y
	var ray := PhysicsRayQueryParameters3D.create(eye,eye+aim*20)
	ray.exclude = [officer.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.get("collider")==suspect: game._damage(officer,suspect,7,false,hit.position,aim)


func close_cabin() -> void:
	cabin.hide()
	for deck in decks.get(lift_base,[]): deck.show()

# The Rocketbox skeleton uses centimetres and a different hand bind pose.
func _attach_patrol_prop(held: Node3D) -> void:
	var skeleton: Skeleton3D = held.owner_skeleton
	var socket := BoneAttachment3D.new()
	skeleton.add_child(socket)
	socket.bone_name = "Bip01 R Hand"
	var wrist := held.get_parent_node_3d().global_transform.affine_inverse() * skeleton.global_transform * skeleton.get_bone_global_pose(socket.bone_idx)
	var prop_pose := Transform3D(Basis(Vector3.UP,PI*.5),Vector3(.056,.105,-.68))
	held.pairs.clear()
	held.set_process(false)
	held.weapon_skeleton.reset_bone_poses()
	held.reparent(socket,false)
	held.transform = wrist.affine_inverse() * prop_pose
