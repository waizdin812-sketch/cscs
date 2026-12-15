extends Node3D

const Architecture := preload("res://scripts/foundry/architecture.gd")
const PROFILES := {
	"wind": ["#758397","#a3b2c2","#bcc6ce",.74,.25,"#cfdef2",.68,"#c7dbed",.37,.0026,-6.0],
	"sunny": ["#517da9", "#c4d4db", "#e0ded5", .45, .92, "#fff0dc", 1.36, "#bdcce0", .26, .0008, -27.0],
	"cloudy": ["#8896a2", "#c1c7cb", "#cfd1d0", .83, .12, "#e6edf3", .49, "#ccd5df", .40, .0022, -20.0],
	"rain": ["#505f71", "#87969e", "#858d98", 1.0, 0.0, "#c6d3df", .25, "#a9baca", .40, .0050, -14.0],
	"snow": ["#8399aa", "#c6d2d9", "#dce1e5", .94, .10, "#dfecfa", .45, "#d1deee", .44, .0042, -18.0],
}
# Distance at which haze starts, followed by the strength of the display curve.
const VISIBILITY := {
	"wind": Vector2(38,.45),
	"sunny": Vector2(75, .54),
	"cloudy": Vector2(32, .39),
	"rain": Vector2(17, .33),
	"snow": Vector2(23, .31),
}
const WEATHER_SURFACES := ["clay_tile", "asphalt_04", "concrete_pavement_03", "cobblestone_04", "gravel_floor", "leafy_grass", "forest_floor"]
const COUNT := 1100
const WEATHER_SOUNDS := "res://assets/sounds/foundry/"

var current := ""
var winter := false
var change_at := 0.0
var nearby_roofs: Array[AABB] = []

var blended := []
var previous := ""
var transition := 0.0
var particles := ""
var daylight := 1.0

func set_brightness(level: float) -> void:
	daylight=level
	_contact.set_shader_parameter("haze_color",blended[1]*level)


func forecast(t: float) -> void:
	if t>=change_at:
		previous=current
		transition=t
		_roll(t)
		if previous=="": previous=current
	var weight := smoothstep(0.0,12.0,t-transition)
	blended.clear()
	for i in PROFILES[current].size():
		var a = PROFILES[previous][i]
		var b = PROFILES[current][i]
		blended.append(Color(a).lerp(Color(b),weight) if a is String else lerpf(a,b,weight))
	for i in 5:
		_sky.set_shader_parameter(["zenith","horizon","clouds","cover","sunshine"][i],blended[i])
	_environment.ambient_light_color=blended[7]
	_contact.set_shader_parameter("haze_density",blended[9])
	var view: Vector2=VISIBILITY[previous].lerp(VISIBILITY[current],weight)
	_contact.set_shader_parameter("haze_start",view.x)
	_contact.set_shader_parameter("daylight_contrast",view.y)
	_wind.volume_db=blended[10]-(13 if sheltered else 0)
	var rain := lerpf(float(previous=="rain"),float(current=="rain"),weight)
	if rain>0:
		if not _rain.playing: _rain.play()
		_rain.volume_db=linear_to_db(rain)- (27 if sheltered else 15)
	elif _rain.playing: _rain.stop()
	particles=previous if weight<.5 else current
	_precipitation.visible=particles in ["rain","snow"]
	_flakes.set_shader_parameter("snow",float(particles=="snow"))
	var density := 1.0 if previous==current else absf(2*weight-1)
	_flakes.set_shader_parameter("density",density)
	if not winter:
		if t<latest or latest<0: snow_cover=0
		var dt:=clampf(t-latest,0,.5)
		latest=t
		snow_cover=move_toward(snow_cover,float(particles=="snow"),dt*(.027 if particles=="snow" else .04 if particles=="rain" else .012))
		for mat in [_splash_surface,_road_splash]:
			mat.set_shader_parameter("snow",snow_cover)
			mat.set_shader_parameter("wet",float(particles=="rain"))
			mat.set_shader_parameter("density",maxf(snow_cover,density*rain))
		if _weather_surfaces.size()>0 and _weather_surfaces[0].visible!=(_precipitation.visible or snow_cover>0):
			for surface in _weather_surfaces: surface.visible=_precipitation.visible or snow_cover>0

func _roll(t: float) -> void:
	var options := ["snow","snow","rain","sunny","cloudy","wind"]
	if cos(TAU*t/180.0)<0: options.append_array(["snow","wind"])
	else: options.append("sunny")
	while current in options: options.erase(current)
	apply(options[rng.randi_range(0,options.size()-1)])
	change_at = t+rng.randf_range(32,58)

var sheltered := false
var rng := RandomNumberGenerator.new()
var _game: Node3D
var _district: Node3D
var _architecture: Architecture
var _sun: DirectionalLight3D
var _sky: ShaderMaterial
var _environment: Environment
var _original: Environment
var _sun_settings: Array
var _contact: ShaderMaterial
var _original_contact_settings: Dictionary
var _weather_surfaces: Array[MeshInstance3D] = []
var _splash_surface: ShaderMaterial
var _road_splash: ShaderMaterial
var _precipitation: MultiMeshInstance3D
var _flakes: ShaderMaterial
const MAX_ROOFS:=128
var drift:=Vector3.ZERO
var snow_cover:=0.0
var latest:=-1.0
var previous_camera:=Vector3.INF
var _wind: AudioStreamPlayer
var _rain: AudioStreamPlayer
var _thunder: AudioStreamPlayer
var _next_lightning := INF
var _thunder_delay := -1.0
var flash_level:=0.0
var _flash := 0.0
var _sun_energy := 0.0
var _shelter_poll := 0.0


func setup(game: Node3D, district: Node3D, architecture: Architecture) -> void:
	_game = game
	_district = district
	_architecture = architecture
	_sun = game.get_node("Daylight")
	var world := game.get_node("WorldLighting") as WorldEnvironment
	_original = world.environment
	_environment = _original.duplicate()
	_environment.sky = Sky.new()
	_environment.sky.radiance_size = Sky.RADIANCE_SIZE_32
	_environment.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	_sky = ShaderMaterial.new()
	_sky.shader = preload("res://scripts/foundry/sky.gdshader")
	_environment.sky.sky_material = _sky
	_sun_settings = [_sun.light_color, _sun.light_energy, _sun.directional_shadow_max_distance, _sun.shadow_normal_bias, _sun.light_angular_distance, _sun.basis]
	_contact = (_game.get_node("ContactOcclusion") as MeshInstance3D).material_override
	for parameter in [&"haze_color", &"haze_density", &"haze_start", &"daylight_contrast", &"occlusion_radius", &"occlusion_strength"]:
		_original_contact_settings[parameter] = _contact.get_shader_parameter(parameter)
	_splash_surface = ShaderMaterial.new()
	_splash_surface.shader = preload("res://scripts/foundry/weather_surface.gdshader")
	_road_splash = _splash_surface.duplicate() as ShaderMaterial
	_road_splash.set_shader_parameter("road_surface", true)
	winter = architecture == null
	if not winter: _prepare_surfaces()
	_prepare_precipitation()
	_wind = _sound("wind")
	_rain = _sound("rain")
	_thunder = _sound("thunder")
	set_physics_process(false)


func _sound(id: String) -> AudioStreamPlayer:
	var audio := AudioStreamPlayer.new()
	var stream := load(WEATHER_SOUNDS+id+".wav") as AudioStreamWAV
	if id != "thunder":
		stream = stream.duplicate() as AudioStreamWAV
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_begin = 0
		stream.loop_end = int(stream.get_length() * stream.mix_rate)
	audio.stream = stream
	add_child(audio)
	return audio


func _prepare_surfaces() -> void:
	var source_meshes := _architecture.weather_meshes.duplicate()
	for child in _district.get_children():
		var mesh := child as MeshInstance3D
		if mesh != null and String(mesh.name).begins_with("Streets"):
			source_meshes.append(mesh)
	for original: MeshInstance3D in source_meshes:
		var surfaces := [ArrayMesh.new(), ArrayMesh.new()]
		for surface in original.mesh.get_surface_count():
			var material := original.mesh.surface_get_material(surface)
			if not WEATHER_SURFACES.any(func(prefix): return material.resource_name.begins_with(prefix)):
				continue
			var target: ArrayMesh = surfaces[int(material.resource_name.begins_with("asphalt_04"))]
			target.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, original.mesh.surface_get_arrays(surface))
		for index in surfaces.size():
			var mesh: ArrayMesh = surfaces[index]
			if mesh.get_surface_count() == 0: continue
			var overlay := MeshInstance3D.new()
			overlay.mesh = mesh
			overlay.material_override = _road_splash if index == 1 else _splash_surface
			overlay.position.y = .022
			overlay.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			overlay.hide()
			original.add_child(overlay)
			_weather_surfaces.append(overlay)


func _prepare_precipitation() -> void:
	_precipitation = MultiMeshInstance3D.new()
	var points := MultiMesh.new()
	points.transform_format = MultiMesh.TRANSFORM_3D
	points.use_custom_data=true
	var quad := QuadMesh.new()
	quad.size = Vector2(1,1)
	points.mesh = quad
	points.instance_count = COUNT
	points.custom_aabb = AABB(Vector3(-22,-12,-22), Vector3(44,40,44))
	_precipitation.multimesh = points
	_flakes = ShaderMaterial.new()
	_flakes.shader = preload("res://scripts/foundry/precipitation.gdshader")
	_flakes.render_priority = 1
	_precipitation.material_override = _flakes
	_precipitation.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_precipitation.hide()
	add_child(_precipitation)
	for i in COUNT:
		points.set_instance_transform(i,Transform3D.IDENTITY)
		points.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),rng.randf(),1))


func start_random() -> void:
	var choices := ["sunny","cloudy","rain","snow"]
	apply(choices[rng.randi_range(0, choices.size()-1)])


func apply(id: String) -> void:
	if not PROFILES.has(id): return
	var profile: Array = PROFILES[id]
	current = id
	_sky.set_shader_parameter("drift",.13 if id=="wind" else .009)
	var world := _game.get_node("WorldLighting") as WorldEnvironment
	world.environment = _environment
	_sky.set_shader_parameter("zenith", Color(profile[0]))
	_sky.set_shader_parameter("horizon", Color(profile[1]))
	_sky.set_shader_parameter("clouds", Color(profile[2]))
	_sky.set_shader_parameter("cover", profile[3])
	_sky.set_shader_parameter("sunshine", profile[4])
	_sun.basis = Basis.looking_at(Vector3(.62, -.39, -.68), Vector3.UP)
	_sun.light_color = Color(profile[5])
	_sun_energy = profile[6]
	_sun.light_energy = _sun_energy
	_sun.light_angular_distance = 1.3 if id == "sunny" else 4.0
	_sun.directional_shadow_max_distance = 135.0 if id == "sunny" else 112.0
	# Prevent self-shadowing bands on flat terrain with the longer Foundry cascades.
	_sun.shadow_normal_bias = 2.0
	_environment.ambient_light_color = Color(profile[7])
	_environment.ambient_light_energy = profile[8]
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_contact.set_shader_parameter("haze_color", Color(profile[1]))
	_contact.set_shader_parameter("haze_density", profile[9])
	var visibility: Vector2 = VISIBILITY[id]
	_contact.set_shader_parameter("haze_start", visibility.x)
	_contact.set_shader_parameter("daylight_contrast", visibility.y)
	_contact.set_shader_parameter("occlusion_radius", .35)
	_contact.set_shader_parameter("occlusion_strength", 1.03)
	var precipitation := id == "rain" or id == "snow"
	_flakes.set_shader_parameter("snow", float(id=="snow"))
	for surface_material in [_splash_surface, _road_splash]:
		surface_material.set_shader_parameter("snow", float(id=="snow"))
		surface_material.set_shader_parameter("wet", float(id=="rain"))
	for surface in _weather_surfaces: surface.visible = precipitation
	_precipitation.visible = precipitation
	_wind.volume_db = profile[10]
	if not _wind.playing: _wind.play()
	if id == "rain":
		_rain.volume_db = -15.0
		if not _rain.playing: _rain.play()
	elif blended.is_empty():
		_rain.stop()
	_thunder.stop()
	_next_lightning = rng.randf_range(12.0, 28.0) if id=="rain" else INF
	_thunder_delay = -1.0
	_flash = 0.0
	_shelter_poll = 0.0
	set_physics_process(true)


func stop() -> void:
	if current.is_empty(): return
	current = ""
	blended.clear()
	daylight=1
	set_physics_process(false)
	for sound in [_wind,_rain,_thunder]: sound.stop()
	for surface in _weather_surfaces: surface.hide()
	_precipitation.hide()
	(_game.get_node("WorldLighting") as WorldEnvironment).environment = _original
	_sun.light_color = _sun_settings[0]
	_sun.light_energy = _sun_settings[1]
	_sun.directional_shadow_max_distance = _sun_settings[2]
	_sun.shadow_normal_bias = _sun_settings[3]
	_sun.light_angular_distance = _sun_settings[4]
	_sun.basis = _sun_settings[5]
	for parameter in _original_contact_settings:
		_contact.set_shader_parameter(parameter, _original_contact_settings[parameter])


func _physics_process(delta: float) -> void:
	var viewpoint := get_viewport().get_camera_3d()
	if viewpoint == null: return
	var point := viewpoint.global_position
	_shelter_poll -= delta
	if _shelter_poll <= 0.0 or point.distance_squared_to(previous_camera)>16:
		previous_camera=point
		_shelter_poll = .19
		var query := PhysicsRayQueryParameters3D.create(point, point + Vector3.UP*35, 1)
		sheltered = not get_world_3d().direct_space_state.intersect_ray(query).is_empty()
		nearby_roofs.clear()
		var volume:=AABB(point-Vector3(25,12,25),Vector3(50,33,50))
		for area: AABB in (_district.roofs if winter else _architecture.roof_areas):
			if volume.intersects(area): nearby_roofs.append(area)
		var boxes:=PackedVector3Array()
		boxes.resize(MAX_ROOFS*2)
		for i in mini(nearby_roofs.size(),MAX_ROOFS):
			boxes[i*2]=nearby_roofs[i].position
			boxes[i*2+1]=nearby_roofs[i].end
		_flakes.set_shader_parameter("boxes",boxes)
		_flakes.set_shader_parameter("roof_count",mini(nearby_roofs.size(),MAX_ROOFS))
		var profile: Array = PROFILES[current]
		if blended.is_empty(): _wind.volume_db = move_toward(_wind.volume_db, profile[10]+(-13.0 if sheltered else 0.0), 5.0)
		if blended.is_empty(): _rain.volume_db = move_toward(_rain.volume_db, -27.0 if sheltered else -15.0, 5.0)
	if _precipitation.visible:
		_update_precipitation(point, viewpoint.global_basis, delta)
	flash_level=0
	if current == "rain":
		_tick_storm(delta)


func _update_precipitation(camera_position: Vector3, facing: Basis, delta: float) -> void:
	var snowing := (particles if not blended.is_empty() else current) == "snow"
	var speed := Vector3(.55,-1.85,.24) if snowing else Vector3(2.2,-15.0,.8)
	var position_y := camera_position.y - 5.5
	_precipitation.global_position = Vector3(camera_position.x, position_y, camera_position.z)
	drift+=speed*delta
	drift=Vector3(fposmod(drift.x,40),fposmod(drift.y,20),fposmod(drift.z,40))
	_flakes.set_shader_parameter("drift",drift)
	_flakes.set_shader_parameter("billboard",facing.rotated(facing.z,.16 if snowing else -.17))

func _tick_storm(delta: float) -> void:
	_next_lightning -= delta
	if _next_lightning <= 0.0:
		_next_lightning = rng.randf_range(21.0, 46.0)
		_flash = .46
		_thunder_delay = rng.randf_range(.55, 2.4)
	if _flash > 0.0:
		_flash = maxf(0.0, _flash-delta)
		var brightness := maxf(0.0,cos(_flash*39.0)) * _flash
		flash_level=brightness
		if not blended.is_empty(): _sun.light_energy = daylight*blended[6]+brightness*1.1
		else: _sun.light_energy = _sun_energy + brightness*1.1
	if _thunder_delay >= 0.0:
		_thunder_delay -= delta
		if _thunder_delay < 0.0:
			_thunder.volume_db = -22.0 if sheltered else -12.0
			_thunder.play()
