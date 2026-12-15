extends RefCounted

const Form=preload("res://scripts/survival_shapes.gd")
const PRICE:=500
var node: Node3D
var rotor: Node3D
var tail: Node3D
var point:=Vector3.INF
var start:=0.0
var boarding:=false
var landed:=false
var invited:={}

func ticket(game,b) -> int:
	return 0 if game.survival.events.passes.has(b) else PRICE

func passenger(game,b) -> bool:
	if not landed or not boarding: return false
	if b==game.player: return true
	return invited.has(b) and game.survival.allies.leaders.get(b)==game.player and game.state_by_body[b].cash>=ticket(game,b)

func reset() -> void:
	if is_instance_valid(node): node.queue_free()
	node=null
	invited.clear()
	point=Vector3.INF
	boarding=false
	landed=false

func begin(game) -> bool:
	var s=game.survival
	var q:=PhysicsShapeQueryParameters3D.new()
	var clearance:=BoxShape3D.new()
	clearance.size=Vector3(16,100,16)
	q.shape=clearance
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var candidates: Array=s.drop_points.duplicate()
	candidates.shuffle()
	for p in candidates:
		if p.y>12 or s.raid.exits.any(func(exit):return exit.distance_to(p)<40): continue
		if p.distance_to(game.player.position)>275: continue
		var ground:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP,p-Vector3.UP*2,1))
		if ground.is_empty() or ground.normal.y<.98: continue
		q.transform.origin=ground.position+Vector3.UP*50.65
		if not space.intersect_shape(q,1).is_empty(): continue
		point=ground.position
		break
	if not point.is_finite(): return false
	start=game.elapsed
	node=game._world_item("",point+Vector3.UP*95)
	build()
	s.story.sample(game,"接驳航班",point)
	return true

# Map the service stripes and door trim directly onto the curved cabin.
func skin(t: float,a: float,offset: float,side: int) -> Vector3:
	var r:=offset+pow(maxf(0,1-pow(absf(2*t-1),2.65)),.49)
	return Vector3(side*r*1.24*sin(a),1.69+r*1.21*cos(a),5.65*t-3.03)

func build() -> void:
	var paint:=Form.material(Color("#e99834"),.3,.42)
	var white:=Form.material(Color("#dee5dc"),.17,.38)
	var black:=Form.material(Color("#222e35"),.52,.32)
	var glass:=Form.material(Color("#20455b"),.62,.13)
	var steel:=Form.material(Color("#879094"),.7,.24)
	var parts:=Node3D.new()
	Form.patch(parts,80,64,func(u,v):
		var r:=pow(maxf(0,1-pow(absf(2*v-1),2.65)),.49)
		return Vector3(r*1.24*sin(TAU*u),1.69+r*1.21*cos(TAU*u),5.65*v-3.03),paint)
	Form.rounded(parts,Vector3(0,2.6,.3),Vector3(1.66,.84,3.24),.4,white)
	Form.rail(parts,Vector3(0,1.78,1.1),Vector3(0,2.4,7.1),.7,paint,.16)
	Form.rail(parts,Vector3(0,2.4,6.4),Vector3(0,2.44,6.71),.22,white,.2)
	Form.patch(parts,36,14,func(u,v):
		return Vector3(.08*cos(u*TAU),1.91+2.32*v,6.53+.84*v+(.74-.49*v)*sin(u*TAU)),paint)
	Form.rounded(parts,Vector3(0,2.33,5.83),Vector3(3.05,.085,.6),.04,white)
	for side in [-1,1]:
		Form.patch(parts,64,6,func(u,v): return skin(.04+.91*u,2.19+.19*v,.009,side),white)
		Form.patch(parts,64,4,func(u,v): return skin(.04+.91*u,2.4+.05*v,.009,side),black)
		for seam in [.2,.418,.625]:
			Form.patch(parts,3,24,func(u,v): return skin(seam+.003*u,.38+1.81*v,.011,side),black)
		Form.patch(parts,24,3,func(u,v): return skin(.2+.425*u,2.16+.016*v,.012,side),black)
		Form.patch(parts,16,16,func(u,v): return skin(.665+.135*u,1.16+.78*v,.013,side),white)
		var emblem:=Form.material(Color("#0c827b"),.14,.42)
		for dim in [Vector2(.093,.149),Vector2(.029,.52)]:
			Form.patch(parts,14,12,func(u,v): return skin(.7325+dim.x*(u-.5),1.55+dim.y*(v-.5),.019,side),emblem)
		for t in [.376,.575]:
			Form.rail(parts,skin(t-.024,1.8,.025,side),skin(t+.024,1.8,.025,side),.032,black)
		for i in 3:
			Form.patch(parts,24,28,func(u,v):
				var a: float=.39+1.26*u
				var t: float=[.016,.205,.425][i]+v*[.174,.204,.187][i]
				var r:=.02+pow(maxf(0,1-pow(absf(2*t-1),2.65)),.49)
				return Vector3(side*r*1.24*sin(a),1.69+r*1.21*cos(a),5.65*t-3.03),glass)
		Form.rail(parts,Vector3(side*.65,2.72,1.1),Vector3(side*.65,2.8,2.26),.275,steel,.22)
		Form.rail(parts,Vector3(side*.65,2.8,2.26),Vector3(side*.65,2.81,2.29),.19,black)
		for z in [-1.26,1.18]:
			Form.rail(parts,Vector3(side*.74,.98,z),Vector3(side*1.27,.13,z),.069,black)
		Form.rail(parts,Vector3(side*1.27,.13,-2.1),Vector3(side*1.27,.13,2.03),.084,steel)
		Form.rail(parts,Vector3(side*1.27,.13,-2.1),Vector3(side*1.27,.32,-2.51),.084,steel,.056)
		Form.rail(parts,Vector3(side*.44,1.05,-2.4),Vector3(side*.44,1.05,-2.64),.134,black)
		Form.rail(parts,Vector3(side*.44,1.05,-2.64),Vector3(side*.44,1.05,-2.65),.107,white)
		for i in 2:
			var z:=4.2+i*.38
			var y:=1.78+(z-1.1)*.103
			var r:=.71-(z-1.1)*.09
			if side==1: Form.rail(parts,Vector3(0,y,z),Vector3(0,y+.018,z+.17),r,white,r-.014)
	Form.rail(parts,Vector3(0,3.37,0),Vector3(0,3.51,0),.39,steel,.25)
	Form.rail(parts,Vector3(0,3.55,0),Vector3(0,3.71,0),.23,black,.15)
	Form.rail(parts,Vector3(0,2.94,0),Vector3(0,3.59,0),.13,steel)
	var hull:=MeshInstance3D.new()
	hull.mesh=preload("res://scripts/survival_cargo.gd").bake(parts)
	node.add_child(hull)
	rotor=Node3D.new()
	node.add_child(rotor)
	rotor.position.y=3.59
	tail=Node3D.new()
	node.add_child(tail)
	tail.position=Vector3(.22,2.53,6.9)
	for i in 4:
		var blade:=Node3D.new()
		rotor.add_child(blade)
		blade.rotation.y=PI*.5*i
		Form.rounded(blade,Vector3(3.05,0,0),Vector3(5.95,.045,.28),.021,black)
		Form.rounded(blade,Vector3(5.88,0,0),Vector3(.23,.05,.29),.02,paint)
		var fan:=Node3D.new()
		tail.add_child(fan)
		fan.rotation.x=PI*.5*i
		Form.rounded(fan,Vector3(0,.5,0),Vector3(.04,.95,.14),.019,black)

func tick(game) -> void:
	if not node: return
	var t: float=game.elapsed-start
	rotor.rotation.y=t*18
	tail.rotation.x=t*34
	landed=t>=15 and t<75
	node.position=point+Vector3.UP*(.12+94*(1-smoothstep(0,15,t)+smoothstep(75,90,t)))
	if not landed or game.survival.story.down.has(game.player) or not game.survival.raid.near(game.player,point): boarding=false

func request(game) -> bool:
	if not landed or not game.survival.raid.near(game.player,point): return false
	if not game.survival.raid.can_extract(game,game.player) or game.local.cash<ticket(game,game.player):
		game.say("需达成撤离条件并备有 $500")
	elif game.elapsed-start>64: game.say("航班即将离场，已停止登机")
	elif not boarding:
		boarding=true
		invited.clear()
		var s=game.survival
		for b in s.allies.leaders:
			if s.allies.leaders[b]!=game.player or game.state_by_body[b].hp<=0: continue
			var t: Dictionary=s.allies.traits[b]
			var reply:="我还没达到撤离条件。"
			if s.story.down.has(b): reply="我需要救援。"
			elif game.state_by_body[b].cash<ticket(game,b): reply="钱不够，我走普通出口。"
			elif s.raid.can_extract(game,b):
				if t.obedience+t.favor*.05>=3 or game.state_by_body[b].hp<300:
					invited[b]=true
					reply="收到，跟你登机。"
				else: reply="我留下再搜一阵。"
			s.radio.post(s.story.title(game,b),reply)
	return true
