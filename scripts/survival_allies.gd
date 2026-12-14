extends RefCounted

const Inventory=preload("res://scripts/survival_inventory.gd")

var traits := {}
var requests := {}
var leaders := {}
var rejected := {}
var pending: CharacterBody3D
var recipient: CharacterBody3D

func reset(game) -> void:
	traits.clear()
	requests.clear()
	leaders.clear()
	rejected.clear()
	pending=null
	recipient=null
	for b in game.state_by_body:
		if b==game.player: continue
		var t := {"favor":0,"harm":0,"ask_at":game.rng.randf_range(6,30),"patrol_at":0.0}
		for key in ["courage","accuracy","obedience","sociability","patience","exploration"]:
			t[key]=game.rng.randi_range(1,5)
		traits[b]=t
		b.profile=b.profile.duplicate()
		update_skill(b)

func update_skill(b) -> void:
	var t: Dictionary=traits[b]
	b.profile.skill=clampi(10+t.accuracy*14+t.favor/5,5,100)

func arm(game,b) -> void:
	var f=game.state_by_body[b]
	for slot in ["primary","primary2","secondary"]:
		var id: String=f.slots.get(slot,"")
		if id!="" and (f.clips.get(id,0)>0 or f.reserve.get(f.ammo_type(id),0)>0):
			if f.active!=id:
				f.equip(id)
				game._bot_visual(b)
			return

func ask(game,b,host) -> void:
	var f=game.state_by_body[b]
	if f.slots.get("melee")!="knife": return
	f.equip("knife")
	game._bot_visual(b)
	b.contact_lost()
	if b.has_meta("bot_target"): b.remove_meta("bot_target")
	b.set_meta("under_attack_until",-1)
	requests[b]={"host":host,"until":game.elapsed+26}
	if host==game.player:
		pending=b
		game.survival.radio.play_clip(game,game.catalog.roles[f.role_id].name,"join")

func answer(game,b,accept: bool) -> void:
	if not requests.has(b): return
	var host=requests[b].host
	var rendezvous_end: float=requests[b].until
	var f=game.state_by_body[b]
	if pending==b: pending=null
	requests.erase(b)
	rejected[b]=host
	if f.hp<=0: return
	if accept and f.active=="knife" and game.state_by_body[host].hp>0:
		leaders[b]=host
		f.faction=game.state_by_body[host].faction
		traits[b].health=f.hp
		game.survival.scans.erase(b)
		if host==game.player:
			game.survival.story.log_event(game,game.survival.story.title(game,b)+" 加入小队")
			game.say("已收留队友，Tab 打开背包赠送物品")
			game.survival.radio.play_clip(game,game.catalog.roles[f.role_id].name,"follow")
	elif host==game.player:
		if not accept and game.elapsed<rendezvous_end: game.survival.story.memory(game,b,"投奔遭拒",-5)
		game.say("投奔已结束")
	arm(game,b)
	b.set_meta("loot_check",-1.0)

func think(game,b,visible) -> void:
	var t: Dictionary=traits[b]
	if requests.has(b):
		var r: Dictionary=requests[b]
		if game.elapsed>=r.until or game.state_by_body[b].active!="knife" or game.state_by_body[r.host].hp<=0:
			answer(game,b,false)
		elif r.host!=game.player and b.position.distance_to(r.host.position)<6:
			answer(game,b,game.rng.randf()<.12*traits[r.host].sociability)
		return
	if game.survival.story.objectives.get(b)=="独行": return
	if leaders.has(b) or rejected.has(b) or game.elapsed<t.ask_at: return
	t.ask_at=game.elapsed+game.rng.randf_range(18,42)
	if leaders.values().has(b) or game.elapsed<b.get_meta("under_attack_until",-1): return
	var host=visible
	var nearby: bool=b.position.distance_to(game.player.position)<120 and not pending
	if nearby: host=game.player
	if not host or leaders.has(host) or requests.has(host) or (host==game.player and pending): return
	if requests.values().any(func(r): return r.host==b): return
	var chance: float=t.sociability*(.085 if host==game.player else .045)
	if host==game.player:
		if t.favor< -20 or game.survival.story.down.has(host): return
		if game.local.pack_perks & 8: chance+=.1
		chance+=t.favor*.006+game.survival.homes.home(game.survival.homes.key_for(game,host)).get("reputation",0)*.002
	else:
		var count:=leaders.values().count(host)
		if count>=5: return
		chance*=(2.0 if game.survival.story.objectives.get(host)=="领袖" else 1.0)/(1+count)
	if game.rng.randf()<chance:
		ask(game,b,host)

func guard(game,b,enemy) -> void:
	b.set_meta("last_attacker",enemy)
	b.set_meta("under_attack_until",game.elapsed+6.0)
	b.set_meta("attack_origin",enemy.position)
	b.set_meta("think_at",game.elapsed)
	arm(game,b)

func hurt(game,attacker,victim,lost: int) -> void:
	if lost<=0: return
	var dead: bool=game.state_by_body[victim].hp<=0
	if requests.has(victim) and (dead or requests[victim].host==attacker): answer(game,victim,false)
	if leaders.has(victim) and leaders[victim]==attacker:
		var t: Dictionary=traits[victim]
		t.harm+=lost
		t.favor=maxi(-100,t.favor-ceili(100.0*lost/t.health))
		update_skill(victim)
		if attacker==game.player: remember(game,victim)
		if t.harm>t.health*.8 and not dead:
			leaders.erase(victim)
			game.state_by_body[victim].faction="FFA_%d"%victim.get_instance_id()
			victim.set_meta("retaliate_until",game.elapsed+10)
			guard(game,victim,attacker)
			if attacker==game.player: game.say("队友因累计伤害超过 80% 而反击")
	if dead:
		leaders.erase(victim)
		if victim!=game.player:
			var successor=null
			var rank:=-1
			for member in leaders:
				if leaders[member]!=victim or game.survival.story.down.has(member): continue
				var score: int=traits[member].sociability+traits[member].courage
				if score>rank:
					successor=member
					rank=score
			if successor:
				leaders.erase(successor)
				game.survival.story.objectives[successor]="领袖"
				for member in leaders:
					if leaders[member]==victim:
						leaders[member]=successor
						traits[member].health=game.state_by_body[member].hp
						traits[member].harm=0
	for ally in leaders.keys():
		if leaders[ally]!=victim: continue
		if dead:
			leaders.erase(ally)
			game.state_by_body[ally].faction="FFA_%d"%ally.get_instance_id()
		elif game.state_by_body.has(attacker) and game.state_by_body[attacker].faction!=game.state_by_body[victim].faction:
			guard(game,ally,attacker)

func patrol(game,b,goal: Vector3) -> Vector3:
	if requests.has(b):
		var host=requests[b].host
		return host.position if b.position.distance_to(host.position)>4 else Vector3.INF
	if not leaders.has(b): return goal
	var center: Vector3=leaders[b].position
	var raid=game.survival.raid
	if game.elapsed<traits[b].get("rally",0): return center if b.position.distance_to(center)>3 else Vector3.INF
	if leaders[b]==game.player and raid.eligible(game.local,game.player):
		var exit_point: Vector3=raid.nearest(game,game.player)
		if center.distance_to(exit_point)<35:
			return exit_point
	var t: Dictionary=traits[b]
	var loyalty := clampf(t.obedience*.13+t.favor*.003,0,1)
	var radius := 195.0-125*loyalty
	if b.position.distance_to(center)>radius: return center
	if goal.distance_to(center)<radius and (game.state_by_body[b].active=="knife" or game.elapsed<b.get_meta("under_attack_until",-1)): return goal
	if game.elapsed>=t.patrol_at or center.distance_to(t.get("point",Vector3.INF))>radius or b.position.distance_to(t.point)<3:
		var offset: Vector3 = Vector3.RIGHT.rotated(Vector3.UP,game.rng.randf()*TAU)*radius*(.14+.14*t.exploration)
		var graph: AStar3D=game.routes.graph
		t.point=graph.get_point_position(graph.get_closest_point(center+offset))
		t.patrol_at=game.elapsed+5+t.patience*2
	return t.point

func give(game,b,entry: Dictionary) -> bool:
	if not is_instance_valid(b) or leaders.get(b)!=game.player: return false
	var f=game.state_by_body[b]
	if f.hp<=0: return false
	if game.survival.LABEL.has(entry.id):
		if game.survival.useful(f,entry.id,entry.clip):
			game.survival.consume(f,entry.id,entry.clip)
			if entry.id=="fieldpack": game._bot_visual(b)
		elif not game._store_entry(f,entry): return false
	else:
		if entry.id in f.slots.values(): return false
		var slot: String=game.catalog.weapons[entry.id].slot
		if slot=="primary" and f.slots.has(slot): slot="primary2"
		if f.slots.has(slot):
			var old: String=f.slots[slot]
			if old!="knife":
				if not game._store_entry(f,Inventory.weapon_entry(f,old)): return false
		Inventory.equip(f,slot,entry)
		if slot not in ["primary","primary2","secondary"]: arm(game,b)
		game._bot_visual(b)
	game.survival.story.memory(game,b,"收到赠礼",25 if entry.id in game.survival.Cargo.PREMIUM else 10,1)
	return true


func remember(game,b) -> void:
	var db=game.survival.homes
	game.survival.story.relation(game,b).favor=traits[b].favor
	if not db.save(): game.say("好友记录写入失败")
