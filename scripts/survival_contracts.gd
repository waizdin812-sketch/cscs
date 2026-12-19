extends RefCounted

var current:=""
var stage:=0
var next:=0.0
var deadline:=0.0
var target:=Vector3.INF
var delivery:=Vector3.INF
var contender: CharacterBody3D
var passenger: Node3D
var path:=PackedVector3Array()
var step:=0
var count:=0
var partner: CharacterBody3D
var mission_owner:=""
var anim: AnimationPlayer
var distress:=""

func reset() -> void:
	anim=null
	if is_instance_valid(passenger): passenger.queue_free()
	passenger=null
	contender=null
	partner=null
	target=Vector3.INF
	current=""
	distress=""
	stage=0

func report(game,message: String) -> void:
	game.survival.radio.post("委托站",message)
	game.survival.story.log_event(game,message)

func finish(game,success: bool,reason: String) -> void:
	if success:
		var e=game.survival.events
		e.reward(game,game.player,current,500)
		if current=="护送":
			e.passes[game.player]=true
			game.survival.radio.post("委托站","护送奖励 · 本局接驳航班免票")
		if not e.clinic.is_empty() and e.clinic.get("locked",false):
			e.badges[game.player]=true
			game.survival.radio.post("委托站","附送 302 急救站门卡 · M 查看位置")
		if is_instance_valid(partner) and game.state_by_body[partner].hp>0 and partner.position.distance_to(delivery)<18 and game.survival.story.peaceful(game,partner,game.player):
			e.reward(game,partner,current,250)
			game.survival.story.memory(game,partner,"共同完成委托",12,3)
		if distress!="":
			var home: Dictionary=game.survival.homes.home("ai/"+distress)
			home.erase("distress")
			home.report="已获救并安全抵达交接点"
			home.favor=mini(100,home.favor+12)
			game.survival.homes.save()
	report(game,current+" · "+reason)
	next=game.elapsed+35
	reset()

func accept(game) -> void:
	if current!="" or game.elapsed<next: return
	var s=game.survival
	var graph: AStar3D=game.routes.graph
	var origin: Vector3=game.player.position
	var start: int=game.routes.area_at(origin)
	if start<0 or game.elapsed>790:
		game.say("地点或剩余时间不适合接取委托")
		return
	var attempts:=0
	for candidate in s.drop_points:
		var d: float=origin.distance_to(candidate)
		if d<32 or d>105 or candidate.y>12: continue
		var id: int=game.routes.area_at(candidate)
		if id<0: continue
		attempts+=1
		path=graph.get_point_path(id,start)
		if path.size()>1 and path[0].distance_to(candidate)<3 and path[-1].distance_to(origin)<6:
			var length:=0.0
			for i in range(1,path.size()): length+=path[i].distance_to(path[i-1])
			if length<145 and game.elapsed+length*.85+38<900:
				target=path[0]
				delivery=path[-1]
				deadline=minf(game.elapsed+length*.85+65,895)
				break
		if attempts>=5: break
	if not target.is_finite():
		game.say("附近没有可达的委托路线")
		return
	mission_owner=s.homes.key_for(game,game.player)
	current=["调查","寻物","护送"][count%3]
	count+=1
	for id in s.homes.community.members(s.homes):
		if s.homes.home("ai/"+id).get("distress",false) and game.catalog.roles.has(id):
			distress=id
			current="护送"
			break
	for b in s.story.truce:
		if s.story.peaceful(game,b,game.player) and game.state_by_body[b].hp>0:
			partner=b
			break
	if current=="调查":
		for b in s.allies.traits:
			if s.story.eligible(game,b) and b!=partner and b.position.distance_to(target)<100 and b.position.distance_to(target)>35 and s.story.objectives.get(b)=="探索":
				contender=b
				break
	elif current=="护送":
		passenger=Node3D.new()
		game.add_child(passenger)
		passenger.position=target
		var role: Dictionary=game.catalog.roles.get(distress,{})
		var model: Node3D = preload("res://scripts/studio_pose.gd").instantiate_model(load(role.get("model","res://assets/maps/winter/npc/Male_Adult_01.scn")))
		passenger.add_child(model)
		if distress!="": model.position.y=.914
		var players:=model.find_children("*","AnimationPlayer",true,false)
		if not players.is_empty():
			anim=players[0]
			var clip: String=role.get("animations",{}).get("walk","stroll")
			if anim.has_animation(clip):
				anim.play(clip)
				anim.pause()
			else: anim=null
	step=1
	s.story.sample(game,current,target)
	report(game,current+" · M 查看目标，返回接单处交付"+(" · 有竞争者" if contender else "")+(" · 停战协作" if partner else ""))

func interact(game) -> bool:
	if current=="" or game.player.position.distance_to(target)>3 or not game.survival.events.visible(game,game.player.position,target): return false
	if stage==1:
		if passenger and passenger.position.distance_to(target)>4:
			game.say("等待护送对象抵达")
			return true
		finish(game,true,"已交付")
		return true
	if current=="寻物":
		var i: int=game.survival_bag.find_custom(func(e):return e.id=="medkit")
		if i<0:
			game.say("现场需要一个医疗包，交付后带回回执")
			return true
		game.survival_bag.remove_at(i)
	stage=1
	target=delivery
	contender=null
	report(game,current+" · 返回接单处")
	return true

func tick(game,dt: float) -> void:
	if current=="": return
	if game.elapsed>=deadline or mission_owner!=game.survival.homes.key_for(game,game.player):
		finish(game,false,"超时或委托人已变更")
		return
	if contender and game.state_by_body[contender].hp>0 and not game.survival.story.down.has(contender) and contender.position.distance_to(target)<2.5:
		game.survival.events.reward(game,contender,current,500)
		finish(game,false,"其他探索者抢先完成")
		return
	if not passenger or stage!=1: return
	if step>=path.size() or passenger.position.distance_to(game.player.position)>12:
		if anim: anim.pause()
		return
	if anim and not anim.is_playing(): anim.play()
	var toward:=path[step]-passenger.position
	if Vector2(toward.x,toward.z).length_squared()>.01: passenger.rotation.y=atan2(-toward.x,-toward.z)
	passenger.position=passenger.position.move_toward(path[step],dt*2.65)
	if passenger.position.distance_to(path[step])<.1: step+=1

func hint(game) -> String:
	if current=="": return "[T] 接取委托" if game.elapsed>=next and game.elapsed<790 else ""
	var action: String="交付" if stage else {"调查":"调查现场","寻物":"交出医疗包","护送":"接应"}[current]
	if stage and passenger and passenger.position.distance_to(game.player.position)>12: action="请返回护送对象身边"
	return "%s · F %s %.0fm · %ds"%[current,action,game.player.position.distance_to(target),ceili(deadline-game.elapsed)]
