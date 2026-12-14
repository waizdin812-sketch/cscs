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

func begin(game,s) -> void:
	# Keep one route available even at the smallest circle.
	exits.append(s.zone_end)
	for point in s.drop_points:
		if exits.size()>=4: break
		if is_instance_valid(s.district) and point.y>12: continue
		if exits.any(func(p): return p.distance_to(point)<s.start_radius*.65): continue
		exits.append(point)
	for p in exits:
		var marker := MeshInstance3D.new()
		var ring := TorusMesh.new()
		ring.inner_radius=RADIUS-.28
		ring.outer_radius=RADIUS
		var mat := StandardMaterial3D.new()
		mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color=Color("#45f7ad")
		ring.material=mat
		marker.mesh=ring
		game.add_child(marker)
		marker.position=p+Vector3.UP*.16
		markers.append(marker)

func available(s,p: Vector3) -> bool:
	return not s.zone_active or Vector2(p.x-s.zone_center.x,p.z-s.zone_center.z).length()<=s.zone_radius

func nearest(game,body) -> Vector3:
	var best:=Vector3.INF
	var s=game.survival
	for p in exits:
		if not available(s,p): continue
		if body.position.distance_squared_to(p)<body.position.distance_squared_to(best): best=p
	return best

func eligible(f,body) -> bool:
	return f.scavenged>=REQUIRED or f.cash-int(body.get_meta("start_cash",0))>=CASH

func window(t: float) -> bool:
	return (t>=360 and t<450) or (t>=600 and t<690) or t>=780

func restriction(game,body) -> String:
	match game.menu.survival_rule:
		"限时撤离":
			if not window(game.elapsed): return "等待第 %d 分钟开放"%(6 if game.elapsed<360 else (10 if game.elapsed<600 else 13))
		"末日委托":
			if not game.survival.events.completed.has(body): return "完成委托或开启 1408"
		"极限寒冬":
			if game.elapsed<600: return "坚持至第 10 分钟"
		"势力争霸","和平统一":
			var faction: String=game.state_by_body[body].faction
			for other in game.state_by_body.values():
				if other.hp>0 and other.faction!=faction: return "成为唯一势力"
			if game.menu.survival_rule=="和平统一" and game.state_by_body[body].kills_pvp>0: return "已击败参赛者，和平目标失败"
	return ""

func can_extract(game,body) -> bool:
	return eligible(game.state_by_body[body],body) and restriction(game,body)==""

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
	elif eligible(f,body): status="按住 E 撤离 %.1f / 5 秒"%timers.get(body,0.0) if near(body,p) else "已满足撤离条件"
	if game.menu.survival_rule!="自由撤离": status=game.menu.survival_rule+" · "+status
	return "%s　撤离点 %s %.0fm [M]　头盔 %d"%[status,dir,body.position.distance_to(p),f.helmet_hp]

func tick(game,delta: float) -> void:
	for i in markers.size(): markers[i].visible=available(game.survival,exits[i])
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
