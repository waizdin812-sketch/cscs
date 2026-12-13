extends Node3D

const Door := preload("res://scripts/foundry/door.gd")
const ASSETS := "res://assets/maps/foundry/"
const STOREY := 3.05
const PALETTES := [
	["#b98571", "#4e514c", 2, 6.4, 5.5],
	["#dfd8c3", "#596d69", 5, 6.8, 5.8],
	["#a5afb5", "#41464b", 4, 5.8, 5.9],
	["#ba9b73", "#3d4c55", 3, 6.5, 5.2],
	["#b8ac98", "#653d35", 6, 6.0, 5.7],
]
# Paired residential streets and blocks around the open promenades.
const OPEN_POSITIONS := [
	Vector2(-178, 53), Vector2(-158, 59), Vector2(-122, -1), Vector2(-102, 1),
	Vector2(-122, 53), Vector2(-102, 59), Vector2(-66, -59), Vector2(-46, -53),
	Vector2(-10, 53), Vector2(10, 59), Vector2(46, 53), Vector2(66, 59),
]

var doors: Array[Door] = []
var roof_areas: Array[AABB] = []
var weather_meshes: Array[MeshInstance3D] = []
var floors: Array[Vector3] = []
var buildings: Array[Node3D] = []
var _materials := {}
var _groups := {}
var _detailed_materials := {}
var _body: StaticBody3D
const Urban := preload("res://scripts/foundry/urban.gd")
var urban: Urban
const GroundDetail := preload("res://scripts/foundry/ground_detail.gd")
var ground_detail: GroundDetail
var shade_trees: Array[MeshInstance3D] = []
var _foliage_materials := {}


func build(district: Node3D, existing_collision: StaticBody3D) -> void:
	ground_detail = GroundDetail.new()
	ground_detail.name = "GroundDetail"
	add_child(ground_detail)
	ground_detail.begin()
	var index := 0
	for node in district.get_children():
		var house := node as MeshInstance3D
		if house == null: continue
		if String(house.name).begins_with("jacaranda_tree") or String(house.name).begins_with("fir_tree_01"):
			_prepare_tree(house)
		if String(house.name).begins_with("Streets"):
			for surface in house.mesh.get_surface_count():
				var original_surface := house.mesh.surface_get_material(surface) as StandardMaterial3D
				if original_surface and original_surface.resource_name.begins_with("concrete_pavement_03"):
					house.set_surface_override_material(surface, _detail(original_surface, 4))
		if not String(house.name).begins_with("Housing"): continue
		var plot := Vector2(house.position.x, house.position.z)
		if plot in OPEN_POSITIONS:
			var original := _matching_collision(existing_collision, plot)
			if original:
				existing_collision.remove_child(original)
				original.queue_free()
			var row := OPEN_POSITIONS.find(plot)
			_build_apartment(house.position, row % PALETTES.size())
			house.free()
		else:
			var original := _matching_collision(existing_collision, plot)
			var height := 0.77 + float((index * 13) % 9) * .067
			house.scale.y *= height
			if original:
				original.shape.size.y *= height
				original.position.y = house.position.y + original.shape.size.y * .5
				var size: Vector3 = original.shape.size
				roof_areas.append(AABB(Vector3(plot.x - size.x*.5, house.position.y, plot.y-size.z*.5), size))
			_recolor(house, index)
		index += 1
	_build_embankment(district)
	urban = Urban.new()
	urban.name = "EastDistrict"
	add_child(urban)
	urban.build(self, district)
	ground_detail.finish()


func _matching_collision(body: StaticBody3D, plot: Vector2) -> CollisionShape3D:
	for child: CollisionShape3D in body.get_children():
		if Vector2(child.position.x, child.position.z).is_equal_approx(plot):
			return child
	return null


func _recolor(house: MeshInstance3D, index: int) -> void:
	var palette: Array = PALETTES[(index * 7 + 1) % PALETTES.size()]
	for surface in house.mesh.get_surface_count():
		var original := house.mesh.surface_get_material(surface) as StandardMaterial3D
		if original == null or not "plaster" in original.resource_name: continue
		var family := index % 3
		var key := original.resource_name + str(palette[0]) + str(family)
		if not _materials.has(key):
			var tinted := original.duplicate() as StandardMaterial3D
			tinted.albedo_color = Color(palette[0]).lerp(Color.WHITE, .32)
			var repaint := _painted("fired_brick" if family == 0 else "lime_render", Color.WHITE)
			tinted.albedo_texture = repaint.albedo_texture
			tinted.normal_enabled = true
			tinted.normal_texture = repaint.normal_texture
			tinted.normal_scale = .68
			tinted.roughness_texture = repaint.roughness_texture
			tinted.uv1_scale = Vector3(3.8, 3.8, 1)
			tinted.resource_name = repaint.resource_name
			_materials[key] = tinted
		house.set_surface_override_material(surface, _detail(_materials[key]))


func _surface(key: String, tint: Color) -> StandardMaterial3D:
	var id := key + tint.to_html()
	if _materials.has(id): return _materials[id]
	var material := StandardMaterial3D.new()
	material.resource_name = key
	material.albedo_color = tint
	material.roughness = 0.86
	if key == "painted_steel":
		material.resource_name = key
		_materials[id] = material
		return material
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if not key.is_empty():
		var albedo := ASSETS + key + "__Diffuse.jpg"
		var normal := ASSETS + key + "__nor_gl.jpg"
		if key == "plaster":
			var stem := ASSETS + "modular_urban_apartments_facade__textures__modular_urban_apartments_facade_plaster"
			albedo = stem + "_diff_2k.jpg"
			normal = stem + "_nor_gl_2k.jpg"
		material.albedo_texture = load(albedo)
		material.normal_enabled = true
		material.normal_texture = load(normal)
		material.normal_scale = .52
	_materials[id] = material
	return material


func _painted(key: String, tint: Color) -> StandardMaterial3D:
	var id := key + tint.to_html()
	if _materials.has(id): return _materials[id]
	var material := _surface("", tint).duplicate() as StandardMaterial3D
	var stem := ASSETS + "repaint/" + key
	material.resource_name = key
	material.albedo_texture = load(stem + "_color.jpg")
	material.normal_enabled = true
	material.normal_texture = load(stem + "_normal.png")
	material.normal_scale = .82
	material.roughness_texture = load(stem + "_rough.jpg")
	_materials[id] = material
	return material


func _begin(parent: Node3D) -> void:
	_body = StaticBody3D.new()
	parent.add_child(_body)
	_groups.clear()


func _collision(parent: CollisionObject3D, center: Vector3, size: Vector3, tilt := 0.0) -> void:
	var slot := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	slot.shape = shape
	slot.position = center
	slot.rotation.x = tilt
	parent.add_child(slot)


func _box(material: Material, center: Vector3, size: Vector3, solid := false,
		tile := 2.2, tilt := 0.0, weather := false) -> void:
	var key := [material, weather]
	if not _groups.has(key):
		var builder := SurfaceTool.new()
		builder.begin(Mesh.PRIMITIVE_TRIANGLES)
		builder.set_material(material)
		_groups[key] = builder
	var builder: SurfaceTool = _groups[key]
	var mesh := BoxMesh.new()
	mesh.size = size
	var arrays := mesh.get_mesh_arrays()
	var basis := Basis(Vector3.RIGHT, tilt)
	for index in arrays[Mesh.ARRAY_INDEX]:
		var normal: Vector3 = arrays[Mesh.ARRAY_NORMAL][index]
		var point: Vector3 = arrays[Mesh.ARRAY_VERTEX][index]
		var world := basis * point + center
		var uv := Vector2(world.x, world.z)
		if absf(normal.x) > .5: uv = Vector2(world.z, -world.y)
		if absf(normal.z) > .5: uv = Vector2(world.x, -world.y)
		builder.set_uv(uv / tile)
		builder.set_normal(basis * normal)
		builder.add_vertex(basis * point + center)
	if solid: _collision(_body, center, size, tilt)


func _detail(source: StandardMaterial3D, override_kind := -1) -> Material:
	if override_kind < 0 and source.resource_name not in ["fired_brick", "lime_render", "oak_door", "clay_tile", "asphalt_04", "concrete_pavement_03", "painted_steel"]:
		return source
	var key := [source, override_kind]
	if _detailed_materials.has(key): return _detailed_materials[key]
	var material := ShaderMaterial.new()
	material.resource_name = source.resource_name
	material.shader = preload("res://scripts/foundry/surface_detail.gdshader")
	material.set_shader_parameter("color_map", source.albedo_texture)
	material.set_shader_parameter("normal_map", source.normal_texture)
	material.set_shader_parameter("rough_map", source.roughness_texture)
	material.set_shader_parameter("tint", source.albedo_color)
	material.set_shader_parameter("uv_scale", Vector2(source.uv1_scale.x, source.uv1_scale.y))
	material.set_shader_parameter("aggregate", preload("res://assets/maps/foundry/concrete_pavement_03__Diffuse.jpg"))
	var kind: int = {"oak_door": 1, "asphalt_04": 2, "clay_tile": 3, "concrete_pavement_03": 5, "painted_steel": 6}.get(source.resource_name, 0)
	if override_kind >= 0: kind = override_kind
	if kind == 4:
		material.set_shader_parameter("paving_color", preload("res://assets/maps/foundry/cobblestone_04__Diffuse.jpg"))
		material.set_shader_parameter("paving_normal", preload("res://assets/maps/foundry/cobblestone_04__nor_gl.jpg"))
	material.set_shader_parameter("surface_kind", kind)
	_detailed_materials[key] = material
	return material


func _finish(parent: Node3D) -> void:
	for key in _groups:
		var builder: SurfaceTool = _groups[key]
		builder.generate_tangents()
		builder.index()
		var instance := MeshInstance3D.new()
		instance.mesh = builder.commit()
		instance.mesh.surface_set_material(0, _detail(key[0]))
		parent.add_child(instance)
		if key[1]: weather_meshes.append(instance)
	_groups.clear()


func _build_apartment(origin: Vector3, style: int) -> void:
	var palette: Array = PALETTES[style]
	var levels: int = palette[2]
	var width: float = palette[3]
	var depth: float = palette[4]
	var facade := _painted("fired_brick" if style in [0, 2, 3] else "lime_render",
		[Color("#d6bab0"), Color("#d2c8b2"), Color("#a5afbe"), Color("#ad9290"), Color("#e1d2bd")][style])
	var frame := _surface("painted_steel", Color(palette[1]))
	var trim := _surface("concrete_pavement_03", Color("#d8ccb6") if style % 2 == 0 else Color("#a6a8a3"))
	var wall := _painted("lime_render", Color("#cec0a8"))
	var floor_mat := _surface("cobblestone_04", Color("#acaa9e"))
	var upper_floor := _surface("concrete_pavement_03", Color("#c0b0a1"))
	var roof := _surface("gravel_floor", Color("#777c80"))
	var rail := _surface("", Color("#3c4b4d"))
	var house := Node3D.new()
	house.name = "Apartment_%02d" % (buildings.size() + 1)
	house.position = origin
	add_child(house)
	buildings.append(house)
	house.set_meta("storeys",levels)
	house.set_meta("stair_x",(-width-3.45)*.5)
	for level in levels:
		floors.append(origin+Vector3(0,level*STOREY+(.09 if level==0 else 0),0))
	roof_areas.append(AABB(origin - Vector3(width+.3,0,depth+.3), Vector3(2*width+.6, levels*STOREY, 2*depth+.6)))
	_begin(house)
	_box(floor_mat, Vector3(0,.045,0), Vector3(width*2,.09,depth*2), true)
	var positions := [-width*.72, -width*.28, width*.29, width*.72]
	for level in levels:
		var base := level * STOREY
		var y := base + STOREY*.5
		_box(facade, Vector3(-width,y,0), Vector3(.34,STOREY,depth*2), true)
		_box(facade, Vector3(width,y,0), Vector3(.34,STOREY,depth*2), true)
		var span := 1.33 + .20 * (style % 3)
		for side: int in [-1, 1]:
			var front := side == 1
			var line := depth * side
			var windows: Array[Vector2] = []
			for x: float in positions: windows.append(Vector2(x,span))
			if front and level == 0: windows.append(Vector2(0,1.64))
			windows.sort_custom(func(a: Vector2,b: Vector2): return a.x<b.x)
			var last := -width
			for opening in windows:
				var left := opening.x-opening.y*.5
				_panel(facade, Vector3((last+left)*.5,y,line), Vector3(left-last,STOREY,.34))
				var entrance := front and level == 0 and is_zero_approx(opening.x)
				var sill := 0.0 if entrance else .96
				var top := 2.58 if entrance else 2.50
				_panel(facade, Vector3(opening.x,base+sill*.5,line), Vector3(opening.y,sill,.34))
				_panel(facade, Vector3(opening.x,base+(top+STOREY)*.5,line), Vector3(opening.y,STOREY-top,.34))
				if not entrance:
					_window(frame, trim, opening.x, base+sill, line, opening.y, top-sill)
				last = opening.x+opening.y*.5
			_panel(facade, Vector3((last+width)*.5,y,line), Vector3(width-last,STOREY,.34))
			_box(trim, Vector3(0,base+.15,line+side*.10), Vector3(width*2,.22,.47))
			if style in [0,3,4]:
				_box(trim, Vector3(0,base+2.72,line+side*.11), Vector3(width*2,.13,.40))
		for side: int in [-1, 1]:
			var wall_x := side*(width+.18)
			_box(trim, Vector3(wall_x,base+.25,0), Vector3(.09,.16,depth*2))
			if style in [0, 3, 4]:
				for z: float in [-depth+.40, depth-.40]:
					_box(trim, Vector3(wall_x,y,z),Vector3(.13,STOREY,.48))
			if style in [1, 2, 4]:
				for z: float in [-depth*.58, depth*.58]:
					_box(trim, Vector3(wall_x,base+1.78,z),Vector3(.12,1.28,1.07))
					_box(frame, Vector3(wall_x+side*.075,base+1.78,z),Vector3(.05,1.08,.86))
					for louver in 5:
						_box(trim, Vector3(wall_x+side*.109,base+1.34+louver*.21,z),Vector3(.033,.032,.85))
		if level > 0:
			# Narrow stairwell at the west side. Landings link it to a full-width corridor.
			_box(upper_floor, Vector3((-3.35+width)*.5,base-.08,0), Vector3(width+3.35,.16,depth*2), true)
			_box(floor_mat, Vector3((-width-3.35)*.5,base-.08,(-depth-4.02)*.5), Vector3(width-3.35,.16,depth-4.02), true)
			_box(floor_mat, Vector3((-width-3.35)*.5,base-.08,(depth+3.54)*.5), Vector3(width-3.35,.16,depth-3.54), true)
			_box(rail, Vector3(-3.38,base+.95,.35), Vector3(.06,.06,6.40))
			_collision(_body, Vector3(-3.38,base+.48,.35), Vector3(.09,.96,6.40))
			for z in [-2.85, -2.1, -.7, .7, 2.1, 3.5]:
				_box(rail, Vector3(-3.38,base+.47,z), Vector3(.06,.94,.06))
		# Room divider ends short of both hallways. Furniture gives each room scale.
		_box(wall, Vector3(1.37,y,-.45), Vector3(.14,STOREY-.20,3.7), true)
		_box(trim, Vector3(width-1.07,base+.41,depth-1.36), Vector3(1.6,.82,.49), true)
		_box(upper_floor, Vector3(width-1.07,base+.86,depth-1.36), Vector3(1.68,.08,.58))
		_box(frame, Vector3(3.5,base+.43,-depth+1.2), Vector3(1.2,.86,.60), true)
		_box(trim, Vector3(3.5,base+.90,-depth+1.2), Vector3(1.27,.08,.70))
		_add_light(house, Vector3(.4,base+2.67,.9))
		if level < levels - 1:
			for tread in 16:
				var top := base + (tread + 1) * STOREY / 16.0
				var run := .83 if tread == 15 else .45
				_box(floor_mat, Vector3((-width-3.45)*.5,top-.17,3.54-tread*.45-run*.5), Vector3(width-3.54,.34,run), true)
	var roof_y := levels*STOREY
	_box(roof, Vector3(0,roof_y+.03,0), Vector3(width*2+.37,.28,depth*2+.35), true, 2.6, 0, true)
	for side in [-1,1]:
		_box(facade, Vector3(0,roof_y+.42,depth*side), Vector3(width*2,.8,.24), true)
		_box(trim, Vector3(0,roof_y+.84,depth*side), Vector3(width*2+.36,.10,.35))
		_box(facade, Vector3(width*side,roof_y+.42,0), Vector3(.24,.8,depth*2), true)
	var canopy_depth := 1.45 + style * .12
	_box(frame, Vector3(0,2.66,depth+canopy_depth*.40), Vector3(2.78,.16,canopy_depth))
	_box(trim, Vector3(0,.055,depth+.55), Vector3(2.54,.11,1.15), false, 1.2, 0, true)
	for side in [-1,1]:
		_box(frame, Vector3(side*1.08,1.31,depth+canopy_depth*.65), Vector3(.14,2.62,.14), true)
		_box(rail, Vector3(side*(width-.24),levels*STOREY*.5,depth+.26), Vector3(.10,levels*STOREY,.10))
	_add_door(house, depth, style)
	_finish(house)
	ground_detail.frontage(origin, width, depth)
	ground_detail.pavement(origin + Vector3(0, .014, depth + 3.8), 8)


func _panel(material: Material, center: Vector3, size: Vector3) -> void:
	if size.x > .01 and size.y > .01: _box(material, center, size, true)


func _window(frame: Material, trim: Material, x: float, bottom: float, z: float, width: float, height: float) -> void:
	_box(trim, Vector3(x,bottom-.03,z), Vector3(width+.22,.095,.56))
	for edge in [-1, 1]:
		_box(frame, Vector3(x+edge*(width*.5-.04),bottom+height*.5,z), Vector3(.085,height,.14))
		_box(frame, Vector3(x,bottom+height*(edge+1)*.5,z), Vector3(width,.085,.14))
	_box(frame, Vector3(x,bottom+height*.56,z), Vector3(width,.055,.085))
	_box(frame, Vector3(x,bottom+height*.5,z), Vector3(.055,height,.085))
	# A low invisible barrier prevents stepping through an open window.
	_collision(_body, Vector3(x,bottom+.19,z), Vector3(width,.38,.13))


func _add_light(house: Node3D, center: Vector3) -> void:
	var bulb := _surface("", Color("#eee1bc"))
	_box(bulb, center+Vector3.UP*.23, Vector3(.6,.08,.29))
	var light := OmniLight3D.new()
	light.position = center
	light.light_color = Color("#ffe4bc")
	light.light_energy = .72
	light.omni_range = 5.8
	light.omni_attenuation = 1.80
	house.add_child(light)


func _add_door(house: Node3D, depth: float, style: int) -> void:
	var door := Door.new()
	door.name = "EntryDoor"
	door.position = Vector3(-.75,.09,depth)
	house.add_child(door)
	var oak := _painted("oak_door", [Color.WHITE, Color("#abbbc2"), Color("#c2aa91"),
		Color("#a4baa7"), Color("#ad8d80")][style])
	var dark := _painted("oak_door", Color("#8f8582"))
	var metal := _surface("", Color("#967b49")).duplicate() as StandardMaterial3D
	metal.metallic = .78
	metal.roughness = .37
	var reveal := _painted("lime_render", Color("#ac9d83"))
	_box(reveal, Vector3(0,2.52,depth+.051), Vector3(1.86,.17,.27))
	for side: int in [-1,1]:
		_box(reveal, Vector3(side*.80,1.28,depth+.055), Vector3(.10,2.47,.27))
	# Keep frame geometry on the building and batch all the moving details on the leaf.
	var frame_groups := _groups.duplicate()
	_groups.clear()
	_box(dark, Vector3(.75,1.20,0), Vector3(1.50,2.40,.092))
	for side: int in [-1,1]:
		for x: float in [.104,1.396]:
			_box(oak, Vector3(x,1.20,side*.052), Vector3(.19,2.40,.045),false,1.1)
		for y: float in [.12,.957,1.52,2.29]:
			_box(oak, Vector3(.75,y,side*.052), Vector3(1.12,.15,.047),false,1.1)
		for x: float in [.485,1.015]:
			for panel: Vector2 in [Vector2(.53,.59),Vector2(1.24,.37),Vector2(1.91,.53)]:
				var center := Vector3(x,panel.x,side*.066)
				_box(oak, center,Vector3(.425,panel.y,.048),false,.74)
				for edge: int in [-1,1]:
					_box(dark, center+Vector3(edge*.205,0,side*.025),Vector3(.027,panel.y+.013,.016))
					_box(dark, center+Vector3(0,edge*panel.y*.5,side*.025),Vector3(.42,.025,.018))
		_box(metal, Vector3(1.34,1.06,side*.087),Vector3(.102,.28,.033))
		_box(metal, Vector3(1.34,1.109,side*.133),Vector3(.042,.043,.10))
		_box(metal, Vector3(1.25,1.10,side*.176),Vector3(.206,.036,.038))
		_box(dark, Vector3(1.34,.993,side*.107),Vector3(.018,.036,.014))
	for y: float in [.24,1.2,2.18]:
		var hinge := MeshInstance3D.new()
		var pin := CylinderMesh.new()
		pin.top_radius = .029
		pin.bottom_radius = .029
		pin.height = .125
		pin.radial_segments = 12
		pin.material = metal
		hinge.mesh = pin
		hinge.position = Vector3(.033,y,.085)
		door.add_child(hinge)
	_finish(door)
	_groups = frame_groups
	_collision(door, Vector3(.75,1.20,0), Vector3(1.50,2.40,.15))
	var clearance := Area3D.new()
	clearance.collision_layer = 0
	clearance.collision_mask = 2
	clearance.position = Vector3(0,0,depth)
	house.add_child(clearance)
	_collision(clearance, Vector3(0,1.0,.24), Vector3(1.8,2.0,1.6))
	door.occupants = clearance
	doors.append(door)


func reset_doors() -> void:
	for door in doors: door.reset_door()


func door_at(camera: Camera3D) -> Door:
	var source := camera.global_position
	var ray := PhysicsRayQueryParameters3D.create(source, source-camera.global_basis.z*2.8, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if not hit.is_empty() and hit.collider is Door:
		return hit.collider
	# An open door can be edge-on when approached from the street.
	for door in doors:
		if not door.opened: continue
		var center := door.global_position + Vector3(.78,1.18,0)
		var offset := center-source
		if offset.length() < 2.7 and offset.normalized().dot(-camera.global_basis.z) > .86:
			if hit.is_empty() or source.distance_to(hit.position) > offset.length()-.20: return door
	return null


func use_door(camera: Camera3D) -> bool:
	var door := door_at(camera)
	if door == null: return false
	door.toggle()
	return true


func _build_embankment(district: Node3D) -> void:
	var terrain := Node3D.new()
	terrain.name = "WestTerraces"
	add_child(terrain)
	_begin(terrain)
	var grass := _surface("leafy_grass", Color("#a8af79"))
	var paving := _surface("cobblestone_04", Color("#b2aaa0"))
	var rock := _surface("brick_wall_13", Color("#8f8780"))
	var cap := _surface("concrete_pavement_03", Color("#c9bdab"))
	var steel := _surface("", Color("#4d5c56"))
	# The west verge is 20 m wide. The inner service road remains at street level.
	for z in [-142.0, -52.0, 38.0, 128.0]:
		for section: Vector4 in [
			Vector4(-38, -24, 0, 2.0), Vector4(-24,-10,2.0,2.0),
			Vector4(-10,5,2.0,4.8), Vector4(5,17,4.8,4.8),
			Vector4(17,35,4.8,0)
		]:
			var length := section.y-section.x
			var rise := section.w-section.z
			var slope := -atan2(rise, length)
			var slab_length := Vector2(length,rise).length()
			var mid := Vector3(-199.5,(section.z+section.w)*.5-.11,z+(section.x+section.y)*.5)
			_box(paving, mid, Vector3(4.1,.22,slab_length), true, 1.6, slope, true)
			for flank in [-1,1]:
				_box(grass, mid+Vector3(flank*4.85,-.025,0),Vector3(5.6,.22,slab_length),true,2.6,slope,true)
				_box(rock, mid+Vector3(flank*7.65,-2.55,0),Vector3(.28,5.2,slab_length),true,2.0,slope)
		for flank in [-1,1]:
			_box(cap, Vector3(-199.5+flank*7.64,4.80,z+11),Vector3(.52,.18,12),false,1.3,0,true)
			_box(steel, Vector3(-199.5+flank*7.63,5.66,z+11),Vector3(.075,.065,12))
			for offset in [5.0,8.0,11.0,14.0,17.0]:
				_box(steel, Vector3(-199.5+flank*7.63,5.25,z+offset),Vector3(.07,.86,.07))
		_reuse_prop(district, terrain, "jacaranda_tree", Vector3(-204,4.8,z+12), .56)
		_reuse_prop(district, terrain, "painted_wooden_bench", Vector3(-196.1,4.80,z+14), 1.25)
		_reuse_prop(district, terrain, "shrub_02", Vector3(-204,2.0,z-15), 1.25)
	for house in buildings:
		var origin := house.position
		_reuse_prop(district, terrain, "shrub_02", origin+Vector3(4.9,.04,6.8), .75)
		_reuse_prop(district, terrain, "painted_wooden_bench", origin+Vector3(-3.9,.04,7.3), 1.15)
		_box(cap, origin+Vector3(3.55,.18,6.75), Vector3(1.4,.36,.62),false,1.0,0,true)
		for offset: Vector3 in [Vector3(-4.6,0,8.8), Vector3(4.7,0,8.8)]:
			var planter := origin+offset
			_box(rock, planter+Vector3.UP*.24,Vector3(1.25,.48,1.06),false,1.1)
			_box(grass, planter+Vector3.UP*.48,Vector3(1.16,.035,.95),false,1.0,0,true)
			_reuse_prop(district, terrain, "shrub_02", planter+Vector3.UP*.48, .55)
		_reuse_prop(district, terrain, "fire_hydrant", origin+Vector3(6.1,.04,9.3), 1.0)
	_finish(terrain)


func _reuse_prop(source: Node3D, target: Node3D, prefix: String, point: Vector3, size: float) -> void:
	for child in source.get_children():
		if child is MeshInstance3D and String(child.name).begins_with(prefix):
			var instance := MeshInstance3D.new()
			instance.mesh = child.mesh
			instance.position = point
			instance.scale = Vector3.ONE*size
			target.add_child(instance)
			if prefix in ["jacaranda_tree", "fir_tree_01"]:
				_prepare_tree(instance)
			return


func _prepare_tree(tree: MeshInstance3D) -> void:
	# Alpha-clipped leaves use the main mesh for the shadow pass so their UVs are present.
	tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var mesh := tree.mesh as ArrayMesh
	if mesh:
		mesh.shadow_mesh = null
	for index in tree.mesh.get_surface_count():
		var source := tree.mesh.surface_get_material(index) as StandardMaterial3D
		if source == null or source.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
			continue
		if not _foliage_materials.has(source):
			var canopy := source.duplicate() as StandardMaterial3D
			canopy.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			canopy.alpha_scissor_threshold = .30
			canopy.cull_mode = BaseMaterial3D.CULL_DISABLED
			_foliage_materials[source] = canopy
		tree.set_surface_override_material(index, _foliage_materials[source])
	shade_trees.append(tree)
