extends Node3D

var fleets: Array[Dictionary] = []
var models: Array[PackedScene] = []
var _active := false


func set_running(value: bool) -> void:
	_active = value
	set_process(value)


func add_route(points: PackedVector3Array, count: int, speed: float, seed_offset: int) -> void:
	var path := Curve3D.new()
	path.up_vector_enabled = false
	path.bake_interval = .65
	for index in points.size():
		var prev := points[posmod(index-1,points.size())]
		var point := points[index]
		var next := points[(index+1)%points.size()]
		var incoming := (prev-point).normalized()
		var outgoing := (next-point).normalized()
		if incoming.dot(outgoing) < -.98:
			path.add_point(point)
			continue
		var radius := minf(4.5, minf(prev.distance_to(point),next.distance_to(point))*.24)
		path.add_point(point+incoming*radius,Vector3.ZERO,-incoming*radius*.72)
		path.add_point(point+outgoing*radius,-outgoing*radius*.72)
	path.add_point(path.get_point_position(0),path.get_point_in(0))
	var length := path.get_baked_length()
	var cars: Array[Node3D] = []
	if models.is_empty():
		for kind in 6:
			models.append(_model(kind))
	for index in count:
		var car := models[(index+seed_offset)%models.size()].instantiate() as Node3D
		car.name = "Vehicle_%02d" % (index+1)
		add_child(car)
		cars.append(car)
	var fleet := {"path":path,"length":length,"speed":speed,"offset":6.0,"cars":cars}
	fleets.append(fleet)
	_place(fleet)
	if not _active: set_process(false)


func _process(delta: float) -> void:
	for fleet in fleets:
		fleet.offset = fposmod(fleet.offset + fleet.speed * delta, fleet.length)
		_place(fleet)


func _place(fleet: Dictionary) -> void:
	var path: Curve3D = fleet.path
	var length: float = fleet.length
	var cars: Array[Node3D] = fleet.cars
	for index in cars.size():
		var distance := fposmod(fleet.offset + length*index/cars.size(),length)
		var center := path.sample_baked(distance,true)
		var front := path.sample_baked(fposmod(distance+1.1,length),true)
		var rear := path.sample_baked(fposmod(distance-1.1,length),true)
		cars[index].position = center+Vector3.UP*.032
		cars[index].basis = Basis.looking_at((front-rear).normalized(),Vector3.UP,true)


func _finish_material(tint: String, roughness: float, metal := 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(tint)
	material.roughness = roughness
	material.metallic = metal
	return material


func _model(kind: int) -> PackedScene:
	var car := Node3D.new()
	var bus := kind == 2
	var van := kind == 4
	var coat := _finish_material(["#314c64","#a04236","#ddcc9e","#787967","#dadbd0","#5d676b"][kind],.34,.30)
	var trim := _finish_material("#24292b",.72)
	var window := _finish_material("#33474f",.18,.24)
	var rubber := _finish_material("#252627",.93)
	var alloy := _finish_material("#a9ada7",.32,.68)
	var headlamp := _finish_material("#e6dcc0",.23,.17)
	var tail := _finish_material("#8e261e",.35)
	var length := 8.65 if bus else (5.35 if van else 4.65)
	var width := 2.48 if bus else (2.03 if van else 1.84)
	var height := 3.04 if bus else (2.37 if van else 1.41)
	var wheel_radius := .51 if bus else .35
	var axle := length * (.32 if bus else .31)
	var lower := .73 if bus else .47
	var belt := height - (.86 if bus else .46)
	if bus or van:
		_hull(car, coat, [
			Vector4(-length*.49,.42,belt,width*.44),Vector4(-length*.44,.40,belt,width*.49),
			Vector4(length*.45,.40,belt,width*.49),Vector4(length*.50,.48,belt-.07,width*.44)])
		_hull(car,coat, [
			Vector4(-length*.48,belt,height-.13,width*.43),Vector4(-length*.43,belt,height,width*.47),
			Vector4(length*.43,belt,height,width*.47),Vector4(length*.48,belt,height-.14,width*.43)])
		var panes := 6 if bus else 2
		for index in panes:
			var z := -length*.37 + float(index)*(length*.74/maxi(1,panes-1))
			for side: int in [-1,1]:
				_box(car,window,Vector3(side*width*.472,belt+.31,z),
					Vector3(.034,.56,length*.67/panes))
		_box(car,window,Vector3(0,belt+.32,length*.479),Vector3(width*.76,.58,.032))
		if bus:
			_box(car,window,Vector3(0,belt+.30,-length*.479),Vector3(width*.68,.50,.035))
			var panel_edge := _finish_material("#514e44",.72,.16)
			var apron := _finish_material("#767368",.56,.37)
			_box(car,panel_edge,Vector3(0,belt+.18,-length*.503),Vector3(width*.85,.16,.047))
			_box(car,apron,Vector3(0,.78,-length*.502),Vector3(width*.90,.28,.05))
			for rib in 5:
				var y := 1.02+rib*.095
				_box(car,panel_edge,Vector3(0,y,-length*.497),Vector3(width*.62,.034,.033))
				for side: int in [-1,1]:
					_box(car,apron,Vector3(side*width*.494,y,0),Vector3(.05,.029,length*.87))
			for side: int in [-1,1]:
				_box(car,panel_edge,Vector3(side*width*.505,1.73,-length*.12),Vector3(.021,.68,.034))
				_box(car,alloy,Vector3(side*width*.512,1.76,-length*.14),Vector3(.024,.029,.15))
			for side: int in [-1,1]:
				_box(car,alloy,Vector3(side*width*.497,lower+.16,0),Vector3(.033,.14,length*.90))
	else:
		_hull(car,coat,[
			Vector4(-length*.50,.42,.76,width*.42), Vector4(-length*.41,.40,.91,width*.49),
			Vector4(-length*.21,.40,.98,width*.50), Vector4(length*.29,.40,.89,width*.50),
			Vector4(length*.43,.42,.81,width*.47), Vector4(length*.50,.48,.68,width*.40)])
		_hull(car,window,[
			Vector4(-length*.29,.83,.92,width*.44), Vector4(-length*.17,.93,height-.035,width*.40),
			Vector4(length*.095,.92,height,width*.40),Vector4(length*.24,.86,.95,width*.45)])
		_box(car,coat,Vector3(0,height-.02,-.17),Vector3(width*.77,.065,1.20))
		for side: int in [-1,1]:
			_box(car,coat,Vector3(side*width*.422,1.16,-.20),Vector3(.065,.43,.095))
	_box(car,trim,Vector3(0,lower,length*.49),Vector3(width*.87,.16,.12))
	_box(car,trim,Vector3(0,lower,-length*.49),Vector3(width*.87,.18,.12))
	_box(car,alloy,Vector3(0,lower+.065,length*.505),Vector3(.30,.12,.04))
	for side: int in [-1,1]:
		var x := side*width*.34
		_box(car,headlamp,Vector3(x,lower+.22,length*.501),Vector3(width*.21,.135,.068))
		_box(car,tail,Vector3(x,lower+.23,-length*.499),Vector3(width*.16,.15,.066))
		_box(car,trim,Vector3(side*width*.53,height*.81,length*.23),Vector3(.22,.12,.15))
		for z: float in [-axle,axle]:
			var wheel := Vector3(side*(width*.47),wheel_radius,z)
			_cylinder(car,rubber,wheel,wheel_radius,.245)
			_cylinder(car,alloy,wheel+Vector3(side*.129,0,0),wheel_radius*.62,.025)
			_cylinder(car,trim,wheel+Vector3(side*.143,0,0),wheel_radius*.20,.025)
	# Geometry and materials are shared between all vehicles of the same body and paint.
	var scene := PackedScene.new()
	for child in car.get_children(): child.owner = car
	scene.pack(car)
	car.free()
	return scene


func _hull(car: Node3D, material: Material, sections: Array[Vector4]) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(material)
	var rings: Array[PackedVector3Array] = []
	for section in sections:
		var z := section.x
		var low := section.y
		var high := section.z
		var w := section.w
		rings.append(PackedVector3Array([
			Vector3(-w*.89,low,z),Vector3(w*.89,low,z),
			Vector3(w,lerpf(low,high,.28),z),Vector3(w*.97,lerpf(low,high,.81),z),
			Vector3(w*.70,high,z),Vector3(-w*.70,high,z),
			Vector3(-w*.97,lerpf(low,high,.81),z),Vector3(-w,lerpf(low,high,.28),z)]))
	for section in rings.size()-1:
		var a := rings[section]
		var b := rings[section+1]
		for side in a.size():
			var next := (side+1)%a.size()
			for vertex in [a[side],b[side],a[next],a[next],b[side],b[next]]:
				tool.add_vertex(vertex)
	for edge in range(1,7):
		for vertex in [rings[0][0],rings[0][edge],rings[0][edge+1],
				rings[-1][0],rings[-1][edge+1],rings[-1][edge]]:
			tool.add_vertex(vertex)
	tool.generate_normals()
	var mesh := MeshInstance3D.new()
	mesh.mesh = tool.commit()
	car.add_child(mesh)


func _box(parent: Node3D, material: Material, center: Vector3, extent: Vector3) -> void:
	var shape := BoxMesh.new()
	shape.size = extent
	shape.material = material
	var mesh := MeshInstance3D.new()
	mesh.mesh = shape
	mesh.position = center
	parent.add_child(mesh)


func _cylinder(parent: Node3D, material: Material, center: Vector3, radius: float, width: float) -> void:
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = width
	shape.radial_segments = 18
	shape.rings = 1
	shape.material = material
	var mesh := MeshInstance3D.new()
	mesh.mesh = shape
	mesh.position = center
	mesh.rotation.z = PI*.5
	parent.add_child(mesh)
