extends RefCounted

const Form=preload("res://scripts/survival_shapes.gd")
const Cargo=preload("res://scripts/survival_cargo.gd")
var vehicles:=[]
var cases:=[]
var path: Curve3D
var start_at:=0.0
var offset:=0.0
var riding:=false
var stopped:=false
var landing:=Vector3.INF
var landed:=false
var seat: Node3D
var fleet:={}
var hidden:=[]
var last_stop:=-1

func reset(game) -> void:
	if riding: dismount(game)
	for box in cases:
		if game.opened_crate==box and game.bag_panel.visible: game._toggle_bag()
		game.crates.erase(box)
		if is_instance_valid(box.node): box.node.queue_free()
	cases.clear()
	for v in vehicles:
		if is_instance_valid(v): v.queue_free()
	for v in hidden:
		if is_instance_valid(v): v.show()
	hidden.clear()
	vehicles.clear()
	path=null
	fleet={}
	seat=null
	landing=Vector3.INF
	landed=false
	riding=false
	stopped=false
	last_stop=-1

func trailer(game,passenger: bool) -> Node3D:
	var root: Node3D=game._world_item("",Vector3.ZERO)
	var blue:=Form.material(Color("#365764"),.35,.45)
	var gold:=Form.material(Color("#f7b554"),.32,.4)
	var rubber:=Form.material(Color("#27292a"))
	var aluminum:=Form.material(Color("#9babad"),.65,.29)
	var parts:=Node3D.new()
	Form.rounded(parts,Vector3(0,.61,0),Vector3(2.1,.22,4.46),.06,blue)
	Form.rounded(parts,Vector3(0,.742,0),Vector3(2.04,.065,4.4),.025,aluminum)
	Form.rail(parts,Vector3(0,.51,-2.17),Vector3(0,.51,-3.07),.078,rubber)
	for side in [-1,1]:
		for z in [-1.46,1.46]:
			Form.rail(parts,Vector3(side*.78,.39,z),Vector3(side*1.09,.39,z),.39,rubber)
			Form.rail(parts,Vector3(side*1.09,.39,z),Vector3(side*1.104,.39,z),.22,aluminum)
			Form.rail(parts,Vector3(side*1.105,.39,z),Vector3(side*1.157,.39,z),.086,blue)
		for z in [-2.1,2.1]:
			var top:=Vector3(side*.99,2.84 if passenger else 1.42,z)
			Form.rail(parts,Vector3(side*.99,.77,z),top,.041,blue)
		Form.rail(parts,Vector3(side*.99,1.42,-2.1),Vector3(side*.99,1.42,2.1),.028,gold)
		for i in 7:
			Form.rounded(parts,Vector3(side*1.053,.63,i*.62-1.85),Vector3(.022,.082,.45),.009,gold if i%2==0 else aluminum)
		if passenger:
			Form.rounded(parts,Vector3(side*.77,1.02,0),Vector3(.42,.2,3.65),.08,rubber)
			Form.rounded(parts,Vector3(side*.955,1.38,0),Vector3(.105,.55,3.65),.048,blue)
	if passenger: Form.rounded(parts,Vector3(0,2.84,0),Vector3(2.17,.145,4.54),.069,blue)
	var model:=MeshInstance3D.new()
	model.mesh=Cargo.bake(parts)
	root.add_child(model)
	return root

func convoy(game,events) -> bool:
	var s=game.survival
	var traffic=s.district.city.traffic if is_instance_valid(s.district) else s.architecture.urban.traffic
	var best:=INF
	for route in traffic.fleets:
		if route.length<195: continue
		for j in 12:
			var t: float=route.length*j/12
			var p: Vector3=route.path.sample_baked(t)
			if not s.raid.available(s,p): continue
			var distance: float=p.distance_to(game.player.position)
			if distance<best:
				best=distance
				offset=t
				fleet=route
	if fleet.is_empty(): return false
	path=fleet.path
	for v in fleet.cars:
		if v.visible:
			hidden.append(v)
			v.hide()
	start_at=game.elapsed
	var truck: Node3D=game._world_item("",Vector3.ZERO)
	var model: Node3D=load("res://assets/maps/winter/library/truck.scn").instantiate()
	truck.add_child(model)
	model.scale=Vector3.ONE*.81
	model.position.y=1.3
	model.rotation.y=PI
	var goods:=trailer(game,false)
	seat=trailer(game,true)
	vehicles=[truck,goods,seat]
	for i in 3:
		var supplies: Array=[[{"id":"medkit","clip":0},{"id":"medkit","clip":0}],[{"id":"armor","clip":300},{"id":"helmet","clip":300}],[{"id":"ammo","clip":0},{"id":"fieldpack","clip":7}]][i]
		var box: Dictionary=events.crate(game,Vector3.ZERO,"列车货箱",supplies)
		box.node.reparent(goods)
		box.node.position=Vector3(0,.78,(i-1)*1.26)
		box.transport=true
		cases.append(box)
	tick(game,events)
	return true

func update_convoy(game,events,age: float) -> void:
	var leg:=mini(2,int(age/34))
	var local_time:=age-34*leg
	var leg_length:=minf(135,path.get_baked_length()*.32)
	var distance:=offset+leg_length*(leg+smoothstep(18,34,local_time))
	stopped=local_time<18 or leg==2
	for i in vehicles.size():
		var sample:=fposmod(distance-[0.0,6.3,11.55][i],path.get_baked_length())
		var v: Node3D=vehicles[i]
		v.position=path.sample_baked(sample,true)+Vector3.UP*.03
		var forward:=path.sample_baked(fposmod(sample+1,path.get_baked_length()),true)-path.sample_baked(fposmod(sample-1,path.get_baked_length()),true)
		if forward.length_squared()>.01: v.basis=Basis.looking_at(forward.normalized())
	events.point=vehicles[1].position
	if stopped and leg!=last_stop:
		last_stop=leg
		game.survival.radio.play_clip(game,"运输队","stop"," 第%d站 · [F] 取货 [L] 上下车"%(leg+1))
	if not stopped and game.opened_crate.get("transport",false): game._toggle_bag()
	if riding:
		game.player.position=seat.to_global(Vector3(0,.8,0))
		game.player.velocity=Vector3.ZERO
		if game.survival.story.down.has(game.player) or game.local.hp<=0: dismount(game)

func board(game) -> bool:
	if not path or not stopped: return false
	if riding:
		dismount(game)
		return true
	if game.player.position.distance_to(seat.position)>4.3: return false
	if not game.survival.events.visible(game,game.player.position,seat.position): return false
	riding=true
	game.survival.story.log_event(game,"搭乘公路列车")
	return true

func dismount(game) -> void:
	riding=false
	var p=game.player
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	for dir in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK]:
		var spot:=seat.to_global(dir*2.6)
		var ground:=space.intersect_ray(PhysicsRayQueryParameters3D.create(spot+Vector3.UP*1.3,spot-Vector3.UP*1.5,1))
		if ground.is_empty() or ground.normal.y<.8: continue
		var query:=PhysicsShapeQueryParameters3D.new()
		var shape:=CapsuleShape3D.new()
		shape.radius=.35
		shape.height=1.84
		query.shape=shape
		query.transform.origin=ground.position+Vector3.UP*.98
		query.exclude=[p.get_rid()]
		if space.intersect_shape(query,1).is_empty():
			p.position=ground.position+Vector3.UP*.05
			return

func airfield(game,events) -> bool:
	var s=game.survival
	var query:=PhysicsShapeQueryParameters3D.new()
	var shape:=BoxShape3D.new()
	shape.size=Vector3(34,120,32)
	query.shape=shape
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	for p in s.drop_points:
		if p.y>12 or not s.raid.available(s,p): continue
		query.transform.origin=p+Vector3.UP*60.72
		if not space.intersect_shape(query,1).is_empty(): continue
		var level:=true
		for q in [Vector3.ZERO,Vector3.RIGHT*12,Vector3.LEFT*12,Vector3.FORWARD*12,Vector3.BACK*12]:
			var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+q+Vector3.UP,p+q-Vector3.UP,1))
			if hit.is_empty() or hit.normal.y<.9:
				level=false
				break
		if not level: continue
		var clear:=true
		for i in range(1,9):
			var center: Vector3=p+Vector3.BACK*18*i+Vector3.UP*(60.7+2.35*i*i)
			query.transform.origin=center
			if not space.intersect_shape(query,1).is_empty():
				clear=false
				break
		if clear:
			landing=p
			break
	if not landing.is_finite(): return false
	start_at=game.elapsed
	var plane: Node3D=game._world_item("",landing)
	s.cargo.aircraft(plane)
	vehicles.append(plane)
	events.point=landing
	tick(game,events)
	return true

func tick(game,events) -> void:
	var age:=maxf(0,game.elapsed-start_at)
	if path:
		update_convoy(game,events,age)
	elif landing.is_finite() and not landed:
		var t:=clampf(age/19,0,1)
		var plane: Node3D=vehicles[0]
		plane.position=landing+Vector3.BACK*210*(1-t)+Vector3.UP*(2+135*pow(1-t,2.25))
		plane.rotation.x=-.18*(1-t)
		plane.rotation.z=.04*sin(t*PI*4)
		if t>=1:
			landed=true
			var smoke:=Node3D.new()
			plane.add_child(smoke)
			smoke.position=Vector3(5.1,.3,-1)
			game.survival.cargo.smoke(smoke)
			for i in 3:
				var pos:=landing+Vector3(4+i*1.55,0,7)
				var hit: Dictionary=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pos+Vector3.UP*2,pos-Vector3.UP*2,1))
				if hit.is_empty(): continue
				var box: Dictionary=events.crate(game,hit.position,"应急行李",[{"id":"medkit","clip":0},{"id":"ammo","clip":0}])
				box.key=i==0
				box.transport=true
				cases.append(box)
			game.survival.radio.play_clip(game,"机组","landed")
