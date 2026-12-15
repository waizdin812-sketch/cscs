extends RefCounted

const Form=preload("res://scripts/survival_shapes.gd")
var machines: Array[Node3D]=[]
var contents:=[]
var announced:=false
var premium_until:=0.0
var closing:=false

func clear() -> void:
	for machine in machines:
		if is_instance_valid(machine): machine.queue_free()
	machines.clear()
	contents.clear()
	announced=false
	premium_until=0.0
	closing=false

func build(game) -> void:
	var trim:=Form.material(Color("#b4b6ae"),.4,.34)
	var body:=Form.material(Color("#233840"),.48,.35)
	var glass:=Form.material(Color("#182525"),.42,.15)
	var highlight:=Form.material(Color("#51e4bb"),.2,.4)
	highlight.emission_enabled=true
	highlight.emission=Color("#24624e")
	for exit_point in game.survival.raid.exits:
		var p: Vector3=game.survival.events.site(game,exit_point,65)
		if not p.is_finite() or machines.any(func(other):return p.distance_to(other.position)<30): continue
		var atm:=Node3D.new()
		atm.name="ATM"
		game.add_child(atm,true)
		machines.append(atm)
		atm.position=p
		atm.rotation.y=atan2(exit_point.x-p.x,exit_point.z-p.z)
		var parts:=Node3D.new()
		Form.rounded(parts,Vector3(0,.97,0),Vector3(1,1.94,.53),.047,body)
		Form.rounded(parts,Vector3(0,.48,.26),Vector3(.92,.84,.09),.019,trim)
		Form.rounded(parts,Vector3(0,1.28,.27),Vector3(.87,.58,.07),.028,trim)
		Form.rounded(parts,Vector3(0,1.28,.31),Vector3(.76,.46,.029),.014,glass)
		Form.rounded(parts,Vector3(0,.94,.38),Vector3(.95,.071,.39),.02,body)
		for i in 12:
			Form.rounded(parts,Vector3((i%3-1)*.064,.982,.36+i/3*.052),Vector3(.056,.018,.045),.005,trim)
		Form.rounded(parts,Vector3(0,.72,.307),Vector3(.49,.068,.032),.008,glass)
		Form.rounded(parts,Vector3(0,.72,.325),Vector3(.39,.013,.01),.004,highlight)
		var mesh:=MeshInstance3D.new()
		mesh.mesh=preload("res://scripts/survival_cargo.gd").bake(parts)
		atm.add_child(mesh)
		var label:=Label3D.new()
		label.name="Display"
		label.text="ATM"
		label.position=Vector3(0,1.3,.33)
		label.font_size=64
		label.modulate=Color("#a7ffde")
		atm.add_child(label)

func tick(game) -> void:
	if not closing and game.elapsed>=720 and not machines.is_empty():
		closing=true
		game.survival.radio.post("银行","90 秒后 ATM 停止服务，暂存物资仍随撤离结算。")
	if premium_until<=game.elapsed or game.local.hp<=0 or game.local.hp>300 or game.survival.story.down.has(game.player): return
	premium_until=0.0
	game.local.hp+=200
	game.survival.radio.post("银行","医疗险已赔付 · 恢复 200 生命")

func near(game) -> bool:
	if game.elapsed>=810: return false
	for atm in machines:
		if not game.survival.events.outage(atm.position) and game.player.position.distance_squared_to(atm.position)<8 and game.survival.events.visible(game,game.player.position,atm.position): return true
	return false

func store(game,item: Dictionary) -> void:
	if not near(game) or game.local.hp<=0 or game.survival.story.down.has(game.player): return
	var index: int=game.survival_bag.find_custom(func(e):return is_same(e,item))
	if index<0: return
	if contents.size()>=4:
		game.bag_title.text="暂存柜已满"
		return
	contents.append(game.survival_bag.pop_at(index))
	game._refresh_bag()

func interact(game,key: int) -> bool:
	if key not in [KEY_I,KEY_O,KEY_6,KEY_7,KEY_8] or not near(game): return false
	var e=game.survival.events
	var f=game.local
	match key:
		KEY_I:
			if f.cash<100: game.say("至少需要 $100")
			else:
				f.cash-=100
				e.stored+=100
		KEY_O:
			f.cash+=e.stored
			e.stored=0
		KEY_6:
			if contents.is_empty(): game.say("暂存柜为空")
			elif game._store_entry(f,contents.back()): contents.pop_back()
			else: game.say("背包空间不足")
		KEY_8:
			if premium_until>game.elapsed: game.say("医疗险生效中")
			elif f.cash<150 or f.hp<=300: game.say("投保需要 $150 且生命高于 300")
			else:
				f.cash-=150
				premium_until=game.elapsed+180
				game.say("医疗险生效 180 秒 · 生命降至 300 时一次恢复 200")
		KEY_7:
			var friend
			var nearest:=20.0
			for b in game.survival.allies.leaders:
				if game.survival.allies.leaders[b]!=game.player or game.state_by_body[b].hp<=0: continue
				var d: float=b.position.distance_to(game.player.position)
				if d<nearest:
					friend=b
					nearest=d
			if f.cash<100 or not friend: game.say("转账需要 $100 和 20 米内的队友")
			else:
				f.cash-=100
				game.state_by_body[friend].cash+=100
				game.say("已转账 $100 给"+game.survival.story.title(game,friend))
	return true
