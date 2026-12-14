extends RefCounted

const REQUIRED := 3
const CASH := 600
const WAIT := 5.0
const RADIUS := 5.0
var exits: Array[Vector3]=[]
var markers := []
var timers := {}
var seekers := {}

func reset() -> void:
	for node in markers:
		if is_instance_valid(node): node.queue_free()
	markers.clear()
	exits.clear()
	timers.clear()
	seekers.clear()

const COUNT:=4
const OPEN_AT:=300.0
const LOCKED_COLOR:=Color("#a4b5cf")
const OPEN_COLOR:=Color("#45f7ad")
var ring_material:=StandardMaterial3D.new()

func begin(game,s) -> void:
	# Use walkable ground, with room for the marker and no roof or wall at its center.
	var points: Array=s.drop_points.duplicate()
	points.shuffle()
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var query:=PhysicsShapeQueryParameters3D.new()
	var clearance:=BoxShape3D.new()
	clearance.size=Vector3(5,5,5)
	query.shape=clearance
	query.collision_mask=1
	var candidates: Array[Vector3]=[]
	for point in points:
		if point.y>12: continue
		var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP,point-Vector3.UP*2,1))
		if hit.is_empty() or hit.normal.y<.97 or not hit.collider is StaticBody3D: continue
		query.transform.origin=hit.position+Vector3.UP*2.85
		if not space.intersect_shape(query,1).is_empty(): continue
		candidates.append(hit.position)
		if candidates.size()>=128: break
	# Relax spacing on small maps instead of dropping an exit.
	for pool in [candidates,points,s.spots]:
		for spacing in [240.0,120.0,60.0,2.1*RADIUS]:
			for p in pool:
				if exits.any(func(q):return Vector2(q.x-p.x,q.z-p.z).length()<spacing): continue
				exits.append(p)
				if exits.size()==COUNT: break
			if exits.size()==COUNT: break
		if exits.size()==COUNT: break
	ring_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_material.albedo_color=LOCKED_COLOR
	var ring:=TorusMesh.new()
	ring.inner_radius=RADIUS-.28
	ring.outer_radius=RADIUS
	ring.material=ring_material
	for p in exits:
		var marker:=MeshInstance3D.new()
		marker.mesh=ring
		game.add_child(marker)
		marker.position=p+Vector3.UP*.16
		markers.append(marker)

func is_open(game) -> bool:
	return game.elapsed>=OPEN_AT and game.elapsed<game.survival.MATCH_SECONDS

func schedule(game) -> String:
	if game.elapsed>=game.survival.MATCH_SECONDS: return "撤离结束"
	if is_open(game): return "%d 个撤离点已开放"%exits.size()
	var remaining:=ceili(OPEN_AT-game.elapsed)
	return "撤离开放倒计时 %02d:%02d"%[remaining/60,remaining%60]

func nearest(_game,body) -> Vector3:
	var best:=Vector3.INF
	for p in exits:
		if body.position.distance_squared_to(p)<body.position.distance_squared_to(best): best=p
	return best

func eligible(f,body) -> bool:
	return f.scavenged>=REQUIRED or f.cash-int(body.get_meta("start_cash",0))>=CASH

func restriction(game,body) -> String:
	match game.menu.survival_rule:
		"末日委托":
			if not game.survival.events.completed.has(body): return "完成委托或开启 1408"
		"势力争霸","和平统一":
			var faction: String=game.state_by_body[body].faction
			for other in game.state_by_body.values():
				if other.hp>0 and other.faction!=faction: return "成为唯一势力"
			if game.menu.survival_rule=="和平统一" and game.state_by_body[body].kills_pvp>0: return "已击败参赛者，和平目标失败"
	return ""

func can_extract(game,body) -> bool:
	return is_open(game) and eligible(game.state_by_body[body],body) and restriction(game,body)==""

func wants_out(game,body) -> bool:
	var f=game.state_by_body[body]
	if game.survival.story.down.has(body) or game.survival.story.aid_target(game,body) or not can_extract(game,body) or game.survival.allies.requests.has(body): return false
	if game.survival.allies.leaders.has(body):
		var leader=game.survival.allies.leaders[body]
		if leader==game.player: return false
		return seekers.has(leader)
	var delay: float=120+game.survival.allies.traits[body].exploration*40
	match game.survival.story.objectives.get(body,""):
		"生存": delay=90
		"探索": delay=375
		"领袖": delay=320
	if game.elapsed>=delay or f.hp<300:
		seekers[body]=true
	return seekers.has(body)

func near(body,p: Vector3) -> bool:
	return absf(body.position.y-p.y)<2.5 and Vector2(body.position.x-p.x,body.position.z-p.z).length()<=RADIUS

func hint(game) -> String:
	var body=game.player
	var f=game.local
	var p:=nearest(game,body)
	var angle := wrapf(rad_to_deg(atan2(body.position.x-p.x,body.position.z-p.z)-body.rotation.y),-180,180)
	var dir := "←" if angle>20 else ("→" if angle< -20 else "↑")
	var status := "搜集 %d/%d 或净赚 $%d/%d"%[f.scavenged,REQUIRED,maxi(0,f.cash-body.get_meta("start_cash",0)),CASH]
	var rule:=restriction(game,body)
	if rule!="": status+=" · "+rule
	elif eligible(f,body) and not is_open(game): status="物资达标，等待开放"
	elif eligible(f,body): status="按住 E 撤离 %.1f / 5 秒"%timers.get(body,0.0) if near(body,p) else "已满足撤离条件"
	if game.menu.survival_rule!="自由撤离": status=game.menu.survival_rule+" · "+status
	return "%s　撤离点 %s %.0fm [M]　头盔 %d"%[status,dir,body.position.distance_to(p),f.helmet_hp]

func tick(game,delta: float) -> void:
	ring_material.albedo_color=OPEN_COLOR if is_open(game) else LOCKED_COLOR
	if not is_open(game):
		timers.clear()
		return
	delta=minf(delta,game.elapsed-OPEN_AT)
	for body in game.state_by_body:
		var f=game.state_by_body[body]
		if f.hp<=0 or f.extracted: continue
		var human: bool=body==game.player
		if not human and game.ai_paused: continue
		var active: bool=Input.is_physical_key_pressed(KEY_E) and not (game.menu.visible or game.bag_panel.visible or game.map_open or game.live_watch) if human else wants_out(game,body)
		if game.survival.story.down.has(body) or not active or not can_extract(game,body) or not near(body,nearest(game,body)):
			timers.erase(body)
			continue
		timers[body]=timers.get(body,0.0)+delta
		if timers[body]>=WAIT:
			extract(game,body)
			if game.phase!="active": return

func extract(game,body) -> void:
	if game.phase!="active" or game.elapsed>=game.survival.MATCH_SECONDS or not game.state_by_body.has(body): return
	var f=game.state_by_body[body]
	if game.survival.story.down.has(body) or f.hp<=0 or f.extracted or not can_extract(game,body) or not near(body,nearest(game,body)): return
	timers.erase(body)
	if body==game.player and game.survival.events.stored>0:
		game.say("还有暂存现金，请在撤离点按 O 取回")
		return
	if not game.survival.homes.deposit(game,body):
		game.say("仓库写入失败，请重新尝试撤离")
		return
	var allies=game.survival.allies
	for b in allies.leaders.keys():
		if allies.leaders[b]!=body: continue
		if not game.survival.story.down.has(b) and near(b,nearest(game,body)) and can_extract(game,b):
			extract(game,b)
			if body==game.player and game.state_by_body[b].extracted:
				game.survival.story.memory(game,b,"共同撤离",10,2)
		else:
			allies.leaders.erase(b)
			game.state_by_body[b].faction="FFA_%d"%b.get_instance_id()
	if body==game.player:
		game.finish_round("ffa","撤离成功")
		return
	allies.leaders.erase(body)
	f.hp=0
	body.stop()
	game._set_alive_collision(body,false)
	game.say("%s 已撤离"%game.catalog.roles[f.role_id].name)
