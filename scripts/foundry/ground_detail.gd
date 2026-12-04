extends Node3D

var _random := RandomNumberGenerator.new()
var _plants := SurfaceTool.new()
var _litter := SurfaceTool.new()


func begin() -> void:
	_random.seed = 48735
	_plants.begin(Mesh.PRIMITIVE_TRIANGLES)
	_litter.begin(Mesh.PRIMITIVE_TRIANGLES)


func frontage(origin: Vector3, width: float, depth: float) -> void:
	for side: int in [-1, 1]:
		for i in 6:
			var x := side * lerpf(1.78, width - .30, (i + _random.randf()) / 6.0)
			var z := depth + _random.randf_range(.24, .67)
			_patch(origin + Vector3(x, .014, z), .24, 3)
		for i in 4:
			var x := side * lerpf(1.95, width - .6, _random.randf())
			_patch(origin + Vector3(x, .012, depth + _random.randf_range(1.5, 3.6)), .26, 3)


func pavement(origin: Vector3, sections: int) -> void:
	for section in sections:
		var angle := _random.randf_range(0, TAU)
		var center := origin + Vector3(_random.randf_range(-8, 8), 0, _random.randf_range(-2.7, 2.7))
		var direction := Vector3(cos(angle), 0, sin(angle))
		for i in _random.randi_range(3, 8):
			center += direction * _random.randf_range(.16, .42)
			_patch(center, .16, _random.randi_range(1, 3))


func verge(origin: Vector3) -> void:
	_patch(origin, .56, 8)


func _patch(center: Vector3, radius: float, count: int) -> void:
	for i in count:
		var offset := Vector3(_random.randf_range(-radius, radius), 0, _random.randf_range(-radius, radius))
		var point := center + offset
		var size := _random.randf_range(.065, .28)
		for blade in _random.randi_range(4, 8):
			var angle := _random.randf_range(0, TAU)
			var outward := Vector3(cos(angle), 0, sin(angle))
			var width := _random.randf_range(.006, .020)
			var height := size * _random.randf_range(.48, 1.23)
			var side := outward.cross(Vector3.UP) * width
			var base := point + outward * _random.randf_range(.01, .04)
			var shoulder := base + outward * height * .42 + Vector3.UP * height * .68
			var tip := base + outward * height * .95 + Vector3.UP * height
			var leaf := Color("#3f5430").lerp(Color("#777844"), _random.randf())
			_triangle(_plants, base-side, shoulder, base+side, leaf.darkened(.26), leaf, leaf.darkened(.26))
			_triangle(_plants, shoulder-side*.67, tip, shoulder+side*.67, leaf, leaf.lightened(.16), leaf)
	for i in count * 2:
		var point := center + Vector3(_random.randf_range(-radius*1.5, radius*1.5), .007, _random.randf_range(-radius*1.5, radius*1.5))
		var forward := Vector3.FORWARD.rotated(Vector3.UP, _random.randf_range(0, TAU)) * _random.randf_range(.018, .061)
		var side := forward.cross(Vector3.UP) * _random.randf_range(.37, .65)
		var color := Color("#795337").lerp(Color("#a68c61"), _random.randf())
		var ridge := point + Vector3.UP * _random.randf_range(.004, .022)
		_triangle(_litter, point+forward, ridge, point+side, color, color.lightened(.16), color)
		_triangle(_litter, point-forward, ridge, point-side, color, color.lightened(.16), color)


func _triangle(builder: SurfaceTool, a: Vector3, b: Vector3, c: Vector3,
		ca: Color, cb: Color, cc: Color) -> void:
	builder.set_color(ca)
	builder.add_vertex(a)
	builder.set_color(cb)
	builder.add_vertex(b)
	builder.set_color(cc)
	builder.add_vertex(c)


func finish() -> void:
	_commit(_plants, "Weeds")
	_commit(_litter, "LeafLitter")


func _commit(builder: SurfaceTool, label: String) -> void:
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.roughness = .9
	builder.set_material(material)
	builder.generate_normals()
	builder.index()
	var instance := MeshInstance3D.new()
	instance.name = label
	instance.mesh = builder.commit()
	add_child(instance)
