extends Node3D

var map_id := "cf_dust"
func map_asset(suffix: String) -> String:
	return "res://assets/maps/" + map_id + suffix

const GSG9_MODEL := "res://assets/players/gsg9.glb"
const ANNA_MODEL := "res://assets/players/anna.glb"
const GSG9_M4 := "res://assets/viewmodels/m4a1_gsg9.glb"
const ANNA_M4 := "res://assets/viewmodels/m4a1_anna.glb"
const GSG9_KNIFE := "res://assets/viewmodels/knife_gsg9.glb"
const ANNA_KNIFE := "res://assets/viewmodels/knife_anna.glb"
const M1911_VIEW := preload("res://scripts/m1911_view.gd")
const M1911_CLIP := 7
const GOLD_SRC_UNIT := 0.0254
const SUN_DIRECTION := Vector3(-0.603956, 0.629320, 0.489074)
const WALK_SPEED := 5.84
const GRAVITY := 800.0 * GOLD_SRC_UNIT
const JUMP_SPEED := 6.65

var buy_zones := {"gsg9": [], "anna": []}
var player: CharacterBody3D
var camera: Camera3D
var third_person_camera: Camera3D
var display_gamma := ColorRect.new()
var weapon_overlay := SubViewportContainer.new()
var weapon_camera := Camera3D.new()
var recoil_angle := 0.0
var applied_recoil := 0.0
var gait_time := 0.0
var gait_bob := 0.0
var viewmodel_root: Node3D
var viewmodel_basis := Basis.IDENTITY
var viewmodel: Node3D
var viewmodel_animation: AnimationPlayer
var role_character: Node3D
var role_animation: AnimationPlayer
var third_person_mode := false
var hud := preload("res://scripts/hud.gd").new()
var crosshair: Control
var weapon_audio := AudioStreamPlayer.new()
const SHOT_SOUND := preload("res://assets/sounds/m4a1_unsil-1.wav")
const SLASH_SOUNDS := [preload("res://assets/sounds/knife_slash1.wav"), preload("res://assets/sounds/knife_slash2.wav")]
var slash_index := 0
var muzzle_flash: Sprite3D
var flash_time := 0.0
var practice: RefCounted
var role := "gsg9"
var weapon := "m4a1"
var ammo := 30
var reserve_ammo := 90
var reloading := false
var impacts: Array[Sprite3D] = []
var shot_cooldown := 0.0
var reload_time := 0.0
var pistol_clip := M1911_CLIP
var pistol_reserve := 35
var pistol_busy := 0.0
var pistol_reloading := false


func _is_practice() -> bool:
	return true


func _ready() -> void:
	if _is_practice():
		var definitions: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/catalog.json"))
		practice = preload("res://scripts/fighter.gd").new(definitions,"gsg9")
		practice.spawn(false)
		practice.give("m4a1")
		practice.reserve[practice.ammo_type("m4a1")] = 90
		practice.action_time = 0
	add_child(weapon_audio)
	_setup_input()
	_setup_environment()
	_load_map()
	_setup_player()
	_setup_hud()
	if _is_practice():
		_equip_current_weapon("draw_unsil")
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var capture_path := ""
	var demo := false
	for argument in OS.get_cmdline_user_args():
		if argument in ["--role=anna", "--role=yuri2"]:
			_set_role("anna")
		elif argument == "--role=gsg9":
			_set_role("gsg9")
		elif argument == "--weapon=knife":
			_set_weapon("knife")
		elif argument == "--weapon=m4a1":
			_set_weapon("m4a1")
		elif argument == "--weapon=m1911":
			_set_weapon("m1911")
		elif argument == "--demo":
			demo = true
		elif argument == "--camera=third":
			_set_camera_mode(true)
		elif argument.begins_with("--capture="):
			capture_path = argument.trim_prefix("--capture=")
		elif argument == "--capture":
			capture_path = "tmp/playtest.png"
	if not capture_path.is_empty():
		_capture_playtest_frame(capture_path)
	if demo:
		_demo()


func _physics_process(delta: float) -> void:
	_update_movement(delta)
	_update_view_bob(delta)
	weapon_camera.global_transform = camera.global_transform
	if third_person_mode:
		_position_inspection_camera()
	_update_weapon_timers(delta)
	var pressed := Input.is_action_pressed("fire")
	if weapon == "m1911":
		pressed = Input.is_action_just_pressed("fire")
	if weapon == "m4a1":
		if Input.is_action_just_pressed("fire") and practice.clips.m4a1 == 0:
			_reload()
		pressed = practice.m4_trigger(pressed)
	if pressed:
		_fire()
	if Input.is_action_pressed("reload"):
		_reload()
	if Input.is_action_just_pressed("weapon_m4"):
		_set_weapon("m4a1")
	if Input.is_action_just_pressed("weapon_knife"):
		_set_weapon("knife")
	if Input.is_action_just_pressed("weapon_pistol"):
		_set_weapon("m1911")
	if Input.is_action_just_pressed("role_gsg9"):
		_set_role("gsg9")
	if Input.is_action_just_pressed("role_anna"):
		_set_role("anna")
	if Input.is_action_just_pressed("camera_toggle"):
		_set_camera_mode(not third_person_mode)
	_update_hud()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		player.rotate_y(-event.relative.x * deg_to_rad(0.022 * 3.3))
		camera.rotation.x = clampf(camera.rotation.x - event.relative.y * deg_to_rad(0.022 * 3.3),
			deg_to_rad(-89.0), deg_to_rad(89.0))
	elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _setup_input() -> void:
	_bind_key("move_forward", KEY_W)
	_bind_key("move_back", KEY_S)
	_bind_key("move_left", KEY_A)
	_bind_key("move_right", KEY_D)
	_bind_key("jump", KEY_SPACE)
	_bind_key("duck", KEY_CTRL)
	_bind_key("walk", KEY_SHIFT)
	_bind_key("reload", KEY_R)
	_bind_key("weapon_m4", KEY_1)
	_bind_key("weapon_knife", KEY_2)
	_bind_key("weapon_pistol", KEY_3)
	_bind_key("role_gsg9", KEY_F1)
	_bind_key("role_anna", KEY_F2)
	_bind_key("camera_toggle", KEY_V)
	if not InputMap.has_action("fire"):
		InputMap.add_action("fire")
	var fire_event := InputEventMouseButton.new()
	fire_event.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("fire", fire_event)


func _bind_key(action: StringName, key: Key) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	var event := InputEventKey.new()
	event.physical_keycode = key
	InputMap.action_add_event(action, event)


func _setup_environment() -> void:
	var viewport := get_viewport()
	viewport.msaa_3d = Viewport.MSAA_4X
	viewport.scaling_3d_scale = 1.20

	var environment := WorldEnvironment.new()
	environment.name = "WorldLighting"
	var environment_data := Environment.new()
	environment_data.background_mode = Environment.BG_SKY
	var atmosphere := ProceduralSkyMaterial.new()
	atmosphere.sky_top_color = Color("#9badbf")
	atmosphere.sky_horizon_color = Color("#c4cdd2")
	atmosphere.ground_horizon_color = atmosphere.sky_horizon_color.lerp(Color("#a69d8c"), 0.24)
	atmosphere.ground_bottom_color = Color("#898478")
	atmosphere.sky_curve = 0.27
	atmosphere.ground_curve = 0.20
	atmosphere.sun_angle_max = 0.0
	var sky := Sky.new()
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	sky.process_mode = Sky.PROCESS_MODE_REALTIME
	sky.sky_material = atmosphere
	environment_data.sky = sky
	environment_data.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	environment_data.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment_data.ambient_light_color = Color("#dadfe2")
	environment_data.ambient_light_energy = 0.37
	var advanced := RenderingServer.get_current_rendering_method() == "forward_plus"
	if advanced:
		viewport.use_taa = true
		viewport.use_debanding = true
		preload("res://scripts/forward_effects.gd").apply(environment_data)
	environment.environment = environment_data
	add_child(environment)
	var sun := DirectionalLight3D.new()
	sun.name = "Daylight"
	sun.basis = Basis.looking_at(-SUN_DIRECTION, Vector3.UP)
	sun.light_color = Color("#f2f3f2")
	sun.light_energy = 0.47
	sun.light_cull_mask = 7
	sun.shadow_enabled = true
	if advanced:
		sun.light_angular_distance = 1.3
	sun.shadow_bias = 0.047
	sun.shadow_normal_bias = 0.68
	sun.directional_shadow_max_distance = 42.0
	sun.directional_shadow_blend_splits = true
	add_child(sun)

	var contact_pass := MeshInstance3D.new()
	contact_pass.name = "ContactOcclusion"
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	contact_pass.mesh = quad
	contact_pass.layers = 16 if advanced else 0
	contact_pass.custom_aabb = AABB(Vector3(-1024, -1024, -1024), Vector3(2048, 2048, 2048))
	contact_pass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pass_material := ShaderMaterial.new()
	pass_material.shader = preload("res://scripts/contact_occlusion.gdshader")
	# Process the opaque scene before smoke, sprites and other transparent effects.
	pass_material.render_priority = Material.RENDER_PRIORITY_MIN
	contact_pass.material_override = pass_material
	add_child(contact_pass)


const FoundryArchitecture := preload("res://scripts/foundry/architecture.gd")
const FoundryWeather := preload("res://scripts/foundry/weather.gd")
var foundry_architecture: FoundryArchitecture
var foundry_weather: FoundryWeather
var map_brushes: Array[StaticBody3D] = []
var ladders: Array[AABB] = []
var floor_materials := {}
var floor_groups := PackedStringArray()
const STEP_GROUPS := {"M":"metal", "D":"dirt", "V":"duct", "G":"grate", "T":"tile", "S":"slosh", "N":"snow"}


func _step_group(material: Material) -> String:
	if material == null:
		return "step"
	var texture := material.resource_name.to_lower()
	if texture.begins_with("-") or texture.begins_with("+"):
		texture = texture.substr(2)
	if texture.left(1) in ["{", "!", "~", " "]:
		texture = texture.substr(1)
	return floor_materials.get(texture.left(12), "step")


func _floor_group(body: CharacterBody3D) -> String:
	var query := PhysicsRayQueryParameters3D.create(body.position + Vector3.UP * 0.15, body.position + Vector3.DOWN * 0.5, 1)
	query.exclude = [body.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return "step"
	var ground: CollisionObject3D = hit.collider
	if ground.name == "MapCollision":
		var face := int(hit.get("face_index", -1))
		if face >= 0 and face < floor_groups.size():
			return floor_groups[face]
	var owner := ground.shape_find_owner(hit.shape)
	var shape := ground.shape_owner_get_owner(owner)
	return shape.get_meta("step_group", "step") if shape else "step"

func _load_map() -> void:
	floor_groups.clear()
	if floor_materials.is_empty():
		for line in FileAccess.get_file_as_string("res://assets/sounds/footsteps/materials.txt").split("\n"):
			var words := line.strip_edges().replace("\t", " ").split(" ", false)
			if words.size() >= 2 and words[0].length() == 1:
				var key := words[1].to_lower().left(12)
				if not floor_materials.has(key):
					floor_materials[key] = STEP_GROUPS.get(words[0], "step")
	if map_id == "winter":
		map_brushes.clear()
		ladders.clear()
		var winter := load(map_asset("/winter.gd")).new() as Node3D
		winter.name = "OriginalMap"
		add_child(winter)
		var terrain := StaticBody3D.new()
		terrain.name = "MapCollision"
		add_child(terrain)
		return
	if map_id == "foundry":
		_load_foundry()
		return
	var map_scene := load(map_asset(".glb")) as PackedScene
	if map_scene == null:
		push_error("无法载入地图场景: " + map_id)
		return
	var map_root := map_scene.instantiate()
	map_root.name = "OriginalMap"
	add_child(map_root)
	var lightmap := load(map_asset("_lightmap.png")) as Texture2D
	for mesh_instance in map_root.find_children("*", "MeshInstance3D", true, false):
		var mesh := mesh_instance as MeshInstance3D
		for surface in mesh.mesh.get_surface_count():
			var source := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
			var material := ShaderMaterial.new()
			material.shader = preload("res://scripts/bsp_surface.gdshader")
			material.set_shader_parameter("diffuse_map", source.albedo_texture)
			material.set_shader_parameter("light_map", lightmap)
			mesh.set_surface_override_material(surface, material)
	map_brushes.clear()
	ladders.clear()
	var brushes := {}
	for entity in JSON.parse_string(FileAccess.get_file_as_string(map_asset("_entities.json"))):
		if not entity.has("bounds_min") or not entity.has("model"): continue
		var key := str(entity.model).trim_prefix("*")
		brushes[key] = entity
		if entity.classname == "func_ladder":
			var lo: Array = entity.bounds_min
			var hi: Array = entity.bounds_max
			ladders.append(AABB(Vector3(lo[0],lo[1],lo[2]),Vector3(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])).grow(0.4))
	var bodies := {}
	for mesh: MeshInstance3D in map_root.find_children("brush_*","MeshInstance3D",true,false):
		var key := str(mesh.name).get_slice("_",1)
		var entity: Dictionary = brushes[key]
		if entity.classname in ["func_door","func_door_rotating","func_breakable"]:
			if not bodies.has(key):
				var body := preload("res://scripts/map_brush.gd").new()
				map_root.add_child(body)
				body.configure(entity)
				bodies[key] = body
				map_brushes.append(body)
			mesh.reparent(bodies[key],false)
			var collider := CollisionShape3D.new()
			collider.shape = mesh.mesh.create_trimesh_shape()
			collider.set_meta("step_group", _step_group(mesh.mesh.surface_get_material(0)))
			bodies[key].add_child(collider)
		elif entity.classname in ["func_ladder","func_illusionary","func_water","func_buyzone","func_bomb_target","func_hostage_rescue"] or str(entity.classname).begins_with("trigger_"):
			mesh.set_meta("non_solid",true)
			if entity.classname == "func_ladder" or str(entity.classname).begins_with("trigger_"): mesh.hide()
	var collision_faces := PackedVector3Array()
	_collect_collision_faces(map_root, collision_faces)
	if collision_faces.size() >= 3:
		var map_body := StaticBody3D.new()
		map_body.name = "MapCollision"
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(collision_faces)
		var collider := CollisionShape3D.new()
		collider.shape = shape
		map_body.add_child(collider)
		add_child(map_body)
	else:
		push_error("地图没有可用三角面，无法生成碰撞")


func _load_foundry() -> void:
	map_brushes.clear()
	ladders.clear()
	var scene := load(map_asset("/district.gltf")) as PackedScene
	if scene == null:
		push_error("无法载入铸造街区")
		return
	var district := scene.instantiate()
	for node in district.find_children("*", "MeshInstance3D", true, false):
		var mesh := (node as MeshInstance3D).mesh
		for surface in mesh.get_surface_count():
			var material := mesh.surface_get_material(surface) as BaseMaterial3D
			if material:
				material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	district.name = "OriginalMap"
	add_child(district)
	var body := StaticBody3D.new()
	body.name = "MapCollision"
	add_child(body)
	var boxes: Array = JSON.parse_string(FileAccess.get_file_as_string(map_asset("_collision.json")))
	for box: Array in boxes:
		var shape := BoxShape3D.new()
		shape.size = Vector3(box[3], box[4], box[5])
		var collider := CollisionShape3D.new()
		collider.shape = shape
		collider.position = Vector3(box[0], box[1], box[2])
		body.add_child(collider)

	foundry_architecture = FoundryArchitecture.new()
	foundry_architecture.name = "FoundryArchitecture"
	district.add_child(foundry_architecture)
	foundry_architecture.build(district, body)
	foundry_weather = FoundryWeather.new()
	foundry_weather.name = "FoundryWeather"
	district.add_child(foundry_weather)
	foundry_weather.setup(self, district, foundry_architecture)


func _collect_collision_faces(node: Node, faces: PackedVector3Array) -> void:
	if node is StaticBody3D or node.has_meta("non_solid"): return
	if node is MeshInstance3D and node.mesh != null:
		for surface in node.mesh.get_surface_count():
			var group := _step_group(node.mesh.surface_get_material(surface))
			var count: int = node.mesh.surface_get_array_index_len(surface)
			if count == 0:
				count = node.mesh.surface_get_array_len(surface)
			for triangle in range(count / 3):
				floor_groups.append(group)
		var mesh_faces: PackedVector3Array = node.mesh.get_faces()
		var mesh_transform := (node as MeshInstance3D).global_transform
		for vertex in mesh_faces:
			faces.append(mesh_transform * vertex)
	for child in node.get_children():
		_collect_collision_faces(child, faces)


var player_collision: CollisionShape3D
var ducked := false
var duck_time := 0.0
var jump_recovery := 0.0


func _set_duck_shape(active: bool) -> void:
	ducked = active
	var height := (36.0 if active else 72.0) * GOLD_SRC_UNIT
	(player_collision.shape as CylinderShape3D).height = height
	player_collision.position.y = height * 0.5


func _update_duck(delta: float) -> void:
	if Input.is_action_pressed("duck"):
		duck_time = minf(0.4, duck_time + delta)
		if not ducked and (duck_time >= 0.4 or not player.is_on_floor()):
			_set_duck_shape(true)
			if not player.is_on_floor():
				player.position.y += 18.0 * GOLD_SRC_UNIT
		return
	if ducked:
		var air_offset := 0.0 if player.is_on_floor() else -18.0 * GOLD_SRC_UNIT
		var query := PhysicsShapeQueryParameters3D.new()
		var shape := CylinderShape3D.new()
		shape.radius = 0.32
		shape.height = 72 * GOLD_SRC_UNIT - 0.002
		query.shape = shape
		query.transform.origin = player.global_position + Vector3.UP * (36.0 * GOLD_SRC_UNIT + air_offset)
		query.exclude = [player.get_rid()]
		query.collision_mask = player.collision_mask
		if not player.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty():
			return
		player.position.y += air_offset
		_set_duck_shape(false)
	duck_time = 0.0


func _eye_height() -> float:
	var blend := 1.0 if ducked else smoothstep(0.0, 0.4, duck_time)
	return lerpf(53.0, 30.0, blend) * GOLD_SRC_UNIT


func _setup_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	var hull := CylinderShape3D.new()
	hull.radius = 0.32
	hull.height = 72 * GOLD_SRC_UNIT
	var body_collision := CollisionShape3D.new()
	body_collision.shape = hull
	body_collision.position.y = hull.height * 0.5
	player_collision = body_collision
	player.add_child(body_collision)
	camera = Camera3D.new()
	camera.name = "FirstPersonCamera"
	camera.position.y = (36.0 + 17.0) * GOLD_SRC_UNIT
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.fov = 90.0
	camera.near = 0.01
	camera.cull_mask = 1 | 16
	player.add_child(camera)
	third_person_camera = Camera3D.new()
	third_person_camera.name = "ThirdPersonCamera"
	third_person_camera.position = Vector3(0.0, 1.75, 4.0)
	third_person_camera.rotation.x = deg_to_rad(-8.0)
	third_person_camera.cull_mask = 3 | 16
	third_person_camera.current = false
	player.add_child(third_person_camera)
	viewmodel_root = Node3D.new()
	viewmodel_root.name = "ViewModel"
	# Studio forward is +X. Original right-hand mode mirrors its lateral axis.
	viewmodel_root.position.y = -GOLD_SRC_UNIT
	# A second depth buffer keeps nearby map walls from cutting through the arms.
	var weapon_view := SubViewport.new()
	weapon_view.transparent_bg = true
	weapon_view.msaa_3d = get_viewport().msaa_3d
	weapon_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	weapon_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	weapon_overlay.stretch = true
	add_child(weapon_overlay)
	weapon_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	weapon_overlay.add_child(weapon_view)
	weapon_view.add_child(weapon_camera)
	weapon_camera.keep_aspect = camera.keep_aspect
	weapon_camera.fov = camera.fov
	weapon_camera.near = camera.near
	weapon_camera.cull_mask = 4
	# The weapon viewport shares the world, but needs a transparent background
	# and must not run the map's fog, GI and screen-space passes a second time.
	if RenderingServer.get_current_rendering_method() == "forward_plus":
		# Keep targets sharp at gameplay distances, including when aiming.
		var lens := CameraAttributesPractical.new()
		lens.dof_blur_far_enabled = true
		lens.dof_blur_far_distance = 350.0
		lens.dof_blur_far_transition = 240.0
		lens.dof_blur_amount = 0.045
		camera.attributes = lens
		third_person_camera.attributes = lens
		var hands := Environment.new()
		hands.background_mode = Environment.BG_CLEAR_COLOR
		hands.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		hands.ambient_light_color = Color("#dadfe2")
		hands.ambient_light_energy = 0.37
		hands.tonemap_mode = Environment.TONE_MAPPER_ACES
		hands.tonemap_exposure = 1.06
		weapon_camera.environment = hands
	weapon_camera.add_child(viewmodel_root)
	var spawn := _first_spawn()
	player.position = spawn.position
	player.rotation.y = spawn.yaw
	add_child(player)
	_load_role_character()


func _first_spawn() -> Dictionary:
	buy_zones = {"gsg9": [], "anna": []}
	var file := FileAccess.open(map_asset("_entities.json"), FileAccess.READ)
	if file == null:
		return {"position": Vector3(0.0, 2.0, 0.0), "yaw": 0.0}
	var entities: Variant = JSON.parse_string(file.get_as_text())
	if entities is Array:
		for entity in entities:
			if entity.get("classname") == "func_buyzone" and entity.has("bounds_min"):
				var lo: Array = entity.bounds_min
				var hi: Array = entity.bounds_max
				var origin := Vector3(lo[0], lo[1], lo[2])
				var zone := AABB(origin, Vector3(hi[0], hi[1], hi[2]) - origin)
				if entity.get("team", "0") != "1":
					buy_zones.gsg9.append(zone)
				if entity.get("team", "0") != "2":
					buy_zones.anna.append(zone)
		for entity in entities:
			if entity is Dictionary and entity.get("classname") == "info_player_start":
				var coordinates := String(entity.get("origin", "0 0 0")).split(" ", false)
				if coordinates.size() == 3:
					var x := coordinates[0].to_float()
					var y := coordinates[1].to_float()
					var z := coordinates[2].to_float()
					var angles := String(entity.get("angles", "0 0 0")).split(" ", false)
					var yaw := 0.0
					if angles.size() >= 2:
						yaw = deg_to_rad(angles[1].to_float()) - PI * 0.5
					return {"position": Vector3(x, z, -y) * GOLD_SRC_UNIT,
						"yaw": yaw}
	return {"position": Vector3(0.0, 2.0, 0.0), "yaw": 0.0}


func _setup_hud() -> void:
	var correction := ShaderMaterial.new()
	correction.shader = preload("res://scripts/display_gamma.gdshader")
	display_gamma.material = correction
	display_gamma.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(display_gamma)
	display_gamma.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var layer := CanvasLayer.new()
	add_child(layer)
	layer.add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	crosshair = Control.new()
	layer.add_child(crosshair)
	crosshair.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	for direction in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		var bar := ColorRect.new()
		bar.color = Color8(250, 250, 50)
		bar.size = Vector2(6, 2) if direction.x else Vector2(2, 6)
		bar.position = direction * 7.0 - bar.size / 2
		crosshair.add_child(bar)


func _update_movement(delta: float) -> void:
	jump_recovery = maxf(0.0, jump_recovery - delta)
	player_collision.rotation.y = -player.rotation.y
	_update_duck(delta)
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := player.global_basis * Vector3(input.x, 0.0, input.y)
	direction.y = 0.0
	if direction.length_squared() > 1.0:
		direction = direction.normalized()
	var speed := _movement_speed()
	if ducked or duck_time > 0.0:
		speed *= 0.34
	elif _uses_calibrated_gait() and Input.is_action_pressed("walk"):
		speed *= 0.52
	var horizontal := Vector3(player.velocity.x, 0.0, player.velocity.z)
	var grounded := player.is_on_floor() and not Input.is_action_just_pressed("jump")
	if grounded:
		var magnitude := horizontal.length()
		var friction := maxf(magnitude, 75.0 * GOLD_SRC_UNIT) * 4.0 * delta
		horizontal = horizontal.normalized() * maxf(0.0, magnitude - friction)
		if jump_recovery > 0.0:
			horizontal *= 1.0 - 0.19 * jump_recovery
	var wish_speed := direction.length() * speed
	var wish_dir := direction.normalized()
	var limit := wish_speed if grounded else minf(wish_speed, 30.0 * GOLD_SRC_UNIT)
	var increase := limit - horizontal.dot(wish_dir)
	if increase > 0:
		horizontal += wish_dir * minf(increase, (5.0 if grounded else 10.0) * wish_speed * delta)
	player.velocity.x = horizontal.x
	player.velocity.z = horizontal.z
	if not player.is_on_floor():
		player.velocity.y -= _gravity() * delta
	elif Input.is_action_just_pressed("jump"):
		player.velocity.y = JUMP_SPEED * (1.0 - 0.19 * jump_recovery)
		jump_recovery = 1.315789429
	else:
		player.velocity.y = 0.0
	var motion := Vector3(player.velocity.x, 0.0, player.velocity.z) * delta
	if player.is_on_floor() and player.velocity.y <= 0 and not motion.is_zero_approx():
		_step_up(motion)
	for ladder in ladders:
		if ladder.has_point(player.position+Vector3.UP) and not motion.is_zero_approx():
			player.velocity.y = 2.5 if camera.rotation.x > -0.4 else -2.5
			break
	player.move_and_slide()
	_update_role_animation(input.length_squared() > 0.01)


func _gravity() -> float:
	return GRAVITY


func _movement_speed() -> float:
	return 250.0 * GOLD_SRC_UNIT if weapon == "knife" else WALK_SPEED


func _update_view_bob(delta: float) -> void:
	var pitch := camera.rotation.x - deg_to_rad(applied_recoil)
	recoil_angle = move_toward(recoil_angle,0.0,(8.0+recoil_angle*0.5)*delta)
	applied_recoil = recoil_angle
	camera.rotation.x = clampf(pitch + deg_to_rad(applied_recoil),deg_to_rad(-89),deg_to_rad(89))
	if _uses_calibrated_gait():
		var motion := player.get_real_velocity()
		gait_bob = _gait_sample(delta, Vector2(motion.x, motion.z).length(), player.is_on_floor())
		_apply_gait(gait_bob)
	elif player.is_on_floor():
		gait_time = fmod(gait_time + delta, 0.8)
		var speed := Vector2(player.velocity.x, player.velocity.z).length()
		var bob := speed * 0.01 * (0.3 + 0.7 * sin(TAU * gait_time / 0.8))
		camera.position.y = _eye_height() + clampf(bob, -7.0 * GOLD_SRC_UNIT, 4.0 * GOLD_SRC_UNIT)
		viewmodel_root.position = Vector3(0.0, bob - GOLD_SRC_UNIT, -0.4 * bob)


func _uses_calibrated_gait() -> bool:
	return true


func _gait_sample(delta: float, speed: float, grounded: bool, equipped := "") -> float:
	if not grounded:
		return gait_bob
	if speed < 0.01:
		gait_time = 0.0
		return 0.0
	gait_time = fmod(gait_time + delta, 0.8)
	var phase := TAU * gait_time / 0.8
	var amplitude := clampf(speed * 0.0005, 0.0, 0.14 * GOLD_SRC_UNIT)
	if (weapon if equipped == "" else equipped) == "usp":
		return amplitude * sin(phase)
	return -amplitude * cos(phase)


func _apply_gait(bob: float, equipped := "") -> void:
	# Keep the eye at its original height and animate only the held viewmodel.
	if equipped == "":
		camera.position.y = _eye_height()
		equipped = weapon
	viewmodel_root.position = Vector3(0.0, -GOLD_SRC_UNIT + bob, -0.4 * bob)
	if equipped == "usp":
		viewmodel_root.position.x = -1.46 * bob
	var units := bob / GOLD_SRC_UNIT
	var angles := Vector3(0.19, -0.26, -0.56) if equipped == "knife" else Vector3(0.34, -0.44, -0.54)
	viewmodel_root.basis = Basis.from_euler(angles * deg_to_rad(units * 0.05)) * viewmodel_basis


func _reset_gait() -> void:
	gait_time = 0.0
	gait_bob = 0.0
	_apply_gait(0.0)



func _step_up(motion: Vector3) -> void:
	var start := player.global_transform
	var obstacle := KinematicCollision3D.new()
	if not player.test_move(start, motion, obstacle) or obstacle.get_normal().y > 0.7:
		return
	var rise := Vector3.UP * (18.0 * GOLD_SRC_UNIT)
	if player.test_move(start, rise) or player.test_move(start.translated(rise), motion):
		return
	var landing := KinematicCollision3D.new()
	if player.test_move(start.translated(rise + motion), -rise, landing) and landing.get_normal().y > 0.7:
		player.global_position.y += rise.y + landing.get_travel().y


func _update_weapon_timers(delta: float) -> void:
	pistol_busy = maxf(0.0, pistol_busy - delta)
	if pistol_reloading and pistol_busy == 0.0:
		var take := mini(M1911_CLIP - pistol_clip, pistol_reserve)
		pistol_clip += take
		pistol_reserve -= take
		pistol_reloading = false
	flash_time = maxf(0.0, flash_time - delta)
	if is_instance_valid(muzzle_flash):
		muzzle_flash.visible = flash_time > 0.0
	practice.tick(delta)
	_sync_practice()


func _sync_practice() -> void:
	if weapon == "m1911":
		ammo = pistol_clip
		reserve_ammo = pistol_reserve
		reloading = pistol_reloading
		return
	ammo = int(practice.clips["m4a1"])
	reserve_ammo = int(practice.reserve[practice.ammo_type("m4a1")])
	shot_cooldown = practice.action_time
	reloading = practice.reloading
	reload_time = practice.action_time if reloading else 0.0


func _fire() -> void:
	if weapon == "m1911":
		_fire_pistol()
		return
	if not practice.attack(): return
	_sync_practice()
	if weapon == "knife":
		_play_viewmodel_animation("midslash%d" % (slash_index + 1))
		weapon_audio.stream = SLASH_SOUNDS[slash_index]
		weapon_audio.play()
		slash_index = 1 - slash_index
		return
	weapon_audio.stream = SHOT_SOUND
	weapon_audio.play()
	flash_time = 0.045
	if is_instance_valid(muzzle_flash):
		muzzle_flash.visible = true
	recoil_angle = minf(recoil_angle+0.65,8.0)
	_play_viewmodel_animation("shoot1_unsil")
	var query := PhysicsRayQueryParameters3D.create(camera.global_position,
		camera.global_position - camera.global_basis.z * 80.0)
	query.exclude = [player.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		_place_impact(hit)


func _place_impact(hit: Dictionary) -> void:
	var mark := Sprite3D.new()
	mark.texture = preload("res://assets/effects/shot1.png")
	mark.pixel_size = GOLD_SRC_UNIT
	mark.double_sided = false
	add_child(mark)
	var normal: Vector3 = hit.normal
	mark.global_position = hit.position + normal * 0.002
	var up := Vector3.RIGHT if absf(normal.y) > 0.99 else Vector3.UP
	mark.look_at(mark.global_position + normal, up, true)
	impacts.append(mark)
	if impacts.size() > 64:
		impacts.pop_front().queue_free()
	_crosshair_feedback()


func _fire_pistol() -> void:
	if pistol_busy > 0.0 or pistol_reloading:
		return
	if pistol_clip == 0:
		_reload()
		return
	pistol_clip -= 1
	pistol_busy = 0.16
	recoil_angle = minf(recoil_angle + 1.6, 8.0)
	_play_viewmodel_animation("shoot")
	var query := PhysicsRayQueryParameters3D.create(camera.global_position,
		camera.global_position - camera.global_basis.z * 80.0)
	query.exclude = [player.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		_place_impact(hit)


func _reload() -> void:
	if weapon == "m1911":
		if not pistol_reloading and pistol_busy == 0.0 and pistol_clip < M1911_CLIP and pistol_reserve > 0:
			pistol_reloading = true
			pistol_busy = M1911_VIEW.RELOAD_TIME
			_play_viewmodel_animation("reload")
		return
	if weapon == "m4a1" and practice.start_reload():
		_sync_practice()
		_play_viewmodel_animation("reload_unsil")


func _set_weapon(next_weapon: String) -> void:
	if weapon == next_weapon:
		return
	weapon = next_weapon
	if weapon == "m1911":
		practice.cancel_action()
		_sync_practice()
		_equip_current_weapon("draw")
		return
	practice.equip(weapon)
	_sync_practice()
	_equip_current_weapon("draw_unsil" if weapon == "m4a1" else "draw")


func _set_role(next_role: String) -> void:
	if role == next_role:
		return
	practice.cancel_action()
	practice.role_id = "yuri2" if next_role == "anna" else next_role
	practice.team = practice.catalog.roles[practice.role_id].team
	_sync_practice()
	role = next_role
	get_window().title = "CSCS · " + ("GSG9" if role == "gsg9" else "yuri2")
	_load_role_character()
	_equip_current_weapon("draw_unsil" if weapon == "m4a1" else "draw")


func _equip_current_weapon(draw_animation: String, shown_weapon := "") -> void:
	# Right-hand mode mirrors the rifle. Both default knife assets are right-handed already.
	var visual_weapon := weapon if shown_weapon.is_empty() else shown_weapon
	var lateral := Vector3.RIGHT if visual_weapon == "knife" else Vector3.LEFT
	viewmodel_basis = Basis(Vector3.FORWARD, Vector3.UP, lateral)
	viewmodel_root.basis = viewmodel_basis
	if is_instance_valid(viewmodel):
		viewmodel.hide()
		viewmodel.queue_free()
	weapon_audio.stop()
	if visual_weapon == "m1911":
		viewmodel = M1911_VIEW.new()
		viewmodel.name = "CurrentWeapon"
		viewmodel_root.add_child(viewmodel)
		# 子节点以相机空间建模，抵消视角模型根节点的 Studio 轴向。
		viewmodel.transform = Transform3D(viewmodel_basis.inverse(), Vector3.ZERO)
		viewmodel_animation = viewmodel.player
		viewmodel_animation.animation_finished.connect(_on_viewmodel_animation_finished)
		_play_viewmodel_animation(draw_animation)
		return
	var model_path := _current_model_path()
	var model_scene := load(model_path) as PackedScene
	if model_scene == null:
		push_error("无法载入第一人称模型: " + model_path)
		return
	viewmodel = preload("res://scripts/studio_pose.gd").instantiate_model(model_scene)
	viewmodel.name = "CurrentWeapon"
	viewmodel_root.add_child(viewmodel)
	for geometry: GeometryInstance3D in viewmodel.find_children("*", "GeometryInstance3D", true, false):
		geometry.layers = 4
		geometry.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	viewmodel_animation = viewmodel.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if viewmodel_animation == null:
		for child in viewmodel.find_children("*", "AnimationPlayer", true, false):
			viewmodel_animation = child as AnimationPlayer
			break
	if viewmodel_animation != null:
		if visual_weapon == "m4a1" and viewmodel_animation.has_animation("draw_unsil"):
			_attach_rifle_sounds()
			if _is_practice(): _attach_muzzle_flash()
		viewmodel_animation.animation_finished.connect(_on_viewmodel_animation_finished)
	_play_viewmodel_animation(draw_animation)


func _attach_muzzle_flash() -> void:
	var skeleton := viewmodel.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var attachment := BoneAttachment3D.new()
	skeleton.add_child(attachment)
	# Studio event 5021 uses attachment zero on Bone50, 18.5 units along -Y.
	attachment.bone_name = "Bone50"
	muzzle_flash = Sprite3D.new()
	attachment.add_child(muzzle_flash)
	muzzle_flash.position.z = 18.5 * GOLD_SRC_UNIT
	muzzle_flash.texture = preload("res://assets/effects/muzzleflash2.png")
	muzzle_flash.pixel_size = 0.0032
	muzzle_flash.layers = 4
	muzzle_flash.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	glow.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	glow.albedo_texture = muzzle_flash.texture
	muzzle_flash.material_override = glow
	muzzle_flash.visible = false


# Frame numbers and rates come from the Studio sequence event table (event 5004).
func _attach_rifle_sounds() -> void:
	var audio := AudioStreamPlayer.new()
	audio.name = "StudioAudio"
	viewmodel_animation.get_node(viewmodel_animation.root_node).add_child(audio)
	_audio_track("draw_unsil", 40.0, [[1, "m4a1_deploy"], [17, "m4a1_boltpull"]])
	_audio_track("reload_unsil", 37.0, [[25, "m4a1_clipout"], [53, "m4a1_clipin"], [88, "m4a1_boltpull"]])


func _audio_track(clip: String, fps: float, events: Array) -> void:
	var animation := viewmodel_animation.get_animation(clip)
	if animation.find_track(^"StudioAudio", Animation.TYPE_AUDIO) >= 0:
		return
	var track := animation.add_track(Animation.TYPE_AUDIO)
	animation.track_set_path(track, ^"StudioAudio")
	for event in events:
		var stream := load("res://assets/sounds/%s.wav" % event[1]) as AudioStream
		animation.audio_track_insert_key(track, float(event[0]) / fps, stream)


func _current_model_path() -> String:
	if weapon == "m4a1":
		return GSG9_M4 if role == "gsg9" else ANNA_M4
	return GSG9_KNIFE if role == "gsg9" else ANNA_KNIFE


func _character_path() -> String:
	return GSG9_MODEL if role == "gsg9" else ANNA_MODEL


func _load_role_character() -> void:
	if is_instance_valid(role_character):
		role_character.queue_free()
	var character_path := _character_path()
	var character_scene := load(character_path) as PackedScene
	if character_scene == null:
		push_error("无法载入角色模型: " + character_path)
		return
	role_character = preload("res://scripts/studio_pose.gd").instantiate_model(character_scene)
	role_character.name = "RoleCharacter"
	player.add_child(role_character)
	preload("res://scripts/lciay_lod.gd").attach(role_character,character_path)
	role_character.rotation.y = PI * 0.5
	role_character.position.y = 36.0 * GOLD_SRC_UNIT
	for node in role_character.find_children("*", "GeometryInstance3D", true, false):
		(node as GeometryInstance3D).layers = 2
	var phase15 := character_path in [preload("res://scripts/lciay_lod.gd").PHASE15_BASE, preload("res://scripts/lciay_lod.gd").PHASE15_UNIFORM]
	var calibrated := phase15 or character_path in [preload("res://scripts/lciay_lod.gd").BASE, preload("res://scripts/lciay_lod.gd").NEAR]
	_set_calibrated_display(calibrated and third_person_mode)
	third_person_camera.set_cull_mask_value(4, calibrated)
	if calibrated:
		for item: MeshInstance3D in role_character.find_children("*","MeshInstance3D",true,false):
			item.layers = 8
		preload("res://scripts/lciay_reference_light.gd").install(role_character, phase15)
		var lighting := get_node("WorldLighting") as WorldEnvironment
		third_person_camera.environment = preload("res://scripts/lciay_reference_light.gd").environment(lighting.environment, phase15)
	else:
		third_person_camera.environment = null
	role_animation = role_character.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if role_animation == null:
		for child in role_character.find_children("*", "AnimationPlayer", true, false):
			role_animation = child as AnimationPlayer
			break
	_update_role_animation(false)


func _update_role_animation(is_moving: bool) -> void:
	if role_animation == null:
		return
	var next_animation := "jump" if not player.is_on_floor() else ("run" if is_moving else "idle1")
	if role_animation.current_animation != next_animation and role_animation.has_animation(next_animation):
		role_animation.play(next_animation)


func _set_calibrated_display(enabled: bool) -> void:
	display_gamma.visible = not enabled
	var contact := get_node_or_null("ContactOcclusion") as MeshInstance3D
	if contact:
		contact.visible = not enabled


func _set_camera_mode(use_third_person: bool) -> void:
	third_person_mode = use_third_person
	_set_calibrated_display(use_third_person and third_person_camera.get_cull_mask_value(4))
	camera.current = not use_third_person
	third_person_camera.current = use_third_person
	weapon_overlay.visible = not use_third_person


func _position_inspection_camera() -> void:
	var focus := player.global_position + Vector3.UP
	var space := get_world_3d().direct_space_state
	var best_distance := 0.0
	for local_direction in [Vector3.FORWARD, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK]:
		var direction := (player.global_basis * Vector3(local_direction) + Vector3.UP * 0.12).normalized()
		var query := PhysicsRayQueryParameters3D.create(focus, focus + direction * 3.1)
		query.exclude = [player.get_rid()]
		var hit := space.intersect_ray(query)
		var distance := 3.1 if hit.is_empty() else focus.distance_to(hit.position) - 0.15
		if distance > best_distance:
			best_distance = distance
			third_person_camera.global_position = focus + direction * distance
	if best_distance > 0.0:
		third_person_camera.look_at(focus)


func _play_viewmodel_animation(animation_name: String) -> void:
	if viewmodel_animation == null:
		return
	var animation_key := StringName(animation_name)
	if viewmodel_animation.has_animation(animation_key):
		viewmodel_animation.stop()
		viewmodel_animation.play(animation_key)
	else:
		var idle_animation := _idle_clip()
		if viewmodel_animation.has_animation(idle_animation):
			viewmodel_animation.play(idle_animation)


func _idle_clip() -> String:
	return "idle_unsil" if weapon == "m4a1" else "idle"


func _on_viewmodel_animation_finished(_animation_name: StringName) -> void:
	var idle_animation := _idle_clip()
	if viewmodel_animation != null and viewmodel_animation.has_animation(idle_animation):
		viewmodel_animation.play(idle_animation)


func _crosshair_feedback() -> void:
	if crosshair != null:
		crosshair.modulate = Color(1.0, 0.25, 0.2, 1.0)
		get_tree().create_timer(0.12).timeout.connect(func(): crosshair.modulate = Color.WHITE)


func _capture_playtest_frame(relative_path: String) -> void:
	relative_path = relative_path.simplify_path()
	if not relative_path.begins_with("tmp/") or relative_path.get_extension().to_lower() != "png":
		push_error("截图路径必须位于 cscs/tmp/ 下")
		get_tree().quit(1)
		return
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	var frame := get_viewport().get_texture().get_image()
	var result := frame.save_png("res://" + relative_path)
	if result != OK:
		push_error("截图写入失败: " + error_string(result))
	get_tree().quit(0 if result == OK else 1)


func _update_hud() -> void:
	var in_buy_zone := false
	for zone: AABB in buy_zones[role]:
		if zone.has_point(player.position + Vector3.UP * 0.9):
			in_buy_zone = true
			break
	hud.set_weapon_state(ammo, reserve_ammo, weapon != "knife", in_buy_zone)
	crosshair.visible = not third_person_mode


# 录屏用：拔枪、待机、三连发、换弹、再开两枪、打空后换弹，然后退出。
func _demo() -> void:
	var tree := get_tree()
	if weapon != "m1911":
		_set_weapon("m1911")
	await tree.create_timer(2.0).timeout
	for i in 3:
		_fire()
		await tree.create_timer(0.42).timeout
	await tree.create_timer(0.7).timeout
	_reload()
	await tree.create_timer(2.6).timeout
	for i in 2:
		_fire()
		await tree.create_timer(0.45).timeout
	await tree.create_timer(0.8).timeout
	_reload()
	await tree.create_timer(2.8).timeout
	tree.quit()
