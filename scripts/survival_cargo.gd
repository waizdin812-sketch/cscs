extends RefCounted

# Curated variants. Standard NST models remain in the regular rotation.
const PREMIUM := [
	"ak47gold","m4a1gold","ak47dragon","m4a1dragon","guitar","m4a1scope","ak47knife",
	"cartblue","cartred","awpcamo","trg42g","m95","dualkriss","mp5tiger","watergun",
	"crossbow","sl8g","waterpistol","lugerg","deaglegold","infinityex2",
	"golden_ak47","thompson_gold","awp_xmas","m134_xmas","m249_xmas","mg3_xmas",
	"m249ex","qbb95ex","m1887g","usas12camo","m134","svdex","dmp7a1","infinityex1"
]
var next := 300.0
var flight := {}

const Form=preload("res://scripts/survival_shapes.gd")
static var cases:={}

# Build once per finish. Each case has two moving pieces sharing cached meshes.
static func bake(parts: Node3D) -> ArrayMesh:
	var tools:={}
	for part in parts.get_children():
		var m: Material=part.mesh.surface_get_material(0)
		if not tools.has(m):
			tools[m]=SurfaceTool.new()
			tools[m].begin(Mesh.PRIMITIVE_TRIANGLES)
			tools[m].set_material(m)
		tools[m].append_from(part.mesh,0,part.transform)
	var result:=ArrayMesh.new()
	for tool in tools.values(): tool.commit(result)
	parts.free()
	return result

static func build_case(kind: String) -> Array:
	var base:=Node3D.new()
	var lid:=Node3D.new()
	var death:=kind=="death"
	var paint:=Form.material(Color("#763861") if death else (Color("#cb4526") if kind=="air" else Color("#247e76")),.14,.48)
	var trim:=Form.material(Color("#c7bdca") if death else Color("#ffb640"),.28,.4)
	var rubber:=Form.material(Color("#1f262a"))
	var steel:=Form.material(Color("#7b8587"),.66,.26)
	Form.rounded(base,Vector3(0,.065,0),Vector3(.85,.114,.565),.04,rubber)
	Form.rounded(base,Vector3(0,.23,0),Vector3(.808,.383,.528),.048,paint)
	Form.rounded(base,Vector3(0,.414,0),Vector3(.85,.05,.56),.02,rubber)
	Form.rounded(base,Vector3(0,.434,0),Vector3(.746,.018,.459),.008,steel)
	Form.rounded(lid,Vector3(0,.045,.28),Vector3(.854,.091,.567),.032,paint)
	Form.rounded(lid,Vector3(0,-.003,.28),Vector3(.745,.022,.46),.01,rubber)
	for sign in [-1,1]:
		var x: float=sign*.303
		Form.rounded(base,Vector3(x,.225,0),Vector3(.062,.39,.57),.014,trim)
		Form.rounded(lid,Vector3(x,.056,.28),Vector3(.062,.112,.58),.014,trim)
		Form.rail(base,Vector3(x-.064,.438,-.28),Vector3(x+.064,.438,-.28),.021,steel)
		Form.rounded(lid,Vector3(x,-.013,.578),Vector3(.089,.144,.038),.014,rubber)
		Form.rounded(lid,Vector3(x,-.03,.601),Vector3(.066,.082,.017),.008,steel)
		Form.rounded(base,Vector3(sign*.11,.292,.287),Vector3(.048,.092,.079),.016,steel)
		Form.rounded(base,Vector3(sign*.405,.235,0),Vector3(.036,.157,.295),.016,rubber)
		Form.rail(base,Vector3(sign*.43,.26,-.122),Vector3(sign*.43,.26,.122),.018,steel)
	Form.rail(base,Vector3(-.115,.29,.324),Vector3(.115,.29,.324),.024,rubber)
	for i in 5:
		var x: float=(i-2)*.094
		Form.rounded(base,Vector3(x,.174,0),Vector3(.052,.195,.551),.018,paint)
		if not death: Form.rounded(lid,Vector3(x,.089,.28),Vector3(.049,.03,.411),.013,paint)
	if death:
		for angle in [-.62,.62]:
			Form.rounded(lid,Vector3(0,.093,.28),Vector3(.47,.012,.06),.005,trim).rotation.y=angle
	return [bake(base),bake(lid)]

static func box(game,pos: Vector3,kind: String) -> Node3D:
	var root: Node3D=game._world_item("",pos)
	if not cases.has(kind): cases[kind]=build_case(kind)
	for i in 2:
		var part:=MeshInstance3D.new()
		part.mesh=cases[kind][i]
		part.name="Lid" if i else "Case"
		if i: part.position=Vector3(0,.44,-.28)
		root.add_child(part)
	if kind=="death": root.scale=Vector3(1.25,.64,.86)
	elif kind=="air": root.scale=Vector3(2.3,3.3,3)
	return root

static func animate(game, node: Node3D, actor: CharacterBody3D) -> void:
	var lid := node.get_node("Lid") as Node3D
	lid.rotation.x=0
	node.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT).tween_property(lid,"rotation:x",-1.95,.42)
	game._play_sound(actor,"res://assets/sounds/m4a1_boltpull.wav")

func reset() -> void:
	for loadout in flight.get("loads",[]):
		if is_instance_valid(loadout.get("box")): loadout.box.queue_free()
	for key in ["plane"]:
		if is_instance_valid(flight.get(key)): flight[key].queue_free()
	flight={}
	next=300

func launch(game, points: Array,count:=1) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	var volume := BoxShape3D.new()
	volume.size=Vector3(4,120,4)
	query.shape=volume
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var candidates := points.duplicate()
	candidates.shuffle()
	var loads:=[]
	var target := Vector3.INF
	var low := Vector3.INF
	var high := -Vector3.INF
	for p in points:
		low=low.min(p)
		high=high.max(p)
	for p in candidates:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP,p-Vector3.UP*2,1))
		if hit.is_empty() or hit.normal.y<.98 or not hit.collider is StaticBody3D: continue
		query.transform.origin=hit.position+Vector3.UP*60.4
		if space.intersect_shape(query,1).is_empty():
			if loads.any(func(loadout):return loadout.target.distance_to(hit.position)<12): continue
			if not target.is_finite(): target=hit.position
			loads.append({"target":hit.position})
			if loads.size()>=count: break
	if loads.size()!=count: return false
	var edge := low.lerp(high,randf())
	if randi()%2: edge.x=[low.x,high.x].pick_random()
	else: edge.z=[low.z,high.z].pick_random()
	edge.y=high.y+100
	var release := Vector3(target.x,edge.y,target.z)
	var plane: Node3D=game._world_item("",edge)
	aircraft(plane)
	var heading := edge.direction_to(release)
	if heading.is_zero_approx(): heading=Vector3.FORWARD
	plane.look_at(edge+heading)
	flight={"loads":loads,"plane":plane,"release":release,"target":target,"dir":heading,"at":game.elapsed+edge.distance_to(release)/55}
	return true

func aircraft(plane: Node3D) -> void:
	var shell:=Form.material(Color("#859699"),.25,.46)
	var glass:=Form.material(Color("#153044"),.38,.18)
	var graphite:=Form.material(Color("#34414b"),.48,.34)
	var stripe:=Form.material(Color("#e96135"))
	var hull:=Curve.new()
	hull.max_value=2
	for p in [Vector2(0,.04),Vector2(.025,.84),Vector2(.09,1.54),Vector2(.18,1.82),Vector2(.57,1.84),Vector2(.7,1.55),Vector2(.96,.38),Vector2(1,.08)]:
		hull.add_point(p)
	for i in hull.point_count: hull.set_point_left_mode(i,Curve.TANGENT_LINEAR)
	Form.patch(plane,72,100,func(u,v):
		var r:=hull.sample_baked(v)
		return Vector3(cos(u*TAU)*r,sin(u*TAU)*r*1.06+2.2*smoothstep(.58,1,v),v*25-12),shell)
	for side in [-1,1]:
		for i in 3:
			Form.patch(plane,12,8,func(u,v):
				var t: float=.065+v*.051
				var a: float=(i+u*.95)*.43+.08
				var r:=hull.sample_baked(t)+.04
				return Vector3(side*r*sin(a),r*cos(a)*1.06,t*25-12),glass)
		for i in 7:
			Form.rail(plane,Vector3(side*1.7,.22,i*1.25-6.8),Vector3(side*1.86,.22,i*1.25-6.8),.18,glass)
		for tail in [false,true]:
			Form.patch(plane,64,16,func(u,v):
				var chord: float=lerpf(1.62,.55,v) if tail else lerpf(2.9,1.09,v)
				var x: float=side*v*(6.3 if tail else 16.2)
				var z: float=(9.3 if tail else -1.7)+v*(1.8 if tail else 3.5)+chord*cos(u*TAU)
				return Vector3(x,(2.3 if tail else 1.3)+v*.42+chord*.147*sin(u*TAU)*(1-.43*cos(u*TAU)),z),shell)
		for span in [5.1,10.1]:
			var pos:=Vector3(span*side,.02,span*.22-2.9)
			Form.rounded(plane,pos+Vector3(0,.93,.45),Vector3(.27,1.15,2.45),.12,graphite)
			Form.rail(plane,pos+Vector3.BACK*2,pos+Vector3.FORWARD*1.41,.63,shell,1.01)
			Form.rail(plane,pos+Vector3.FORWARD*1.41,pos+Vector3.FORWARD*1.56,1.01,graphite,.92)
			Form.rail(plane,pos+Vector3.FORWARD*1.56,pos+Vector3.FORWARD*1.85,.28,shell,.055)
			Form.rail(plane,pos+Vector3.BACK*2,pos+Vector3.BACK*2.4,.6,graphite,.48)
	Form.patch(plane,48,28,func(u,v):
		return Vector3(.27*sin(TAU*u)*(1-.65*v),1.7+5.6*v,9.4+v*2.5+(2.5-v*1.65)*cos(TAU*u)),stripe)

func parachute(root: Node3D) -> void:
	var rig:=Node3D.new()
	rig.name="Rig"
	root.add_child(rig)
	rig.scale=Vector3.ONE/root.scale
	var orange:=Form.material(Color("#e85123"))
	var cream:=Form.material(Color("#ffdea1"))
	var rope:=Form.material(Color("#eee5cc"))
	for i in 24:
		Form.patch(rig,12,28,func(u,v):
			var angle: float=TAU*(u+i)/24
			var arch: float=lerpf(.07,PI*.5,v)
			var billow: float=sin(PI*u)*sin(arch)
			var radius: float=(4+.14*billow)*sin(arch)
			return Vector3(radius*cos(angle),7.95+2.46*cos(arch)+.19*billow,radius*sin(angle)),cream if i%6<2 else orange)
		var axis:=Vector3.RIGHT.rotated(Vector3.UP,TAU*i/24)
		Form.rail(rig,axis*.68+Vector3.UP*1.72,axis*4+Vector3.UP*7.96,.014,rope)

func smoke(root: Node3D) -> void:
	var plume := CPUParticles3D.new()
	root.add_child(plume)
	plume.scale=Vector3.ONE/root.scale
	plume.position.y=.56
	plume.amount=130
	plume.lifetime=6
	plume.direction=Vector3.UP
	plume.gravity=Vector3(.35,.5,0)
	plume.spread=17
	plume.initial_velocity_min=2
	plume.initial_velocity_max=3
	plume.scale_amount_min=1
	plume.scale_amount_max=2.4
	var quad := QuadMesh.new()
	var mat := StandardMaterial3D.new()
	mat.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED
	mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.vertex_color_use_as_albedo=true
	var tex := GradientTexture2D.new()
	tex.fill=GradientTexture2D.FILL_RADIAL
	tex.fill_from=Vector2(.5,.5)
	tex.fill_to=Vector2(1,.5)
	tex.gradient=Gradient.new()
	tex.gradient.colors=PackedColorArray([Color(1,.14,.03,.84),Color(1,.25,.06,0)])
	mat.albedo_texture=tex
	quad.material=mat
	plume.mesh=quad
	plume.color_ramp=Gradient.new()
	plume.color_ramp.colors=PackedColorArray([Color.WHITE,Color(1,1,1,0)])
	plume.emitting=true

func tick(game, points: Array) -> void:
	if game.elapsed>=next and flight.is_empty():
		next+=300 if launch(game,points) else 5
	if flight.is_empty(): return
	var t: float=game.elapsed-flight.at
	if is_instance_valid(flight.plane):
		flight.plane.position=flight.release+flight.dir*t*55
		if t>20: flight.plane.queue_free()
	if t<0: return
	for loadout in flight.loads:
		descend(game,t,loadout)
	if t>=35: flight={}

func descend(game,t: float,loadout: Dictionary) -> void:
	if not loadout.has("box"):
		loadout.box=box(game,flight.release,"air")
		parachute(loadout.box)
	var node: Node3D=loadout.box
	var progress:=clampf(t/35,0,1)
	node.position=flight.release.lerp(loadout.target,progress)
	node.position+=Vector3(sin(t*.58)*1.1,0,sin(t*.38)*.74)*sin(progress*PI)
	node.rotation.z=.065*sin(t*.84)*sin(progress*PI)
	if t<35: return
	node.get_node("Rig").queue_free()
	smoke(node)
	var pool := PREMIUM.filter(func(id): return game.catalog.weapons.has(id) and game.catalog.weapons[id].buyable)
	pool.shuffle()
	var items := []
	for id in pool.slice(0,3):
		items.append({"id":id,"clip":game.catalog.weapons[id].clip,"full":true})
	for id in ["medkit","armor","ammo","side_ammo"]: items.append({"id":id,"clip":0})
	game.crates.append({"node":node,"owner":"空投补给","items":items,"air":true})
