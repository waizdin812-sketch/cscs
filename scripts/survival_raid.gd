extends RefCounted

const REQUIRED := 3
const CASH := 600
const WAIT := 10.0
const RADIUS := 6.5
var exits: Array[Vector3]=[]
var markers := []
var timers := {}
var timer_sites := {}
var seekers := {}
var next_review:={}
var tone: AudioStreamWAV
var sound: AudioStreamPlayer
var countdown:=0

func reset() -> void:
	for node in markers:
		if is_instance_valid(node): node.queue_free()
	markers.clear()
	exits.clear()
	timers.clear()
	timer_sites.clear()
	seekers.clear()
	next_review.clear()
	countdown=0
	if is_instance_valid(sound): sound.queue_free()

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
	sound=AudioStreamPlayer.new()
	game.add_child(sound)
	tone=AudioStreamWAV.new()
	tone.format=AudioStreamWAV.FORMAT_16_BITS
	tone.mix_rate=24000
	var samples:=PackedByteArray()
	samples.resize(7680)
	for i in 3840:
		var t:=i/24000.0
		samples.encode_s16(2*i,int(12800*sin(TAU*815*t)*minf(1,t*180)*exp(-19*t)))
	tone.data=samples
	sound.stream=tone
	var ring:=TorusMesh.new()
	ring.rings=128
	ring.inner_radius=RADIUS-.28
	ring.outer_radius=RADIUS
	ring.material=ring_material
	for p in exits:
		var marker:=MeshInstance3D.new()
		marker.mesh=ring
		game.add_child(marker)
		marker.position=p+Vector3.UP*.16
		markers.append(marker)
		for axis in 2:
			var crossbar:=MeshInstance3D.new()
			var mesh:=BoxMesh.new()
			mesh.size=Vector3(5.5,.034,.84)
			mesh.material=ring_material
			crossbar.mesh=mesh
			crossbar.rotation.y=axis*PI*.5
			marker.add_child(crossbar)

func is_open(game) -> bool:
	return game.elapsed>=OPEN_AT and game.elapsed<game.survival.MATCH_SECONDS

func schedule(game) -> String:
	if game.elapsed>=game.survival.MATCH_SECONDS: return "撤离结束"
	if is_open(game): return "%d 个撤离点已开放"%exits.size()
	var remaining:=ceili(OPEN_AT-game.elapsed)
	return "撤离开放倒计时 %02d:%02d"%[remaining/60,remaining%60]

func nearest(_game,body) -> Vector3:
	if _game.survival.events.lift.passenger(_game,body): return _game.survival.events.lift.point
	var best:=Vector3.INF
	for p in exits:
		if body.position.distance_squared_to(p)<body.position.distance_squared_to(best): best=p
	return best

func eligible(f,body) -> bool:
	return f.scavenged>=REQUIRED or f.cash-int(body.get_meta("start_cash",0))>=CASH

func restriction(game,body) -> String:
	match game.menu.survival_rule:
		"财富战争":
			var gain: int=game.state_by_body[body].cash-body.get_meta("start_cash",0)
			if gain<2000: return "净赚 $%d / 2000"%gain
		"赏金猎人":
			var count: int=game.survival.events.hunted.get(body,0)
			if count<6: return "击败僵尸 %d / 6"%count
		"城市霸主":
			var zones: Dictionary=game.survival.events.regions.get(body,{})
			var held:=zones.values().filter(func(t):return t>=8).size()
			if held<2: return "在两个出口 12 米内各累计驻留 8 秒 · %d/2"%held
		"末日委托":
			if not game.survival.events.completed.has(body): return "完成委托或开启 1408"
		"势力争霸","和平统一":
			var faction: String=game.state_by_body[body].faction
			for other in game.state_by_body.values():
				if other.hp>0 and other.faction!=faction: return "成为唯一势力"
			if game.menu.survival_rule=="和平统一":
				var allies=game.survival.allies
				for ally in game.state_by_body:
					var member=game.state_by_body[ally]
					if member.hp<=0: continue
					if member.kills_pvp>0: return "存活成员曾击败参赛者"
					if allies.leaders.has(ally) and not game.survival.story.network.consent.has(ally): return "成员尚未同意结盟"
	return ""

func can_extract(game,body) -> bool:
	return is_open(game) and eligible(game.state_by_body[body],body) and restriction(game,body)==""

func wants_out(game,body) -> bool:
	var f=game.state_by_body[body]
	if game.survival.story.down.has(body) or game.survival.story.aid_target(game,body) or not can_extract(game,body) or game.survival.allies.requests.has(body): return false
	if game.survival.allies.leaders.has(body):
		var leader=game.survival.allies.leaders[body]
		if leader==game.player: return game.survival.events.lift.passenger(game,body)
		return seekers.has(leader)
	if seekers.has(body): return true
	if game.elapsed<next_review.get(body,0): return false
	next_review[body]=game.elapsed+1
	var t: Dictionary=game.survival.allies.traits[body]
	var delay: float=t.get("leave_at",660.0)
	match game.survival.story.objectives.get(body,""):
		"生存": delay-=45
		"探索","领袖": delay+=40
	var value:=preload("res://scripts/survival_inventory.gd").carried(f,game.bot_bags.get(f,[]),[])
	var judgment=game.survival.story.judgment
	var urgent: bool=f.hp<220
	var cautious: bool=judgment.cautious(body)
	var travel:=clampf(body.position.distance_to(nearest(game,body))/3.5+35,65,180)
	if game.elapsed>=900-travel:
		game.survival.story.review.add(game,"决策",body,null,"时间紧迫，前往出口")
		seekers[body]=true
	elif cautious or urgent or (game.elapsed>=delay and value>=t.get("target_value",1000)):
		next_review[body]=game.elapsed+18+t.patience*2
		var chance: float=.36+.08*(3-t.courage)+.05*(3-t.exploration)+(.36 if cautious else 0.0)+(.28 if urgent else 0.0)
		var why: String="保护贵重装备" if cautious else ("重伤" if urgent else "收益达标")
		if judgment.choose(game,body,null,"立即撤离",chance,why+" · 勇气%d 探索%d"%[t.courage,t.exploration]): seekers[body]=true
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
	elif eligible(f,body): status="自动撤离 %.1f / 10 秒"%timers.get(body,0.0) if near(body,p) else "已满足撤离条件"
	if game.menu.survival_rule!="自由撤离": status=game.menu.survival_rule+" · "+status
	return "%s　撤离点 %s %.0fm [M]　头盔 %d"%[status,dir,body.position.distance_to(p),f.helmet_hp]

func tick(game,delta: float) -> void:
	ring_material.albedo_color=OPEN_COLOR if is_open(game) else LOCKED_COLOR
	if not is_open(game):
		countdown=0
		timers.clear()
		timer_sites.clear()
		return
	delta=minf(delta,game.elapsed-OPEN_AT)
	for body in game.state_by_body:
		var f=game.state_by_body[body]
		if f.hp<=0 or f.extracted: continue
		var human: bool=body==game.player
		if not human and game.ai_paused: continue
		var active: bool=human or wants_out(game,body)
		if not active and not timers.has(body): continue
		var site:=nearest(game,body)
		if game.survival.story.down.has(body) or not active or not can_extract(game,body) or not near(body,site):
			timer_sites.erase(body)
			timers.erase(body)
			continue
		if timer_sites.get(body,Vector3.INF)!=site:
			timer_sites[body]=site
			timers[body]=0.0
		timers[body]+=delta
		if timers[body]>=WAIT:
			extract(game,body)
			if game.phase!="active": return

	var number:=ceili(WAIT-timers[game.player]) if timers.has(game.player) else 0
	if number!=countdown and number>0:
		sound.pitch_scale=1.35 if number<=3 else 1.0
		sound.play()
	countdown=number

func extract(game,body) -> void:
	if game.phase!="active" or game.elapsed>=game.survival.MATCH_SECONDS or not game.state_by_body.has(body): return
	var f=game.state_by_body[body]
	if game.survival.story.down.has(body) or f.hp<=0 or f.extracted or not can_extract(game,body) or not near(body,nearest(game,body)): return
	timers.erase(body)
	timer_sites.erase(body)
	var deposit: int=game.survival.events.stored if body==game.player else 0
	var lift=game.survival.events.lift
	var fare: int=lift.ticket(game,body) if lift.passenger(game,body) else 0
	if fare and (not lift.landed or f.cash<fare):
		lift.boarding=false
		return
	f.cash+=deposit-fare
	if not game.survival.homes.deposit(game,body):
		f.cash+=fare-deposit
		game.say("仓库写入失败，请重新尝试撤离")
		return
	game.survival.story.review.add(game,"事件",body,null,("直升机撤离 · 票价 $%d"%fare) if lift.passenger(game,body) else "从出口 %d 撤离"%(exits.find(nearest(game,body))+1))
	if body==game.player: game.survival.events.stored=0
	var allies=game.survival.allies
	for b in allies.leaders.keys():
		if allies.leaders[b]!=body: continue
		if not game.survival.story.down.has(b) and near(b,nearest(game,body)) and can_extract(game,b) and (not lift.passenger(game,body) or lift.passenger(game,b)):
			extract(game,b)
			if game.state_by_body[b].extracted:
				game.survival.story.network.together(game,body,b,"共同撤离",15)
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
