extends Node3D
var shaders := {}
const WATER_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_disabled, specular_schlick_ggx;
uniform vec3 deep : source_color = vec3(0.05, 0.16, 0.25);
uniform vec3 bright : source_color = vec3(0.32, 0.52, 0.64);
void fragment() {
	vec3 world = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 p = world.xz * 0.45;
	float a = sin(p.x * 1.7 + TIME * 1.3) * 0.5 + sin(p.y * 2.3 - TIME * 1.1) * 0.5;
	float b = sin((p.x + p.y) * 3.1 + TIME * 2.0);
	float wave = clamp(0.5 + 0.32 * a + 0.14 * b, 0.0, 1.0);
	ALBEDO = mix(deep, bright, wave);
	ROUGHNESS = 0.12;
	SPECULAR = 0.7;
	ALPHA = 0.84;
}
"""
const MATERIALS = {
	"Rock":["scans/plastered_wall_03_Diffuse","877e73",1.1,4,.94], "Ground":["scans/snow_03_Diffuse","eeeefa",2.3,1,.95], "Ice":["ice","b8c9d4",4.0,2,.25],
	"Brick":["scans/brown_brick_02_Diffuse","fff3e9",1.86,4,.88], "Ochre":["scans/brown_brick_02_Diffuse","deba90",1.86,4,.92],
	"Lime":["scans/plastered_wall_03_Diffuse","e5dcd0",2.8,5,.94], "Masonry":["scans/plastered_wall_03_Diffuse","88877e",1.4,4,.91],
	"Roof":["scans/red_slate_roof_tiles_01_Diffuse","877976",2.1,3,.81], "Timber":["scans/weathered_planks_Diffuse","a79e92",1.65,4,.88],
	"Door":["scans/weathered_planks_Diffuse","71806b",1.4,4,.86], "Trim":["scans/weathered_planks_Diffuse","c6c2b5",1.65,4,.82],
	"Glass":["ice","566471",2.4,0,.19], "Cap":["scans/plastered_wall_03_Diffuse","d7cfc6",1.7,4,.86],
	"Bark":["scans/bark_brown_02_Diffuse","b6aaa0",1.9,4,.96], "Straw":["scans/weathered_planks_Diffuse","d5b58e",2.0,0,.96],
	"Frost":["scans/snow_03_Diffuse","b7bfbd",1.2,0,.93], "Needles":["scans/bark_brown_02_Diffuse","426348",1.0,0,.94], "Birch":["scans/plastered_wall_03_Diffuse","c9c1b2",.78,0,.94],
	"Iron":["scans/red_slate_roof_tiles_01_Diffuse","615c58",1.0,0,.64]
}

func _ready() -> void:
	var base_world := preload("res://assets/maps/winter/polder.glb").instantiate()
	add_child(base_world)
	var shapes := {}
	for mesh_node: MeshInstance3D in base_world.find_children("*","MeshInstance3D",true,false):
		var plot := str(mesh_node.name)
		if plot.begins_with("SolidFence") and mesh_node.position.z>12 and mesh_node.position.z<46 and absf(mesh_node.position.x-3)<18:
			mesh_node.queue_free()
			continue
		var replacement := ""
		if plot.begins_with("SolidHouse"):
			replacement = "cottage%d"%(plot.to_int()%12)
		elif plot == "SolidTownHall":
			replacement = "town4"
		elif plot.begins_with("SolidTown"):
			var town_styles := [0,1,2,3,5]
			replacement = "town%d"%town_styles[posmod(plot.hash(),town_styles.size())]
		elif plot == "SolidGate":
			replacement = "gate"
		if replacement != "":
			mesh_node.mesh = load("res://assets/maps/winter/architecture/%s.res"%replacement)
		var mesh := mesh_node.mesh
		if plot == "SolidIce":
			var water := ShaderMaterial.new()
			water.shader = Shader.new()
			water.shader.code = WATER_SHADER
			for i in mesh.get_surface_count():
				mesh_node.set_surface_override_material(i, water)
			continue
		for i in mesh.get_surface_count():
			var key := mesh.surface_get_material(i).resource_name
			if not shaders.has(key):
				var values: Array = MATERIALS[key]
				var mat := ShaderMaterial.new()
				mat.shader = preload("res://assets/maps/winter/surface.gdshader")
				mat.set_shader_parameter("exposed_brick",preload("res://assets/maps/winter/scans/brown_brick_02_Diffuse.jpg"))
				mat.set_shader_parameter("stone_diff",preload("res://assets/maps/winter/scans/slate_floor_02_Diffuse.jpg"))
				mat.set_shader_parameter("stone_normal",preload("res://assets/maps/winter/scans/slate_floor_02_nor_gl.jpg"))
				mat.set_shader_parameter("stone_arm",preload("res://assets/maps/winter/scans/slate_floor_02_arm.jpg"))
				mat.set_shader_parameter("mud_scan",preload("res://assets/maps/winter/scans/brown_mud_rocks_01_Diffuse.jpg"))
				mat.set_shader_parameter("footways",preload("res://assets/maps/winter/landmarks/footways.png"))
				mat.set_shader_parameter("roads",preload("res://assets/maps/winter/routes.png"))
				mat.set_shader_parameter("tile",load("res://assets/maps/winter/%s.jpg" % values[0]))
				mat.set_shader_parameter("tint",Color(values[1]))
				mat.set_shader_parameter("meters",Vector2.ONE * values[2])
				mat.set_shader_parameter("kind",values[3])
				mat.set_shader_parameter("rough",values[4])
				shaders[key] = mat
			mesh_node.set_surface_override_material(i,shaders[key])
		if str(mesh_node.name).begins_with("Solid"):
			if not shapes.has(mesh):
				var shape := mesh.create_trimesh_shape()
				shape.backface_collision = true
				shapes[mesh] = shape
			var body := StaticBody3D.new()
			var collider := CollisionShape3D.new()
			collider.shape = shapes[mesh]
			mesh_node.add_child(body)
			body.add_child(collider)
	# 河面改成可以涉水通过的浅水：水面网格不再挡人，河床抬到水面下约 0.4 米。
	var river_bed := StaticBody3D.new()
	var bed_shape := BoxShape3D.new()
	bed_shape.size = Vector3(1300.0, 1.0, 1300.0)
	var bed_collider := CollisionShape3D.new()
	bed_collider.shape = bed_shape
	river_bed.add_child(bed_collider)
	river_bed.position = Vector3(0.0, -1.05, 0.0)
	add_child(river_bed)
