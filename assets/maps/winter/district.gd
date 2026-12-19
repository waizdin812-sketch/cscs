extends Node3D

const PLAN = preload("res://assets/maps/winter/layout.json")
const DOOR = preload("res://scripts/foundry/door.gd")
const FINISH = ["Asphalt012","Concrete034","Gravel023","PavingStones092","Road007","Rocks025","Wood049","brick"]
var doors := []
var floors := []
var walkers := []
var landmarks := {}
var ramps: Array[Vector3] = [Vector3(194,2.65,13)]
var city := preload("res://assets/maps/winter/city.gd").new()
var running := false
var groups := {}
var materials := {}
var chunks := {}
var anchors := []
var blocked := {}
var parts := {}
var batches := {}
var roofs: Array[AABB] = []

# Normalize library meshes around their base, preserving component transforms.
func _prop(id: String, origin: Vector3, scale3 := Vector3.ONE, yaw := 0.0, part := "") -> void:
	if not parts.has(id):
		var model = load("res://assets/maps/winter/library/"+id+".scn").instantiate()
		parts[id] = []
		for child in model.get_children():
			parts[id].append([child.name,child.mesh,child.transform])
		model.free()
	var placement := Transform3D(Basis(Vector3.UP,yaw) * Basis.from_scale(scale3),origin)
	for data in parts[id]:
		if part!="" and data[0]!=part: continue
		var tr: Transform3D = data[2]
		if id!="metal_office_desk":
			var bounds: AABB = tr*data[1].get_aabb()
			tr.origin -= Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
		var mesh: Mesh = data[1]
		var cell := Vector2i(floori(origin.x/48),floori(origin.z/48))
		var key := Vector3i(cell.x,cell.y,mesh.get_instance_id() & 0x7fffffff)
		if not batches.has(key): batches[key]=[mesh,[],240 if part!="" or id=="fir_sapling_medium" else 65]
		batches[key][1].append(placement*tr)

func _plant(p: Vector3) -> void:
	for side in [-1,1]:
		var bed := p+Vector3(5.6*side,-.09,10.7)
		_box(bed-Vector3.UP*.57,Vector3(4.6,1.14,4.2),14,true)
		_prop("fir_sapling_medium",bed,Vector3.ONE*.63,side)
		for i in 8:
			_prop("grass_medium_01",bed+Vector3(cos(i*.785),0,sin(i*.785))*1.45,Vector3(3,1,3),i)
	_box(p+Vector3(0,-.65,11.65),Vector3(6.6,.32,2.3),3)


var homes := []

func add_house(p: Vector3, town: bool) -> void:
	homes.append([p,1 if town else 0])

func _ready() -> void:
	for index in homes.size():
		if index%10 in [2,5,8]: continue
		var home: Array=homes[index]
		_build(home[0],home[1])
	for entry in PLAN.data.roads:
		if entry[0]==1:
			var end: Array=entry[1].back()
			ramps.append(Vector3(end[0],end[1],end[2]))
		_road(entry[1],entry[0]>0)
	# Valley crossings and ramps to the two elevated north/south trunks.
	# 立交桥只保留四分之一：每段都会生成大量桥面、护栏和桥墩碰撞体。
	var spans: Array = []
	for z in [-527,-466,-382,-260,-68,74,307,385,456]:
		spans.append([Vector3(-168,2.44,z),Vector3(-32,2.44,z)])
	for z in [-265,280]:
		spans.append([Vector3(28,10.24,z),Vector3(89,2.36,z)])
	spans.append([Vector3(-149,15,-374),Vector3(-225,2.45,-374)])
	spans.append([Vector3(-149,5,374),Vector3(-182,2.44,374)])
	spans.append([Vector3(206,12.3,-148),Vector3(129,2.48,-134)])
	spans.append([Vector3(206,12.3,12),Vector3(130,2.43,12)])
	spans.append([Vector3(204,12.35,138),Vector3(128,2.42,138)])
	spans.append([Vector3(-303,2.51,31),Vector3(-303,2.51,93)])
	spans.append([Vector3(-412,2.65,19),Vector3(-412,2.65,90)])
	spans.append([Vector3(180,2.57,105),Vector3(265,2.83,105)])
	spans.append([Vector3(260,2.83,105),Vector3(307,3.38,194)])
	spans.append([Vector3(306,3.38,194),Vector3(371,6.9,269)])
	spans.append([Vector3(173,11.48,-463),Vector3(93,2.44,-463)])
	spans.append([Vector3(45,10.22,341),Vector3(117,2.45,343)])
	spans.append([Vector3(28,10.22,-218),Vector3(-33,2.45,-218)])
	for i in range(0,spans.size(),4):
		_span(spans[i][0],spans[i][1])
	add_child(city)
	city.build(self)
	for row in PLAN.data.plots:
		_build(Vector3(row[0],row[1],row[2]),int(row[3]))
	for base in landmarks.values():
		_walker(base+Vector3(1.62,.04,0),Vector3(0,0,5.8))
		var offset := Vector3(-.15,.04,0) if base == landmarks["游泳馆"] else Vector3(-.84,3.64,0)
		_walker(base+offset,Vector3(0,0,5.3))
	for entry in batches.values():
		var node := MultiMeshInstance3D.new()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = entry[0]
		mm.instance_count = entry[1].size()
		for i in mm.instance_count: mm.set_instance_transform(i,entry[1][i])
		node.multimesh = mm
		node.visibility_range_end = entry[2]
		add_child(node)
	batches.clear()
	parts.clear()
	for key in groups:
		var data: Array = groups[key]
		var instance := MultiMeshInstance3D.new()
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		var mesh := BoxMesh.new()
		mesh.size = Vector3.ONE
		mesh.material = _material(key.z)
		batch.mesh = mesh
		batch.instance_count = data.size()
		for i in data.size(): batch.set_instance_transform(i,data[i])
		instance.multimesh = batch
		add_child(instance)
	groups.clear()
	chunks.clear()

func _material(id: int) -> StandardMaterial3D:
	if materials.has(id): return materials[id]
	var mat := StandardMaterial3D.new()
	if id in [8,9,11,12,14,15]:
		mat.albedo_texture = load("res://assets/maps/foundry/leafy_grass__Diffuse.jpg" if id==14 else "res://assets/maps/winter/scans/"+("slate_floor_02" if id==15 else "plastered_wall_03")+"_Diffuse.jpg")
		mat.uv1_triplanar = true
		mat.uv1_world_triplanar = true
		mat.uv1_scale = Vector3.ONE*.35
		mat.albedo_color = Color({8:"eee7db",9:"a5b6bd",11:"994839",12:"547665",14:"b6bd94",15:"fafafa"}[id])
	elif id < FINISH.size():
		mat.albedo_texture = load("res://assets/maps/winter/district/"+FINISH[id]+".res")
		mat.uv1_triplanar = true
		mat.uv1_world_triplanar = true
		mat.uv1_scale = Vector3.ONE*.28
	else:
		mat.albedo_color = Color(["e6e7da","293c49","b99754","7d2633","3e6659","ffce81"][id-8])
		if id == 13:
			mat.emission_enabled = true
			mat.emission = Color("#ffbd67")
	materials[id] = mat
	return mat

func _box(p: Vector3, size: Vector3, id: int, solid := true, basis3 := Basis.IDENTITY, draw := true) -> void:
	var key := Vector3i(floori(p.x/90),floori(p.z/90),id)
	if draw and not groups.has(key): groups[key] = []
	if draw: groups[key].append(Transform3D(basis3 * Basis.from_scale(size),p))
	if not solid: return
	var sector := Vector2i(key.x,key.y)
	if not chunks.has(sector):
		var body := StaticBody3D.new()
		add_child(body)
		chunks[sector] = body
	var collider := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collider.shape = shape
	collider.transform = Transform3D(basis3,p)
	chunks[sector].add_child(collider)

func _span(a: Vector3,b: Vector3) -> void:
	if absf(a.y-b.y)>2: ramps.append(a if a.y<b.y else b)
	var n := ceili(a.distance_to(b)/4)
	var axes := Basis.looking_at(b-a)
	for i in n:
		var p := a.lerp(b,(i+.5)/n)
		anchors.append(p)
		var length := a.distance_to(b)/n
		_box(p-axes.y*.16,Vector3(5.4,.32,length+.04),3,true,axes)
		if i%4==2:
			_box(p-Vector3.UP*(p.y*.5+1.2),Vector3(.72,p.y+2.35,.72),1)
		for side in [-1,1]:
			if i>1 and i<n-2:
				_box(p+axes.x*2.61*side+axes.y*.17,Vector3(.11,.34,length+.05),12,false,axes)

func _over_road(p: Vector3, own: Array) -> bool:
	for road in PLAN.data.roads:
		if is_same(road[1],own): continue
		for row in road[1]:
			if absf(row[0]-p.x)<6 and absf(row[2]-p.z)<6: return true
	return false

func _road(points: Array, high: bool) -> void:
	for i in range(1,points.size()):
		var r: Array = points[i]
		var q: Array = points[i-1]
		var a := Vector3(q[0],q[1],q[2])
		var b := Vector3(r[0],r[1],r[2])
		var mid := (a+b)*.5
		var axes := Basis.looking_at(b-a)
		var length := a.distance_to(b)
		var width := 9.0 if high else 7.2
		var height := mid.y - float(q[3]+r[3])*.5
		var bridge := height > 1.25
		var thickness := .46 if bridge else maxf(.22,height+.24)
		_box(mid-axes.y*thickness*.5,Vector3(width,thickness,length+.22),0 if high else 4,true,axes)
		anchors.append(mid)
		blocked[Vector2i(roundi(mid.x/5),roundi(mid.z/5))] = true
		_box(mid+axes.y*.02,Vector3(.14,.022,length*.54),10,false,axes)
		for sign_side in [-1,1]:
			var side: Vector3 = mid+axes.x*(width*.5-.24)*sign_side
			_box(side+axes.y*.02,Vector3(.13,.025,length),8,false,axes)
			if bridge and i%5 not in [0,1] and i>4:
				_box(side+axes.y*.18,Vector3(.18,.36,length+.15),1,false,axes)
				_box(side+axes.y*.4,Vector3(.22,.08,length+.15),8,false,axes)
			elif height > .38:
				_box(side-axes.y*height*.54,Vector3(.9,height+.04,length+.2),2,true,axes)
		if bridge and i%4==0 and i>5 and not _over_road(mid,points):
			_box(mid-Vector3.UP*(height*.5+.45),Vector3(1.6,height+.7,1.6),1)
			_box(mid-Vector3.UP*.63,Vector3(width-.4,.55,1.6),1,false,axes)
		if i%9==0:
			var pole := mid+axes.x*(width*.5-.28)
			_prop("street_lamp_01",pole,Vector3.ONE*1.32,axes.get_euler().y)

# Downward cones keep lighting on the occupied floor. Fade before rendering distant interiors.
func _ceiling_light(origin: Vector3, tint: Color, energy: float, shadows: bool) -> void:
	var light := SpotLight3D.new()
	light.position = origin + Vector3.UP*3.18
	light.rotation.x = -PI*.5
	light.light_color = tint
	light.light_energy = energy
	light.spot_range = 7.2
	light.spot_angle = 71
	light.spot_angle_attenuation = .38
	light.spot_attenuation = .65
	light.shadow_enabled = shadows
	light.shadow_normal_bias = .45
	light.distance_fade_enabled = true
	light.distance_fade_begin = 19
	light.distance_fade_shadow = 13
	light.distance_fade_length = 9
	add_child(light)

func _build(p: Vector3, style: int) -> void:
	var levels: int = [2,3,6,3,10,3,1][style]
	var wall: int = [7,1,9,3,9,7,3][style]
	var trim: int = [12,11,8,9,9,8,12][style]
	roofs.append(AABB(p-Vector3(8,0,8),Vector3(16,3.6*levels,16)))
	_plant(p)
	for x in range(-2,3):
		for z in range(-2,3): blocked[Vector2i(roundi(p.x/5)+x,roundi(p.z/5)+z)] = true
	_box(p-Vector3.UP*.87,Vector3(16,1.74,16),15)
	for sign_side in [-1,1]:
		for i in 7:
			_box(p+Vector3(0,-.13-i*.19,sign_side*(8.15+.37*i)),Vector3(4,.26,.41),3)
	_door(p+Vector3(-1,0,8))
	if levels>=6: city.add_lift(p+Vector3(-5.9,0,5.65),levels)
	for level in levels+1:
		var base := p+Vector3.UP*level*3.6
		for z in [-6.7,0.0,6.7]:
			anchors.append(base+Vector3(0,0,z))
		anchors.append(base+Vector3(4.75,0,-6.7))
		anchors.append(base+Vector3(4.75,0,6.7))
		if level>0:
			if levels>=6:
				_box(base+Vector3(-2.5,-.12,-1.95),Vector3(11,.24,12.1),6)
				_box(base+Vector3(-.675,-.12,6.05),Vector3(7.35,.24,3.9),6)
				_box(base+Vector3(-7.725,-.12,6.05),Vector3(.55,.24,3.9),6)
				_box(base+Vector3(-5.9,-.12,7.6),Vector3(3.1,.24,.8),6)
			else: _box(base+Vector3(-2.5,-.12,0),Vector3(11,.24,16),6)
			for s in [-1,1]: _box(base+Vector3(5.5,-.12,s*6.5),Vector3(5,.24,3),6)
			_box(base+Vector3(7,-.12,0),Vector3(2,.24,10),6)
		if level==levels:
			for side in [-1,1]:
				_box(base+Vector3(0,.35,side*7.9),Vector3(16,.7,.2),8)
				_box(base+Vector3(side*7.9,.35,0),Vector3(.2,.7,16),8)
			break
		floors.append(base)
		if style >= 4:
			_ceiling_light(base+Vector3(.25,0,2.65),Color("#fff1e3"),3.2,level==0)
			_ceiling_light(base+Vector3(1.6,0,-2.75),Color("#dbeaff"),2.45,false)
			if style == 6:
				for z in [-3,3]:
					_ceiling_light(base+Vector3(-4.6,0,z),Color("#ccefff"),2.0,false)
		if style == 5:
			_prop("standing_chalkboard_01",base+Vector3(-5.45,0,-6.5),Vector3(2.2,1.35,1))
			for x in [-6.7,-4.5]:
				for z in [-2.4,-.6,1.2,3.0]:
					_prop("SchoolDesk_01",base+Vector3(x,0,z),Vector3(1.32,.94,1.12))
					_prop("SchoolChair_01",base+Vector3(x,0,z+.63))
					_box(base+Vector3(x,.41,z+.22),Vector3(.94,.82,1.08),6,true,Basis.IDENTITY,false)
		elif style==4:
			for z in [-3,0,3]:
				_prop("metal_office_desk",base+Vector3(-5.7,0,z))
				_prop("GreenChair_01",base+Vector3(-5.7,0,z+.93),Vector3.ONE,PI)
				_prop("desk_lamp_arm_01",base+Vector3(-6.39,.79,z),Vector3.ONE*.75)
				_box(base+Vector3(-5.7,.39,z),Vector3(2,.78,.91),6,true,Basis.IDENTITY,false)
		elif style!=6:
			_prop("WoodenTable_01",base+Vector3(-5.5,0,-4))
			_prop("GreenChair_01",base+Vector3(-5.5,0,-3.2),Vector3.ONE,PI)
			_box(base+Vector3(-5.5,.275,-4),Vector3(1.8,.55,.65),6,true,Basis.IDENTITY,false)
		_prop("modular_fire_escape",base+Vector3(4.5,0,0),Vector3(3.34,.9,2.19),PI/2)
		for i in 20:
			_box(base+Vector3(4.5,.18*i+.04,4.75-.5*i),Vector3(3,.28,.505),3,true,Basis.IDENTITY,false)
		for side in [-1,1]:
			for front in [true,false]:
				var basis3 := Basis.IDENTITY if front else Basis(Vector3.UP,PI/2)
				var center: Vector3 = base+basis3.z*7.9*side
				for x in [-7.15,-3.55,3.55,7.15]:
					_box(center+basis3.x*x+Vector3.UP*1.65,Vector3(1.55,3.3,.27),wall,true,basis3)
				for x in [-4.5,4.5]:
					_box(center+basis3.x*x+Vector3.UP*.48,Vector3(7,.96,.29),wall,true,basis3)
				if level>0 or not front:
					_box(center+Vector3.UP*1.62,Vector3(2,3.25,.28),wall,true,basis3)
				_box(center+Vector3.UP*2.95,Vector3(16,.88,.31),wall,true,basis3)
				_box(center+Vector3.UP*3.42,Vector3(16.55,.22,.65),trim,false,basis3)
				var facing: Vector3 = basis3.z*side
				var angle := atan2(facing.x,facing.z)
				var facade := "modular_urban_apartments_facade"
				for x in [-5.35,-1.9,1.9,5.35]:
					var at: Vector3 = center+basis3.x*x+facing*.16
					_prop(facade,at+Vector3.UP*.92,Vector3(1.01,.82,.92),angle,"window_centered_large_02")
					if style in [2,4]:
						_prop(facade,at+facing*.03,Vector3(1.13,1.1,1),angle,"wall_window_centered_large_02")
				if level==levels-1:
					for x in [-6,-2,2,6]:
						_prop(facade,center+basis3.x*x+Vector3.UP*3.25+facing*.24,Vector3(1.34,.88,1),angle,"crown_standard_standard_01")
				if not front and side==1 and level%2==0:
					_prop("exterior_aircon_unit",center+facing*.33+Vector3.UP*1.2,Vector3.ONE,angle)
		if style==6: continue
		_box(base+Vector3(-3,1.65,-1),Vector3(.2,3.3,7),wall)
		_prop("modern_ceiling_lamp_01",base+Vector3(-5.5,2.41,0))
	if style>=4:
		var title: String = ["世贸大厦","雪原学校","游泳馆"][style-4]
		landmarks[title] = p
		var signboard := Label3D.new()
		signboard.text = title
		signboard.font_size = 112
		signboard.pixel_size = .008
		signboard.position = p+Vector3(0,2.94,8.32)
		signboard.modulate = Color("#ffe49e")
		add_child(signboard)
	if style == 6:
		_prop("lifebuoy",p+Vector3(-4.3,1.44,-7.62))
		var pool := p+Vector3(-4.3,0,0)
		for side in [-1,1]:
			_box(pool+Vector3(2.58*side,.35,0),Vector3(.32,.7,12),3)
			_box(pool+Vector3(0,.35,5.85*side),Vector3(5,.7,.3),3)
		var water := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(4.92,11.55)
		var mat := StandardMaterial3D.new()
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color = Color(.06,.61,.84,.74)
		mat.roughness = .12
		plane.material = mat
		water.mesh = plane
		water.position = pool+Vector3.UP*.6
		add_child(water)
		for x in [-.8,.8]:
			for z in 32: _box(pool+Vector3(x,.62,-5.4+z*.35),Vector3(.09,.09,.31),11 if z%2 else 8,false)
		for i in 3: _box(pool+Vector3(2.87+i*.24,.53-i*.2,0),Vector3(.28,.24,2),3)
	if style == 3:
		for x in [-7,-4,-2,2,4,7]:
			_box(p+Vector3(x,5.4,10.5),Vector3(.7,11,.7),8)
			for y in [.3,10.4]: _box(p+Vector3(x,y,10.5),Vector3(1.1,.6,1.1),10)
		_box(p+Vector3(0,11,9.5),Vector3(17,.7,4),3)
		for i in 9: _box(p+Vector3(0,11.5+.32*i,9.5),Vector3(16-i*1.7,.33,4),10,false)
	elif style == 0:
		for s in [-1,1]:
			_box(p+Vector3(-4.5,8.6,s*4),Vector3(7,.3,9),11,true,Basis(Vector3.RIGHT,s*.32))

func _door(p: Vector3) -> void:
	var door := DOOR.new()
	door.position = p
	add_child(door)
	var panel := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(2,2.5,.15)
	mesh.material = _material(6)
	panel.mesh = mesh
	panel.position = Vector3(1,1.25,0)
	door.add_child(panel)
	var collider := CollisionShape3D.new()
	collider.shape = BoxShape3D.new()
	collider.shape.size = mesh.size
	collider.position = panel.position
	door.add_child(collider)
	var area := Area3D.new()
	area.collision_layer = 0
	area.collision_mask = 2
	area.position = p+panel.position
	add_child(area)
	var clearance := CollisionShape3D.new()
	clearance.shape = BoxShape3D.new()
	clearance.shape.size = Vector3(2,2.5,.65)
	area.add_child(clearance)
	door.occupants = area
	doors.append(door)

func use_door(camera: Camera3D) -> bool:
	for door in doors:
		var offset: Vector3 = door.position+Vector3(1,1.25,0)-camera.global_position
		if offset.length()<3.2 and (offset.length()<1.6 or offset.normalized().dot(-camera.global_basis.z)>.1):
			door.toggle()
			return true
	return false

func _walker(point: Vector3, axis: Vector3) -> void:
	var actor := Node3D.new()
	add_child(actor)
	actor.position = point
	var residents := ["Tifa","Male_Adult_01","Female_Adult_03","Male_Adult_02"]
	if point.distance_to(landmarks["游泳馆"])<2.0:
		residents = ["MHXX","PillarWoman"]
	var id: String = residents[walkers.size()%residents.size()]
	var model: Node3D = preload("res://scripts/studio_pose.gd").instantiate_model(load("res://assets/maps/winter/npc/"+id+".scn"))
	actor.add_child(model)
	var animation := model.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
	animation.play("stroll")
	animation.seek(randf()*animation.current_animation_length,true)
	var body := CharacterBody3D.new()
	body.collision_layer = 4
	body.collision_mask = 0
	body.set_meta("resident",walkers.size())
	var collider := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = .33
	capsule.height = 1.86
	collider.shape = capsule
	body.add_child(collider)
	add_child(body)
	collider.position.y = .93
	body.position = point
	walkers.append({"body":body,"hp":100,"actor":actor,"anim":animation,"base":point,"axis":axis,"phase":randf()*TAU})

func _physics_process(delta: float) -> void:
	if city.active != running:
		city.active = running
		city.traffic.set_running(running)
		if is_instance_valid(city.officer): city.officer.freeze_pose(not running)
	for walker in walkers:
		if walker.hp<=0: continue
		var anim: AnimationPlayer = walker.anim
		if not running:
			anim.speed_scale = 0
			continue
		walker.phase += delta*.25
		var t: float = walker.phase
		var speed := absf(cos(t))
		anim.speed_scale = speed*walker.axis.length()*.16
		var actor: Node3D = walker.actor
		actor.position = walker.base+walker.axis*sin(t)
		walker.body.position = actor.position
		var heading := atan2(walker.axis.x,walker.axis.z)
		actor.rotation.y = lerp_angle(actor.rotation.y,heading if cos(t)>0 else heading+PI,minf(1,delta*5))

func assist(body: CharacterBody3D) -> void:
	for door in doors:
		var offset: Vector3 = door.position+Vector3.RIGHT-body.position
		if not door.opened and offset.length_squared()<6.25 and offset.dot(-body.global_basis.z)>0:
			door.toggle()
			return
