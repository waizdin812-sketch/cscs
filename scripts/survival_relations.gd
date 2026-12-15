extends RefCounted

# Store only role keys in the save. Live character references expire each round.
var incidents:={}
var grudges:={}
var rendezvous:={}
var wide:=false
var next_call:=0.0

func pair(game,a,b,create:=true) -> Dictionary:
	var db=game.survival.homes
	var h: Dictionary=db.home(db.key_for(game,a))
	var key: String=db.key_for(game,b)
	if not create: return h.get("relations",{}).get(key,{})
	return h.get_or_add("relations",{}).get_or_add(key,{"favor":0})

func affinity(game,a,b) -> int:
	return int(pair(game,a,b,false).get("favor",0))

func note(game,a,b,reason: String,change: int) -> void:
	if a==b or not game.state_by_body.has(a) or not game.state_by_body.has(b): return
	var edge:=pair(game,a,b)
	edge.favor=clampi(int(edge.favor)+change,-100,100)
	edge[reason]=int(edge.get(reason,0))+1
	var log: Array=edge.get_or_add("causes",[])
	log.append(reason)
	edge.causes=log.slice(-5)
	var allies=game.survival.allies
	if allies.traits.has(a): allies.traits[a].get("attitudes",{}).erase(b)

func together(game,a,b,reason: String,change: int) -> void:
	game.survival.story.review.add(game,"关系",a,b,reason+" · 双方好感 %+d"%change)
	note(game,a,b,reason,change)
	note(game,b,a,reason,change)

func hit(game,attacker,victim) -> void:
	if not game.state_by_body.has(attacker): return
	var s=game.survival
	var dead: bool=game.state_by_body[victim].hp<=0
	var key:=Vector2i(attacker.get_index(),victim.get_index())
	if not dead and game.elapsed<incidents.get(key,-1): return
	incidents[key]=game.elapsed+10
	note(game,victim,attacker,"受伤",-14)
	if s.allies.traits.has(victim) and game.state_by_body[victim].hp<250: s.story.objectives[victim]="生存"
	var broken: bool=s.story.peaceful(game,attacker,victim)
	if broken and attacker!=game.player and victim!=game.player:
		var a=s.allies.leaders.get(attacker,attacker)
		var v=s.allies.leaders.get(victim,victim)
		s.story.review.add(game,"关系",attacker,victim,"打破势力停战")
		treaties.get(a,{}).erase(v)
		treaties.get(v,{}).erase(a)
	if not dead and not broken: return
	var informed:={}
	for b in s.allies.traits:
		if b in [victim,attacker] or game.state_by_body[b].hp<=0: continue
		if b.position.distance_squared_to(victim.position)>3600 or not s.events.visible(game,b.position,victim.position): continue
		var friend: bool=affinity(game,b,victim)>=10 or game.state_by_body[b].faction==game.state_by_body[victim].faction
		if not broken and not friend: continue
		note(game,b,attacker,"目击违约" if broken else "好友遇害",-25)
		s.story.review.add(game,"关系",b,attacker,("目击违约" if broken else "目击好友遇害")+" · 好感 -25")
		informed[b]=true
		if friend and dead and game.state_by_body[b].faction!=game.state_by_body[attacker].faction:
			s.story.objectives[b]="复仇"
			grudges[b]={"target":attacker,"point":victim.position,"until":game.elapsed+65}
			s.allies.guard(game,b,attacker)
	if s.events.current=="通信故障": return
	for member in s.allies.leaders:
		var host=s.allies.leaders[member]
		if not informed.has(member) and informed.has(host) and member!=victim:
			note(game,member,attacker,"队长转述",-8)

func destination(game,b,goal: Vector3) -> Vector3:
	if rendezvous.has(b): return rendezvous[b].point
	if camps.has(b) and not game.survival.allies.leaders.has(b) and not grudges.has(b) and game.state_by_body[b].slots.has("primary"):
		if game.survival.events.current=="避难所": return game.survival.events.point
		if game.elapsed<500 and b.position.distance_to(camps[b])>80: return camps[b]
	if grudges.has(b):
		var info: Dictionary=grudges[b]
		if game.elapsed<info.until and game.state_by_body[info.target].hp>0 and b.position.distance_to(info.point)>4: return info.point
		grudges.erase(b)
		game.survival.story.objectives[b]="生存"
	return goal

func request_help(game,key: int) -> void:
	var s=game.survival
	if key==KEY_0:
		wide=not wide
		s.radio.post("系统提示","已切换至"+("全图频道" if wide else "附近频道 · 80 米"))
		return
	if game.elapsed<next_call: return
	var ammo: String=s.Inventory.pack_for(game.catalog,game.local.active)
	if key==KEY_6:
		if ammo=="":
			s.radio.post("系统提示","先切换到需要补弹的主武器或副武器")
			return
		if game.local.cash<s.Inventory.SHOP[ammo][1]:
			s.radio.post("系统提示","现金不足，求购需要 $%d"%s.Inventory.SHOP[ammo][1])
			return
	next_call=game.elapsed+10
	var point: Vector3=game.player.position
	if key==KEY_8:
		if not s.cargo.flight.is_empty(): point=s.cargo.flight.target
		else:
			var air: Array=game.crates.filter(func(c):return c.get("air",false))
			if air.is_empty():
				s.radio.post("系统提示","当前没有可约定的空投")
				return
			point=air.back().node.position
	var label: String={KEY_5:"求医",KEY_6:"求购弹药",KEY_7:"约定交易",KEY_8:"相约空投",KEY_9:"请求救援"}[key]
	if key==KEY_6: label="求购%s · 到货支付 $%d"%[s.pack_name(ammo,0),s.Inventory.SHOP[ammo][1]]
	s.story.review.add(game,"救援" if key in [KEY_5,KEY_9] else "事件",game.player,null,label)
	s.radio.post("你",label+("（全图）" if wide else "（附近）"))
	var best
	var distance:=INF if wide else 80.0
	for b in s.allies.traits:
		if s.story.down.has(b) or game.state_by_body[b].hp<=0 or rendezvous.has(b): continue
		var allied: bool=s.allies.leaders.get(b)==game.player or s.story.peaceful(game,b,game.player)
		if not allied:
			if key!=KEY_9 or not s.story.down.has(game.player) or s.allies.leaders.has(b): continue
			if b==s.story.down[game.player].source or s.allies.traits[b].sociability<4 or affinity(game,b,game.player)<0: continue
			if b.position.distance_to(game.player.position)>65: continue
		var d: float=b.position.distance_to(game.player.position)
		if d>=distance: continue
		var bag: Array=game.bot_bags.get(game.state_by_body[b],[])
		if key==KEY_5 and not bag.any(func(e):return e.id=="medkit"): continue
		if key==KEY_6 and not bag.any(func(e):return e.id==ammo): continue
		var t: Dictionary=s.allies.traits[b]
		var willingness: float=.12+.11*t.sociability+.065*t.obedience+.004*t.favor+(.22 if allied else 0.0)
		if not s.story.judgment.choose(game,b,game.player,"响应"+label,willingness,"社交%d 服从%d"%[t.sociability,t.obedience]): continue
		best=b
		distance=d
	if not best:
		s.radio.post("系统提示","没有符合条件的应答者")
		return
	if key==KEY_9 and s.story.down.has(game.player):
		var record: Dictionary=s.story.down[game.player]
		if s.allies.leaders.get(best)!=game.player:
			s.story.truce[best]=maxf(game.elapsed+60,s.story.truce.get(best,0))
			record.volunteer=best
		if record.medic!=best: record.since=-1
		record.medic=best
		s.radio.post(s.story.title(game,best),"我来救你，找掩护等我。")
		return
	rendezvous[best]={"point":point,"until":game.elapsed+clampf(distance/3+20,35,140),"key":key,"label":label,"ammo":ammo}
	s.radio.post(s.story.title(game,best),"收到，正在赶往约定地点。")

func tick(game) -> void:
	consider_groups(game)
	var s=game.survival
	for b in rendezvous.keys():
		var r: Dictionary=rendezvous[b]
		var f=game.state_by_body[b]
		var name: String=s.story.title(game,b)
		if game.elapsed>r.until or f.hp<=0 or (s.allies.leaders.get(b)!=game.player and not s.story.peaceful(game,b,game.player)):
			s.radio.post("系统提示",name+" 未能赴约 · "+r.label)
			rendezvous.erase(b)
			continue
		if b.position.distance_to(r.point)>4: continue
		if r.key!=KEY_8 and (b.position.distance_to(game.player.position)>4 or not s.events.visible(game,b.position,game.player.position)): continue
		rendezvous.erase(b)
		s.story.review.add(game,"关系",b,game.player,"应约抵达 · "+r.label)
		s.radio.post(name,"已到达 · "+r.label)
		if r.key==KEY_7: s.story.propose(game,b)
		if r.key not in [KEY_5,KEY_6]: continue
		var bag: Array=game.bot_bags.get(f,[])
		var id: String="medkit" if r.key==KEY_5 else r.ammo
		var i:=bag.find_custom(func(e):return e.id==id)
		var cost: int=0 if r.key==KEY_5 else s.Inventory.SHOP[id][1]
		if i<0 or game.local.cash<cost or not game._store_entry(game.local,bag[i]):
			s.radio.post("系统提示","交付失败，请检查库存、资金和空间")
			continue
		bag.remove_at(i)
		game.local.cash-=cost
		f.cash+=cost
		s.story.review.add(game,"交易",b,game.player,"交付 "+s.pack_name(id,0)+" · $%d"%cost)
		s.radio.post(name,s.pack_name(id,0)+" 已交付 · $%d"%cost)
		if game.bag_panel.visible: game._refresh_bag()

var camps:={}
var treaties:={}
var next_council:=65.0
var consent:={}

func consider_groups(game) -> void:
	if game.elapsed<next_council or game.ai_paused: return
	next_council=game.elapsed+25
	var s=game.survival
	var allies=s.allies
	var parties:={}
	for member in allies.leaders:
		var chief=allies.leaders[member]
		if chief==game.player or game.state_by_body[chief].hp<=0 or s.story.down.has(chief): continue
		parties.get_or_add(chief,[]).append(member)
	for chief in parties:
		var t: Dictionary=allies.traits[chief]
		if not camps.has(chief) or chief.position.distance_to(camps[chief])>220:
			camps[chief]=s.raid.nearest(game,chief)
		if t.sociability<4 or allies.leaders.has(chief): continue
		for other in parties:
			if other==chief or allies.leaders.has(other) or allies.traits[other].sociability<3: continue
			if chief.position.distance_to(other.position)>45 or not s.events.visible(game,chief.position,other.position): continue
			if affinity(game,chief,other)<0 or affinity(game,other,chief)<0: continue
			if parties[chief].size()+parties[other].size()>5: continue
			if not allied(game,chief,other):
				var chance: float=.3+.07*(t.sociability+allies.traits[other].sociability)-.05*(t.courage+allies.traits[other].courage)
				if not s.story.judgment.choose(game,chief,other,"势力停战",chance,"双方性格与会面意愿"): continue
				treaties.get_or_add(chief,{})[other]=game.elapsed+90
				treaties.get_or_add(other,{})[chief]=game.elapsed+90
				together(game,chief,other,"势力停战",5)
				continue
			if affinity(game,chief,other)<5 or parties[chief].size()<parties[other].size(): continue
			if not parties[other].all(func(b):return allies.traits[b].obedience>=3 and affinity(game,b,chief)>=0): continue
			for member in parties[other]+[other]:
				allies.leaders[member]=chief
				var f=game.state_by_body[member]
				f.faction=game.state_by_body[chief].faction
				allies.traits[member].health=f.hp
				allies.traits[member].harm=0
				member.contact_lost()
				consent[member]=true
				together(game,member,chief,"势力合并",8)
			camps.erase(other)
			return

func allied(game,a,b) -> bool:
	if treaties.is_empty(): return false
	var groups: Dictionary=game.survival.allies.leaders
	var chief=groups.get(a,a)
	return treaties.has(chief) and game.elapsed<treaties[chief].get(groups.get(b,b),0)

func conflict(game,b,box: Dictionary) -> void:
	if not box.has("node") or not is_instance_valid(box.node): return
	var n: Node3D=box.node
	if not n.has_meta("claimant") or game.elapsed>n.get_meta("claim_end",0): return
	var owner=n.get_meta("claimant")
	if owner==b or not game.state_by_body.has(owner) or game.state_by_body[owner].hp<=0 or owner.position.distance_to(b.position)>20: return
	if game.state_by_body[b].faction!=game.state_by_body[owner].faction and game.survival.events.visible(game,b.position,owner.position):
		if game.survival.story.judgment.ranks.has(box.get("id","")):
			game.survival.story.judgment.resent(game,owner,b,box.id,"争抢补给")
		else:
			note(game,owner,b,"争抢补给",-6)
			game.survival.story.review.add(game,"关系",owner,b,"争抢补给 · 好感 -6")
		n.remove_meta("claimant")
