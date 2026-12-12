extends Node

const CHARACTERS := preload("res://assets/catalog/characters/character_models.gd")
const BASE := "res://assets/hd/lciay_base.glb"
const NEAR := "res://assets/hd/lciay_full_near.glb"
const PHASE15_UNIFORM := "res://assets/hd/lciay15_uniform.glb"
const PHASE15_BASE := "res://assets/hd/lciay15_base.glb"
const NEAR_PLAY := 3
const MESHES := ["", "res://assets/hd/lciay_mid_mesh.res", "res://assets/hd/lciay_far_mesh.res", "res://assets/hd/lciay_near_mesh.res"]
const HAND_MODELS := ["res://assets/hd/gsg9_hands.glb", "res://assets/hd/jennifer_hands.glb"]
const LABELS := ["near", "mid", "far"]
const SKIN_SHADER := preload("res://scripts/lciay_skin.gdshader")
const PROTECTED_PARTS := ["Skin", "Uniform", "Footwear"]
static var resources := {}
static var pending := {}
static var materials := {}
static var inspection_meshes := {}
var parts: Array[MeshInstance3D] = []
var batch: MeshInstance3D
var character_root: Node3D
var body_origin: Node3D
var tier := 0
var active_mesh := 0
var until_check := 0.0

static func prepare() -> void:
	for level in [1,2,NEAR_PLAY]:
		if resources.has(level) or pending.has(level): continue
		if ResourceLoader.load_threaded_request(MESHES[level],"ArrayMesh")==OK:
			pending[level]=true

static func ready_for(level: int) -> bool:
	if resources.has(level): return true
	if not pending.has(level): return false
	var status:=ResourceLoader.load_threaded_get_status(MESHES[level])
	if status==ResourceLoader.THREAD_LOAD_IN_PROGRESS: return false
	if status==ResourceLoader.THREAD_LOAD_LOADED and materials.is_empty(): return false
	pending.erase(level)
	if status!=ResourceLoader.THREAD_LOAD_LOADED: return false
	var mesh:=ResourceLoader.load_threaded_get(MESHES[level]) as ArrayMesh
	if not mesh: return false
	for surface in mesh.get_surface_count():
		var name_:=mesh.surface_get_name(surface)
		if not materials.has(name_):
			push_error("Lciay LOD has unknown material "+name_)
			return false
		mesh.surface_set_material(surface, materials[name_])
	resources[level]=[mesh,mesh.get_meta("rig")]
	return true

static func set_service_cap(character: Node3D, worn: bool) -> void:
	for item: MeshInstance3D in character.find_children("*", "MeshInstance3D", true, false):
		if item.name.begins_with("Headwear") or item.name.begins_with("UnderCap"):
			item.visible = worn
		elif item.name.begins_with("Uncovered"):
			item.visible = not worn

static func attach(character: Node3D, path: String) -> void:
	if CHARACTERS.body_names.has(path):
		CHARACTERS.attach(character, CHARACTERS.body_names[path])
		return
	if path in [PHASE15_UNIFORM, PHASE15_BASE]:
		set_service_cap(character, path == PHASE15_UNIFORM)
		for item: MeshInstance3D in character.find_children("*", "MeshInstance3D", true, false):
			preload("res://scripts/character_software_textures.gd").prepare(item.mesh)
			for i in item.mesh.get_surface_count():
				var standard := item.mesh.surface_get_material(i) as StandardMaterial3D
				if standard == null:
					continue
				var portrait := standard.resource_name.begins_with("Portrait ")
				if not (standard.resource_name.begins_with("Phase15 ") or portrait):
					continue
				var skin := ShaderMaterial.new()
				skin.shader = preload("res://scripts/lciay_torso.gdshader") if standard.resource_name == "Phase15 body skin" else SKIN_SHADER
				skin.set_shader_parameter("use_vertex_color", not portrait)
				if portrait:
					skin.set_shader_parameter("portrait_uv", true)
				skin.set_shader_parameter("skin_color", standard.albedo_texture)
				skin.set_shader_parameter("skin_detail", standard.normal_texture)
				skin.set_shader_parameter("skin_properties", standard.roughness_texture)
				item.set_surface_override_material(i, skin)
		preload("res://scripts/lciay_floor_ik.gd").attach(character)
		return
	if path != NEAR and path != BASE and path not in HAND_MODELS:
		return
	var meshes := character.find_children("*", "MeshInstance3D", true, false)
	if meshes.is_empty(): return
	for item: MeshInstance3D in meshes:
		preload("res://scripts/character_software_textures.gd").prepare(item.mesh)
	if path == BASE:
		for item: MeshInstance3D in meshes:
			item.lod_bias = 128.0
			if item.name == "Skin" or item.name == "Footwear":
				item.mesh = inspection_mesh(item)
		preload("res://scripts/lciay_floor_ik.gd").attach(character, false)
	if path != NEAR: return
	prepare()
	var controller = new()
	controller.name = "BodyLOD"
	controller.character_root = character
	controller.body_origin = character.get_parent() if character.get_parent() is CharacterBody3D else character
	for part: MeshInstance3D in meshes:
		if part.name in PROTECTED_PARTS:
			part.mesh = inspection_mesh(part)
		controller.parts.append(part)
		for surface in part.mesh.get_surface_count():
			var material: Material = part.mesh.surface_get_material(surface)
			materials[material.resource_name] = material
	var anchor: MeshInstance3D = meshes[0]
	controller.batch = MeshInstance3D.new()
	controller.batch.name = "LciayDistanceMesh"
	controller.batch.hide()
	anchor.get_parent().add_child(controller.batch)
	controller.batch.transform = anchor.transform
	controller.batch.skeleton = controller.batch.get_path_to(anchor.get_node(anchor.skeleton))
	controller.batch.cast_shadow = anchor.cast_shadow
	controller.batch.layers = anchor.layers
	character.add_child(controller)
	preload("res://scripts/lciay_floor_ik.gd").attach(character)

static func inspection_mesh(part: MeshInstance3D) -> ArrayMesh:
	var source := part.mesh as ArrayMesh
	if inspection_meshes.has(source):
		return inspection_meshes[source]
	var mesh := source.duplicate() as ArrayMesh
	var records: Array = mesh.get("_surfaces")
	for record: Dictionary in records:
		record.erase("lods")
	mesh.set("_surfaces", records)
	if part.name == "Skin" or part.name == "Footwear":
		for index in mesh.get_surface_count():
			var standard := mesh.surface_get_material(index) as StandardMaterial3D
			if standard == null:
				continue
			var skin := ShaderMaterial.new()
			skin.resource_name = standard.resource_name
			skin.shader = SKIN_SHADER
			skin.set_shader_parameter("skin_color", standard.albedo_texture)
			skin.set_shader_parameter("skin_detail", standard.normal_texture)
			skin.set_shader_parameter("skin_properties", standard.roughness_texture)
			if standard.resource_name == "Lucia torso pigment" or source.surface_get_name(index) == "Lucia torso pigment":
				skin.shader = preload("res://scripts/lciay_torso.gdshader")
				skin.set_shader_parameter("use_roughness_uv2", true)
				skin.set_shader_parameter("detail_depth", standard.normal_scale)
			mesh.surface_set_material(index, skin)
	inspection_meshes[source] = mesh
	return mesh

func _process(delta: float) -> void:
	until_check -= delta
	if until_check > 0.0: return
	until_check = 0.12
	var camera := get_viewport().get_camera_3d()
	if camera == null or not character_root.is_visible_in_tree(): return
	var distance := character_root.global_position.distance_to(camera.global_position)
	# Preserve the full silhouette when the viewer leans in to inspect a face,
	# a hand or a shoe. Measure distance to the body axis rather than its feet.
	var eye_local := body_origin.to_local(camera.global_position)
	var body_axis := Vector3(0.0, clampf(eye_local.y, 0.10, 1.72), 0.0)
	var detail_distance := body_origin.to_global(body_axis).distance_to(camera.global_position)
	var bias := lerpf(1.0, 0.18, smoothstep(0.55, 1.20, detail_distance))
	if active_mesh == 0:
		for part in parts: part.lod_bias = bias
	# The distance meshes already include protected silhouette and clothing seams.
	# Use their coarser screen-space index levels once the inspection parts are hidden.
	batch.lod_bias = bias * 0.45
	# Separate entry and exit distances keep the model stable near a boundary.
	var next := tier
	if distance < 3.8 or (tier == 0 and distance < 4.4):
		next = 0
	elif distance > 12.6 or (tier == 2 and distance > 11.5):
		next = 2
	else:
		next = 1
	var stream := next
	if next == 0 and camera.projection == Camera3D.PROJECTION_PERSPECTIVE:
		# A zoomed camera and higher resolutions retain the inspection mesh
		# further out. The compact stream keeps the near UVs and the authored materials.
		var screen_scale := get_viewport().get_visible_rect().size.y / 720.0
		screen_scale *= tan(deg_to_rad(57.0) * .5) / tan(deg_to_rad(camera.fov) * .5)
		var inspection_distance := .91 if active_mesh == NEAR_PLAY else 1.10
		if detail_distance > inspection_distance * screen_scale:
			stream = NEAR_PLAY
	if stream == active_mesh: return
	if stream != 0 and not ready_for(stream): return
	if stream == 0:
		batch.hide()
		for part in parts:
			part.lod_bias = bias
			part.show()
	else:
		batch.mesh = resources[stream][0]
		batch.skin = resources[stream][1]
		if active_mesh == 0:
			for part in parts: part.hide()
		batch.show()
	active_mesh = stream
	tier = next
