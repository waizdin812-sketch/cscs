extends RefCounted

const Inv=preload("res://scripts/survival_inventory.gd")
var ranks:={}
var plans:={}
var escorts:={}
var retreats:={}
var next_check:=0.0

func build(game) -> void:
	var s=game.survival
	for id in game.catalog.weapons:
		var w: Dictionary=game.catalog.weapons[id]
		if w.slot not in ["primary","secondary"] or not w.buyable: continue
		var premium: bool=id in s.Cargo.PREMIUM
		var classic: bool=id==w.base
		var pool: Array=s.equipment[w.slot] if classic else s.variants[w.slot]
		var chance: float=(s.CLASSIC_CHANCE if classic else 1-s.CLASSIC_CHANCE)/maxi(1,pool.size())
		var rare:=1.0 if premium else clampf(.005/maxf(chance,.001),.05,.75)
		# Use the game's own simulated stats and acquisition pools, independent of display names.
		var power:=clampf(.45*minf(1,float(w.damage)*maxi(1,w.pellets)/90.0)+.35*minf(1,w.damage/maxf(.05,w.interval)/390.0)+.2*minf(1,w.clip/35.0),0,1)
		var worth:=clampf(.36*power+.20*minf(1,w.price/5000.0)+.44*rare,0,1)
		ranks[id]={"power":power,"worth":worth,"rare":rare,"special":premium or worth>=.56 or power>=.82,"source":"空投限定" if premium else ("经典" if classic else "普通 NST")}

func worth(id: String) -> float:
	return ranks.get(id,{}).get("worth",0.0)

func ability(id: String) -> float:
	return ranks.get(id,{}).get("power",0.0)

func choose(game,b,other,label: String,chance: float,why: String) -> bool:
	chance=clampf(chance,.01,.99)
	var yes: bool=game.rng.randf()<chance
	game.survival.story.review.add(game,"决策",b,other,"%s %d%% · %s · %s"%[label,roundi(100*chance),"是" if yes else "否",why])
	return yes

func acquired(game,b,id: String,origin: String,previous: String="") -> void:
	var s=game.survival
	var review=s.story.review
	var name: String=game.catalog.weapons.get(id,{}).get("name","")
	if name=="": name=s.pack_name(id,0) if s.LABEL.has(id) else id
	var owner
	if previous!="" and previous!=s.homes.key_for(game,b):
		for actor in game.state_by_body:
			if s.homes.key_for(game,actor)==previous:
				owner=actor
				break
	review.add(game,"物资",b,owner,origin+" · "+name)
	if not ranks.has(id): return
	var rank: Dictionary=ranks[id]
	if owner and game.state_by_body[owner].faction!=game.state_by_body[b].faction and not s.story.peaceful(game,owner,b):
		resent(game,owner,b,id,"夺取装备")
	if b==game.player or not rank.special or game.state_by_body[b].hp<=0: return
	if plans.has(b) and worth(plans[b].id)>=rank.worth: return
	var t: Dictionary=s.allies.traits[b]
	var risk:=1.0-clampf(game.state_by_body[b].hp/1000.0,0,1)
	var caution: float=.30+.38*rank.worth+.075*(3-t.courage)+.05*(3-t.exploration)+.04*(t.patience-3)+.2*risk
	var why:="%s · %s · 强度%d 稀有度%d · 勇气%d 探索%d"%[name,rank.source,roundi(rank.power*100),roundi(rank.rare*100),t.courage,t.exploration]
	var leave:=choose(game,b,null,"保守撤离",caution,why)
	var protect:=choose(game,b,null,"寻求保护",.22+.09*t.sociability+.065*(3-t.courage)+.16*risk+.12*rank.rare,"社交%d · %s"%[t.sociability,name])
	plans[b]={"id":id,"leave":leave,"protect":protect,"next":game.elapsed,"until":game.elapsed+70}
	t.get("attitudes",{}).clear()

func resent(game,owner,b,id: String,reason: String) -> void:
	var s=game.survival
	var penalty:=5+roundi(worth(id)*18)+(15 if ranks.get(id,{}).get("special",false) else 0)
	s.story.network.note(game,owner,b,reason,-penalty)
	s.story.review.add(game,"关系",owner,b,"%s · %s · 好感 -%d"%[reason,game.catalog.weapons[id].name,penalty])
	if b==game.player and s.allies.traits.has(owner):
		var t: Dictionary=s.allies.traits[owner]
		t.favor=maxi(-100,t.favor-penalty)
		s.story.relation(game,owner).favor=t.favor
		s.allies.update_skill(owner)
	if game.state_by_body[owner].hp>0 and not s.story.peaceful(game,owner,b) and owner!=game.player and owner.position.distance_to(b.position)<30 and s.events.visible(game,owner.position,b.position):
		var t: Dictionary=s.allies.traits[owner]
		if choose(game,owner,b,"追讨",.12+.09*t.courage+.008*penalty,"勇气%d · 损失%d"%[t.courage,penalty]):
			s.story.network.grudges[owner]={"target":b,"point":b.position,"until":game.elapsed+40}
			s.allies.guard(game,owner,b)

func cautious(b) -> bool:
	return plans.get(b,{}).get("leave",false)

func tick(game) -> void:
	if game.ai_paused or game.elapsed<next_check: return
	next_check=game.elapsed+.5
	var s=game.survival
	var allies=s.allies
	for b in plans.keys():
		var plan: Dictionary=plans[b]
		if plan.next>game.elapsed: continue
		plan.next=game.elapsed+2
		var f=game.state_by_body[b]
		if b==game.player or f.hp<=0 or (plan.id not in f.slots.values() and not game.bot_bags.get(f,[]).any(func(e):return e.id==plan.id)):
			plans.erase(b)
			allies.traits.get(b,{}).get("attitudes",{}).clear()
			continue
		if not plan.protect or game.elapsed>plan.until or s.story.down.has(b) or allies.requests.has(b): continue
		if game.elapsed<b.get_meta("under_attack_until",-1): continue
		var chief=allies.leaders.get(b)
		if chief or allies.leaders.values().has(b):
			var helper=chief if chief else allies.leaders.find_key(b)
			if not helper or game.state_by_body[helper].hp<=0 or s.story.down.has(helper): continue
			plan.protect=false
			if helper==game.player:
				s.radio.post(s.story.title(game,b),"我拿到了贵重装备，请掩护我！")
			else:
				var t: Dictionary=allies.traits[helper]
				if not choose(game,helper,b,"接受护送",.12+.09*t.sociability+.08*t.obedience+.004*s.story.network.affinity(game,helper,b),"社交%d 服从%d"%[t.sociability,t.obedience]): continue
			var follower=b if chief else helper
			escorts[follower]=game.elapsed+75
			s.story.review.add(game,"救援",b,helper,"请求贴身掩护")
			continue
		if not s.story.eligible(game,b) or f.slots.get("melee")!="knife": continue
		var best
		var score:=-INF
		for target in game.state_by_body:
			if target==b or game.state_by_body[target].hp<=0 or s.story.down.has(target) or allies.leaders.has(target) or allies.requests.has(target): continue
			var d: float=b.position.distance_to(target.position)
			if d>30 or allies.leaders.values().count(target)>=5: continue
			if target==game.player and (allies.pending or not allies.in_view(game,b) or not s.story.offers.is_empty()): continue
			var affinity: int=s.story.network.affinity(game,b,target)
			if affinity<0 or (target==game.player and allies.traits[b].favor<0) or not s.events.visible(game,b.position,target.position): continue
			var value: float=affinity+ability(game.state_by_body[target].active)*25-d
			if value>score:
				score=value
				best=target
		if best:
			plan.protect=false
			allies.ask(game,b,best)
			if allies.requests.has(b):
				allies.requests[b].protect=true
				s.story.review.add(game,"救援",b,best,"携带珍贵装备，申请保护")
				if best==game.player: s.radio.post(s.story.title(game,b),"我带着贵重物资，能保护我撤离吗？")

func withdraw(game,b,target) -> void:
	var s=game.survival
	if not target or not game.state_by_body.has(target) or game.state_by_body[b].faction==game.state_by_body[target].faction or b.retreat_direction!=Vector3.ZERO or s.allies.requests.has(b) or s.story.aid_target(game,b): return
	var t: Dictionary=s.allies.traits[b]
	if game.elapsed>=t.get("withdraw_check",0):
		t.withdraw_check=game.elapsed+9+t.patience
		var f=game.state_by_body[b]
		var p: float=.12+.075*(3-t.courage)+.3*(1-f.hp/1000.0)+(.28 if cautious(b) else 0.0)+.16*(ability(game.state_by_body[target].active)-ability(f.active))
		if choose(game,b,target,"拉开距离",p,"勇气%d · 生命%d%s"%[t.courage,f.hp," · 保护战利品" if cautious(b) else ""]):
			retreats[b]=game.elapsed+4.5
	if game.elapsed<retreats.get(b,0) and b.position.distance_to(target.position)<32:
		var away: Vector3=b.position-target.position
		away.y=0
		b.retreat_direction=s.horde.escape_direction(game,b,away.normalized(),Vector3.ZERO)
