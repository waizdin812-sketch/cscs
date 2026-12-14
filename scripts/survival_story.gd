extends RefCounted

var lines: Array[String]=[]
var truce:={}
var cooldown:=0.0
var channel_until:=0.0
var objectives:={}
var down:={}
var helped:={}
var offers:={}
var next_trade:=30.0
var taken:=false
var heirs:=[]
var squad:=[]
var former_body: CharacterBody3D
var ready_to_end:=false
var injuries:={}
var recorded:=false
var reunited:={}

func reset() -> void:
	lines.clear()
	truce.clear()
	objectives.clear()
	down.clear()
	helped.clear()
	offers.clear()
	heirs.clear()
	squad.clear()
	former_body=null
	injuries.clear()
	reunited.clear()
	next_trade=30
	taken=false
	ready_to_end=false
	recorded=false
	cooldown=0
	channel_until=0

func log_event(game,line: String) -> void:
	var sec:=int(game.elapsed)
	lines.append("%02d:%02d  %s"%[sec/60,sec%60,line])
	if lines.size()>40: lines.remove_at(1)

func title(game,b) -> String:
	return game.catalog.roles[game.state_by_body[b].role_id].name

func begin(game) -> void:
	var s=game.survival
	log_event(game,"携带 %d 件物资出发"%s.homes.selected.size())
	for b in s.allies.traits:
		var t: Dictionary=s.allies.traits[b]
		var goal: String=["搜集","生存","领袖","探索","独行","交易"][game.rng.randi_range(0,5)]
		if t.sociability>=4: goal="领袖"
		elif t.courage==1: goal="生存"
		elif t.exploration==5: goal="探索"
		objectives[b]=goal
		if game.state_by_body[b].role_id in s.homes.community.roster and t.favor>=90:
			s.allies.ask(game,b,game.player)
			s.allies.answer(game,b,true)
	s.homes.community.roster.clear()

# Original friendships live on each NPC for compatibility with the home UI.
# A controlled companion has a separate, sparse list of encounters.
func relation(game,b) -> Dictionary:
	var db=game.survival.homes
	var key: String=db.key_for(game,b)
	if not taken: return db.home(key)
	var owner: Dictionary=db.home(db.key_for(game,game.player))
	if not owner.has("relations"): owner.relations={}
	if not owner.relations.has(key): owner.relations[key]={"favor":0}
	return owner.relations[key]

func memory(game,b,line: String,change:=0,rep:=0) -> void:
	if b==former_body or not game.survival.allies.traits.has(b): return
	var db=game.survival.homes
	var h:=relation(game,b)
	var t: Dictionary=game.survival.allies.traits[b]
	t.favor=clampi(t.favor+change,-100,100)
	h.favor=t.favor
	game.survival.allies.update_skill(b)
	var owner: Dictionary=db.home(db.key_for(game,game.player))
	owner.reputation=clampi(int(owner.get("reputation",0))+rep,-100,100)
	if not h.has("history"): h.history=[]
	h.history.append("第%d局 · %s"%[owner.trips,line])
	h.history=h.history.slice(-8)
	log_event(game,title(game,b)+" · "+line)
	if not db.save(): game.say("无法保存伙伴记录")

func finish(game) -> void:
	if recorded: return
	recorded=true
	var db=game.survival.homes
	var home: Dictionary=db.home("player")
	var summary: String="救援者" if not helped.is_empty() else ("搜集专家" if game.local.scavenged>=6 else ("幸存者" if game.local.extracted else "探索者"))
	log_event(game,game.reason+" · "+summary)
	if not home.has("stories"): home.stories=[]
	home.stories.push_front(["第%d局 · %s"%[home.trips,game.map_id]]+Array(lines))
	home.stories=home.stories.slice(0,3)
	if not db.save(): game.menu.info.text+=" · 回顾保存失败"
	for line in lines:
		var label:=Label.new()
		label.text=line
		game.menu.grid.add_child(label)
		game.menu.grid.add_child(Control.new())

func recognize(game,b) -> void:
	if reunited.has(b) or peaceful(game,b,game.player): return
	var t: Dictionary=game.survival.allies.traits[b]
	if absf(t.favor)<40: return
	reunited[b]=true
	var name:=title(game,b)
	var entry:=relation(game,b)
	if t.favor>=40 and eligible(game,b):
		truce[b]=game.elapsed+35
		game.survival.radio.play_clip(game,name,"friend")
		log_event(game,"重遇好友 "+name)
	elif t.favor<=-40:
		objectives[b]="复仇"
		game.survival.allies.guard(game,b,game.player)
		if entry.has("history"): game.say(name+" 仍记得之前的冲突")
		log_event(game,"重遇对手 "+name)

func peaceful(game,a,b) -> bool:
	if a!=game.player and b!=game.player: return false
	return game.elapsed<truce.get(b if a==game.player else a,0.0)

func eligible(game,b) -> bool:
	var allies=game.survival.allies
	return b!=game.player and game.state_by_body[b].hp>0 and not down.has(b) and not allies.leaders.has(b) and not allies.requests.has(b) and b not in allies.leaders.values()

func call_radio(game,key: int) -> void:
	var s=game.survival
	channel_until=0
	if game.elapsed<cooldown:
		game.say("无线电冷却 %d 秒"%ceili(cooldown-game.elapsed))
		return
	cooldown=game.elapsed+12
	if key==KEY_3:
		var n:=0
		for b in s.allies.leaders:
			if s.allies.leaders[b]==game.player:
				s.allies.traits[b].rally=game.elapsed+30
				n+=1
		s.radio.play_clip(game,"小队","rally"," · %d 人"%n)
		return
	var best: CharacterBody3D
	var score:=-INF
	var rep:=int(s.homes.home(s.homes.key_for(game,game.player)).get("reputation",0))
	for b in s.allies.traits:
		if not eligible(game,b): continue
		var t: Dictionary=s.allies.traits[b]
		var distance: float=b.position.distance_to(game.player.position)
		if distance>(180 if key==KEY_1 else 60) or t.favor< -20: continue
		if key==KEY_1 and (s.allies.pending or objectives[b]=="独行" or t.favor<0): continue
		if key==KEY_2 and peaceful(game,b,game.player) and truce[b]-game.elapsed>20: continue
		var rating: float=t.favor+rep*.35+12*t.sociability-distance*.16
		if rating>=12 and rating>score:
			best=b
			score=rating
	if not best:
		s.radio.play_clip(game,"公共频道","unanswered")
		return
	if key==KEY_1:
		s.allies.ask(game,best,game.player)
	else:
		truce[best]=game.elapsed+120
		best.set_meta("agreed_truce",true)
		best.contact_lost()
		best.remove_meta("bot_target")
		best.remove_meta("last_attacker")
		best.set_meta("under_attack_until",-1)
		s.radio.play_clip(game,title(game,best),"truce")
		log_event(game,"与"+title(game,best)+"约定停战")

func hit(game,attacker,victim,lost: int) -> void:
	if lost<=0 or attacker==victim: return
	var s=game.survival
	if attacker==game.player and s.allies.traits.has(victim) and s.allies.leaders.get(victim)!=attacker:
		if peaceful(game,attacker,victim):
			truce.erase(victim)
			victim.remove_meta("agreed_truce")
			memory(game,victim,"撕毁停战协议",-50,-15)
		elif not injuries.has(victim):
			injuries[victim]=true
			memory(game,victim,"遭到攻击",-40)
		if game.state_by_body[victim].hp<=0:
			for ally in s.allies.leaders:
				if s.allies.leaders[ally]==victim:
					memory(game,ally,"领队遇害",-60,-5)
					objectives[ally]="复仇"
					s.allies.guard(game,ally,attacker)

func propose(game,b) -> bool:
	var s=game.survival
	if not offers.is_empty() or s.allies.pending or down.has(b) or game.state_by_body[b].hp<=0: return false
	if s.allies.leaders.get(b)!=game.player and not peaceful(game,b,game.player): return false
	var f=game.state_by_body[b]
	if b.position.distance_to(game.player.position)>16: return false
	for item in game.survival_bag:
		if item.id not in ["ammo","medkit","helmet","armor"] or not s.useful(f,item.id,item.clip): continue
		var price:=preload("res://scripts/survival_inventory.gd").sale(game.catalog,item)
		if f.cash<price: continue
		offers={"actor":b,"item":item,"price":price,"until":game.elapsed+15}
		s.radio.play_clip(game,title(game,b),"offer"," %s · $%d"%[s.pack_name(item.id,item.clip),price])
		return true
	return false

func valid_trade(game) -> bool:
	if offers.is_empty(): return false
	var b=offers.actor
	var f=game.state_by_body[b]
	var s=game.survival
	return f.hp>0 and not down.has(b) and not down.has(game.player) and game.elapsed<offers.until and b.position.distance_to(game.player.position)<=16 and (s.allies.leaders.get(b)==game.player or peaceful(game,b,game.player)) and f.cash>=offers.price and game.survival_bag.any(func(e): return is_same(e,offers.item)) and s.useful(f,offers.item.id,offers.item.clip)

func trade(game,key: int) -> void:
	if key not in [KEY_Y,KEY_U]: return
	if valid_trade(game) and key==KEY_Y:
		var b=offers.actor
		var f=game.state_by_body[b]
		game.survival.consume(f,offers.item.id,offers.item.clip)
		game.survival_bag.remove_at(game.survival_bag.find_custom(func(e):return is_same(e,offers.item)))
		if game.bag_panel.visible: game._refresh_bag()
		f.cash-=offers.price
		game.local.cash+=offers.price
		memory(game,b,"完成交易 +$%d"%offers.price,5,1)
	offers.clear()

func tick(game) -> void:
	var s=game.survival
	for b in truce.keys():
		if game.state_by_body[b].hp<=0 or s.allies.leaders.has(b): truce.erase(b)
		elif game.elapsed>=truce[b]:
			truce.erase(b)
			if b.has_meta("agreed_truce"):
				b.remove_meta("agreed_truce")
				memory(game,b,"履行停战协议",20,4)
	if not offers.is_empty() and not valid_trade(game): offers.clear()
	if game.elapsed>=next_trade and not down.has(game.player):
		next_trade=game.elapsed+12
		for b in s.allies.traits:
			if propose(game,b): break
	for b in down.keys():
		var record: Dictionary=down[b]
		if game.elapsed>=record.until:
			down.erase(b)
			var source=record.source if is_instance_valid(record.source) else b
			game._damage(source,b,9999,false,Vector3.INF,Vector3.ZERO,"bleed")
			if b==game.player: return
			continue
		if game.ai_paused: continue
		var rescuer=record.medic
		if not able(game,rescuer,b):
			record.medic=helper(game,b)
			record.since=-1
			continue
		if rescuer==game.player: continue
		if not near(game,rescuer,b):
			record.since=-1
		elif record.since<0: record.since=game.elapsed
		elif game.elapsed-record.since>=3: revive(game,b,rescuer)

func able(game,b,victim) -> bool:
	return is_instance_valid(b) and b!=victim and game.state_by_body[b].hp>0 and not down.has(b) and game.state_by_body[b].faction==game.state_by_body[victim].faction

func helper(game,victim):
	var chosen=null
	var best:=195.0
	for b in game.state_by_body:
		if not able(game,b,victim): continue
		var d: float=b.position.distance_to(victim.position)
		if d<best:
			best=d
			chosen=b
	return chosen

func near(game,b,target) -> bool:
	if b.position.distance_to(target.position)>2.6: return false
	var q:=PhysicsRayQueryParameters3D.create(b.position+Vector3.UP,target.position+Vector3.UP,1)
	return game.get_world_3d().direct_space_state.intersect_ray(q).is_empty()

func incapacitate(game,b,source) -> bool:
	if helped.has(b) or down.has(b) or game.survival.allies.leaders.get(b)==source: return false
	var medic=helper(game,b)
	if not medic: return false
	down[b]={"source":source,"medic":medic,"until":game.elapsed+40,"since":-1}
	game.state_by_body[b].hp=1
	if b==game.player:
		if game.bag_panel.visible: game._toggle_bag()
		if game.menu.visible: game.menu.close()
		if game.map_open: game._set_map_view(false)
		if game.live_watch: game._leave_watch()
		game.survival.radio.play_clip(game,"小队","rescue")
	else:
		b.stop()
		b.action("death")
	if b==game.player or medic==game.player: log_event(game,title(game,b)+" 倒地")
	return true

func revive(game,b,medic) -> bool:
	if not down.has(b) or not able(game,medic,b) or not near(game,medic,b): return false
	down.erase(b)
	helped[b]=true
	game.state_by_body[b].hp=350
	if b!=game.player: b.stop()
	if medic==game.player: memory(game,b,"获救",40,8)
	elif b==game.player: memory(game,medic,"赶来救援",15,4)
	return true

func aid_target(game,b):
	for victim in down:
		if down[victim].medic==b and able(game,b,victim): return victim
	return null

func hint(game) -> String:
	if down.has(game.player): return "倒地 · 等待救援 %d 秒"%ceili(down[game.player].until-game.elapsed)
	var text:=""
	for victim in down:
		if able(game,game.player,victim):
			text+="　%s 倒地 %.0fm · 靠近按 F 救助"%[title(game,victim),victim.position.distance_to(game.player.position)]
			break
	for b in truce: text+="　%s 停战 %ds"%[title(game,b),ceili(truce[b]-game.elapsed)]
	if not offers.is_empty() and not game.survival.allies.pending:
		text+="\n%s 出价 $%d 收购%s　Y 同意　U 拒绝"%[title(game,offers.actor),offers.price,game.survival.pack_name(offers.item.id,offers.item.clip)]
	if game.elapsed<channel_until: text+="\n公共频道　1 招募　2 停战　3 集合　Z 关闭"
	return text

func input(game,key: int) -> bool:
	if down.has(game.player): return key!=KEY_ESCAPE
	if key==KEY_F:
		for victim in down.keys():
			if revive(game,victim,game.player): return true
	if key==KEY_Z:
		channel_until=0 if game.elapsed<channel_until else game.elapsed+8
		return true
	if game.elapsed<channel_until and key in [KEY_1,KEY_2,KEY_3]:
		call_radio(game,key)
		return true
	if not offers.is_empty() and not game.survival.allies.pending and key in [KEY_Y,KEY_U]:
		trade(game,key)
		return true
	return false

func candidates(game) -> void:
	if taken: return
	var allies=game.survival.allies
	for b in allies.leaders:
		if allies.leaders[b]!=game.player or game.state_by_body[b].hp<=0: continue
		squad.append(b)
		if able(game,b,game.player) and allies.traits[b].favor>=70: heirs.append(b)

func succession(game) -> bool:
	if heirs.is_empty() or taken or ready_to_end: return false
	game.phase="succession"
	game.menu.screen="succession"
	game.menu.reset()
	game.menu.title.text="已阵亡 · 选择一名伙伴继续"
	game.menu.description.text="原角色遗物留在现场。撤离所得归接管角色。"
	for b in heirs:
		var f=game.state_by_body[b]
		game.menu.button(game.menu.grid,"%s · HP %d · %.0fm"%[title(game,b),f.hp,b.position.distance_to(game.player.position)],take_over.bind(game,b))
	game.menu.button(game.menu.footer,"结束本局",decline.bind(game))
	return true

func decline(game) -> void:
	if game.phase!="succession": return
	ready_to_end=true
	game.menu.close()
	game.phase="active"
	game.finish_round("ffa","你已阵亡")

func take_over(game,b) -> void:
	if game.phase!="succession" or taken or b not in heirs or game.state_by_body[b].hp<=0: return
	var s=game.survival
	var p=game.player
	former_body=b
	taken=true
	var previous=game.local
	game.local=game.state_by_body[b]
	game.state_by_body[p]=game.local
	game.state_by_body[b]=previous
	game.survival_bag.clear()
	game.survival_bag.append_array(game.bot_bags.get(game.local,[]))
	game.bot_bags.erase(game.local)
	p.set_meta("start_cash",b.get_meta("start_cash",0))
	p.position=b.position
	p.rotation.y=b.rotation.y
	p.velocity=Vector3.ZERO
	game._set_alive_collision(b,false)
	game._set_alive_collision(p,true)
	game.role=game.local.role_id
	s.events.stored=0
	s.events.warm=false
	s.events.rested=false
	for table in [s.events.keys,s.events.completed,s.events.temperature,s.events.kills,s.events.delivered,s.events.load_kg]:
		table.erase(p)
		if table.has(b):
			table[p]=table[b]
			table.erase(b)
	game.killer_view=null
	game._clear_death_view()
	game._set_camera_mode(false)
	game._set_duck_shape(false)
	game.camera.rotation.x=0
	game._load_role_character()
	game._refresh_weapon()
	s.scans.clear()
	s.outside_time.erase(p)
	s.raid.timers.erase(p)
	s.raid.timers.erase(b)
	s.raid.seekers.erase(b)
	s.outside_time.erase(b)
	for data in s.horde.living.values():
		if data.target in [p,b]:
			data.target=null
			data.swing=null
			data.next=0.0
	# Do not transfer the deceased player's private contracts or their reputation.
	for actor in truce: actor.remove_meta("agreed_truce")
	injuries.clear()
	reunited.clear()
	cooldown=0
	channel_until=0
	s.allies.recipient=null
	for actor in s.allies.requests.keys():
		if s.allies.requests[actor].host in [p,b]:
			s.allies.requests.erase(actor)
			s.allies.arm(game,actor)
	var relations: Dictionary=s.homes.home(s.homes.key_for(game,p)).get("relations",{})
	for actor in s.allies.traits:
		if actor==b or game.state_by_body[actor].hp<=0: continue
		var t: Dictionary=s.allies.traits[actor]
		t.favor=int(relations.get(s.homes.key_for(game,actor),{}).get("favor",0))
		s.allies.update_skill(actor)
		if actor.has_meta("last_attacker") and actor.get_meta("last_attacker")==p:
			actor.remove_meta("last_attacker")
			actor.set_meta("under_attack_until",-1)
		if s.allies.rejected.get(actor)==p: s.allies.rejected.erase(actor)
		if actor in squad:
			s.allies.leaders[actor]=p
			game.state_by_body[actor].faction=game.local.faction
			t.health=game.state_by_body[actor].hp
			t.harm=0
			if down.has(actor): down[actor].medic=p
			actor.contact_lost()
			actor.remove_meta("bot_target")
	squad.clear()
	s.allies.leaders.erase(b)
	s.allies.pending=null
	truce.clear()
	offers.clear()
	down.erase(p)
	helped[p]=true
	heirs.clear()
	game.menu.close()
	game.phase="active"
	log_event(game,"接管 "+title(game,p)+" · 此后收益与关系归该伙伴")
	game.say("已接管 "+title(game,p)+" · 撤离所得归该伙伴")
