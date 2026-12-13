extends RefCounted

# Static components are shared by all instances of a supply type.
static func scene(kind: String) -> PackedScene:
	var root := Node3D.new()
	var dark := Color("202a36")
	var white := Color("f4f5eb")
	if kind == "armor":
		_box(root,Vector3(0,.06,0),Vector3(.38,.12,.4),dark)
		for side in [-1,1]:
			_box(root,Vector3(.13*side,.055,-.24),Vector3(.09,.1,.14),dark)
		for z in [-.1,0,.1]:
			_box(root,Vector3(0,.13,z),Vector3(.33,.035,.083),Color("43689a"))
		_box(root,Vector3(0,.15,-.1),Vector3(.15,.01,.04),white)
	else:
		var medical := kind == "medkit"
		var paint := Color("c73223") if medical else Color("57683e")
		_box(root,Vector3(0,.11,0),Vector3(.46,.21,.28),paint)
		_box(root,Vector3(0,.19,0),Vector3(.48,.025,.3),dark)
		_box(root,Vector3(0,.23,0),Vector3(.48,.055,.3),paint.lightened(.13))
		for side in [-1,1]:
			_box(root,Vector3(.17*side,.16,.146),Vector3(.05,.11,.025),dark)
		if medical:
			_box(root,Vector3(0,.26,0),Vector3(.18,.01,.06),white)
			_box(root,Vector3(0,.26,0),Vector3(.06,.01,.18),white)
			_box(root,Vector3(0,.095,.14),Vector3(.14,.045,.01),white)
			_box(root,Vector3(0,.095,.14),Vector3(.045,.14,.01),white)
		else:
			for x in [-.07,0,.07]:
				_box(root,Vector3(x,.26,0),Vector3(.04,.012,.16),Color("ffc457"))
				_box(root,Vector3(x,.09,.14),Vector3(.04,.1,.01),Color("ffc457"))
	var result := PackedScene.new()
	result.pack(root)
	root.free()
	return result

static func _box(root: Node3D, pos: Vector3, size: Vector3, color: Color) -> void:
	var part := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	mesh.material = material
	part.mesh = mesh
	root.add_child(part)
	part.owner = root
	part.position = pos
