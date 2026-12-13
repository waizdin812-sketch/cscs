extends Node3D
var shaders := {}
var district := preload("res://assets/maps/winter/district.gd").new()
const WATER_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_back;
varying vec3 wp;
varying float depth;
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	depth=COLOR.r;
	VERTEX.y+=.048*sin(wp.x*.94+wp.z*.38+TIME*1.7)+.032*sin(wp.z*1.31-TIME*.85);
}
void fragment(){
	float a=cos(wp.x*3.1+wp.z*1.32+TIME*2.);
	float b=sin(wp.z*5.3-wp.x*.75-TIME*3.);
	vec3 n=normalize(vec3(.09*a+.04*b,1.,.11*b+.03*a));
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	float fresnel=pow(1.-max(0.,dot(VIEW,NORMAL)),3.);
	float foam=(1.-smoothstep(.0,.36,depth))*(.34+.16*b);
	ALBEDO=mix(vec3(.095,.31,.29),vec3(.011,.072,.11),depth)+vec3(.44,.56,.63)*fresnel+foam;
	ROUGHNESS=.16;
	SPECULAR=.72;
	ALPHA=clamp(.43+.37*depth+fresnel,.4,.98);
}
"""

func _river(terrain: MeshInstance3D) -> void:
	# Keep only cells intersecting the channel. Terrain clips the margins.
	var data := terrain.mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	var water := PackedVector3Array()
	var depth := PackedColorArray()
	var faces := PackedInt32Array()
	for i in vertices.size():
		var v := vertices[i]
		water.append(Vector3(v.x,-.14,v.z))
		depth.append(Color(clampf((-.14-v.y)/1.7,0,1),0,0))
		if v.y < -.14: vertices[i].y = -.14 + (v.y+.14)*.51
	for i in range(0,indices.size(),3):
		var a := indices[i]
		var b := indices[i+1]
		var c := indices[i+2]
		if minf(vertices[a].y,minf(vertices[b].y,vertices[c].y)) < .04:
			faces.append(a)
			faces.append(b)
			faces.append(c)
	var coast := preload("res://assets/maps/winter/coast.gd").new()
	add_child(coast)
	coast.build(vertices)
	var bed := ArrayMesh.new()
	data[Mesh.ARRAY_VERTEX] = vertices
	bed.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	bed.surface_set_material(0,terrain.mesh.surface_get_material(0))
	terrain.mesh = bed
	var surface := ArrayMesh.new()
	var channels := []
	channels.resize(Mesh.ARRAY_MAX)
	channels[Mesh.ARRAY_VERTEX] = water
	channels[Mesh.ARRAY_COLOR] = depth
	channels[Mesh.ARRAY_INDEX] = faces
	surface.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,channels)
	var stream := MeshInstance3D.new()
	stream.mesh = surface
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = WATER_SHADER
	stream.material_override = mat
	stream.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(stream)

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
			if replacement!="gate":
				# Replace sealed decorative shells with usable buildings and real doorways.
				var center := mesh_node.global_transform * mesh_node.mesh.get_aabb().get_center()
				var foot := mesh_node.global_transform * Vector3(0,mesh_node.mesh.get_aabb().position.y,0)
				district.add_house(Vector3(center.x,foot.y,center.z),replacement.begins_with("town"))
				mesh_node.queue_free()
				continue
		if plot == "SolidIce":
			mesh_node.queue_free()
			continue
		if plot == "SolidTerrain": _river(mesh_node)
		if plot.begins_with("Grove") or plot.begins_with("Plant"):
			var key := Vector2i(roundi(mesh_node.position.x/5),roundi(mesh_node.position.z/5))
			if district.blocked.has(key):
				mesh_node.queue_free()
				continue
		var mesh := mesh_node.mesh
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

	add_child(district)
