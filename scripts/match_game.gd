extends "res://scripts/main.gd"

const PackModel=preload("res://scripts/survival_pack_model.gd")
const Inventory=preload("res://scripts/survival_inventory.gd")
var bag_view:=preload("res://scripts/survival_bag_view.gd").new()
const CHARACTERS := preload("res://assets/catalog/characters/character_models.gd")
const Poses = preload("res://scripts/studio_pose.gd")
const Parts = preload("res://scripts/detached_part.gd")
const CUES = {"CT":preload("res://assets/sounds/ctwin.res"),"T":preload("res://assets/sounds/terwin.res")}
const DETONATION = preload("res://assets/catalog/sounds/weapons/c4_explode1.wav")
const Fighter = preload("res://scripts/fighter.gd")
const Menu = preload("res://scripts/local_menu.gd")
const MODE_NAMES := {"survival":"生存歼灭", "objective": "爆破", "infection": "生化"}
const FREEZE_SECONDS := 6.0
const ROUND_SECONDS := 300.0
const BUY_SECONDS := 90.0
const DEVICE_SECONDS := 45.0
var catalog: Dictionary
var menu := Menu.new()
var night_filter := ColorRect.new()
var night_enabled := false
var shield_visual: Node3D
var damage_overlay := ColorRect.new()
var banner := Label.new()
var sight := TextureRect.new()
var sight_top := ColorRect.new()
var sight_bottom := ColorRect.new()
var sight_back := ColorRect.new()
var sight_right := ColorRect.new()
var weapon_icon := TextureRect.new()
var body_action_time := 0.0
var state_by_body := {}
var local: Fighter
var stage := "5"
var mode := ""
var phase := "lobby"
var round_number := 0
var score := {}
var time_left := 0.0
var elapsed := 0.0
var spawns := {"T": [], "CT": []}
var sites: Array[AABB] = []
var routes
var drops: Array[Dictionary] = []
var carrier: CharacterBody3D
var device: Node3D
var device_position := Vector3.ZERO
var device_status := ""
var device_time := 0.0
var earliest_bomb_plant_time := 0.0
var interacting: CharacterBody3D
var progress := 0.0
var prior_device_weapon := ""
var beep_at := 0.0
var bio := preload("res://scripts/infection.gd").new()
var bio_started := false
var revive_queue := {}
var winner := ""
var last_drop: Node3D
var reason := ""
var notice := ""
var notice_time := 0.0
var held: Node3D
var muzzle_models: Dictionary
var effects: Array[Dictionary] = []
var flash_overlay := ColorRect.new()
var rng := RandomNumberGenerator.new()
var queued_empty_reload := ""
var death_time := 0.0
var live_watch := false
var saved_camera := Transform3D.IDENTITY
var saved_zoom := 90.0
var saved_light := false
var watched_bot: CharacterBody3D
var watched_weapon := ""
var watched_animation := -1
var spectator_mode := 0
var orbit := Vector3.ZERO
var view_flash_attachments: Array[BoneAttachment3D] = []
var shot_rng := RandomNumberGenerator.new()
var bot_assignments := {}
var bot_cleared_areas := {"T": {}, "CT": {}}
var bot_objective_worker: CharacterBody3D
var friendly_fire := false
var ai_paused := false
var scoreboard := PanelContainer.new()
var scoreboard_title := Label.new()
var scoreboard_grid := GridContainer.new()
var map_camera: Camera3D
var map_surface: MeshInstance3D
var map_overlay: Node3D
var mini_terrain := Node3D.new()
var mini_terrain_ready := false
var map_terrain := Node3D.new()
var map_terrain_ready := false
var killer_view: CharacterBody3D
var replay_time := 0.0
var bot_bags := {}
const Cargo = preload("res://scripts/survival_cargo.gd")
var crates: Array[Dictionary]=[]
var opened_crate := {}
var map_material: StandardMaterial3D
var mini_view := SubViewport.new()
var mini_camera := Camera3D.new()
var mini_refresh := 0
var map_open := false
var map_press := Vector2.INF
var map_hint := Label.new()
var marks := Control.new()
var board_refresh := 0
var site_targets := []
var survival_destination := Vector3.INF
var survival_bag: Array[Dictionary] = []
var ffa_ranking: Array = []

var bag_fade: Tween
var bag_panel := PanelContainer.new()
var gift_target := OptionButton.new()
var bag_grid := GridContainer.new()
var bag_title := Label.new()
var bag_viewport := SubViewport.new()
var bag_camera := Camera3D.new()
var bag_pivot := Node3D.new()
var bag_model_path := ""

func _uses_calibrated_gait() -> bool:
	return stage.to_int() >= 12


func _setup_environment() -> void:
	super._setup_environment()
	if menu.stage >= 19:
		var contact := get_node("ContactOcclusion") as MeshInstance3D
		var material := contact.material_override as ShaderMaterial
		material.set_shader_parameter("occlusion_view_height_range", Vector2(.55, 1.75))

func _is_practice() -> bool:
	return false

var metrics: Node

func _exit_tree() -> void:
	if is_instance_valid(metrics): metrics.flush()
	survival.stop_streaming()

func _ready() -> void:
	catalog = JSON.parse_string(FileAccess.get_file_as_string("res://assets/catalog.json"))
	muzzle_models = JSON.parse_string(FileAccess.get_file_as_string("res://assets/effects/muzzles.json"))
	_apply_stage()
	bio.configure(self,catalog.get("bio",{}))
	super._ready()
	if "--survival-metrics" in OS.get_cmdline_user_args():
		metrics=preload("res://scripts/survival_metrics.gd").new()
		add_child(metrics)
		metrics.setup(self)
	_read_arena()
	var overlay := CanvasLayer.new()
	add_child(overlay)
	for bar in [sight_back,sight_right,sight_top,sight_bottom]:
		overlay.add_child(bar)
		bar.color = Color.BLACK
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar.hide()
	overlay.add_child(sight)
	sight.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sight.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sight.hide()
	overlay.add_child(weapon_icon)
	weapon_icon.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	weapon_icon.position -= Vector2(232,104)
	weapon_icon.size = Vector2(175,48)
	weapon_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	weapon_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	weapon_icon.modulate = Color("#f1c463")
	weapon_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var night_shader := Shader.new()
	night_shader.code = "shader_type canvas_item; uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest; void fragment(){ vec3 src=texture(screen,SCREEN_UV).rgb; float l=dot(src,vec3(.299,.587,.114)); COLOR=vec4(vec3(.09,1.,.16)*min(1.,.12+l*2.8),1.); }"
	var night_material := ShaderMaterial.new()
	night_material.shader = night_shader
	night_filter.material = night_material
	overlay.add_child(night_filter)
	night_filter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	night_filter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	night_filter.hide()
	overlay.add_child(flash_overlay)
	flash_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	flash_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash_overlay.color = Color(1,1,1,0)
	overlay.add_child(damage_overlay)
	damage_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	damage_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var blood := ShaderMaterial.new()
	blood.shader = Shader.new()
	blood.shader.code = """shader_type canvas_item;
	uniform vec2 direction;
	void fragment(){
		vec2 p = UV * 2.0 - 1.0;
		float rim = smoothstep(0.42,1.04,max(abs(p.x),abs(p.y)));
		float side = clamp(dot(p,direction),0.,1.);
		COLOR = vec4(0.58,0.005,0.01,COLOR.a*rim*(0.28+0.72*side));
	}"""
	damage_overlay.material = blood
	damage_overlay.hide()
	overlay.add_child(banner)
	banner.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	banner.grow_horizontal = Control.GROW_DIRECTION_BOTH
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.position.y = 13
	banner.add_theme_constant_override("outline_size", 4)
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sheet := VBoxContainer.new()
	var frame := StyleBoxFlat.new()
	frame.bg_color = Color("#10181dee")
	frame.border_color = Color("#a49a73")
	frame.set_border_width_all(1)
	frame.set_content_margin_all(15)
	scoreboard.add_theme_stylebox_override("panel",frame)
	scoreboard.add_child(sheet)
	sheet.add_child(scoreboard_title)
	scoreboard_title.modulate = Color("#ebcd84")
	sheet.add_child(HSeparator.new())
	sheet.add_child(scoreboard_grid)
	scoreboard_grid.columns = 2
	scoreboard_grid.add_theme_constant_override("h_separation",30)
	overlay.add_child(scoreboard)
	scoreboard.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	scoreboard.grow_horizontal = Control.GROW_DIRECTION_BOTH
	scoreboard.grow_vertical = Control.GROW_DIRECTION_BOTH
	scoreboard.mouse_filter = Control.MOUSE_FILTER_IGNORE
	scoreboard.hide()
	overlay.add_child(marks)
	marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	marks.draw.connect(_map_markers)
	marks.hide()
	overlay.add_child(map_hint)
	map_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	map_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	map_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	map_hint.position.y = 13
	map_hint.add_theme_constant_override("outline_size", 4)
	map_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	map_hint.text = "左键拖动　滚轮缩放　[M] 关闭"
	map_hint.hide()
	bag_panel.visible = false
	bag_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	overlay.add_child(bag_panel)
	bag_panel.add_child(bag_view)
	var model_view:=TextureRect.new()
	model_view.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	model_view.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	model_view.texture=bag_viewport.get_texture()
	bag_view.setup(self,model_view)
	bag_viewport.texture_mipmap_bias=-.35
	bag_viewport.own_world_3d = true
	bag_viewport.transparent_bg = true
	bag_viewport.msaa_3d = Viewport.MSAA_4X
	bag_viewport.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	model_view.add_child(bag_viewport)
	var bag_environment := WorldEnvironment.new()
	var bag_environment_data := Environment.new()
	bag_environment_data.background_mode = Environment.BG_CLEAR_COLOR
	bag_environment_data.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	bag_environment_data.ambient_light_color = Color("#d8dde2")
	bag_environment_data.ambient_light_energy = 0.86
	bag_environment.environment = bag_environment_data
	bag_viewport.add_child(bag_environment)
	var bag_light := DirectionalLight3D.new()
	bag_light.rotation_degrees = Vector3(-35, 35, 0)
	bag_light.light_energy = 1.36
	bag_viewport.add_child(bag_light)
	bag_viewport.add_child(bag_camera)
	bag_viewport.add_child(bag_pivot)
	gift_target.item_selected.connect(func(i): survival.allies.recipient=gift_target.get_item_metadata(i))
	map_camera = Camera3D.new()
	map_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	map_camera.size = 120.0
	map_camera.near = 0.5
	map_camera.far = 900.0
	map_camera.cull_mask = 3
	map_camera.rotation.x = -PI * 0.5
	add_child(map_camera)
	# 抽象地图几何必须留在世界空间：挂在俯视相机下会继承旋转，水平面会变成竖直的墙。
	map_surface=MeshInstance3D.new()
	var base_plane:=PlaneMesh.new()
	base_plane.size=Vector2(4000,4000)
	map_surface.mesh=base_plane
	map_surface.position=Vector3(0,-.2,0)
	map_surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	map_material=StandardMaterial3D.new()
	map_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	map_material.albedo_color=Color("#243e31")
	map_surface.material_override=map_material
	map_surface.layers=16
	map_surface.visible=false
	add_child(map_surface)
	map_overlay=Node3D.new()
	map_overlay.visible=false
	add_child(map_overlay)
	add_child(map_terrain)
	map_terrain.visible=false
	mini_view.size=Vector2i(528,352)
	mini_view.transparent_bg=true
	mini_view.own_world_3d=true
	mini_view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	add_child(mini_view)
	mini_camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	mini_camera.rotation.x=-PI*.5
	mini_camera.size=176
	mini_camera.far=900
	mini_camera.cull_mask=16
	mini_view.add_child(mini_camera)
	var mini_surface:=MeshInstance3D.new()
	mini_surface.mesh=PlaneMesh.new()
	mini_surface.layers=16
	var mini_material:=StandardMaterial3D.new()
	mini_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mini_material.albedo_color=Color("#243e31")
	mini_surface.material_override=mini_material
	mini_surface.visible=false
	mini_camera.add_child(mini_surface)
	mini_view.add_child(mini_terrain)
	hud.map_texture=mini_view.get_texture()
	menu.catalog = catalog
	menu.homes=survival.homes
	menu.supplies=survival
	survival.homes.read_save()
	var models := {}
	for id in catalog.roles:
		var path: String=catalog.roles[id].model
		if path!="" and ResourceLoader.exists(path) and not models.has(path):
			models[path]=true
			menu.survival_roles.append(id)
	add_child(menu)
	if stage.to_int() >= 6:
		menu.enable_music()
	menu.start_requested.connect(_load_match)
	menu.buy_requested.connect(_menu_buy)
	menu.resume_requested.connect(menu.close)
	menu.lobby_requested.connect(return_lobby)
	return_lobby()

func _read_arena() -> void:
	spawns = {"T": [], "CT": []}
	sites.clear()
	site_targets.clear()
	mini_terrain_ready = false
	for child in mini_terrain.get_children(): child.queue_free()
	map_terrain_ready = false
	for child in map_terrain.get_children(): child.queue_free()
	routes = load("res://scripts/map_routes.gd").new(map_asset("_outdoor.json" if map_id == "foundry" else "_routes.json"))
	for e in JSON.parse_string(FileAccess.get_file_as_string(map_asset("_entities.json"))):
		if e.classname == "ambient_generic" and e.get("message","") == "ambience/cricket.wav":
			var xyz := String(e.origin).split_floats(" ")
			var sound := AudioStreamPlayer3D.new()
			sound.stream = preload("res://assets/sounds/cricket.wav")
			sound.max_distance = 35
			sound.position = Vector3(xyz[0],xyz[2],-xyz[1])*GOLD_SRC_UNIT
			get_node("OriginalMap").add_child(sound)
			sound.add_to_group("arena_ambience")
			sound.finished.connect(func(): sound.play())
		if e.classname in ["info_player_start","info_player_deathmatch"]:
			var xyz := String(e.origin).split_floats(" ")
			var ang := String(e.get("angles","0 0 0")).split_floats(" ")
			var side := "CT" if e.classname == "info_player_start" else "T"
			spawns[side].append({"feet":Vector3(xyz[0],xyz[2],-xyz[1])*GOLD_SRC_UNIT, "yaw":deg_to_rad(ang[1])-PI/2})
		if e.classname == "func_bomb_target":
			var lo := Vector3(e.bounds_min[0],e.bounds_min[1],e.bounds_min[2])
			var hi := Vector3(e.bounds_max[0],e.bounds_max[1],e.bounds_max[2])
			sites.append(AABB(lo, hi-lo))
			site_targets.append(e.get("target",""))

func _switch_arena(id: String) -> void:
	if id == map_id: return
	if is_instance_valid(foundry_weather): foundry_weather.stop()
	foundry_weather = null
	foundry_architecture = null
	for node_name in ["OriginalMap", "MapCollision"]:
		var part := get_node(node_name)
		remove_child(part)
		part.queue_free()
	map_id = id
	_load_map()
	_first_spawn()
	_read_arena()

func _apply_stage() -> void:
	menu.stage = stage.to_int()
	menu.modes = ["objective","infection","survival"]
	if menu.stage >= 20:
		var nina: Dictionary = catalog.roles.lciay.duplicate(true)
		nina.merge({"id": "nina", "name": "Nina", "config_name": "Nina", "model": CHARACTERS.NINA,
			"preview": "res://assets/catalog/characters/nina/portrait.res", "original_menu": {}}, true)
		nina.weapon_animations["m4a1"] = nina.weapon_animations["carbine"]
		catalog.roles["nina"] = nina
	CHARACTERS.register_roles(catalog.roles, menu.stage)
	var original_roles := "gsg9 urban sas choijiyoon natasha lciay leet arctic yuri yuri2 jennifer ritsuka gign chngirl01 guerilla jpngirl01".split(" ")
	var phase_three := ["gsg9","choijiyoon","leet","yuri2"]
	var later := ["gign","chngirl01","guerilla","jpngirl01"]
	for id in catalog.roles.keys():
		if (menu.stage < 6 and id not in original_roles) or (stage == "3" and not id in phase_three) or (stage in ["4","5a"] and id in later):
			catalog.roles.erase(id)
	if menu.stage >= 7: catalog.weapons.knife.buyable = true
	for id in catalog.weapons.keys():
		if catalog.weapons[id].get("first_stage", 1) > menu.stage: catalog.weapons.erase(id)
	if stage == "3":
		for id in catalog.weapons.keys():
			if id not in ["usp","glock18","m4a1","ak47","knife","c4"]: catalog.weapons.erase(id)
	if stage in ["3","4"]:
		menu.modes = ["objective"]
		menu.mode = "objective"
	elif stage in ["5a","5b"]:
		menu.modes = ["objective"]
		menu.mode = "objective"

var survival := preload("res://scripts/survival.gd").new()

func return_lobby() -> void:
	if mode=="survival" and phase in ["active","killcam","succession"] and not survival.story.review.people.is_empty() and not survival.story.recorded and survival.homes.writable:
		if phase=="active": reason="中途退出"
		survival.story.finish(self,false)
	if metrics: metrics.flush()
	survival.stop(self)
	if map_open: _set_map_view(false)
	scoreboard.hide()
	if is_instance_valid(foundry_weather): foundry_weather.stop()
	if is_instance_valid(foundry_architecture): foundry_architecture.urban.traffic.set_running(false)
	for sound in get_tree().get_nodes_in_group("arena_ambience"): sound.stop()
	clear_round_objects()
	for body in state_by_body:
		if body != player:
			remove_child(body)
			body.queue_free()
	state_by_body.clear()
	local = null
	phase = "lobby"
	_set_camera_mode(false)
	var first: Dictionary = spawns.CT[0]
	player.position = first.feet
	player.rotation.y = first.yaw
	camera.rotation.x = 0
	player.velocity = Vector3.ZERO
	if is_instance_valid(role_character): role_character.hide()
	for control in [sight,sight_back,sight_right,sight_top,sight_bottom,weapon_icon]: control.hide()
	menu.lobby()
	hud.hide()
	banner.hide()
	crosshair.hide()
	weapon_overlay.hide()
	_set_alive_collision(player, true)

func clear_round_objects() -> void:
	live_watch = false
	killer_view = null
	for crate in crates: crate.node.queue_free()
	crates.clear()
	opened_crate={}
	bot_bags.clear()
	bot_assignments.clear()
	bot_objective_worker = null
	_clear_death_view()
	hud.damage_time = 0.0
	damage_overlay.hide()
	queued_empty_reload = ""
	bio.reset()
	weapon_audio.stop()
	for sound in get_tree().get_nodes_in_group("match_one_shots"):
		if is_ancestor_of(sound):
			sound.stop()
			sound.queue_free()
	for mark in impacts:
		if is_instance_valid(mark): mark.queue_free()
	impacts.clear()
	night_enabled = false
	night_filter.hide()
	if is_instance_valid(shield_visual): shield_visual.hide()
	prior_device_weapon = ""
	beep_at = 0.0
	for fx in effects:
		if is_instance_valid(fx.node): fx.node.queue_free()
	effects.clear()
	flash_overlay.color.a = 0
	for drop in drops:
		drop.node.queue_free()
	drops.clear()
	if is_instance_valid(device):
		device.queue_free()
	device = null
	carrier = null
	interacting = null
	progress = 0.0
	revive_queue.clear()
	device_status = ""
	bio_started = false
	notice = ""
	notice_time = 0

func _load_match(selected_mode: String, id: String) -> void:
	if phase != "lobby": return
	phase = "loading"
	menu.screen = "loading"
	menu.reset()
	menu.title.text = "载入地图 · " + menu.arena
	menu.description.text = "准备场景资源"
	var bar := ProgressBar.new()
	bar.custom_minimum_size = Vector2(610,30)
	menu.footer.add_child(bar)
	bar.value = 5
	await get_tree().process_frame
	await get_tree().process_frame
	var path := "res://assets/maps/" + menu.arena + ".glb"
	if menu.arena == "winter": path = "res://assets/maps/winter/winter.gd"
	if menu.arena == "foundry": path = "res://assets/maps/foundry/district.gltf"
	var resource: Resource
	if menu.arena != map_id:
		if ResourceLoader.load_threaded_request(path) == OK:
			var status := []
			while ResourceLoader.load_threaded_get_status(path,status) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				if not is_instance_valid(bar): return
				bar.value = 5 + 60 * float(status[0])
				await get_tree().process_frame
			resource = ResourceLoader.load_threaded_get(path)
		if resource == null:
			phase = "lobby"
			menu.lobby()
			menu.description.text = "无法载入 " + menu.arena
			return
	if not is_instance_valid(bar) or phase != "loading": return
	bar.value = 70
	menu.description.text = "生成碰撞与路线"
	await get_tree().process_frame
	await get_tree().process_frame
	if not is_instance_valid(bar) or phase != "loading": return
	_switch_arena(menu.arena)
	bar.value = 90
	menu.description.text = "准备角色"
	await get_tree().process_frame
	await get_tree().process_frame
	phase = "lobby"
	start_match(selected_mode,id)

func start_match(selected_mode: String, id: String) -> void:
	if phase != "lobby" or not selected_mode in menu.modes or not catalog.roles.has(id) or selected_mode not in menu.Arenas.MAPS[menu.arena].modes:
		return
	if selected_mode=="survival":
		if id not in menu.survival_roles: return
		var db=survival.homes
		db.community.settle(db,int(Time.get_unix_time_from_system()))
		if not db.loadout(catalog).valid:
			db.tab="仓库"
			db.open(menu)
			return
		if db.community.roster.size()>=menu.survival_players:
			menu.lobby()
			menu.description.text="同行伙伴人数过多，请调整人数"
			return
		menu.survival_players=clampi(menu.survival_players,2,menu.survival_roles.size()+1)
	_switch_arena(menu.arena)
	if is_instance_valid(foundry_weather): foundry_weather.start_random()
	if is_instance_valid(foundry_architecture): foundry_architecture.urban.traffic.set_running(true)
	if map_id == "cf_dust" and menu.stage >= 11:
		preload("res://scripts/dust_detail.gd").apply(get_node("OriginalMap"), menu.detailed_hands)
	if map_id == "de_dust2" and menu.stage >= 11:
		preload("res://scripts/dust2_detail.gd").apply(get_node("OriginalMap"), menu.detailed_hands)
	for sound in get_tree().get_nodes_in_group("arena_ambience"): sound.play()
	mode = selected_mode
	if mode == "survival": survival.begin(self)
	if mode == "survival":
		survival_bag.clear()
		bag_panel.hide()
		survival_destination = Vector3.INF
	friendly_fire = menu.friendly_fire
	ai_paused = false
	if menu.music: menu.music.stop()
	local = Fighter.new(catalog,id)
	local.cash = 0 if mode == "survival" else menu.start_cash

	state_by_body[player] = local
	var own := local.team
	var other := "T" if own == "CT" else "CT"
	var members := [own, other, other]
	if mode == "survival":
		members.clear()
		for i in maxi(0,menu.survival_players-1): members.append("FFA")
	if mode == "objective" and stage.to_int() >= 7:
		members.clear()
		for i in menu.t_players - (1 if own == "T" else 0): members.append("T")
		for i in menu.ct_players - (1 if own == "CT" else 0): members.append("CT")
	if mode == "infection" and stage.to_int() >= 8:
		members.clear()
		for i in menu.infection_players - 1:
			members.append(other if i % 2 == 0 else own)
	var used: Array=[] if mode=="survival" else [id]
	var profiles: Array = []
	if mode in ["objective","survival"] and stage.to_int() >= 12:
		var database: Array = preload("res://assets/zbot_profiles.json").data
		var difficulty := str(menu.BOT_DIFFICULTIES[menu.bot_difficulty]) if stage.to_int() >= 13 else "NORMAL"
		profiles = database.filter(func(profile): return difficulty in profile.difficulty)
	var pool := profiles.duplicate()
	for side in members:
		var roster: Array=menu.survival_roles if side=="FFA" else catalog.roles.keys()
		var options: Array = roster.filter(func(key): return (side == "FFA" or catalog.roles[key].team == side) and not key in used)
		if side=="FFA":
			options=options.filter(func(key): return survival.homes.community.available(survival.homes,key))
			if options.is_empty(): break
		if options.is_empty():
			options = catalog.roles.keys().filter(func(key): return side == "FFA" or catalog.roles[key].team == side)
		var bot_role: String = options[rng.randi_range(0,options.size()-1)]
		if side=="FFA":
			for friend in survival.homes.community.roster:
				if friend in options:
					bot_role=friend
					break
		used.append(bot_role)
		var bot = load("res://scripts/bot.gd").new()
		add_child(bot)
		state_by_body[bot] = Fighter.new(catalog,bot_role)

		state_by_body[bot].cash = menu.start_cash
		bot.long_paths=survival.long_paths if mode=="survival" else null
		bot.setup(routes, _role_mesh(state_by_body[bot]), "", rng.randi())
		if profiles.is_empty(): profiles = pool.duplicate()
		if not profiles.is_empty():
			bot.profile = profiles.pop_at(rng.randi_range(0, profiles.size() - 1))
			bot.reaction_time = float(bot.profile.reactiontime) + float(bot.profile.get("attackdelay", 0))
			bot.easy = menu.bot_difficulty == "简单"
			bot.safe_time = 15.0 + 0.05 * float(bot.profile.aggression)
		bot.use_view_cone = true
		bot.ladder_volumes = ladders
	score = {"CT":0, "T":0, "human":0, "infected":0}
	round_number = 0
	bot_cleared_areas = {"T": {}, "CT": {}}
	menu.close()
	hud.show()
	banner.show()
	start_round()

func start_round() -> void:
	spectator_mode = 0
	if is_instance_valid(foundry_architecture): foundry_architecture.reset_doors()
	if map_id == "winter":
		for door in get_node("OriginalMap").district.doors: door.reset_door()
	for brush in map_brushes: brush.reset_brush()
	clear_round_objects()
	round_number += 1
	phase = "active" if mode=="survival" else "freeze"
	if bio.enabled() and not bio.custom_mode(): bio.announce(bio.data.preparation)
	time_left = survival.MATCH_SECONDS if mode == "survival" else ROUND_SECONDS
	elapsed = 0.0 if mode=="survival" else -FREEZE_SECONDS
	earliest_bomb_plant_time = rng.randf_range(10.0, 30.0)
	winner = ""
	reason = ""
	var used := {"CT":0,"T":0}
	var occupied: Array[Vector3] = []
	if mode == "survival":
		survival_bag.clear()
		survival.reset(self)
	if map_open: _set_map_view(false)
	for body in state_by_body:
		var f: Fighter = state_by_body[body]
		var keep := round_number > 1 and f.hp > 0 and mode == "objective"
		f.individual_ammo=mode=="survival"
		f.spawn(keep)
		if mode == "survival":
			f.faction = "FFA_%d" % body.get_instance_id()
			f.hp=1000
			f.scavenged=0
			f.kills_pvp=0
			f.pack_perks=0
			f.extracted=false
			f.helmet_hp=0
			f.helmet=false
			f.armor=0
			f.slots.clear()
			f.clips.clear()
			f.reserve.clear()
			f.give("knife")
			f.cash = 0
			survival.homes.deploy(self,body,f)
		if mode == "infection":
			f.faction = "human"
			f.hp = 1000
			f.armor = 500
			f.cash = 16000
			if not f.slots.has("primary"):
				f.give("m4a1" if f.team == "CT" else "ak47")
				f.reserve[f.ammo_type(f.active)] = int(f.definition().reserve)
		var spawn_team: String = f.team
		var spawn: Dictionary = spawns[spawn_team][(used[spawn_team]+(round_number-1)*3)%spawns[spawn_team].size()]
		used[spawn_team] += 1
		if mode == "survival":
			spawn = {"feet":survival.player_spawn(menu.spawn_region) if body==player else survival.spawn_point(occupied),"yaw":rng.randf_range(-PI,PI)}
		elif stage.to_int() >= 7:
			spawn = {"feet":_clear_spawn(spawn.feet,occupied),"yaw":spawn.yaw}
		if mode=="survival" and body!=player and f.role_id in survival.homes.community.roster:
			var near: Vector3=spawn.feet
			for pt in survival.spots:
				if pt.distance_to(player.position)>=near.distance_to(player.position) or absf(pt.y-player.position.y)>2: continue
				if occupied.any(func(pos):return pos.distance_to(pt)<3): continue
				near=pt
			spawn.feet=near
		body.position = spawn.feet
		occupied.append(body.position)
		body.set_meta("step_cooldown",0.0)
		body.set_meta("step_index",0)
		body.rotation.y = spawn.yaw
		body.velocity = Vector3.ZERO
		_set_alive_collision(body,true)
		if body != player:
			body.stop()
			Parts.restore(body.model)
			body.set_meta("patrol_waypoint",0)
			body.set_meta("bot_buy_done", false)
			body.set_meta("bot_buy_at", elapsed + 2.0)
			body.set_meta("bot_buy_kit", f.team == "CT" and mode == "objective" and body.rng.randf() < 0.5)
			body.set_meta("bot_buy_grenade", body.rng.randf() < 0.333)
			body.set_meta("bot_nade_at", elapsed + body.rng.randf_range(6.0, 16.0))
			var default_pistol := "usp" if f.team == "CT" else "glock18"
			var pistol_chance := 33.3 if f.cash >= 1000 else 75.0
			body.set_meta("bot_buy_pistol", f.slots.get("secondary", "") == default_pistol and body.rng.randf_range(0.0, 100.0) < pistol_chance)
			_bot_buy(body)
			_bot_visual(body)
			if ai_paused: body.freeze_pose(true)
		elif body == player:
			_set_duck_shape(false)
			duck_time = 0.0
			jump_recovery = 0.0
			role = local.role_id
			camera.rotation.x = 0
			recoil_angle = 0
			applied_recoil = 0
			_reset_gait()
			_set_camera_mode(false)
			_load_role_character()
			_refresh_weapon()
	if mode=="survival":
		survival.events.secure_room(self)
		survival.events.bank.build(self)
		survival.valuables.begin(self,survival.drop_points)
		survival.story.begin(self)
	if mode=="survival" and not survival.homes.commit_deployment(self):
		return_lobby()
		menu.description.text="家园存档写入失败，未出发"
		return
	if mode=="survival": survival.radio.begin(self)
	if mode == "objective":
		var ts: Array = state_by_body.keys().filter(func(body): return state_by_body[body].team == "T")
		var human_carriers: Array = ts.filter(func(body): return body == player)
		if not human_carriers.is_empty():
			_give_device(human_carriers[0])
		else:
			_give_device(ts[(round_number-1)%ts.size()])
	if mode=="survival":
		for actor in state_by_body:
			if actor!=player: actor.show()
			if state_by_body[actor].hp>0: actor.set_meta("last_safe_position",actor.position)
	if mode!="survival" and stage.to_int() >= 12:
		_assign_bot_routes()
	_update_hud()

func _clear_spawn(original: Vector3, occupied: Array[Vector3]) -> Vector3:
	var area: int = routes.area_at(original)
	var start: Vector3 = routes.surface(area,Vector2(original.x,original.z))
	var space := get_world_3d().direct_space_state
	var query := PhysicsShapeQueryParameters3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = .41
	shape.height = 1.8
	query.shape = shape
	query.collision_mask = 1
	for i in 160:
		var offset := Vector2.from_angle(i*2.4)*sqrt(float(i))*0.68
		var point := start+Vector3(offset.x,0,offset.y)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP,point-Vector3.UP*1.5,1))
		if hit.is_empty() or hit.normal.y < .75: continue
		point = hit.position + Vector3.UP*.055
		if occupied.any(func(other): return other.distance_squared_to(point)<1.1): continue
		query.transform.origin = point + Vector3.UP*.91
		if not space.intersect_shape(query,1).is_empty(): continue
		if i > 0 and not space.intersect_ray(PhysicsRayQueryParameters3D.create(start+Vector3.UP,point+Vector3.UP,1)).is_empty(): continue
		return point
	return original

func _bot_buy(body: CharacterBody3D) -> void:
	if ai_paused or mode == "survival": return
	if body.get_meta("bot_buy_done", false) or elapsed < float(body.get_meta("bot_buy_at", elapsed + 2.0)):
		return
	var f: Fighter = state_by_body[body]
	if not _can_buy(body):
		body.set_meta("bot_buy_done", true)
		return
	var current: String = f.slots.get("primary","")
	var floor_price := int(catalog.weapons[current].price) if current != "" else 0
	var options: Array[String] = []
	var preferred: Array[String] = []
	for id: String in catalog.weapons:
		var item: Dictionary = catalog.weapons[id]
		if item.slot != "primary" or int(item.price) <= floor_price or f.purchase_error(id,true) != "": continue
		if int(item.clip) <= 0 or int(item.reserve) <= 0 or int(item.price) > f.cash - 100: continue
		options.append(id)
		if id in body.profile.get("weapons",[]): preferred.append(id)
	if not preferred.is_empty() and body.rng.randf() < 0.3: options = preferred
	if not options.is_empty():
		_buy_bot_weapon(body,options[body.rng.randi_range(0,options.size()-1)])
	elif current != "":
		f.equip(current)
		_stock_bot(f)
	if f.armor < 100:
		if f.cash >= 1000:
			f.cash -= 1000
			f.armor = 100
			f.helmet = true
		elif f.cash >= 650:
			f.cash -= 650
			f.armor = 100
	if body.get_meta("bot_buy_pistol", false):
		var pistols: Array = catalog.weapons.keys().filter(func(id): return catalog.weapons[id].slot == "secondary" and f.purchase_error(id,true) == "")
		if not pistols.is_empty():
			_buy_bot_weapon(body,pistols[body.rng.randi_range(0,pistols.size()-1)])
	if f.slots.has("secondary"):
		f.equip(f.slots.secondary)
		_stock_bot(f)
	if body.get_meta("bot_buy_kit", false) and f.cash >= 200 and f.team == "CT" and mode == "objective":
		f.cash -= 200
		f.kit = true
	if body.get_meta("bot_buy_grenade", false) and not f.slots.has("grenade"):
		var toss: float = body.rng.randf_range(0.0, 100.0)
		var grenade := "smokegrenade" if toss < 10.0 else ("flashbang" if toss < 35.0 and _team_is_all_bots(f.team) else "hegrenade")
		if catalog.weapons.has(grenade) and f.purchase_error(grenade, true) == "":
			_buy_bot_weapon(body, grenade)
	var best: String = f.slots.get("primary", f.slots.get("secondary", "knife"))
	f.equip(best)
	_bot_visual(body)
	body.set_meta("bot_buy_done", true)

func _buy_bot_weapon(body: CharacterBody3D, id: String) -> void:
	var fighter: Fighter = state_by_body[body]
	fighter.cash -= int(catalog.weapons[id].price)
	fighter.give(id)
	_stock_bot(fighter)

func _stock_bot(fighter: Fighter) -> void:
	var id := fighter.active
	var item: Dictionary = catalog.weapons[id]
	if item.slot not in ["primary", "secondary"]:
		return
	var ammo: Array = fighter.ammo_box()
	var reserve_missing := maxi(0, int(item.reserve) - int(fighter.reserve.get(fighter.ammo_type(id), 0)))
	var boxes_needed := ceili(float(reserve_missing) / maxf(float(ammo[0]), 1.0))
	var count: int = mini(boxes_needed, floori(float(fighter.cash) / float(ammo[1])))
	fighter.cash -= int(ammo[1]) * count
	fighter.reserve[fighter.ammo_type(id)] = mini(int(item.reserve), fighter.spare() + int(ammo[0]) * count)

func _team_is_all_bots(team: String) -> bool:
	return not state_by_body.has(player) or state_by_body[player].team != team

func _bot_visual(body: CharacterBody3D) -> void:
	var f: Fighter = state_by_body[body]
	body.animations = _body_animations(f)
	body.movement_speed = float(catalog.infected.speed if f.infected else f.definition().get("speed_units",250 if f.active=="knife" else 230))*GOLD_SRC_UNIT
	if bio.enabled():
		body.gravity_factor = bio.gravity(f)
		if f.infected: body.movement_speed = bio.speed(f)*GOLD_SRC_UNIT
	else: body.gravity_factor = 1
	body.set_visuals(_role_mesh(f), "" if f.infected and f.definition().slot != "grenade" else f.definition().held)

func _appearance(f: Fighter) -> Dictionary:
	if bio.enabled(): return bio.entry(f)
	return catalog.infected if f.infected else catalog.roles[f.role_id]

func _role_mesh(f: Fighter) -> String:
	return menu.character_path(_appearance(f),f==local)

func _body_animations(f: Fighter) -> Dictionary:
	var entry := _appearance(f)
	var w := f.definition()
	var key := str(w.base)
	if key == "m4a1" and _role_mesh(f) != entry.model: key = "carbine"
	if w.slot == "secondary": key = "dualpistols" if key == "elite" else "onehanded"
	elif w.category == "shotgun": key = "shotgun"
	elif w.category == "smg": key = "mp5"
	elif w.slot == "melee": key = "knife"
	elif w.slot == "grenade": key = "grenade"
	if key == "dualpistols" and f.role_id == "jennifer" and _role_mesh(f) != entry.model:
		var dual: Dictionary = entry.animations.duplicate()
		dual.merge(catalog.roles.lciay.weapon_animations.dualpistols, true)
		return dual
	var anims: Dictionary = entry.animations.duplicate()
	anims.merge(entry.get("weapon_animations",{}).get(key,{}),true)
	return anims

func _set_alive_collision(body: CharacterBody3D, alive: bool) -> void:
	body.collision_layer = 2 if alive else 0
	body.collision_mask = 3 if alive else 0
	body.visible = alive

func _character_path() -> String:
	if local == null:
		return super._character_path()
	return _role_mesh(local)

func _viewed_fighter() -> Fighter:
	return state_by_body.get(watched_bot, local) if is_instance_valid(watched_bot) else local

func _fighter_shield(fighter: Fighter) -> bool:
	return fighter != null and fighter.shield and not fighter.infected and fighter.active in ["usp","glock18","p228","deagle","fiveseven"]

func _paired_shield() -> bool:
	return _fighter_shield(local)

func _current_model_path() -> String:
	var fighter := _viewed_fighter()
	if fighter != null and menu.stage >= 11 and menu.detailed_hands and not fighter.infected and fighter.active == "m4a1":
		return "res://assets/hd/view/m4a1_%d.glb" % int(_appearance(fighter).hand)
	return _studio_model_path()

func _studio_model_path() -> String:
	var fighter := _viewed_fighter()
	if fighter == null:
		return super._current_model_path()
	if fighter.infected:
		return bio.hands(fighter).view if bio.enabled() else catalog.infected.view
	if _fighter_shield(fighter): return "res://assets/equipment/v_shield_%s.glb" % fighter.active
	return fighter.definition().view[str(int(_appearance(fighter).hand))]

func _idle_clip() -> String:
	var fighter := _viewed_fighter()
	if fighter == null:
		return super._idle_clip()
	if fighter.spun_up and fighter.definition().special == "spin": return str(_clips().get("change","idle"))
	return str(_clips().get("silenced_idle" if fighter.suppressed else "idle","idle"))

func _clips() -> Dictionary:
	var fighter := _viewed_fighter()
	if _fighter_shield(fighter): return {"idle":"shield_idle" if fighter.shield_up else "idle1","shoot":"shoot1","draw":"draw","reload":"reload"}
	if bio.enabled() and fighter.infected: return bio.hands(fighter).view_animations
	return catalog.infected.get("view_animations",fighter.definition().animations) if fighter.infected else fighter.definition().animations

func _refresh_weapon() -> void:
	queued_empty_reload = ""
	weapon = local.active
	_equip_current_weapon(str(_clips().get("draw",_idle_clip())))
	_attach_studio_events(local)
	if is_instance_valid(held):
		held.hide()
		held.queue_free()
	held = load("res://scripts/held_model.gd").new()
	role_character.add_child(held)
	var held_path: String = "" if local.infected else local.definition().held
	if _paired_shield(): held_path = "res://assets/equipment/p_shield_%s.glb" % local.active
	held.equip(role_character,held_path)
	for geometry in held.find_children("*","GeometryInstance3D",true,false):
		geometry.layers = 2
	camera.fov = 90.0
	var w := local.definition()
	sight.texture = load(w.scope_texture) if w.get("scope_texture","") != "" else null
	weapon_icon.texture = load(w.hud) if w.get("hud","") != "" else null
	body_action_time = 0.0
	_sync_ammo()

func _attach_studio_events(fighter: Fighter) -> void:
	if fighter.infected or viewmodel_animation == null: return
	var clips: Dictionary = fighter.definition().events
	var root := viewmodel_animation.get_node(viewmodel_animation.root_node)
	if root.get_node_or_null("StudioAudio") == null:
		var audio := AudioStreamPlayer.new()
		audio.name = "StudioAudio"
		root.add_child(audio)
	for key in clips:
		if not viewmodel_animation.has_animation(key): continue
		var anim := viewmodel_animation.get_animation(key)
		if anim.find_track(^"StudioAudio",Animation.TYPE_AUDIO) >= 0: continue
		var track := anim.add_track(Animation.TYPE_AUDIO)
		anim.track_set_path(track,^"StudioAudio")
		for event in clips[key]:
			if event.sound != "":
				anim.audio_track_insert_key(track,event.time,load(event.sound))

func _sync_ammo() -> void:
	ammo = local.clips[local.active]
	reserve_ammo = local.spare()
	reloading = local.reloading

func _gravity() -> float:
	if local and mode == "infection":
		if bio.enabled(): return GRAVITY*bio.gravity(local)
		return GRAVITY * (0.7 if local.infected else 0.93)
	return GRAVITY

func _movement_speed() -> float:
	if local == null:
		return super._movement_speed()
	if local.stagger > 0 or local.frozen_time > 0: return 0
	if bio.enabled() and local.custom_id != "": return bio.speed(local)*GOLD_SRC_UNIT
	if bio.enabled() and local.trapped > 0: return 0
	var slowdown := float(catalog.weapons.grenade_fire.slowdown) if local.burn_time > 0 else 1.0
	if mode=="survival": slowdown*=survival.events.speed(player)
	if local.infected: return (bio.speed(local) if bio.enabled() else float(catalog.infected.speed))*GOLD_SRC_UNIT*slowdown
	return float(local.definition().get("speed_units", 250 if weapon == "knife" else 230)) * GOLD_SRC_UNIT*slowdown

func _update_role_animation(moving: bool) -> void:
	if local == null:
		super._update_role_animation(moving)
		return
	if not role_animation or body_action_time > 0: return
	var anims := _body_animations(local)
	var clip: String = anims.get("jump" if not player.is_on_floor() else ("run" if moving else "aim"),"idle1")
	if CHARACTERS.body_names.has(_character_path()) and player.is_on_floor():
		if ducked:
			var armed := "duck_" + String(anims.get("aim", "idle1"))
			clip = "crouchrun" if moving else (armed if role_animation.has_animation(armed) else "crouch_idle")
		elif moving and not Input.is_action_pressed("walk"):
			clip = "walk"
	if clip in ["run","walk"]:
		clip = Poses.stride(role_animation, clip, anims.get("aim",""))
	if role_animation.current_animation != clip and role_animation.has_animation(clip):
		role_animation.play(clip)

func _body_action(kind: String, override_clip := "") -> void:
	var clip: String = override_clip if override_clip != "" else _body_animations(local).get(kind,"")
	if ducked and role_animation and CHARACTERS.body_names.has(_character_path()) and role_animation.has_animation("duck_" + clip):
		clip = "duck_" + clip
	if role_animation and role_animation.has_animation(clip):
		role_animation.stop()
		role_animation.play(clip)
		body_action_time = minf(role_animation.get_animation(clip).length,0.18 if kind == "shoot" else 1.0)

func _in_buy_zone(body: CharacterBody3D) -> bool:
	var side: String = state_by_body[body].team
	var zones: Array = buy_zones["gsg9" if side == "CT" else "anna"]
	if zones.is_empty():
		for spawn: Dictionary in spawns[side]:
			if body.position.distance_to(spawn.feet) <= 200 * GOLD_SRC_UNIT: return true
	for area: AABB in zones:
		if area.has_point(body.position + Vector3.UP * 0.9):
			return true
	return false

func _can_buy(body: CharacterBody3D) -> bool:
	return (mode=="survival" and phase=="active" and state_by_body[body].hp>0) or (mode != "survival" and phase in ["freeze","active"] and elapsed <= BUY_SECONDS and _in_buy_zone(body) and (mode != "infection" or not bio_started or (bio.enabled() and state_by_body[body].infected)))

func _menu_buy(id: String) -> void:
	var text := purchase(id)
	menu.shop(local, _can_buy(player), text)
	_update_hud()

func purchase(id: String) -> String:
	var allowed := _can_buy(player)
	if mode=="survival":
		if not allowed: return "当前无法购买"
		if survival.events.outage(player.position): return "本区停电，战地商店暂停"
		if survival.events.current=="物资短缺": return "物资短缺，暂停购买"
		if not Inventory.SHOP.has(id): return "无法购买"
		var product: Array=Inventory.SHOP[id]
		if local.cash<product[1]: return "资金不足"
		if not _store_entry(local,{"id":id,"clip":product[2],"value":product[1]}): return "背包空间不足"
		local.cash-=product[1]
		return "已购买 "+product[0]+"，已放入背包"
	if id in ["@helmet","@night","@shield"] and stage.to_int() >= 7:
		if not allowed or local.hp <= 0 or local.infected: return "当前无法购买"
		var cost := int({"@helmet":1000, "@night":1250, "@shield":2200}[id])
		if local.cash < cost: return "资金不足"
		match id:
			"@helmet":
				if local.helmet and local.armor >= 100: return "已装备"
				local.helmet = true
				local.armor = 100
			"@night":
				if local.night_vision: return "已装备"
				local.night_vision = true
			"@shield":
				if local.team != "CT" or local.shield: return "当前无法购买"
				local.shield = true
				_refresh_weapon()
		local.cash -= cost
		return "按 J 切换夜视" if id == "@night" else ("持副武器时右键举盾" if id == "@shield" else "购买成功")
	if id in ["@gas","@launcher"]:
		var gun := local.active
		if not allowed or local.hp <= 0 or local.infected or gun=="m79" or not local.definition().has("launcher"): return "当前无法购买"
		if id=="@gas" and gun!="m4a1_m203": return "当前无法购买"
		var pool := gun+".gas" if id=="@gas" else gun
		var price := 500 if id=="@gas" else 300
		if local.cash < price: return "资金不足"
		if local.launcher_rounds.get(pool,0) >= int(local.definition().launcher.nade): return "备弹已满"
		local.cash -= price
		local.launcher_rounds[pool] = int(local.launcher_rounds.get(pool,0))+1
		return "购买成功"
	if id in ["@armor","@ammo","@kit"]:
		if not allowed or local.hp <= 0 or local.infected:
			return "当前无法购买"
		var price := 650 if id == "@armor" else (200 if id == "@kit" else int(local.ammo_box()[1]))
		if local.cash < price:
			return "资金不足"
		if id == "@kit":
			if local.team != "CT" or mode != "objective" or local.kit: return "当前无法购买"
			local.kit = true
		elif id == "@armor":
			if local.armor >= 100: return "护甲已满"
			local.armor = 100
		else:
			if local.spare() >= int(local.definition().reserve): return "备弹已满"
			local.reserve[local.ammo_type(weapon)] = mini(int(local.definition().reserve), local.spare()+int(local.ammo_box()[0]))
		local.cash -= price
		return "购买成功"
	if not catalog.weapons.has(id) or catalog.weapons[id].slot == "objective":
		return "无法购买"
	var error := local.purchase_error(id, allowed)
	if error != "":
		return error
	var item: Dictionary = catalog.weapons[id]
	var keep_primary: bool = local.definition().slot == "primary" and item.slot == "secondary"
	if local.slots.has(item.slot):
		_drop_item(player,local.slots[item.slot])
	local.cash -= int(item.price)
	if keep_primary:
		local.store_item(id)
	else:
		local.give(id)
		_refresh_weapon()
	return "已购买 " + str(item.name)

func _drop_crate(body: CharacterBody3D, f: Fighter) -> void:
	var box:=PackModel.ground_pack(f.pack_perks)
	add_child(box)
	box.rotation.y=body.rotation.y
	var ray := PhysicsRayQueryParameters3D.create(body.position+Vector3.UP,body.position-Vector3.UP*4,1)
	ray.exclude=[body.get_rid()]
	box.position=get_world_3d().direct_space_state.intersect_ray(ray).get("position",body.position)
	var items: Array=survival_bag.duplicate() if f==local else bot_bags.get(f,[])
	bot_bags.erase(f)
	for id in f.slots.values():
		if id!="knife":
			items.append(Inventory.weapon_entry(f,id))
	if f.armor>0: items.append({"id":"armor","clip":f.armor})
	if mode=="survival" and survival.events.keys.has(body):
		survival.events.keys.erase(body)
		box.set_meta("key",true)
	if f.helmet_hp>0: items.append({"id":"helmet","clip":f.helmet_hp})
	crates.append({"owner_key":survival.homes.key_for(self,body),"pack":f.pack_perks,"node":box,"items":items,"key":box.has_meta("key"),"owner":catalog.roles[f.role_id].name})

func _open_crate() -> bool:
	var nearest:=2.6
	var choice: Dictionary={}
	for crate in crates+drops:
		if not crate.has("items") or (crate.items.is_empty() and not crate.has("pack")): continue
		var pos: Vector3=crate.node.global_position+Vector3.UP*.25
		var distance:=camera.global_position.distance_to(pos)
		if distance>=nearest: continue
		var ray:=PhysicsRayQueryParameters3D.create(camera.global_position,pos,1)
		ray.exclude=[player.get_rid()]
		if not get_world_3d().direct_space_state.intersect_ray(ray).is_empty(): continue
		choice=crate
		nearest=distance
	if choice.is_empty(): return false
	if not survival.events.unseal(self,choice): return true
	survival.events.open_bonus(self,choice)
	Cargo.animate(self,choice.node,player)
	_toggle_bag()
	bag_panel.modulate.a=0
	bag_fade=bag_panel.create_tween()
	bag_fade.tween_property(bag_panel,"modulate:a",1.0,.15).set_delay(.32)
	opened_crate=choice
	_refresh_bag()
	return true

func _take_loot(entry: Dictionary, store := false, cell:=Rect2i(), secure:=false) -> void:
	if opened_crate.is_empty(): return
	var index: int=opened_crate.items.find_custom(func(e):return is_same(e,entry))
	if index<0: return
	if not is_instance_valid(opened_crate.node) or player.position.distance_to(opened_crate.node.position)>3:
		_toggle_bag()
		return
	if secure:
		if not survival.homes.secure_external(self,entry,cell): return
	elif store or survival.LABEL.has(entry.id):
		if not _store_entry(local,entry,cell):
			bag_title.text="连续空格不足，请先整理背包"
			return
	elif not _accept_item(local,entry.id,entry.clip,entry):
		bag_title.text="连续空格不足，请先整理背包"
		return
	survival.story.judgment.acquired(self,player,entry.id,"搜取"+opened_crate.get("owner","补给"),opened_crate.get("owner_key",""))
	survival.events.loot(self,player,opened_crate)
	local.scavenged+=1
	opened_crate.items.remove_at(index)
	if opened_crate.items.is_empty() and not opened_crate.has("pack"):
		if opened_crate.get("supply",false): drops.erase(opened_crate)
		else: crates.erase(opened_crate)
		opened_crate.node.queue_free()
		_toggle_bag()
	_refresh_weapon()
	_refresh_bag()

func _loot_pack(stow: bool) -> void:
	var box:=opened_crate
	if not box.has("pack") or not crates.has(box) or not is_instance_valid(box.node): return
	if phase!="active" or local.hp<=0 or player.position.distance_to(box.node.position)>3: return
	var code:=int(box.pack)
	if stow:
		if not box.items.is_empty():
			bag_title.text="先取空对方背包才能收纳"
			return
		if not _store_entry(local,{"id":"fieldpack","clip":code}):
			bag_title.text="背包中需要连续的 2 × 2 空格"
			return
		survival.events.loot(self,player,box)
		crates.erase(box)
		box.node.queue_free()
		opened_crate={}
	else:
		if code==local.pack_perks: return
		var next:=survival_bag.map(Inventory.loose)
		if not Inventory.fits(catalog,next,code):
			bag_title.text="对方背包装不下你的物品，换包已取消"
			return
		var previous:=PackModel.ground_pack(local.pack_perks)
		previous.transform=box.node.transform
		add_child(previous)
		box.node.queue_free()
		box.node=previous
		box.pack=local.pack_perks
		local.pack_perks=code
		survival_bag.assign(next)
	_refresh_bag()

func _toggle_bag() -> void:
	if bag_fade: bag_fade.kill()
	bag_panel.modulate.a=1
	opened_crate={}
	bag_panel.visible = not bag_panel.visible
	if bag_panel.visible:
		menu.close()
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_refresh_bag()
	else:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _refresh_bag() -> void:
	for child in bag_grid.get_children():
		bag_grid.remove_child(child)
		child.queue_free()
	gift_target.clear()
	for b in survival.allies.leaders:
		if survival.allies.leaders[b]!=player: continue
		gift_target.add_item("赠送给 %s · 好感 %d · %.0f 米"%[catalog.roles[state_by_body[b].role_id].name,survival.allies.traits[b].favor,b.position.distance_to(player.position)])
		gift_target.set_item_metadata(gift_target.item_count-1,b)
		if b==survival.allies.recipient: gift_target.select(gift_target.item_count-1)
	gift_target.visible=gift_target.item_count>0
	if gift_target.visible: survival.allies.recipient=gift_target.get_item_metadata(gift_target.selected)
	gift_target.hide()
	bag_view.build(self)
	_refresh_bag_model()

func _discard_treasure(index: int) -> void:
	if index<0 or index>=survival_bag.size(): return
	var e: Dictionary=survival_bag[index]
	if not Inventory.TREASURE.has(e.id): return
	if not survival.valuables.place(self,player.position,e.id,true):
		bag_title.text="脚下没有平地，藏品仍在背包中"
		return
	survival_bag.remove_at(index)
	_refresh_bag()

func _gift(index: int) -> void:
	if index>=survival_bag.size(): return
	if survival.allies.give(self,survival.allies.recipient,survival_bag[index]):
		survival_bag.remove_at(index)
	else: say("队友暂时无法使用此物品")
	_refresh_bag()

func _refresh_bag_model() -> void:
	var path := _role_mesh(local) if local != null else ""
	if path == bag_model_path: return
	bag_model_path = path
	bag_pivot.rotation.y=0.0
	# The SAS idle pose extends an elbow beyond the normal portrait bounds.
	var wide_pose:=local!=null and local.role_id=="sas"
	bag_camera.position=Vector3(-.062 if wide_pose else -.05,.79,3.65)
	bag_camera.fov=31.0 if wide_pose else 29.0
	for child in bag_pivot.get_children():
		bag_pivot.remove_child(child)
		child.queue_free()
	if local: menu.populate_preview(bag_pivot,_appearance(local),path)

# 主武器进两个主武器栏，副武器、近战、投掷物进对应栏；栏位已满时进背包。
func _accept_item(f: Fighter,id: String,clip: int,source: Dictionary={}) -> bool:
	var entry:={"id":id,"clip":clip,"value":int(catalog.weapons[id].price)}
	for key in ["full","reserve","launcher","gas"]:
		if source.has(key): entry[key]=source[key]
	var slot:=Inventory.free_slot(f.slots,catalog.weapons[id])
	if slot=="": return _store_entry(f,entry)
	Inventory.equip(f,slot,entry)
	return true

func _store_entry(f: Fighter,entry: Dictionary,cell:=Rect2i()) -> bool:
	var bag: Array=survival_bag if f==local else bot_bags.get_or_add(f,[])
	var copy:=Inventory.loose(entry)
	if cell.has_area():
		if not Inventory.vacant(f,bag,copy.id,cell): return false
		Inventory.pin_layout(f,bag)
		Inventory.pin(copy,cell,Inventory.size_for(f.pack_perks).x)
	elif not Inventory.can_add(f,bag,copy): return false
	copy.value=Inventory.value(catalog,copy)
	bag.append(copy)
	return true

func _stow_slot(slot: String,id: String,cell: Rect2i,secure:=false) -> void:
	if local.slots.get(slot)!=id or id=="knife" or not cell.has_area(): return
	var e:=Inventory.weapon_entry(local,id)
	if secure:
		if not survival.homes.secure_external(self,e,cell): return
	elif not _store_entry(local,e,cell): return
	local.slots.erase(slot)
	local.reserve.erase(local.ammo_type(id))
	local.clips.erase(id)
	local.launcher_rounds.erase(id)
	local.launcher_rounds.erase(id+".gas")
	if slot=="melee": local.store_item("knife")
	if local.active==id: local.equip(local.slots.melee)
	_refresh_weapon()
	_refresh_bag()

func _can_equip(index: int,slot: String) -> bool:
	if index<0 or index>=survival_bag.size(): return false
	var id: String=survival_bag[index].id
	if id in local.slots.values(): return false
	if catalog.weapons.get(id,{}).get("slot","")!=("primary" if slot=="primary2" else slot): return false
	var old: String=local.slots.get(slot,"")
	if old in ["","knife"]: return true
	var next:=survival_bag.duplicate()
	next.remove_at(index)
	return Inventory.can_add(local,next,Inventory.weapon_entry(local,old))

func _unequip_pack() -> void:
	if not local.pack_perks: return
	var entry:={"id":"fieldpack","clip":local.pack_perks,"value":0}
	var next:=survival_bag.map(Inventory.loose)
	if not Inventory.fits(catalog,next+[entry],0):
		bag_title.text="标准背包放不下现有物品"
		return
	survival_bag.assign(next+[entry])
	local.pack_perks=0
	_refresh_bag()

func _equip_bag_item(index: int,target:="") -> void:
	if target!="" and not _can_equip(index,target): return
	if index<0 or index>=survival_bag.size(): return
	var incoming: Dictionary=survival_bag[index]
	if incoming.id in Inventory.AMMO.values():
		bag_view.choose_ammo(self,incoming)
		return
	var next:=survival_bag.duplicate()
	next.remove_at(index)
	if incoming.id=="fieldpack":
		if not incoming.clip and not local.pack_perks:
			bag_title.text="当前已使用标准背包"
			return
		next=next.map(Inventory.loose)
		if local.pack_perks: next.append({"id":"fieldpack","clip":local.pack_perks,"value":0})
		if not Inventory.fits(catalog,next,incoming.clip):
			bag_title.text="新背包放不下现有物品，换包已取消"
			return
		local.pack_perks=incoming.clip
	elif survival.LABEL.has(incoming.id):
		if not survival.useful(local,incoming.id,incoming.clip):
			bag_title.text="当前无需使用，已保留物品"
			return
		survival.consume(local,incoming.id,incoming.clip)
	else:
		if incoming.id in local.slots.values():
			bag_title.text="已装备同款"
			return
		var slot: String=catalog.weapons[incoming.id].slot
		if target!="": slot=target
		elif slot=="primary":
			if local.active==local.slots.get("primary2",""): slot="primary2"
			elif local.active!=local.slots.get("primary","") and local.slots.has("primary") and not local.slots.has("primary2"): slot="primary2"
		var old: String=local.slots.get(slot,"")
		if old!="" and old!="knife": next.append(Inventory.weapon_entry(local,old))
		if not Inventory.fits(catalog,next,local.pack_perks):
			bag_title.text="原装备放不进背包，交换已取消"
			return
		Inventory.equip(local,slot,incoming)
		_refresh_weapon()
	survival_bag.assign(next)
	_refresh_bag()

func _quick_ammo() -> void:
	var slot=local.slots.find_key(local.active)
	if slot not in ["primary","primary2","secondary"]:
		say("请先切换到要补给的枪")
		return
	for pack in survival_bag:
		if not Inventory.matches_ammo(catalog,pack.id,local.active): continue
		var count:=survival_bag.size()
		_apply_ammo(pack,slot,local.active)
		say("已补满当前枪支" if survival_bag.size()<count else "弹药已满，保留弹药包")
		return
	say("缺少"+Inventory.SHOP[Inventory.pack_for(catalog,local.active)][0])

func _apply_ammo(pack: Dictionary,slot: String,id: String,stored: Dictionary={}) -> void:
	var index:=survival_bag.find_custom(func(e):return is_same(e,pack))
	if index<0 or not Inventory.matches_ammo(catalog,pack.id,id): return
	if slot!="":
		if local.slots.get(slot)!=id or not Inventory.refill(local,id): return
	else:
		if not survival_bag.any(func(e):return is_same(e,stored)): return
		if stored.id!=id or not Inventory.needs_ammo(catalog,stored): return
		stored.clip=int(catalog.weapons[id].clip)
		stored.reserve=int(catalog.weapons[id].reserve)
		stored.full=true
	survival_bag.remove_at(index)
	_sync_ammo()
	if bag_panel.visible: _refresh_bag()

func _resupply_bot(f: Fighter,id: String,powered:=true) -> void:
	var kind:=Inventory.pack_for(catalog,id)
	if kind=="": return
	var bag: Array=bot_bags.get(f,[])
	var index:=bag.find_custom(func(e):return e.id==kind)
	var price: int=Inventory.SHOP[kind][1]
	if index<0 and (not powered or survival.events.current=="物资短缺"): return
	if index<0 and f.cash<price: return
	if not Inventory.refill(f,id): return
	if index>=0: bag.remove_at(index)
	else: f.cash-=price

func _sell_bag_item(index: int) -> void:
	if index<0 or index>=survival_bag.size(): return
	survival.story.review.add(self,"交易",player,null,"出售 "+bag_view.item_name(self,survival_bag[index])+" · $%d"%Inventory.sale(catalog,survival_bag[index]))
	local.cash += Inventory.sale(catalog,survival_bag[index])
	survival_bag.remove_at(index)
	_refresh_bag()

func _drop_item(body: CharacterBody3D, id: String) -> void:
	if id == "knife":
		return
	var f: Fighter = state_by_body[body]
	var item: Dictionary = catalog.weapons[id]
	var p := body.position - body.global_basis.z * 0.55
	var space := get_world_3d().direct_space_state
	var floor_ray := PhysicsRayQueryParameters3D.create(p+Vector3.UP*1.2,p-Vector3.UP*160.0,1)
	floor_ray.exclude=[body.get_rid()]
	var floor_hit := space.intersect_ray(floor_ray)
	if not floor_hit.is_empty() and floor_hit.normal.y>.45: p=floor_hit.position+Vector3.UP*.12
	else: p=body.position+Vector3.UP*.12
	if item.droppable:
		var node := _world_item(item.world,p)
		drops.append({"owner_key":survival.homes.key_for(self,body) if mode=="survival" else "","node":node,"id":id,"blocked":body == player,"clip":int(f.clips[id]),"reserve":int(f.reserve.get(f.ammo_type(id),0)),"launcher":f.launcher_rounds.get(id,0),"gas":f.launcher_rounds.get(id+".gas",0),"launcher_rounds":f.launcher_rounds.get(id,0)})
	var slot_key: String = item.slot
	if mode=="survival" and item.slot=="primary":
		for candidate in ["primary","primary2"]:
			if f.slots.get(candidate,"")==id:
				slot_key=candidate
				break
	if mode=="survival": f.reserve.erase(f.ammo_type(id))
	f.slots.erase(slot_key)
	f.clips.erase(id)
	f.launcher_rounds.erase(id)
	f.launcher_rounds.erase(id+".gas")
	if item.slot == "melee": f.give("knife")
	if f.active == id:
		f.equip(f.slots.get("primary", f.slots.get("primary2",f.slots.get("secondary", "knife"))))

func _world_item(path: String, p: Vector3) -> Node3D:
	var obj := Node3D.new()
	add_child(obj)
	obj.global_position = p
	if path != "" and ResourceLoader.exists(path):
		obj.add_child(load(path).instantiate())
	return obj

func _pickup(body: CharacterBody3D, automatic := false, own := false) -> bool:
	var f: Fighter = state_by_body[body]
	if f.hp <= 0 or f.infected:
		return false
	var nearest := 1.2 if automatic else 1.7
	var selected := -1
	for i in drops.size():
		var drop := drops[i]
		if body==player and drop.get("supply",false): continue
		var distance := body.global_position.distance_to(drop.node.global_position)
		if own and (not is_instance_valid(last_drop) or drop.node != last_drop): continue
		if body == player and distance > 1.2: drop.blocked = false
		if distance > nearest:
			continue
		var kind: String = drop.get("kind","")
		if survival.LABEL.has(kind):
			if body==player:
				if not Inventory.can_add(f,survival_bag,{"id":kind}): continue
			elif not survival.useful(f,kind,drop.clip): continue
		elif automatic and drop.get("blocked", false): continue
		elif mode=="survival":
			var occupied:=Inventory.free_slot(f.slots,catalog.weapons[drop.id])==""
			if (occupied or (automatic and not drop.get("supply",false))) and not Inventory.can_add(f,survival_bag if f==local else bot_bags.get(f,[]),drop): continue
		elif automatic and f.slots.has(catalog.weapons[drop.id].slot): continue
		var ray := PhysicsRayQueryParameters3D.create(body.global_position+Vector3.UP,drop.node.global_position+Vector3.UP*0.08)
		ray.exclude = [body.get_rid()]
		if not get_world_3d().direct_space_state.intersect_ray(ray).is_empty(): continue
		selected = i
		nearest = distance
	if selected >= 0:
		var drop := drops[selected]
		var kind: String = drop.get("kind","")
		if mode=="survival" and not survival.LABEL.has(kind):
			if not _accept_item(f,drop.id,drop.clip,drop): return false
		if mode=="survival":
			survival.story.judgment.acquired(self,body,drop.id,"补给箱" if drop.get("supply",false) else "地面拾取",drop.get("owner_key",""))
		if drop.get("supply",false):
			survival.events.loot(self,body,drop)
			f.scavenged+=1
			Cargo.animate(self,drop.node,body)
			drop.node.create_tween().tween_callback(drop.node.queue_free).set_delay(.55)
			if opened_crate.get("node")==drop.node and bag_panel.visible: _toggle_bag()
		drops.remove_at(selected)
		if survival.LABEL.has(kind):
			if body==player: _store_entry(f,{"id":kind,"clip":drop.clip})
			else:
				survival.consume(f,kind,drop.clip)
			if not drop.get("supply",false): drop.node.queue_free()
			if body == player: say("已放入背包")
			return true
		var slot: String = catalog.weapons[drop.id].slot
		if mode=="survival":
			if body==player: _refresh_weapon()
			else: _bot_visual(body)
			if not drop.get("supply",false): drop.node.queue_free()
			return true
		if f.slots.has(slot):
			_drop_item(body,f.slots[slot])
		f.give(drop.id,drop.clip)
		if drop.id=="m4a1_m203": f.launcher_rounds["m4a1_m203.gas"] = drop.get("gas",0)
		if f.definition().has("launcher") and drop.id != "m79": f.launcher_rounds[drop.id] = drop.get("launcher_rounds",0)
		drop.node.queue_free()
		if body == player: _refresh_weapon()
		else: _bot_visual(body)
		return true
	return false

func _overlay_input(event: InputEvent) -> bool:
	if local == null or menu.visible:
		return false
	if event is InputEventKey and event.keycode == KEY_ESCAPE:
		if map_open:
			_set_map_view(false)
			return true
		return false
	if event is InputEventKey and not event.echo and event.keycode == KEY_H:
		scoreboard.visible = event.pressed
		if event.pressed: _fill_scoreboard()
		return true
	if event is InputEventKey and not event.echo and event.pressed and event.keycode == KEY_M and local.hp > 0 and phase in ["active","freeze","finished"]:
		_set_map_view(not map_open)
		return true
	if map_open and mode=="survival" and phase=="active" and local.hp>0:
		if event is InputEventKey and event.keycode==KEY_X and event.pressed and not event.echo:
			survival.blink(self)
			return true
		if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed: map_press = event.position
			elif map_press.distance_to(event.position)<5:
				survival.select_point(self,event.position)
				var ray_origin: Vector3 = map_camera.project_ray_origin(event.position)
				var ray_direction: Vector3 = map_camera.project_ray_normal(event.position)
				if absf(ray_direction.y)>.001:
					var distance := (player.global_position.y-ray_origin.y)/ray_direction.y
					survival_destination=ray_origin+ray_direction*distance
			return true
	if map_open and event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		map_camera.position -= Vector3(event.relative.x,0,event.relative.y) * map_camera.size / marks.size.y
		return true
	if map_open and event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			map_camera.size = maxf(20.0, map_camera.size * 0.85)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			map_camera.size = minf(1200.0, map_camera.size / 0.85)
		else:
			return false
		return true
	return map_open

func _set_map_view(open: bool) -> void:
	map_open = open
	map_press = Vector2.INF
	survival.landing = Vector3.INF
	survival.blink_note = ""
	if mode=="survival":
		hud.winter_map=not open and map_id=="winter" and phase in ["active","finished"]
		bag_panel.hide()
		for actor in state_by_body:
			if actor!=player and state_by_body[actor].hp>0:
				actor.visible = not open and (elapsed>4 or actor.position.distance_squared_to(player.position)<144)
	marks.visible = open
	hud.queue_redraw()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if open else Input.MOUSE_MODE_CAPTURED
	map_hint.visible = open
	if open:
		map_camera.size = 1200.0
		# M 地图直接渲染真实地图几何；抽象平面只在左上角雷达里用。
		map_surface.visible = false
		map_terrain.visible = false
		map_overlay.visible = false
		map_camera.global_position = Vector3(0,620,0) if map_id=="winter" else player.position+Vector3.UP*620
		if mode=="survival":
			map_camera.size=maxf(1260.0,1260.0*marks.size.y/maxf(marks.size.x,1))
			weapon_overlay.hide()
		map_camera.current = true
	else:
		map_surface.visible = false
		map_overlay.visible = false
		map_terrain.visible = false
		_set_camera_mode(third_person_mode)

func _map_markers() -> void:
	if not map_open or not local: return
	if mode=="survival":
		var events=survival.events
		for poi in [events.point,events.chest_point]:
			if not poi.is_finite(): continue
			var site_pos:=map_camera.unproject_position(poi)
			marks.draw_circle(site_pos,8,Color.GOLD)
			marks.draw_string(ThemeDB.fallback_font,site_pos+Vector2(10,-6),"1408" if poi==events.chest_point else "EVENT")
		if events.clinic_point.is_finite() and events.badges.has(player):
			var clinic_pos:=map_camera.unproject_position(events.clinic_point)
			marks.draw_string(ThemeDB.fallback_font,clinic_pos,"302",HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color.LIGHT_GREEN)
		for atm in events.bank.machines:
			var pos:=map_camera.unproject_position(atm.position)
			marks.draw_string(ThemeDB.fallback_font,pos,"ATM",HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color.AQUAMARINE)
		if events.jobs.target.is_finite():
			var pin:=map_camera.unproject_position(events.jobs.target)
			marks.draw_circle(pin,7,Color.CORAL)
			marks.draw_string(ThemeDB.fallback_font,pin+Vector2(10,0),"TASK")
		var raid=survival.raid
		var tint: Color=raid.OPEN_COLOR if raid.is_open(self) else raid.LOCKED_COLOR
		for i in raid.exits.size():
			var marker:=map_camera.unproject_position(raid.exits[i])
			marks.draw_circle(marker,9,tint)
			marks.draw_string(ThemeDB.fallback_font,marker+Vector2(12,5),"EXIT %d"%(i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,16,tint)
	if survival.landing.is_finite():
		var center := map_camera.unproject_position(survival.landing)
		marks.draw_arc(center,13,0,TAU,32,Color.AQUAMARINE,3,true)
		marks.draw_circle(center,4,Color.AQUAMARINE)
	var tracked := survival.tracked(self,player) if mode=="survival" else null
	for actor in state_by_body:
		var f: Fighter = state_by_body[actor]
		if f.hp<=0: continue
		if mode=="survival" and actor!=player and actor!=tracked and f.faction!=local.faction: continue
		if mode!="survival" and actor!=tracked and f.faction != local.faction: continue
		var pos := map_camera.unproject_position(actor.global_position)
		if mode=="survival" and actor!=player and f.faction==local.faction:
			hud.badge(marks,pos,hud.portrait(catalog.roles[f.role_id]),16,survival.story.down.has(actor))
			continue
		var facing: Vector3 = -actor.global_basis.z
		var front := Vector2(facing.x,facing.z).normalized()
		var size := 8.0
		var color := Color("#60deff")
		if actor==tracked:
			color = Color("#ff674d") if f.faction!=local.faction else Color("#60deff")
			size = 13
			marks.draw_arc(pos,21,0,TAU,32,color,3,true)
		if actor == player:
			size = 18.0 + 4.0*sin(Time.get_ticks_msec()*0.006)
			color = Color("#ffdf56")
			marks.draw_arc(pos,size+6,0,TAU,32,color,2.0,true)
		for scale_factor in [1.35,1.0]:
			var points := PackedVector2Array()
			for angle in [0,2.42,-2.42]: points.append(pos+front.rotated(angle)*size*scale_factor)
			marks.draw_colored_polygon(points,Color.BLACK if scale_factor > 1.0 else color)
	if mode=="survival":
		var bounds := Rect2(Vector2.ZERO,marks.size)
		for item in drops:
			var p: Vector3=item.node.global_position
			if p.distance_squared_to(player.global_position)>40000: continue
			var spot := map_camera.unproject_position(p)
			if bounds.has_point(spot):
				marks.draw_circle(spot,8,Color.BLACK)
				marks.draw_circle(spot,6,Color("#ffbe18"))
		var labels: Array[Rect2]=[Rect2(map_camera.unproject_position(player.position)-Vector2(26,26),Vector2(52,52))]
		var font := preload("res://assets/ui/InterfaceFont.tres")
		for place in survival.landmarks():
			var pin := map_camera.unproject_position(place.position)
			if not bounds.has_point(pin): continue
			var caption: String=place.name
			var extent := Vector2(font.get_string_size(caption,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+12,26)
			var box := Rect2((pin+Vector2(10,-13)).clamp(Vector2.ZERO,marks.size-extent),extent)
			for shift in [0,28,-28,56,-56,84,-84]:
				box.position.y=clampf(pin.y-13+shift,0,marks.size.y-26)
				if not labels.any(func(other): return other.intersects(box)): break
			labels.append(box)
			marks.draw_line(pin,box.get_center(),Color.BLACK,2)
			marks.draw_circle(pin,4,Color.BLACK)
			marks.draw_rect(box,Color("#ffdf91") if caption=="立交入口" else Color.WHITE)
			marks.draw_rect(box,Color.BLACK,false,1)
			marks.draw_string(font,box.position+Vector2(6,19),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color.BLACK)

func _build_abstract_terrain(parent: Node3D) -> void:
	var district = survival.district
	var roads: Array = district.PLAN.data.roads if is_instance_valid(district) else []
	for row in roads:
		var line: Array=row[1]
		if line.size()<2: continue
		var strip:=MultiMeshInstance3D.new()
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		var tile:=BoxMesh.new()
		tile.size=Vector3.ONE
		var paint:=StandardMaterial3D.new()
		paint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.albedo_color=Color("#556d58") if row[0]==0 else Color("#80906e")
		tile.material=paint
		batch.mesh=tile
		batch.instance_count=line.size()-1
		for i in range(1,line.size()):
			var a:=Vector3(line[i-1][0],.2,line[i-1][2])
			var b:=Vector3(line[i][0],.2,line[i][2])
			if a.is_equal_approx(b): continue
			var axes:=Basis.looking_at(b-a)*Basis.from_scale(Vector3(5 if row[0]==0 else 8,.1,a.distance_to(b)+.4))
			batch.set_instance_transform(i-1,Transform3D(axes,(a+b)*.5))
		strip.multimesh=batch
		strip.layers=16
		parent.add_child(strip)
	var water:=MeshInstance3D.new()
	var plane:=PlaneMesh.new()
	plane.size=Vector2(1100,1100)
	water.mesh=plane
	var water_mat:=StandardMaterial3D.new()
	water_mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	water_mat.albedo_color=Color("#304a42")
	water.material_override=water_mat
	water.layers=16
	parent.add_child(water)
	var terrain:=MeshInstance3D.new()
	var land:=PlaneMesh.new()
	land.size=Vector2(1060,1060)
	terrain.mesh=land
	terrain.position.y=-.1
	var land_mat:=StandardMaterial3D.new()
	land_mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	land_mat.albedo_color=Color("#304d38")
	terrain.material_override=land_mat
	terrain.layers=16
	parent.add_child(terrain)
	if not is_instance_valid(district): return
	for p in district.landmarks.values():
		var building:=MeshInstance3D.new()
		var box:=BoxMesh.new()
		box.size=Vector3(22,.45,22)
		building.mesh=box
		building.position=Vector3(p.x,.15,p.z)
		building.layers=16
		var bm:=StandardMaterial3D.new()
		bm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		bm.albedo_color=Color("#77816a")
		building.material_override=bm
		parent.add_child(building)

func _fill_scoreboard() -> void:
	board_refresh = Time.get_ticks_msec()+350
	if mode=="survival":
		var ranked: Array=state_by_body.keys()
		ranked.sort_custom(func(a,b): return state_by_body[a].kills>state_by_body[b].kills)
		scoreboard_title.text="生存歼灭　击杀排名　存活 %d" % ranked.filter(func(body): return state_by_body[body].hp>0).size()
		for child in scoreboard_grid.get_children(): child.queue_free()
		scoreboard_grid.columns=1
		for i in mini(30,ranked.size()):
			var actor: CharacterBody3D=ranked[i]
			var f: Fighter=state_by_body[actor]
			var row:=Label.new()
			row.text="%02d　%s　击杀 %d　%s" % [i+1,catalog.roles[f.role_id].name,f.kills,"已撤离" if f.extracted else ("存活" if f.hp>0 else "阵亡")]
			row.modulate=Color("#ffe693") if actor==player else Color.WHITE
			scoreboard_grid.add_child(row)
		return
	scoreboard_grid.columns=2
	var alive := tally()
	if mode == "infection":
		scoreboard_title.text = "战绩　人类 %d　感染者 %d　·　第 %d 回合" % [int(alive.get("human",0)), int(alive.get("infected",0)), round_number]
	else:
		scoreboard_title.text = "战绩　CT 存活 %d　T 存活 %d　·　第 %d 回合" % [int(alive.get("CT",0)), int(alive.get("T",0)), round_number]
	for child in scoreboard_grid.get_children():
		scoreboard_grid.remove_child(child)
		child.queue_free()
	var teams := ["human","infected"] if mode == "infection" else ["CT","T"]
	for side in teams:
		var rows := state_by_body.keys().filter(func(b): return state_by_body[b].faction == side)
		rows.sort_custom(func(a,b): return state_by_body[a].kills > state_by_body[b].kills)
		var tint := Color("#88caff") if side == teams[0] else Color("#ff9482")
		var list := GridContainer.new()
		list.columns = 4
		list.add_theme_constant_override("v_separation",0)
		list.add_theme_constant_override("h_separation",16)
		scoreboard_grid.add_child(list)
		var font_size := clampi(int((get_viewport().get_visible_rect().size.y-120)/(rows.size()+1)/1.5),10,17)
		for b in [null]+rows:
			var values := [str(side)+"   /   "+str(score[side]),"击杀","阵亡","状态"]
			var color := tint
			if b:
				var f: Fighter = state_by_body[b]
				values = [("▶ " if b == player else "")+str(catalog.roles[f.role_id].name),str(f.kills),str(f.deaths),"存活" if f.hp > 0 else "阵亡"]
				if b == player: color = Color("#ffe693")
				elif f.hp <= 0: color = tint.darkened(.4)
			for i in 4:
				var cell := Label.new()
				if i == 0: cell.custom_minimum_size.x = 190
				cell.add_theme_font_size_override("font_size",font_size)
				cell.modulate = color
				cell.text = values[i]
				list.add_child(cell)

func _unhandled_input(event: InputEvent) -> void:
	if mode=="survival" and phase=="active" and survival.story.down.has(player) and not menu.visible and event is InputEventKey and not event.echo:
		if event.pressed and event.keycode==KEY_Z:
			if survival.events.current!="通信故障": survival.story.network.request_help(self,KEY_9)
			return
		if event.pressed and event.keycode not in [KEY_V,KEY_TAB,KEY_H,KEY_ESCAPE,KEY_SPACE]: return
		if event.keycode==KEY_H:
			_overlay_input(event)
			return
		if event.pressed and event.keycode==KEY_TAB:
			_toggle_bag()
			return
		if event.pressed and event.keycode==KEY_V:
			if bag_panel.visible: _toggle_bag()
			if not live_watch: _join_watch()
			else:
				var click:=InputEventMouseButton.new()
				click.pressed=true
				click.button_index=MOUSE_BUTTON_LEFT
				_watch_input(click)
			return
	if phase in ["lobby","results","loading","killcam","succession"]:
		return
	if mode=="survival" and phase=="active" and not menu.visible and not live_watch and not map_open and not bag_panel.visible and event is InputEventKey and event.pressed and not event.echo:
		if survival.story.input(self,event.keycode): return
		if event.keycode==KEY_COMMA:
			_quick_ammo()
			return
		if event.keycode==KEY_L and survival.events.transport.board(self): return
		if event.keycode==KEY_O and survival.events.stored>0 and survival.raid.near(player,survival.raid.nearest(self,player)):
			local.cash+=survival.events.stored
			survival.events.stored=0
			say("已取回全部暂存现金")
			return
		if survival.events.bank.interact(self,event.keycode): return
		if event.keycode==KEY_T:
			survival.events.jobs.accept(self)
			return
		if event.keycode==KEY_F and survival.events.lift.request(self): return
		if event.keycode==KEY_F and survival.events.transport.rescue(self,player): return
		if event.keycode==KEY_F and survival.events.jobs.interact(self): return
		if event.keycode==KEY_F and survival.events.unlock(self): return
		if event.keycode in [KEY_F,KEY_I,KEY_O,KEY_K,KEY_6,KEY_7,KEY_8,KEY_9] and survival.events.interact(self,player,event.keycode): return
	if mode=="survival" and phase=="active" and survival.allies.pending and event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_Y,KEY_U]:
		survival.allies.answer(self,survival.allies.pending,event.keycode==KEY_Y)
		return
	if not bag_panel.visible and not live_watch and mode=="survival" and is_instance_valid(survival.district) and local.hp>0 and phase=="active" and not menu.visible and not map_open:
		var city = survival.district.city
		if event is InputEventKey and event.pressed and not event.echo and city.interact(player,event.keycode): return
		if city.riding or city.selecting: return
	if not menu.visible and local.hp>0 and phase=="active" and event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_N:
		if live_watch: _leave_watch()
		else: _join_watch()
		return
	if live_watch:
		if event is InputEventKey and event.pressed and event.keycode==KEY_ESCAPE: _leave_watch()
		else: _watch_input(event)
		return
	if event is InputEventKey and event.keycode==KEY_C and event.pressed and not event.echo and mode=="survival" and not menu.visible and phase=="active":
		if survival.scan(self,player):
			say(survival.scan_label(self))
		else: say(survival.scan_label(self))
		return
	if bag_panel.visible:
		if event is InputEventKey and event.pressed and event.keycode in [KEY_ESCAPE,KEY_TAB,KEY_B,KEY_F]:
			_toggle_bag()
			if event.keycode==KEY_B: menu.shop(local,_can_buy(player),"")
		return
	if _overlay_input(event):
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_TAB and mode == "survival" and local.hp > 0:
			_toggle_bag()
			return
		if event.keycode == KEY_F and mode == "survival" and local.hp > 0 and not menu.visible:
			if _open_crate(): return
			if is_instance_valid(survival.district) and survival.district.use_door(camera): return
			if is_instance_valid(foundry_architecture) and foundry_architecture.use_door(camera): return
			if map_id == "winter" and get_node("OriginalMap").district.use_door(camera): return
			survival.cycle_light()
			say(["手电筒关闭","手电筒 · 近光","手电筒 · 远光"][survival.light_mode])
			return
		if event.keycode == KEY_P and local != null and phase in ["active", "freeze"]:
			ai_paused = not ai_paused
			for actor in state_by_body:
				if actor != player and state_by_body[actor].hp > 0: actor.freeze_pose(ai_paused)
			say("AI 已暂停" if ai_paused else "AI 已恢复")
			return
		if event.keycode == KEY_ESCAPE:
			if menu.visible: menu.close()
			else: menu.pause_menu()
			return
		if event.keycode == KEY_B and local.hp > 0 and (mode=="survival" or not third_person_mode) and phase in ["active","freeze"]:
			if menu.visible and menu.screen == "shop": menu.close()
			elif not menu.visible: menu.shop(local,_can_buy(player),"")
			return
	if menu.visible:
		return
	if local.hp <= 0:
		_watch_input(event)
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_V:
		_set_camera_mode(not third_person_mode)
		if third_person_mode:
			_position_inspection_camera()
			local.burst_left = 0
		return
	if third_person_mode:
		if event is InputEventMouseMotion:
			third_person_camera.global_rotation = _look_angles(third_person_camera.global_rotation, event.relative)
		return
	if event is InputEventMouseMotion:
		super._unhandled_input(_optic_motion(event))
	if event is InputEventKey and event.pressed and not event.echo:
		var slots := {KEY_1:"primary", KEY_2:"secondary", KEY_3:"melee", KEY_4:"grenade", KEY_5:"objective"}
		if mode=="survival": slots={KEY_1:"primary",KEY_2:"primary2",KEY_3:"secondary",KEY_4:"melee",KEY_5:"grenade"}
		if slots.has(event.keycode) and local.slots.get(slots[event.keycode],"") not in ["",local.active]:
			local.equip(local.slots[slots[event.keycode]])
			_refresh_weapon()
		elif event.keycode == KEY_G and phase in ["active","freeze"] and not local.infected:
			if mode == "objective" and carrier == player and weapon == "c4":
				_drop_device(player)
			elif _pickup(player,false,true):
				last_drop = null
			elif weapon != "knife" and local.definition().droppable:
				_drop_item(player,weapon)
				last_drop = drops.back().node
				_refresh_weapon()
		elif event.keycode in [KEY_F,KEY_G] and bio.enabled() and local.infected:
			bio.use_skill(player)
		elif event.keycode == KEY_E:
			if not is_instance_valid(foundry_architecture) or not foundry_architecture.use_door(camera): _pickup(player)
		elif event.keycode == KEY_J and local.night_vision and not local.infected:
			night_enabled = not night_enabled
	if event is InputEventMouseButton and event.pressed and phase == "active":
		if event.button_index == MOUSE_BUTTON_RIGHT:
			_secondary()
		elif event.button_index == MOUSE_BUTTON_MIDDLE and local.definition().special in ["launcher","dual_mode"] and not local.reloading and not local.switching:
			if local.active=="m4a1_m203" and local.alternate: local.gas_selected = not local.gas_selected
			else: _cycle_optic()

func _look_angles(angles: Vector3, motion: Vector2) -> Vector3:
	return Vector3(clampf(angles.x - motion.y * .0025, -1.55, 1.55), angles.y - motion.x * .0025, 0)

func _fly(delta: float) -> void:
	var move := Input.get_vector("move_left","move_right","move_forward","move_back")
	var direction := third_person_camera.global_basis * Vector3(move.x,0,move.y)
	direction.y += Input.get_axis("duck","jump")
	third_person_camera.global_position += direction.limit_length() * delta * (1.4 if Input.is_action_pressed("walk") else 6.0)

func _optic_levels() -> Array:
	var item := local.definition()
	if item.special == "launcher":
		if local.alternate: return []
		if int(item.launcher.get("zoom",0)) and item.zoom.is_empty(): return [55]
	if local.alternate and local.active == "xm8": return [40]
	return item.zoom

func _optic_motion(event: InputEventMouseMotion) -> InputEventMouseMotion:
	if local.zoom_level <= 0: return event
	var scaled := event.duplicate() as InputEventMouseMotion
	scaled.relative *= 1.2 * camera.fov / 90.0
	return scaled

func _cycle_optic() -> void:
	var levels := _optic_levels()
	if levels.is_empty(): return
	local.zoom_level = (local.zoom_level+1)%(levels.size()+1)
	camera.fov = 90.0 if local.zoom_level == 0 else float(levels[local.zoom_level-1])

func _secondary() -> void:
	var def := local.definition()
	if local.shield and not local.infected and def.slot == "secondary":
		local.shield_up = not local.shield_up
		if _paired_shield(): _play_viewmodel_animation("shield_up" if local.shield_up else "shield_down")
		return
	if local.reloading or local.action_time > 0.001: return
	if def.special == "spin":
		local.spun_up = not local.spun_up
		if local.spun_up:
			var clip := str(_clips().get("spin",""))
			_play_viewmodel_animation(clip)
			local.action_time = float(def.animation_times.get(clip,0.45))
		return
	if def.special in ["dual_mode","launcher"] and local.active != "m79":
		var change := str(_clips().get("change",""))
		_play_viewmodel_animation(change)
		local.switching = true
		local.action_time = float(def.get("launcher",{}).get("time_c",def.animation_times.get(change,1)))
		return
	if not _optic_levels().is_empty():
		_cycle_optic()
	elif def.special == "burst":
		local.burst = not local.burst
		say("三连发" if local.burst else "标准射击")
	elif def.special == "silencer":
		local.suppressed = not local.suppressed
		say("已安装消音器" if local.suppressed else "已卸下消音器")
		var anim := str(_clips().get("secondary" if local.suppressed else "unsilence",""))
		if viewmodel_animation and viewmodel_animation.has_animation(anim):
			_play_viewmodel_animation(anim)
			local.action_time = viewmodel_animation.get_animation(anim).length
	elif def.slot == "melee" or weapon == "ak47knife":
		_shoot(player, -camera.global_basis.z, true)

func _physics_process(delta: float) -> void:
	if phase=="killcam":
		replay_time-=delta
		_spectate(delta)
		if replay_time<=0:
			phase="results"
			_show_survival_results()
		return
	if phase in ["lobby","results","loading","succession"] or local == null:
		return
	if is_instance_valid(survival.district): survival.district.running = phase == "active" and not ai_paused and not menu.visible
	if menu.visible and menu.screen == "pause":
		return
	var in_lift := false
	if phase=="active" and is_instance_valid(survival.district):
		var city = survival.district.city
		city.tick(self,delta)
		if phase in ["killcam","succession"]: return
		in_lift = city.riding or city.selecting
	if mode=="survival" and survival.events.transport.riding: in_lift=true
	if phase=="succession": return
	body_action_time = maxf(0,body_action_time-delta)
	var alternate_before := local.alternate
	var shell_count: int = local.clips[local.active]
	for f: Fighter in state_by_body.values():
		if f == local or not ai_paused: f.tick(delta)
	if phase == "active":
		for body in state_by_body:
			var fighter: Fighter = state_by_body[body]
			if fighter.burn_time <= 0 or fighter.hp <= 0: continue
			fighter.burn_time -= delta
			fighter.burn_tick -= delta
			if fighter.burn_tick <= 0 and state_by_body.has(fighter.burn_source):
				fighter.burn_tick += 0.2
				_damage(fighter.burn_source,body,int(catalog.weapons.grenade_fire.tick_damage),false)
	if alternate_before != local.alternate: _refresh_weapon()
	if local.definition().special == "shell_reload" and shell_count < local.clips[local.active]:
		_play_viewmodel_animation(_clips().get("reload" if local.reloading else "reload_end","reload"))
	_tick_effects(delta)
	hud.tick_damage(delta)
	damage_overlay.visible = hud.damage_time > 0 and not third_person_mode
	if damage_overlay.visible:
		damage_overlay.color.a = minf(0.87,hud.damage_time*2.1)
		damage_overlay.material.set_shader_parameter("direction",hud.damage_direction)
	if mode=="survival" and survival.story.down.has(player):
		if live_watch: _spectate(delta)
		var crawl:=Vector2.ZERO if live_watch or bag_panel.visible or menu.visible else Input.get_vector("move_left","move_right","move_forward","move_back")
		player.velocity=player.global_basis*Vector3(crawl.x*.85,0,crawl.y*.85)+Vector3.UP*(player.velocity.y-GRAVITY*delta)
		player.move_and_slide()
	elif live_watch and local.hp>0:
		player.velocity = Vector3(0,player.velocity.y-GRAVITY*delta,0)
		player.move_and_slide()
		_spectate(delta)
	elif local.hp > 0:
		if is_instance_valid(watched_bot) or death_time > 0:
			_clear_death_view()
			_set_camera_mode(false)
			_refresh_weapon()
		if phase in ["active","freeze"] and not bag_panel.visible and not menu.visible and not third_person_mode and not drops.is_empty():
			_pickup(player,true)
		if phase in ["active","finished"] and not menu.visible and not third_person_mode and not map_open and not bag_panel.visible and not in_lift:
			_update_movement(delta)
			if metrics: metrics.moved()
			_update_view_bob(delta)
		if phase == "active" and not menu.visible and not third_person_mode and not map_open and not bag_panel.visible and not in_lift:
			var semi: bool = not bool(local.definition().automatic) and local.definition().slot != "melee"
			var pressed := Input.is_action_just_pressed("fire")
			if stage.to_int() >= 12:
				_check_empty_reload(pressed)
			if pressed and local.burst and not local.reloading and local.action_time <= 0.001 and local.burst_left == 0:
				local.burst_left = mini(3, int(local.clips.get(local.active, 0)))
			var trigger := Input.is_action_just_pressed("fire") if semi or local.burst else Input.is_action_pressed("fire")
			if weapon == "m4a1":
				trigger = local.m4_trigger(Input.is_action_pressed("fire"))
			if trigger or local.burst_left > 0:
				if _shoot(player,-camera.global_basis.z): local.burst_left = maxi(0,local.burst_left-1)
			if Input.is_action_pressed("reload"):
				_reload_active_weapon()
		elif phase != "finished" and not in_lift:
			player.velocity = Vector3(0,player.velocity.y-GRAVITY*delta,0)
			player.move_and_slide()
			_update_role_animation(false)
		weapon_camera.global_transform = camera.global_transform
		if third_person_mode and not menu.visible: _fly(delta)
	else:
		_spectate(delta)
	flash_time = maxf(0, flash_time-delta)
	if is_instance_valid(muzzle_flash): muzzle_flash.visible = flash_time > 0
	notice_time = maxf(0,notice_time-delta)
	if phase == "finished":
		elapsed += delta
		_tick_bots(delta)
		if stage.to_int() >= 6: _tick_footsteps(delta)
		if elapsed >= 4:
			if mode == "survival":
				phase = "results"
				_show_survival_results()
			elif stage.to_int() >= 7 and round_number >= menu.round_limit:
				phase = "results"
				var sides := ["human","infected"] if mode == "infection" else ["CT","T"]
				var names := ["人类","感染者"] if mode == "infection" else ["CT","T"]
				menu.results(names, int(score[sides[0]]), int(score[sides[1]]))
			else:
				start_round()
	elif phase == "freeze":
		for body in state_by_body:
			if body != player and not ai_paused:
				_bot_buy(body)
				body.velocity = Vector3(0,body.velocity.y-GRAVITY*delta,0)
				body.move_and_slide()
		elapsed += delta
		if elapsed >= 0:
			phase = "active"
			elapsed = 0
			if mode=="survival": survival.tick(self)
	else:
		elapsed += delta
		time_left = maxf(0,time_left-delta)
		if mode=="survival":
			for actor in state_by_body:
				if actor!=player and state_by_body[actor].hp>0:
					actor.visible = not map_open and (elapsed>4 or actor.position.distance_squared_to(player.position)<144)
		_tick_bots(delta)
		if stage.to_int() >= 6: _tick_footsteps(delta)
		if phase == "active":
			_tick_rules(delta)
	_sync_ammo()
	_update_hud()

func _check_empty_reload(pressed: bool) -> void:
	var item := local.definition()
	if pressed and item.slot in ["primary", "secondary"] and int(item.clip) > 0 \
			and local.clips[local.active] == 0 and local.spare() > 0 \
			and not local.reloading and not local.switching and not local.shield_up \
			and interacting != player and not (item.special == "launcher" and local.alternate):
		queued_empty_reload = local.active
	if queued_empty_reload == "":
		return
	if local.active != queued_empty_reload or local.clips[local.active] > 0 or local.spare() <= 0:
		queued_empty_reload = ""
	elif _reload_active_weapon():
		queued_empty_reload = ""

func _reload_active_weapon() -> bool:
	if local.shield_up or interacting == player or not local.start_reload():
		return false
	camera.fov = 90
	local.burst_left = 0
	_body_action("reload")
	var clip := "silenced_reload" if local.suppressed else ("reload_start" if local.definition().special == "shell_reload" else "reload")
	_play_viewmodel_animation(_clips().get(clip, "reload"))
	return true

func _flash_sprite(parent: Node3D, point: Vector3, layer: int, style: int, scale_per_pixel: float) -> Sprite3D:
	var sprite := Sprite3D.new()
	sprite.top_level = true
	sprite.layers = layer
	sprite.texture = load("res://assets/effects/studio_flash%d.png" % clampi(style,1,4))
	sprite.hframes = 3 if style == 3 else 1
	sprite.frame = randi_range(0, sprite.hframes - 1)
	sprite.pixel_size = scale_per_pixel
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.double_sided = true
	sprite.no_depth_test = false
	sprite.shaded = false
	sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(sprite)
	sprite.global_position = point
	var timer := sprite.create_tween()
	timer.tween_interval(0.01)
	timer.tween_callback(func():
		# A sub-frame lifetime can expire before the weapon viewport draws.
		if stage.to_int() >= 13 and layer == 4 and DisplayServer.get_name() != "headless":
			await RenderingServer.frame_post_draw
		if is_instance_valid(sprite):
			sprite.queue_free()
	)
	return sprite

func _clear_view_flash() -> void:
	for attachment in view_flash_attachments:
		if is_instance_valid(attachment):
			attachment.hide()
			attachment.queue_free()
	view_flash_attachments.clear()

func _play_viewmodel_animation(animation_name: String) -> void:
	_clear_view_flash()
	super._play_viewmodel_animation(animation_name)

func _view_flash(animation_name: String, max_events := -1) -> void:
	if not is_instance_valid(viewmodel) or not weapon_overlay.is_visible_in_tree():
		return
	var data: Dictionary = muzzle_models.get(_studio_model_path(), {})
	if data.is_empty(): return
	var events: Array = data.events.get(animation_name, [])
	if events.is_empty(): return
	var skeletons := viewmodel.find_children("*","Skeleton3D",true,false)
	if skeletons.is_empty(): return
	var skeleton := skeletons[0] as Skeleton3D
	for event: Array in (events.slice(0, max_events) if max_events >= 0 else events):
		var point: Array = data.attachments[int(event[0])]
		var bone := skeleton.find_bone(point[0])
		if bone < 0: continue
		var attachment := BoneAttachment3D.new()
		skeleton.add_child(attachment)
		attachment.bone_idx = bone
		view_flash_attachments.append(attachment)
		attachment.tree_exited.connect(func(): view_flash_attachments.erase(attachment), CONNECT_ONE_SHOT)
		var option := int(event[1])
		var delay := float(event[3]) if event.size()>3 else 0.0
		var sequence := attachment.create_tween()
		sequence.tween_interval(delay)
		sequence.tween_callback(func():
			if attachment.is_queued_for_deletion():
				return
			if not attachment.is_visible_in_tree() or not weapon_overlay.is_visible_in_tree():
				attachment.queue_free()
				return
			var style := 1 + (option % 10) % 3
			var scale_factor := floorf(option / 10.0) * 0.1
			var flash := _flash_sprite(attachment,Vector3.ZERO,4,style,GOLD_SRC_UNIT * (0.5 if scale_factor == 0.0 else scale_factor))
			flash.top_level=false
			flash.position=Vector3(point[1],point[2],point[3])
			flash.rotation_degrees.z = randi_range(0, 20 if style == 1 else 359)
			flash.tree_exited.connect(func():
				if attachment.is_inside_tree() and not attachment.is_queued_for_deletion():
					attachment.queue_free()
			, CONNECT_ONE_SHOT)
		)

func _firearm_spread(body: CharacterBody3D, fighter: Fighter, item: Dictionary, pellets: int, zoom: int) -> float:
	var speed := Vector2(body.velocity.x, body.velocity.z).length()
	var moving := clampf(speed / WALK_SPEED, 0.0, 1.0)
	if pellets > 1:
		return 0.042 + moving * 0.016
	var standing := 0.008 if item.slot == "secondary" else 0.005
	if item.special == "scope":
		standing = 0.001 if zoom > 0 else 0.025
	var spread := standing + moving * 0.021 + fighter.shot_pressure * 0.003
	if body != player and not body.profile.is_empty():
		spread *= lerpf(1.40, 0.75, clampf(float(body.profile.get("skill", 50)) / 100.0, 0.0, 1.0))
	if not body.is_on_floor():
		spread += 0.032
	elif body == player and ducked:
		spread *= 0.72
	return spread

func _spread_direction(forward: Vector3, spread: float) -> Vector3:
	if is_zero_approx(spread):
		return forward
	var right := forward.cross(Vector3.UP).normalized()
	if right.is_zero_approx():
		right = Vector3.RIGHT
	var up := right.cross(forward)
	var disc := Vector2.from_angle(shot_rng.randf() * TAU) * sqrt(shot_rng.randf()) * spread
	return (forward + right * disc.x + up * disc.y).normalized()

# 原版按模型骨骼命中盒判定部位，爆头必须真正穿过头部。
const HIT_BONES := {
	"head": [["Bip01 Head", 0.12]],
	"chest": [["Bip01 Spine1", 0.24], ["Bip01 L UpperArm",.16], ["Bip01 R UpperArm",.16], ["Bip01 L Forearm", 0.16], ["Bip01 R Forearm", 0.16]],
	"stomach": [["Bip01 Spine", 0.24], ["Bip01 Pelvis", 0.24]],
	"legs": [["Bip01 L Thigh", 0.17], ["Bip01 R Thigh", 0.17], ["Bip01 L Calf", 0.15], ["Bip01 R Calf", 0.15], ["Bip01 L Foot", 0.14], ["Bip01 R Foot", 0.14]],
}

func _bone_hit_group(victim: CharacterBody3D, from: Vector3, to: Vector3) -> String:
	victim.set_meta("hit_bone","")
	var model: Node3D = role_character if victim == player else (victim.get("model") as Node3D)
	if not is_instance_valid(model):
		return ""
	var skeleton := model.find_child("Skeleton3D", true, false) as Skeleton3D
	if skeleton == null:
		return ""
	var best := INF
	var group := ""
	# Follow the animated limb segments between joints, including hands and feet.
	if mode in ["objective","survival"]:
		var first := INF
		for side in ["L","R"]:
			for chain in [["UpperArm","Forearm","Hand"],["Thigh","Calf","Foot"]]:
				for i in 2:
					var name_a := "Bip01 %s %s" % [side,chain[i]]
					var a := skeleton.find_bone(name_a)
					var b := skeleton.find_bone("Bip01 %s %s" % [side,chain[i+1]])
					if a<0 or b<0: continue
					var start := skeleton.global_transform*skeleton.get_bone_global_pose(a).origin
					var end := skeleton.global_transform*skeleton.get_bone_global_pose(b).origin
					var pair := Geometry3D.get_closest_points_between_segments(from,to,start,end)
					var radius := .085 if chain[0]=="UpperArm" else .11
					var depth := pair[0].distance_squared_to(from)
					if pair[0].distance_squared_to(pair[1])<=radius*radius and depth<first:
						first=depth
						group="chest" if chain[0]=="UpperArm" else "legs"
						victim.set_meta("hit_bone",name_a)
		if group!="": return group
	for key: String in HIT_BONES:
		for entry: Array in HIT_BONES[key]:
			var index := skeleton.find_bone(str(entry[0]))
			if index < 0:
				continue
			var center := skeleton.global_transform * skeleton.get_bone_global_pose(index).origin
			var contact := Geometry3D.get_closest_point_to_segment(center, from, to)
			var miss := contact.distance_to(center)
			if miss <= float(entry[1]) and miss < best:
				best = miss
				group = key
				victim.set_meta("hit_bone",entry[0])
	return group

func _height_hit_group(victim: CharacterBody3D, point: Vector3) -> String:
	var height := 1.8
	if victim == player:
		height = (36.0 if ducked else 72.0) * GOLD_SRC_UNIT
	var relative_height := (point.y - victim.global_position.y) / height
	if relative_height >= 0.58: return "chest"
	if relative_height >= 0.43: return "stomach"
	return "legs"

func _firearm_clip(fighter: Fighter, clips: Dictionary, use_burst: bool) -> String:
	var clip := str(clips.get("shoot", ""))
	var empty: bool = fighter.clips[fighter.active] == 0
	if use_burst:
		return str(clips.get("burst_shoot", clip))
	if fighter.suppressed:
		if stage.to_int() >= 13 and fighter.active == "usp" and empty and clips.has("silenced_shoot"):
			return "shootlast"
		return str(clips.get("silenced_shoot", clip))
	if empty and (fighter.active == "glock18" or (stage.to_int() >= 13 and fighter.active == "usp")):
		return str(clips.get("shoot_empty", clip))
	if (fighter.definition().base == "elite" or fighter.active == "dmp7a1") and int(fighter.clips[fighter.active]) % 2 == 1:
		return str(clips.get("shoot_alt", clip))
	return clip

func _shoot(body: CharacterBody3D, direction: Vector3, secondary := false) -> bool:
	var f: Fighter = state_by_body[body]
	if f.shield_up or f.active == "c4" or interacting == body: return false
	if f.definition().special == "spin" and not f.spun_up:
		if f.action_time <= 0.001:
			f.spun_up = true
			var spin := str(f.definition().animations.get("spin",""))
			f.action_time = float(f.definition().animation_times.get(spin,0.45))
			if body == player: _play_viewmodel_animation(spin)
		return false
	var glock_burst := f.active == "glock18" and f.burst and f.burst_left > 0
	var burst_start := glock_burst and not f.burst_followup
	if not f.attack(secondary):
		return false
	var w := f.definition()
	if glock_burst:
		f.action_time = 0.01 if f.burst_left > 1 else float(w.interval)
		f.burst_followup = f.burst_left > 1
	if body != player: body.action("shoot")
	var melee: bool = w.slot == "melee" or secondary or f.infected
	var firearm: bool = not melee and w.slot in ["primary", "secondary"]
	var scoped := f.zoom_level
	var origin: Vector3 = camera.global_position if body == player else body.position+Vector3.UP*1.35
	var launching: bool = w.special == "launcher" and (f.alternate or f.active == "m79")
	if body == player:
		_body_action("shoot")
		var anim: String = _clips().get("secondary" if secondary else "shoot", "")
		if firearm:
			anim = _firearm_clip(f, _clips(), glock_burst)
		if f.active == "knife" and not f.infected:
			anim = "stab" if secondary else "midslash%d" % (slash_index+1)
			slash_index = 1-slash_index
		if launching: anim = str(_clips().get("launcher",anim))
		if not glock_burst or burst_start:
			_play_viewmodel_animation(anim)
		if not melee:
			var kick := 0.65
			if stage.to_int() >= 13 and firearm:
				kick += f.shot_pressure * 0.09
			recoil_angle = minf(recoil_angle+kick*float(w.get("nst",{}).get("recoil",1.0)),8)
			if w.slot in ["primary","secondary"] and (not glock_burst or burst_start):
				_view_flash(anim, f.burst_left if glock_burst else -1)
			if f.zoom_level and f.active in ["awp","scout","m24"]:
				f.zoom_level = 0
				camera.fov = 90
	if firearm and not f.suppressed and (body != player or third_person_mode) and (mode!="survival" or body==player or live_watch or camera.is_position_in_frustum(origin)):
		var flash := _flash_sprite(body,origin + direction * 0.68,1,3,0.0038)
		var grip = held if body == player else body.held
		if is_instance_valid(grip): grip.attach_flash(flash,direction)
	var snd: Variant = w.sounds.get("secondary" if secondary else ("silenced_shoot" if f.suppressed else "shoot"),w.sounds.get("shoot",""))
	if f.infected:
		snd = catalog.infected.get("sounds",{}).get("shoot",snd)
	if w.slot in ["primary", "secondary", "melee"]:
		var hearing_range := 2000.0
		if w.base == "awp":
			hearing_range = 99999.0
		elif w.slot == "melee" or w.base == "tmp" or f.suppressed:
			hearing_range = 1000.0
		_emit_bot_noise(body, hearing_range, 2)
	if launching:
		_play_sound(body,w.sounds.launch)
		_projectile(body,origin,direction,w)
		return true
	if w.slot != "grenade": _play_sound(body,snd)
	if w.slot == "grenade":
		_throw_grenade(body,direction)
		return true
	var pellets := int(w.pellets)
	var spread := 0.0
	if stage.to_int() >= 13 and firearm:
		# Scoped precision is sampled before the first-person auto-unscope.
		spread = _firearm_spread(body, f, w, pellets, scoped)
		f.shot_pressure = minf(5.0, f.shot_pressure + 1.0)
	elif pellets > 1 or (body != player and not melee):
		spread = 0.042 if pellets > 1 else 0.016
	for i in pellets:
		var aim := _spread_direction(direction.normalized(), spread)
		var reach := (float(w.nst.k_radius)*GOLD_SRC_UNIT if secondary and w.special == "bayonet" else 1.85) if melee else maxf(camera.far,2400.0)
		var q := PhysicsRayQueryParameters3D.create(origin,origin+aim*reach)
		q.exclude = [body.get_rid()]
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		if firearm:
			_trace_corpses(origin,hit.get("position",q.to),aim)
		if hit.is_empty():
			continue
		if (hit.collider.has_meta("resident") or hit.collider.has_meta("patrol")) and is_instance_valid(survival.district):
			survival.district.city.hurt(self,hit.collider,int(w.damage),body)
			continue
		if mode=="survival" and survival.horde.living.has(hit.collider):
			survival.horde.hurt(self,hit.collider,body,roundi(w.damage*(1.8 if secondary and melee else 1.0)),aim,w if firearm else {},hit.position)
			continue
		if state_by_body.has(hit.collider):
			var victim: Fighter = state_by_body[hit.collider]
			if (f.faction != victim.faction or friendly_fire or (mode=="survival" and survival.allies.leaders.get(hit.collider)==body)) and victim.hp > 0:
				if f.infected and victim.infected:
					_damage(body,hit.collider,int(w.damage),false,hit.position,aim)
				elif f.infected:
					if bio.enabled() and (f.custom_id == "nemesis" or victim.custom_id == "survivor"):
						_damage(body,hit.collider,250 if f.custom_id == "nemesis" else int(w.damage),false,hit.position,aim)
					else:
						_infect(hit.collider,false,body)
						if f.custom_id != "": f.hp += 300 if f.custom_id == "leech" else 100
				else:
					var bone_group := _bone_hit_group(hit.collider, origin, hit.position + aim * 0.35) if firearm else ""
					var hit_group := ""
					if stage.to_int() >= 13 and firearm and mode != "infection":
						hit_group = bone_group if bone_group != "" else _height_hit_group(hit.collider, hit.position)
					var headshot: bool = hit_group == "head" if hit_group != "" else (bone_group == "head" if firearm else hit.position.y - hit.collider.position.y >= 1.46)
					var multiplier: float = {"head":4.0,"chest":1.0,"stomach":1.25,"legs":0.75}.get(hit_group, 3.0 if headshot and not melee else 1.0)
					var base_damage := float(w.nst.k_damage) if secondary and w.special == "bayonet" else float(w.damage) * (1.8 if secondary and melee else 1.0)
					var blocked: bool = not melee and state_by_body[hit.collider].shield_up and direction.dot(-hit.collider.global_basis.z) < -0.35
					if not blocked:
						if bio.enabled() and victim.infected and not melee: bio.knockback(hit.collider,aim,w)
						_damage(body,hit.collider,maxi(1,roundi(base_damage * multiplier)),headshot,hit.position,aim,hit_group)
					if melee: _play_sound(body,w.sounds.get("stab" if secondary and w.slot == "melee" else "hit",""))
		else:
			if hit.collider.has_method("damage"): hit.collider.damage(w.damage)
			if melee and not f.infected: _play_sound(body,w.sounds.get("wall",""))
			if body == player: _place_impact(hit)
	return true

func _projectile(body: CharacterBody3D, origin: Vector3, direction: Vector3, item: Dictionary) -> void:
	var aim := direction.normalized()
	var ray := PhysicsRayQueryParameters3D.create(origin,origin+aim*85)
	ray.exclude = [body.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	var end: Vector3 = ray.to if hit.is_empty() else hit.position-aim*0.08
	var model := _world_item(item.get("projectile",catalog.weapons.hegrenade.world),origin)
	var duration := maxf(0.05,origin.distance_to(end)/35.0)
	effects.append({"node":model,"kind":"flight","time":duration+0.15})
	var gas: bool = item.id=="m4a1_m203" and state_by_body[body].gas_selected
	var epoch := round_number
	var tween := model.create_tween()
	tween.tween_property(model,"position",end,duration)
	tween.tween_callback(func():
		if phase == "active" and round_number == epoch and state_by_body.has(body):
			_world_sound(end,item.sounds.explode)
			_effect_light(end,Color.ORANGE,5,0.15)
			if gas:
				_smoke(end)
				var cloud := effects.back() as Dictionary
				cloud.merge({"gas_owner":body,"pulse":0.0,"time":5.0},true)
			else:
				_blast(body,state_by_body[body],end,float(item.launcher.radius)*GOLD_SRC_UNIT,float(item.launcher.nade_dmg))
		model.queue_free())

func _emit_bot_noise(source: CharacterBody3D, range_units: float, priority: int) -> void:
	if mode != "objective" or bot_assignments.is_empty():
		return
	var source_team: String = state_by_body[source].team
	var area := -1
	for listener: CharacterBody3D in bot_assignments:
		var fighter: Fighter = state_by_body[listener]
		if fighter.hp <= 0 or fighter.team == source_team:
			continue
		if listener.position.distance_to(source.position) >= range_units * GOLD_SRC_UNIT:
			continue
		if area == -1:
			area = routes.area_at(source.position)
			if area == -1:
				return
		listener.hear(source.position, area, priority)


func _tick_footsteps(delta: float) -> void:
	for body: CharacterBody3D in state_by_body:
		var f: Fighter = state_by_body[body]
		if f.hp <= 0 or f.infected or (ai_paused and body != player):
			continue
		if mode=="survival" and body!=player and body.position.distance_squared_to(camera.global_position)>2500: continue
		var cooldown := maxf(0.0, float(body.get_meta("step_cooldown", 0.0)) - delta)
		body.set_meta("step_cooldown", cooldown)
		if cooldown > 0.00001:
			continue
		if body.get_real_velocity().length() <= 150.0 * GOLD_SRC_UNIT:
			body.set_meta("step_cooldown", 0.4)
			continue
		if not body.is_on_floor():
			continue
		_emit_bot_noise(body, 1100.0, 0)
		var index := int(body.get_meta("step_index", 0))
		var group := _floor_group(body)
		var variant := 1 + (index % 2) * 2 + randi_range(0, 1)
		var directory := "res://assets/sounds/" if group == "step" else "res://assets/sounds/footsteps/"
		var volume := 0.55 if group == "dirt" else (0.7 if group == "duct" else 0.5)
		_world_sound(body.position + Vector3.UP * 0.18, directory + "pl_%s%d.wav" % [group, variant], linear_to_db(volume))
		body.set_meta("step_index", index + 1)
		body.set_meta("step_cooldown", 0.4 if body == player and ducked else 0.3)

func _sound_stream(path: String) -> AudioStream:
	if mode!="survival": return load(path) as AudioStream
	if not survival.resident.has(path): survival.resident[path]=load(path)
	return survival.resident[path] as AudioStream

func _world_sound(point: Vector3, path: String, gain_db := 0.0) -> void:
	if path == "": return
	var sound := AudioStreamPlayer3D.new()
	sound.add_to_group("match_one_shots")
	add_child(sound)
	sound.position = point
	sound.volume_db = gain_db
	sound.stream = _sound_stream(path)
	sound.finished.connect(sound.queue_free)
	sound.play()

func _play_sound(body: CharacterBody3D, path: Variant) -> void:
	if path is Array:
		if path.is_empty(): return
		path = path[rng.randi_range(0,path.size()-1)]
	if mode=="survival" and body!=player and body.position.distance_squared_to(camera.global_position)>90000: return
	if not path is String or path == "" or (not survival.resident.has(path) and not ResourceLoader.exists(path)):
		return
	var stream := _sound_stream(path)
	if body == player:
		weapon_audio.stream = stream
		weapon_audio.play()
	else:
		var sound := AudioStreamPlayer3D.new()
		sound.add_to_group("match_one_shots")
		body.add_child(sound)
		sound.stream = stream
		sound.finished.connect(sound.queue_free)
		sound.play()

func _throw_grenade(body: CharacterBody3D, direction: Vector3) -> void:
	var f: Fighter = state_by_body[body]
	var id := f.active
	var obj := _world_item(f.definition().world,body.position+Vector3.UP*1.2)
	var q := PhysicsRayQueryParameters3D.create(obj.position,obj.position+direction*12)
	q.exclude = [body.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	var end: Vector3 = q.to if hit.is_empty() else hit.position-direction*0.12
	f.slots.erase("grenade")
	f.clips.erase(id)
	f.equip(f.slots.get("primary",f.slots.get("secondary","knife")))
	if body == player: _refresh_weapon()
	else: _bot_visual(body)
	effects.append({"node":obj,"kind":"flight","time":0.65})
	var epoch := round_number
	var tween := obj.create_tween()
	tween.tween_property(obj,"position",end,0.6)
	tween.tween_callback(func():
		if round_number == epoch and phase == "active" and state_by_body.has(body):
			_world_sound(end,str(catalog.weapons[id].sounds.get("explode","")))
			if id == "zombibomb" and bio.enabled():
				bio.bomb_explode(end)
			elif id == "smokegrenade":
				_smoke(end)
			elif id == "flashbang":
				for target in state_by_body:
					var d := end.distance_to(target.position+Vector3.UP)
					if d < 16:
						var sight := PhysicsRayQueryParameters3D.create(end,target.position+Vector3.UP)
						if get_world_3d().direct_space_state.intersect_ray(sight).get("collider") == target:
							state_by_body[target].blind = maxf(0.2,3.5*(1-d/16))
			elif id == "grenade_flare":
				_effect_light(end,Color.WHITE,float(catalog.weapons[id].light_size),float(catalog.weapons[id].duration))
			elif id == "grenade_fire":
				_effect_light(end,Color.ORANGE_RED,6,1)
				for target in state_by_body:
					var victim: Fighter = state_by_body[target]
					if target == body or (not friendly_fire and victim.faction == f.faction) or victim.hp <= 0 or target.position.distance_to(end) > 6: continue
					var sight := PhysicsRayQueryParameters3D.create(end,target.position+Vector3.UP)
					if get_world_3d().direct_space_state.intersect_ray(sight).get("collider") == target:
						victim.burn_source = body
						victim.burn_time = float(catalog.weapons[id].duration)
						victim.burn_tick = 0
			elif id in ["grenade_frost","grenade_infect"]:
				_effect_light(end, Color.AQUA if id == "grenade_frost" else Color.GREEN,6,0.65)
				for target in state_by_body:
					var victim: Fighter = state_by_body[target]
					if victim.hp <= 0 or victim.faction == f.faction or target.position.distance_to(end) > 6: continue
					if id == "grenade_frost": victim.frozen_time = float(catalog.weapons[id].duration)
					elif mode == "infection" and bio_started:
						if not victim.infected: _infect(target,false)
						else: _damage(body,target,80,false)
					else: _damage(body,target,80,false)
			else:
				_effect_light(end,Color.ORANGE_RED if id == "fgrenade" else Color.GOLD,4,0.2)
				_blast(body, f, end,6,float(catalog.weapons[id].damage)*0.75)
		obj.queue_free())

func _effect_light(point: Vector3, color: Color, radius: float, duration: float) -> void:
	var light := OmniLight3D.new()
	add_child(light)
	light.position = point+Vector3.UP*0.5
	light.light_color = color
	light.light_energy = 5
	light.omni_range = radius
	effects.append({"node":light,"kind":"light","time":duration})

func _blast(body: CharacterBody3D, f: Fighter, end: Vector3, radius := 6.0, damage := 75.0) -> void:
	if mode=="survival":
		for z in survival.horde.living.keys():
			var d: float=z.position.distance_to(end)
			if d<radius and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(end,z.position+Vector3.UP)).get("collider")==z:
				survival.horde.hurt(self,z,body,roundi(damage*(1-d/radius)))
	for target in state_by_body:
		if target == body or (not friendly_fire and state_by_body[target].faction == f.faction): continue
		var distance: float = target.position.distance_to(end)
		if distance < radius:
			var sight := PhysicsRayQueryParameters3D.create(end,target.position+Vector3.UP)
			if get_world_3d().direct_space_state.intersect_ray(sight).get("collider") == target:
				_damage(body,target,roundi(damage*(1-distance/radius)),false)

func _smoke(point: Vector3) -> void:
	var cloud := Node3D.new()
	add_child(cloud)
	cloud.position = point+Vector3.UP
	var frames: Array = catalog.weapons.smokegrenade.effect_frames
	for i in 14:
		var puff := Sprite3D.new()
		puff.texture = load(frames[i%frames.size()])
		puff.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		puff.modulate = Color(0.48,0.48,0.46,0.82)
		puff.pixel_size = 4.4/puff.texture.get_width()
		cloud.add_child(puff)
		puff.position = Vector3(rng.randf_range(-1.7,1.7),rng.randf_range(-0.4,1.4),rng.randf_range(-1.7,1.7))
	effects.append({"node":cloud,"kind":"smoke","time":12.0})

func _smoke_between(a: Vector3, b: Vector3) -> bool:
	if a.distance_squared_to(b) < 0.0001: return false
	for fx in effects:
		if fx.kind == "smoke" and is_instance_valid(fx.node):
			var nearest := Geometry3D.get_closest_point_to_segment(fx.node.position,a,b)
			if nearest.distance_squared_to(fx.node.position) < 9: return true
	return false

func _tick_effects(delta: float) -> void:
	night_filter.visible = night_enabled and local.night_vision and not local.infected and local.hp > 0
	if local.shield and not _paired_shield() and not is_instance_valid(shield_visual):
		shield_visual = load("res://assets/equipment/shield.glb").instantiate()
		weapon_camera.add_child(shield_visual)
		shield_visual.rotation_degrees = Vector3(90,0,0)
		shield_visual.scale = Vector3.ONE * 0.36
		for part: GeometryInstance3D in shield_visual.find_children("*","GeometryInstance3D",true,false):
			part.layers = 4
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if is_instance_valid(shield_visual):
		shield_visual.visible = local.shield and not _paired_shield() and not local.infected and local.hp > 0 and local.definition().slot == "secondary" and not third_person_mode
		shield_visual.position = Vector3(-0.08,-0.13,-0.42) if local.shield_up else Vector3(-0.36,-0.31,-0.38)
	flash_overlay.color.a = clampf(local.blind,0,1)
	for i in range(effects.size()-1,-1,-1):
		var fx := effects[i]
		if fx.kind=="part": continue
		if fx.has("gas_owner") and phase=="active" and state_by_body.has(fx.gas_owner):
			fx.pulse -= delta
			if fx.pulse <= 0:
				fx.pulse += 1.0
				_blast(fx.gas_owner,state_by_body[fx.gas_owner],fx.node.position,235*GOLD_SRC_UNIT,70)
		effects[i].time -= delta
		if effects[i].time <= 0 or not is_instance_valid(effects[i].node):
			if is_instance_valid(effects[i].node): effects[i].node.queue_free()
			effects.remove_at(i)

func _damage(attacker: CharacterBody3D, victim: CharacterBody3D, amount: int, headshot: bool,
		point := Vector3.INF, direction := Vector3.ZERO, hit_group := "") -> void:
	var f: Fighter = state_by_body[victim]
	if f.hp <= 0:
		return
	if mode=="survival" and survival.story.down.has(victim): return
	var leader_hit: bool=mode=="survival" and survival.allies.leaders.get(victim)==attacker and attacker!=null
	if not leader_hit and not friendly_fire and attacker != victim and state_by_body.has(attacker) and state_by_body[attacker].faction == f.faction: return
	# AI 记住攻击者，挨打时会放弃搜补给回头反击。
	if not leader_hit and victim != player and attacker != victim and is_instance_valid(attacker) and state_by_body.has(attacker):
		victim.set_meta("last_attacker", attacker)
		victim.set_meta("under_attack_until", elapsed + 5.0)
		victim.set_meta("attack_origin",attacker.position)
		victim.set_meta("think_at",elapsed)
		victim.set_meta("loot_check",-1.0)
	var before := f.hp
	var bypass_armor := hit_group=="legs" or (headshot and stage.to_int() >= 7 and not f.helmet and not f.infected)
	if mode=="survival" and headshot:
		var absorbed := mini(f.helmet_hp,amount/2)
		f.helmet_hp-=absorbed
		f.helmet=f.helmet_hp>0
		amount-=absorbed
		bypass_armor=true
	var killed := f.receive_damage(amount, bypass_armor, hit_group != "")
	if mode=="survival":
		if killed and hit_group!="bleed" and survival.story.incapacitate(self,victim,attacker):
			killed=false
		if killed and victim==player: survival.story.candidates(self)
		survival.story.review.combat(self,attacker,victim,before-f.hp,killed,hit_group=="bleed")
		if hit_group!="bleed": survival.story.hit(self,attacker,victim,before-f.hp)
		survival.allies.hurt(self,attacker,victim,before-f.hp)
	if stage.to_int() >= 12 and before > f.hp:
		_hit_feedback(attacker, victim, f, before - f.hp, killed, point, direction)
	if killed and victim==player and mode=="survival" and attacker!=victim:
		killer_view=attacker
	if killed and victim==player and live_watch: _leave_watch()
	if not killed:
		if mode=="survival" and survival.story.down.has(victim): return
		if bio.enabled() and f.infected:
			bio.hurt(victim,amount)
			if f.custom_id == "": _play_sound(victim,bio.data.classes[f.zombie_class].sounds.hurt)
		if stage.to_int() >= 6 and not f.infected and (victim == player or not ai_paused):
			if victim == player: _body_action("hurt")
			else: victim.action("hurt")
		return
	if bio.enabled() and f.infected and f.custom_id == "": _play_sound(victim,bio.data.classes[f.zombie_class].sounds.death)
	# 肢解只在死亡瞬间触发。
	if hit_group != "" and mode in ["survival","objective"]:
		_dismember(victim, f, hit_group, point, direction)
	if headshot and mode!="survival" and not f.infected:
		var part: RigidBody3D = Parts.detach(role_character if victim == player else victim.model,self,direction)
		if part: effects.append({"node":part,"kind":"part","time":-1.0})
	if carrier == victim: _drop_device(victim)
	if interacting == victim:
		interacting = null
		progress = 0
	if mode=="survival":
		f.cash=0
		if victim==player and bag_panel.visible: _toggle_bag()
		_drop_crate(victim,f)
	elif not f.infected:
		for id: String in f.slots.values():
			if id == f.active or catalog.weapons[id].slot in ["primary","secondary"]:
				_drop_item(victim,id)
	_set_alive_collision(victim,false)
	if victim != player: victim.stop()
	else:
		menu.close()
		weapon_overlay.hide()
		if stage.to_int() >= 12:
			_clear_death_view()
			death_time = 1.2
			_set_camera_mode(true)
		else:
			third_person_camera.current = true
	if stage.to_int() >= 6 and (not f.infected or stage.to_int() >= 12):
		victim.show()
		var animator: AnimationPlayer = role_animation if victim == player else victim.animation
		var fall: String = _body_animations(f).get("death","death1")
		if not f.infected and animator and animator.has_animation("death1"):
			var choice: String = Poses.NORMAL[rng.randi_range(0,Poses.NORMAL.size()-1)]
			if headshot: choice = "head"
			elif victim == player and ducked: choice = "crouch_die"
			fall = Poses.fall(animator,choice)
		if victim == player:
			_body_action("death",fall)
			if stage.to_int() >= 12:
				if role_animation and role_animation.is_playing() and role_animation.current_animation == fall:
					death_time = maxf(death_time, role_animation.current_animation_length)
				_position_inspection_camera()
			if is_instance_valid(held): held.hide()
		else:
			victim.animations.death = fall
			victim.action("death")
			if is_instance_valid(victim.held): victim.held.equip(victim.model, "")
	if mode == "infection" and f.infected and not headshot and not bio.custom_mode():
		revive_queue[victim] = 5.0
	f.deaths += 1
	if attacker.has_meta("survival_zombie"):
		if victim==player: finish_round("ffa","遭僵尸袭击，未能撤离")
		return
	if attacker.has_meta("patrol"):
		if victim==player and mode=="survival": finish_round("ffa","你已阵亡")
		say("巡警击败 %s" % catalog.roles[f.role_id].name)
		return
	var killer: Fighter = state_by_body[attacker]
	if attacker != victim:
		killer.kills += 1
		if mode=="survival": killer.kills_pvp+=1
	if killer.faction != f.faction: killer.cash = killer.cash+300 if mode=="survival" else mini(16000,killer.cash+300)
	say("%s 击败 %s" % [catalog.roles[killer.role_id].name,catalog.roles[f.role_id].name])
	if mode == "survival" and victim == player:
		finish_round("ffa","你已阵亡")

func _dismember(victim: CharacterBody3D, fighter: Fighter, group: String, point: Vector3, direction: Vector3) -> void:
	if fighter.infected or group not in ["head","chest","stomach","legs"]: return
	# 头部 50%，其余部位 20%。
	if rng.randf() >= (0.5 if group == "head" else 0.2): return
	var candidate := "head" if group=="head" else ("waist" if group=="stomach" else "")
	if group in ["chest","legs"]:
		var bone: String=victim.get_meta("hit_bone","")
		if group=="chest" and not bone.to_lower().contains("arm"): return
		var left := bone.contains(" L ")
		if bone=="":
			left=victim.to_local(point).x>0
		var side := "left" if left else "right"
		candidate=side+("_arm" if group=="chest" else "_leg")
	if candidate=="": return
	var model: Node3D=role_character if victim==player else victim.model
	var piece: RigidBody3D = Parts.detach(model,self,direction,candidate)
	if piece: effects.append({"node":piece,"kind":"part","time":-1.0})

func _show_survival_results() -> void:
	for f in state_by_body.values():
		if not f.extracted: f.cash=0
	if killer_view!=null: survival.stop(self)
	hud.show()
	menu.results(["",""],0,0)
	menu.title.text=reason
	menu.description.text="生存歼灭 · %d 名幸存者入场"%state_by_body.size()
	var owner: String=catalog.roles[local.role_id].name if survival.story.taken else "你"
	menu.info.text="击败 %d · 搜集 %d · "%[local.kills,local.scavenged]+("物资与 $%d 已存入%s的家园"%[local.cash,owner] if local.extracted else "安全箱已保留，其余随身物品与现金已遗失")

	survival.story.finish(self)

func _trace_corpses(origin: Vector3, end: Vector3, direction: Vector3) -> void:
	for body: CharacterBody3D in state_by_body:
		if state_by_body[body].hp > 0 or not body.visible: continue
		var nearest := Geometry3D.get_closest_point_to_segment(body.position,origin,end)
		if nearest.distance_squared_to(body.position) > 9: continue
		var model: Node3D = role_character if body == player else body.model
		if not is_instance_valid(model): continue
		var skeleton := model.find_child("Skeleton3D",true,false) as Skeleton3D
		if not skeleton: continue
		var best := INF
		var contact := Vector3.INF
		var struck := ""
		for bone in ["Pelvis","Spine","Spine1","Head","L UpperArm","R UpperArm","L Thigh","R Thigh","L Calf","R Calf","L Foot","R Foot","L Forearm","R Forearm"]:
			var index := skeleton.find_bone("Bip01 "+bone)
			if index < 0: continue
			var center := skeleton.global_transform * skeleton.get_bone_global_pose(index).origin
			var point := Geometry3D.get_closest_point_to_segment(center,origin,end)
			var radius := 0.14 if bone.contains(" ") else 0.23
			if point.distance_to(center) <= radius and origin.distance_to(point) < best:
				best = origin.distance_to(point)
				contact = point
				struck = bone
		if mode in ["objective","survival"] and struck.contains(" "):
			body.set_meta("hit_bone","Bip01 "+struck)
		_spray(contact,direction)

func _spray(point: Vector3, direction: Vector3,grey:=false) -> void:
	if point.is_finite():
		var spray := Sprite3D.new()
		var red := rng.randf() < 0.5
		spray.texture = preload("res://assets/effects/bloodspray_red.res") if red else preload("res://assets/effects/bloodspray.png")
		# GoldSrc red blood uses palette entry 247 on the grayscale sprite.
		spray.modulate = Color.WHITE if red else Color8(103, 0, 0)
		for i in 3:
			var drop := Sprite3D.new()
			drop.texture = preload("res://assets/effects/blood.res") if i == 0 else preload("res://assets/effects/blooddrop.res")
			drop.hframes = 9 if i == 0 else 2
			drop.modulate = Color8(140,4,4)
			drop.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			drop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(drop)
			drop.global_position = point
			var drift := Vector3(randf_range(-.35,.35),randf_range(.05,.28),randf_range(-.35,.35))
			var tween := drop.create_tween()
			tween.tween_property(drop,"position",point+drift,.13)
			tween.tween_property(drop,"position",point+drift*1.6-Vector3.UP*.7,.23)
			drop.create_tween().tween_property(drop,"frame",drop.hframes-1,.35)
			effects.append({"node":drop,"kind":"blood","time":.37})
		spray.hframes = 10
		spray.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		spray.pixel_size = 0.010
		spray.layers = 1
		spray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var blood_material := ShaderMaterial.new()
		blood_material.shader=Shader.new()
		blood_material.shader.code="""shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
uniform vec3 blood_color;
uniform sampler2D texture_albedo : source_color, filter_linear_mipmap, repeat_disable;
void vertex(){ MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]); }
void fragment(){
 vec4 tex=texture(texture_albedo,UV);
 float shade=dot(tex.rgb,vec3(.299,.587,.114));
 float matte=(1.0-smoothstep(.04,.16,tex.b-max(tex.r,tex.g)))*smoothstep(.002,.045,max(shade,tex.r));
 ALBEDO=blood_color*mix(.45,1.0,shade);
 ALPHA=tex.a*matte;
}
"""
		blood_material.set_shader_parameter("blood_color",Vector3(.56,.58,.57) if grey else Vector3(.62,.012,.008))
		blood_material.set_shader_parameter("texture_albedo",spray.texture)
		spray.material_override=blood_material
		for i in range(effects.size()-3,effects.size()):
			var droplet: Sprite3D=effects[i].node
			var material := blood_material.duplicate() as ShaderMaterial
			material.set_shader_parameter("texture_albedo",droplet.texture)
			droplet.material_override=material
		add_child(spray)
		spray.global_position = point - direction * 0.08
		effects.append({"node":spray, "kind":"blood", "time":0.37})
		var motion := spray.create_tween().set_parallel()
		motion.tween_property(spray, "frame", 9, 0.34)
		motion.tween_property(spray, "global_position", spray.global_position +
			(Vector3.UP - direction) * 0.18, 0.34)

func _hit_feedback(attacker: CharacterBody3D, victim: CharacterBody3D, fighter: Fighter,
		lost: int, killed: bool, point: Vector3, direction: Vector3) -> void:
	if victim == player and not killed: recoil_angle = minf(8.0,recoil_angle + clampf(lost*0.07,0.85,3.0))
	if victim == player or victim == watched_bot:
		hud.show_damage(camera.to_local(attacker.global_position), lost)
	if mode=="survival" and victim!=player and victim!=watched_bot and camera.global_position.distance_squared_to(victim.global_position)>14400: return
	_spray(point,direction)
	if fighter.infected and bio.enabled():
		return
	var now := Time.get_ticks_msec()
	if not killed and now < int(victim.get_meta("next_pain", 0)):
		return
	victim.set_meta("next_pain", now + 260)
	var female: bool = catalog.roles[fighter.role_id].sex == "female"
	var variants: Array = [1, 2, 3] if killed or female else [2, 4, 5]
	var prefix := ("f_die" if female else "die") if killed else ("f_bhit_flesh-" if female else "pl_pain")
	_world_sound(victim.global_position + Vector3.UP,
		"res://assets/sounds/phase12/%s%d.wav" % [prefix, variants[posmod(now + victim.get_instance_id(), variants.size())]])

func _join_watch() -> void:
	var eligible := state_by_body.keys().filter(func(b): return b!=player and state_by_body[b].hp>0 and state_by_body[b].faction==local.faction)
	if eligible.is_empty():
		say("没有存活的队友")
		return
	if map_open: _set_map_view(false)
	scoreboard.hide()
	saved_camera = camera.transform
	saved_zoom = camera.fov
	saved_light = mode=="survival" and survival.light.visible
	if saved_light: survival.light.hide()
	camera.fov = 90
	live_watch = true
	spectator_mode = 0
	player.velocity = Vector3.ZERO
	local.burst_left = 0
	_spectate()

func _leave_watch() -> void:
	live_watch = false
	_clear_death_view()
	_set_camera_mode(false)
	_refresh_weapon()
	camera.transform = saved_camera
	camera.fov = saved_zoom
	if saved_light and is_instance_valid(survival.light): survival.light.show()

func _watch_input(event: InputEvent) -> void:
	if not is_instance_valid(watched_bot): return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_SPACE:
		spectator_mode = (spectator_mode + 1) % 3
		orbit = third_person_camera.global_rotation
		_spectate()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var eligible := state_by_body.keys().filter(func(b): return b != player and state_by_body[b].hp > 0 and state_by_body[b].faction == local.faction)
		if eligible.size() > 1:
			var next = eligible[(eligible.find(watched_bot) + 1) % eligible.size()]
			_clear_death_view()
			watched_bot = next
			_spectate()
	elif event is InputEventMouseMotion and spectator_mode == 2:
		orbit = _look_angles(orbit, event.relative)
	return

func _clear_death_view() -> void:
	_clear_view_flash()
	if is_instance_valid(watched_bot):
		hud.damage_time = 0.0
		if is_instance_valid(watched_bot.model):
			watched_bot.model.show()
		camera.position = Vector3(0, 53.0 * GOLD_SRC_UNIT, 0)
		camera.rotation = Vector3.ZERO
		camera.fov = 90
		_reset_gait()
	watched_bot = null
	watched_weapon = ""
	watched_animation = -1
	death_time = 0.0

func _spectate(delta := 0.0) -> void:
	# 阵亡后给一个敌方镜头：站在击败者身后看向他。
	if phase=="killcam" and is_instance_valid(killer_view):
		_set_camera_mode(true)
		var focus := killer_view.global_position + Vector3.UP * 1.35
		var from := focus + killer_view.global_basis.z * 3.6 + Vector3.UP * 0.7
		var ray:=PhysicsRayQueryParameters3D.create(focus,from,1)
		ray.exclude=[killer_view.get_rid()]
		var wall:=get_world_3d().direct_space_state.intersect_ray(ray)
		if not wall.is_empty(): from=focus.lerp(wall.position,.85)
		third_person_camera.global_transform = Transform3D(Basis.looking_at((focus - from).normalized(), Vector3.UP), from)
		return
	if stage.to_int() < 12:
		for body in state_by_body:
			var fighter: Fighter = state_by_body[body]
			if body != player and fighter.faction == local.faction and fighter.hp > 0:
				third_person_camera.current = true
				third_person_camera.global_transform = body.global_transform
				third_person_camera.global_position += Vector3.UP * 1.55 + body.global_basis.z * 0.2
				return
		return
	if death_time > 0:
		death_time = maxf(0.0, death_time - delta)
		if death_time > 0:
			return
	var target := watched_bot
	if not is_instance_valid(target) or not state_by_body.has(target) or state_by_body[target].hp <= 0 or state_by_body[target].faction != local.faction:
		_clear_death_view()
		target = null
		for body: CharacterBody3D in state_by_body:
			var fighter: Fighter = state_by_body[body]
			if body != player and fighter.faction == local.faction and fighter.hp > 0:
				target = body
				break
		if not is_instance_valid(target):
			if live_watch:
				_leave_watch()
				return
			_set_camera_mode(true)
			_position_inspection_camera()
			return
		hud.damage_time = 0.0
		hud.queue_redraw()
		watched_bot = target
		viewmodel_root.position = Vector3(0.0, -GOLD_SRC_UNIT, 0.0)
		viewmodel_root.basis = viewmodel_basis
	var viewed: Fighter = state_by_body[target]
	if spectator_mode != 0:
		if is_instance_valid(target.model): target.model.show()
		_set_camera_mode(true)
		var focus := target.global_position + Vector3.UP * 1.35
		var angles := orbit if spectator_mode == 2 else Vector3(target.view_pitch - .15, target.rotation.y, 0)
		var back := Basis.from_euler(angles).z
		var query := PhysicsRayQueryParameters3D.create(focus, focus + back * 3.0, 1)
		var hit := get_world_3d().direct_space_state.intersect_ray(query)
		third_person_camera.global_transform = Transform3D(Basis.from_euler(angles), focus + back * maxf(.05,focus.distance_to(hit.get("position",query.to)) - .1))
		return
	_set_camera_mode(false)
	camera.global_transform = target.global_transform.translated(Vector3.UP * 53.0 * GOLD_SRC_UNIT)
	camera.rotate_object_local(Vector3.RIGHT, target.view_pitch)
	weapon_camera.global_transform = camera.global_transform
	if is_instance_valid(target.model):
		target.model.hide()
	var visual := _current_model_path()
	if watched_weapon != visual:
		watched_weapon = visual
		_equip_current_weapon(_idle_clip(), viewed.active)
		_attach_studio_events(viewed)
		watched_animation = target.action_serial
	elif target.action_serial != watched_animation:
		watched_animation = target.action_serial
		if target.last_action == "shoot":
			var firearm: bool = not viewed.infected and viewed.definition().slot in ["primary", "secondary"]
			var clip := _firearm_clip(viewed, _clips(), false) if firearm else str(_clips().get("shoot", _idle_clip()))
			_play_viewmodel_animation(clip)
			if firearm:
				_view_flash(clip)
		elif target.last_action == "reload":
			_play_viewmodel_animation(_clips().get("reload", _idle_clip()))
	var motion := target.get_real_velocity()
	gait_bob = _gait_sample(delta, Vector2(motion.x,motion.z).length(), target.is_on_floor(), viewed.active)
	_apply_gait(gait_bob, viewed.active)

func _assign_bot_routes() -> void:
	bot_assignments.clear()
	bot_objective_worker = null
	var order := {"CT":0, "T":0}
	var plan_rng := RandomNumberGenerator.new()
	plan_rng.seed = rng.seed + round_number * 6571
	for body: CharacterBody3D in state_by_body:
		if body == player:
			continue
		var fighter: Fighter = state_by_body[body]
		var index: int = order[fighter.team]
		order[fighter.team] += 1
		var site := (round_number + index - 1) % maxi(sites.size(), 1)
		var heading := plan_rng.randf_range(.1, 1.4) + index * .12
		if body.profile.is_empty():
			body.reaction_time = [0.25, 0.40, 0.30][index % 3]
		bot_assignments[body] = {"index":index, "site":site, "depart":heading,
			"shift":plan_rng.randf_range(11.0, 23.0), "speed":plan_rng.randf_range(.83, 1.02),
			"home":body.position,
			"patrol":index, "hold_until":0.0, "at_post":false}
		if mode == "objective":
			body.crossing_fraction = plan_rng.randf_range(0.15, 0.85)

var worker_check := 0.0
var worker_status := ""

func _select_objective_worker() -> void:
	if device_status == worker_status and elapsed < worker_check and is_instance_valid(bot_objective_worker) and state_by_body[bot_objective_worker].hp > 0 and interacting == null:
		return
	worker_check = elapsed+.4
	worker_status = device_status
	bot_objective_worker = null
	if mode != "objective" or device_status not in ["dropped", "planted"]:
		return
	var team := "T" if device_status == "dropped" else "CT"
	if is_instance_valid(interacting) and state_by_body[interacting].team == team:
		bot_objective_worker = interacting
		return
	var nearest := INF
	for body: CharacterBody3D in bot_assignments:
		var fighter: Fighter = state_by_body[body]
		if fighter.hp <= 0 or fighter.team != team:
			continue
		var path: PackedVector3Array = routes.path(body.position, device_position)
		if path.is_empty():
			continue
		var travel_time: float = (body.position.distance_to(path[0]) + routes._route_length(path)) / maxf(body.movement_speed, 0.01)
		var score: float = travel_time
		if device_status == "planted":
			score += 5.0 if fighter.kit else 10.0
			if score >= device_time:
				continue
		if score < nearest:
			nearest = score
			bot_objective_worker = body

func _bot_cover_post(body: CharacterBody3D, focus: Vector3, angle: float, distance: float) -> Vector3:
	var wanted := focus + Vector3(cos(angle), 0, sin(angle)) * distance
	var path: PackedVector3Array = routes.path(body.position, wanted)
	if not path.is_empty() and absf(path[-1].y - focus.y) < 2.5:
		return path[-1]
	return focus

# mp.dll 0x10019240, default bot_allow_rogues = 1.
func _bot_is_rogue(body: CharacterBody3D, plan: Dictionary) -> bool:
	if elapsed >= float(plan.get("rogue_review", -INF)):
		plan.rogue_review = elapsed + body.rng.randf_range(10.0, 30.0)
		var teamwork := float(body.profile.get("teamwork", 100.0))
		plan.rogue = body.rng.randf_range(0.0, 100.0) < 100.0 - teamwork
	return plan.rogue

# Auto-Following in mp.dll, 0x10030d19 through 0x100310ab.

# mp.dll HuntState chooses an old, cleared NAV area and chooses another on arrival.
func _hunt_destination(body: CharacterBody3D, plan: Dictionary) -> Vector3:
	var area := int(plan.get("hunt_area", -1))
	var current := int(plan.get("last_area", -1))
	if current < 0:
		current = routes.area_at(body.position)
	var cleared: Dictionary = bot_cleared_areas[state_by_body[body].team]
	if area >= 0 and current != area and elapsed < float(plan.get("hunt_until",0)):
		return routes.graph.get_point_position(area)
	var areas: PackedInt64Array = routes.graph.get_point_ids()
	var reachable := {current: true}
	var frontier: Array[int] = [current]
	while not frontier.is_empty():
		var source: int = frontier.pop_back()
		for neighbor: int in routes.graph.get_point_connections(source):
			if reachable.has(neighbor):
				continue
			reachable[neighbor] = true
			frontier.append(neighbor)
	var candidates: Array[int] = []
	var oldest := INF
	for id: int in areas:
		if id == current or id == area: continue
		var extent: Rect2 = routes.bounds[id]
		if extent.size.x < 150.0 * GOLD_SRC_UNIT or extent.size.y < 150.0 * GOLD_SRC_UNIT:
			continue
		if not reachable.has(id):
			continue
		var visited := float(cleared.get(id, 0.0))
		if visited < oldest:
			oldest = visited
			candidates.clear()
			candidates.append(id)
		elif is_equal_approx(visited, oldest):
			candidates.append(id)
	if candidates.is_empty():
		for id: int in reachable:
			if id != current: candidates.append(id)
		if candidates.is_empty(): return Vector3.INF
	var choice: int = candidates[body.rng.randi_range(0, candidates.size() - 1)]
	plan.hunt_area = choice
	plan.hunt_until = elapsed + body.rng.randf_range(9,16)
	return routes.graph.get_point_position(choice)

func _nearest_bombsite(body: CharacterBody3D) -> Vector3:
	var nearest := INF
	var destination := Vector3.INF
	for index in sites.size():
		var site := _site_center(index)
		var path: PackedVector3Array = routes.path(body.position, site)
		if path.is_empty():
			continue
		var distance: float = body.position.distance_to(path[0]) + routes._route_length(path)
		if distance < nearest:
			nearest = distance
			destination = site
	return destination

func _bot_goal(body: CharacterBody3D, fighter: Fighter) -> Vector3:
	var plan: Dictionary = bot_assignments[body]
	if elapsed < float(plan.depart):
		return Vector3.INF
	if mode == "objective" and not sites.is_empty():
		if body == bot_objective_worker:
			return device_position
		if device_status == "dropped" and fighter.team == "CT":
			if not plan.has("loose_bomb_post"):
				var spot := device_position + Vector3.UP * 0.12
				if not _bot_is_rogue(body, plan) and fighter.blind <= 0 and body.point_visible(spot) and not _smoke_between(body.position + Vector3.UP, spot):
					var hiding_spot: Vector3 = routes.guard_hiding_spot(body.position, device_position, body.rng)
					plan.loose_bomb_post = hiding_spot if hiding_spot.is_finite() else device_position
			if plan.has("loose_bomb_post"):
				var post: Vector3 = plan.loose_bomb_post
				return Vector3.INF if body.position.distance_to(post) < 2.0 else post
		if device_status == "planted":
			if fighter.team == "T" and interacting != null:
				return device_position
			if not plan.has("cover") or plan.cover_origin != device_position or elapsed >= plan.rotate_at:
				plan.rotate_at = elapsed + body.rng.randf_range(4.0,7.0)
				plan.rotation = float(plan.get("rotation",0)) + 1.25
				plan.cover_origin = device_position
				var angle: float = float(plan.index) * 2.4 + plan.rotation + (0.8 if fighter.team == "T" else 0.0)
				plan.cover = _bot_cover_post(body, device_position, angle, 4.0 + float(int(plan.index)%5) * 1.1)
			var cover: Vector3 = plan.cover
			if body.position.distance_to(cover) < 1.1:
				return Vector3.INF
			return cover
		if body == carrier and fighter.team == "T":
			if _at_site(body):
				return Vector3.INF
			if elapsed >= earliest_bomb_plant_time:
				return _nearest_bombsite(body)
			return _hunt_destination(body, plan)
		return _hunt_destination(body, plan)
	var opposing := "CT" if fighter.team == "T" else "T"
	if bio.enabled() and bio_started and fighter.infected:
		opposing = "T" if int(plan.index) % 2 else "CT"
	var enemy_start: Array = spawns[opposing]
	var friend_start: Array = spawns[fighter.team]
	var patrol: Array[Vector3] = [
		enemy_start[(int(plan.index) * 3 + round_number) % enemy_start.size()].feet,
		friend_start[(int(plan.index) * 4 + round_number) % friend_start.size()].feet
	]
	for index in sites.size():
		patrol.append(_site_center((int(plan.site) + index) % sites.size()))
	var goal := patrol[int(plan.patrol) % patrol.size()]
	if body.position.distance_to(goal) < 2.1:
		if not plan.at_post:
			plan.at_post = true
			plan.hold_until = elapsed + 0.6 + float(plan.depart)
		if elapsed < float(plan.hold_until):
			return Vector3.INF
		plan.patrol += 1
		plan.at_post = false
		goal = patrol[int(plan.patrol) % patrol.size()]
	return goal

const THINK_INTERVAL := 0.2
# 移动物理分帧：每个 AI 每 MOVE_INTERVAL 帧更新一次，delta 相应放大，速度不变。
const MOVE_INTERVAL := 2

func _tick_bots(delta: float) -> void:
	if survival.long_paths: survival.long_paths.pump()
	for brush in map_brushes: brush.tick_door(delta,state_by_body)
	if ai_paused: return
	if stage.to_int() >= 12:
		_select_objective_worker()
	var bodies: Array = state_by_body.keys()
	var survival_cells := {}
	var night:=mode=="survival" and survival.brightness(fposmod(12+elapsed*24/420,24))<=.01
	var viewpoint:=camera.global_position
	var teammates_by_team := {}
	for actor: CharacterBody3D in bodies:
		var actor_state: Fighter = state_by_body[actor]
		if actor_state.hp <= 0: continue
		if mode=="survival":
			var cell := Vector2i(floori(actor.position.x/72.0),floori(actor.position.z/72.0))
			if not survival_cells.has(cell): survival_cells[cell]=[]
			survival_cells[cell].append(actor)
		else:
			if not teammates_by_team.has(actor_state.team):
				var pool: Array[CharacterBody3D] = []
				teammates_by_team[actor_state.team] = pool
			var team_pool: Array[CharacterBody3D] = teammates_by_team[actor_state.team]
			team_pool.append(actor)
	for body in bodies:
		if phase in ["killcam","succession"]: return
		if body == player: continue
		var f: Fighter = state_by_body[body]
		if mode=="survival":
			body.night_sight_range=20.0 if night else 72.0
			body.combat_range=14.0 if night else 72.0
		if f.hp <= 0 or f.frozen_time > 0: continue
		if mode=="survival":
			if survival.story.down.has(body) or survival.events.transport.riders.has(body): continue
			if body.animation and (Engine.get_physics_frames()+body.get_instance_id())%6==0:
				var visible_now: bool=live_watch or body.position.distance_squared_to(viewpoint)<3600 or camera.is_position_in_frustum(body.position+Vector3.UP)
				if body.animation.active!=visible_now: body.animation.active=visible_now
				if body.held and body.held.instance: body.held.set_process(visible_now)
			if survival.story.offers.get("actor")==body:
				body.velocity=Vector3.ZERO
				body._face(player.position-body.position,delta)
				continue
		# 决策（选目标、算目的地、噪声）按 THINK_INTERVAL 分摊到各帧，移动和开火仍然每帧执行。
		if not body.has_meta("think_at"):
			body.set_meta("think_at", elapsed + THINK_INTERVAL * float(body.get_instance_id() % 12) / 12.0)
		if elapsed >= float(body.get_meta("think_at")):
			var distant: bool=mode=="survival" and body.position.distance_squared_to(viewpoint)>14400 and not body.has_meta("bot_target") and not survival.allies.leaders.has(body) and elapsed>=body.get_meta("under_attack_until",-1)
			body.set_meta("think_at", elapsed + (.43 if distant else THINK_INTERVAL))
			if mode=="survival":
				if elapsed>=float(body.get_meta("progress_at",0.0)) and not survival.allies.requests.has(body) and not survival.allies.traits[body].get("rally",false) and not survival.raid.timers.has(body):
					var previous: Vector3=body.get_meta("progress_origin",Vector3.INF)
					if previous.distance_squared_to(body.position)<2.25 and not f.trigger_held:
						var recovery: Vector3=routes.recovery_point(body.position)
						if recovery.is_finite():
							body.position=recovery
							body.velocity=Vector3.ZERO
							body.stop()
							body.set_meta("loot_check",-1.0)
					body.set_meta("progress_origin",body.position)
					body.set_meta("progress_at",elapsed+9.0)
				if elapsed>=survival.bot_scan.get(body,INF):
					survival.scan(self,body)
					survival.bot_scan[body]=elapsed+60
				if body.position.y < -3.0:
					var fallback: Vector3=body.get_meta("last_safe_position",survival.spots.pick_random() if not survival.spots.is_empty() else Vector3.ZERO)
					body.position=fallback
					body.velocity=Vector3.ZERO
					body.stop()
				elif body.is_on_floor() and elapsed>=float(body.get_meta("safe_point_at",0.0)):
					body.set_meta("last_safe_position",body.position)
					body.set_meta("safe_point_at",elapsed+1.0)
				# 有钱且打空了就自己买弹药。
				if (f.cash >= 90 and not survival.events.outage(body.position)) or not bot_bags.get(f,[]).is_empty():
					for slot in ["primary","primary2","secondary"]:
						var gun: String=f.slots.get(slot,"")
						if gun!="" and f.clips.get(gun,0)<=0 and f.reserve.get(f.ammo_type(gun),0)<=0:
							_resupply_bot(f,gun,not survival.events.outage(body.position))
							if f.active=="knife" and not survival.allies.requests.has(body): survival.allies.arm(self,body)
			if mode != "survival" and bot_assignments.has(body):
				var plan: Dictionary = bot_assignments[body]
				if body.position.distance_squared_to(plan.get("area_check_position", Vector3.INF)) >= 0.04:
					var area: int = routes.area_at(body.position)
					plan.area_check_position = body.position
					if plan.get("last_area", -1) != area:
						plan.last_area = area
						bot_cleared_areas[f.team][area] = elapsed
			var found: CharacterBody3D
			var nearest := INF
			var candidates: Array = bodies
			if mode=="survival":
				candidates=[]
				var center := Vector2i(floori(body.position.x/72.0),floori(body.position.z/72.0))
				for x in range(center.x-1,center.x+2):
					for z in range(center.y-1,center.y+2):
						var bucket:=Vector2i(x,z)
						if survival_cells.has(bucket): candidates.append_array(survival_cells[bucket])
			for other: CharacterBody3D in candidates:
				var opponent: Fighter = state_by_body[other]
				if opponent.hp <= 0 or opponent.faction == f.faction: continue
				if mode=="survival" and (survival.story.down.has(other) or survival.story.peaceful(self,body,other)): continue
				if mode=="survival" and survival.allies.requests.get(other,{}).get("host")==body: continue
				var distance: float = body.position.distance_squared_to(other.position)
				if mode=="survival" and distance>body.night_sight_range*body.night_sight_range: continue
				if bio.enabled() and opponent.zombie_class == "speed" and opponent.skill_time > 0 and distance > 4.0: continue
				if mode=="survival" and elapsed<4 and distance>=144: continue
				if distance < nearest and f.blind <= 0 and (mode!="survival" or survival.allies.hostile(self,body,other)) and not _smoke_between(body.position+Vector3.UP,other.position+Vector3.UP) and body.has_sight(other):
					found = other
					nearest = distance
			var fighting_horde := mode=="survival" and survival.horde.living.has(body.get_meta("bot_target",false))
			if mode=="survival":
				if found==player:
					survival.story.recognize(self,body)
					if survival.story.peaceful(self,body,player): found=null
				survival.allies.think(self,body,found)
				if f.definition().slot=="melee":
					if found: body.set_meta("threat",found)
					elif body.has_meta("threat"): body.remove_meta("threat")
					if elapsed>=body.get_meta("retaliate_until",-1) or survival.allies.requests.has(body):
						if not fighting_horde: body.contact_lost()
						found=null
			body.set_meta("bot_target", found)
			var goal: Vector3 = _destination(body)
			# 只有导航覆盖不到的远处目标才主动追击，避免打乱常规地图的原有战术。
			if mode!="survival" and found == null and not body.investigating_noise and _free_to_pursue(body, f):
				var hunt := _pursuit_goal(body, f)
				if hunt.is_finite() and not routes.covers(hunt):
					goal = hunt
			# The four-role build repeats the same input route for damage/round regressions.
			if stage == "3":
				var points: Array = spawns[local.team]
				goal = points[0].feet
				if f.hp < 50: goal = points[1].feet
			if mode=="survival":
				goal=survival.events.destination(self,body,goal)
				goal=survival.allies.patrol(self,body,goal)
				goal=survival.story.network.destination(self,body,goal)
				if elapsed<float(body.get_meta("under_attack_until",-1.0)):
					var rival: CharacterBody3D=body.get_meta("last_attacker")
					if not survival.allies.requests.has(body) and is_instance_valid(rival) and state_by_body.has(rival) and state_by_body[rival].hp>0 and state_by_body[rival].faction!=f.faction:
						if f.definition().slot not in ["primary","secondary"] or (f.clips.get(f.active,0)==0 and f.spare()==0):
							for slot in ["primary","primary2","secondary"]:
								var id: String=f.slots.get(slot,"")
								if id!="" and (f.clips.get(id,0)>0 or f.reserve.get(f.ammo_type(id),0)>0):
									f.equip(id)
									_bot_visual(body)
									break
						if f.definition().slot in ["primary","secondary"] and f.blind<=0:
							var origin: Vector3=body.get_meta("attack_origin")
							body.investigating_noise=false
							if not found or found==rival or survival.allies.leaders.has(body):
								goal=origin
								body._face(origin-body.position,THINK_INTERVAL)
								if body.has_sight(rival) and not _smoke_between(body.position+Vector3.UP,rival.position+Vector3.UP):
									found=rival
									body.set_meta("bot_target",rival)
				if survival.raid.wants_out(self,body):
					goal=survival.raid.nearest(self,body)
					if not found or nearest>144:
						if not fighting_horde: body.contact_lost()
						if body.has_meta("bot_target"): body.remove_meta("bot_target")
				var injured=survival.story.aid_target(self,body)
				if injured or survival.story.approaching==body:
					goal=(Vector3.INF if survival.story.near(self,body,injured) else injured.position) if injured else player.position-player.global_basis.z*2.4
					if not fighting_horde: body.contact_lost()
					if body.has_meta("bot_target"): body.remove_meta("bot_target")
					nearest=INF
				survival.horde.respond(self,body,f,nearest)
				survival.story.judgment.withdraw(self,body,found)
			body.set_meta("bot_destination", goal)
			if mode == "objective" and bot_assignments.has(body) and body.heard_position.is_finite():
				var friends := 0
				for teammate in bodies:
					if teammate != body and state_by_body[teammate].team == f.team and state_by_body[teammate].hp > 0:
						friends += 1
				var free_to_search: bool = elapsed > body.safe_time and found == null and body != carrier and body != bot_objective_worker and device_status == "carried"
				body.update_noise(THINK_INTERVAL, free_to_search, friends)
			var think_melee: bool = f.infected or f.definition().slot == "melee"
			if mode=="survival" and not survival.allies.leaders.has(body) and elapsed>=float(body.get_meta("under_attack_until",-1.0)) and not think_melee and not body.has_meta("bot_target") and is_instance_valid(survival.district) and f.blind<=0:
				survival.district.city.consider(self,body,think_melee)
		var candidate=body.get_meta("bot_target") if body.has_meta("bot_target") else null
		var target: CharacterBody3D=candidate if is_instance_valid(candidate) else null
		if target and not survival.horde.living.has(target) and (not state_by_body.has(target) or state_by_body[target].hp<=0):
			target = null
		if mode=="survival" and target and state_by_body.has(target) and (survival.story.down.has(target) or survival.story.peaceful(self,body,target) or state_by_body[target].faction==f.faction or survival.allies.requests.get(target,{}).get("host")==body):
			target=null
			body.contact_lost()
		if mode=="survival" and survival.allies.leaders.has(body) and not survival.horde.living.has(target):
			var leader: CharacterBody3D=survival.allies.leaders[body]
			if (survival.allies.traits[body].get("rally",false) and body.position.distance_to(leader.position)>10) or body.position.distance_to(leader.position)>195 or (target and target.position.distance_to(leader.position)>200):
				target=null
				body.contact_lost()
		var destination: Vector3 = body.get_meta("bot_destination") if body.has_meta("bot_destination") else Vector3.INF
		if mode=="survival" and target==null and body.position.distance_squared_to(viewpoint)>14400 and body.is_on_floor() and body.retreat_direction==Vector3.ZERO and not live_watch and not survival.allies.leaders.has(body) and (Engine.get_physics_frames()+body.get_instance_id())%3!=0 and body.deferred_move<.04:
			body.deferred_move+=delta
			continue
		if bio.enabled():
			body.staggered = f.stagger > 0
			if f.infected and target and not body.staggered: bio.use_skill(body,target)
			if not f.infected and f.definition().slot in ["primary","secondary"]:
				f.reserve[f.ammo_type(f.active)] = int(f.definition().reserve)
		if body == interacting or f.trapped > 0:
			body.velocity = Vector3(0,body.velocity.y-GRAVITY*delta,0)
			body.move_and_slide()
			continue
		if (mode!="survival" or (not survival.allies.requests.has(body) and not survival.story.truce.has(body))) and not survival.horde.living.has(target) and _bot_throw_grenade(body, f, target):
			continue
		if target:
			body.set_meta("last_seen",target.position)
			body.set_meta("seen_until",elapsed+3.0)
		var melee: bool = f.infected or f.definition().slot == "melee"
		if not melee and f.clips[f.active] == 0:
			if f.spare() > 0:
				if f.start_reload(): body.action("reload")
			elif not f.reloading:
				f.equip("knife")
				_bot_visual(body)
		var normal_speed: float = body.movement_speed
		if mode=="survival": body.movement_speed*=survival.events.speed(body)
		if bot_assignments.has(body): body.movement_speed *= float(bot_assignments[body].speed)
		if f.burn_time > 0: body.movement_speed *= float(catalog.weapons.grenade_fire.slowdown)
		if mode == "objective" and target != null and elapsed < body.safe_time:
			body.safe_time = elapsed - 2.0
		var teammates: Array[CharacterBody3D] = []
		if mode != "survival" and teammates_by_team.has(f.team):
			teammates = teammates_by_team[f.team]
		var firing := false
		# move_and_slide uses the engine physics step even when tick receives a larger delta.
		if mode=="survival":
			var step: float=delta+body.deferred_move
			body.deferred_move=0.0
			firing=body.tick(step,target,destination,melee,teammates,step/maxf(.0001,delta))
		elif (Engine.get_physics_frames() + body.get_instance_id()) % MOVE_INTERVAL == 0:
			firing = body.tick(delta * MOVE_INTERVAL, target, destination, melee, teammates)
		body.movement_speed = normal_speed
		if target == null and device_status == "planted" and f.team == "T" and (not destination.is_finite() or interacting != null):
			body._face(device_position - body.position,delta)
		if firing and is_instance_valid(target):
			var aim: Vector3 = (target.position+Vector3.UP-(body.position+Vector3.UP*1.35)).normalized()
			if not melee:
				aim = (aim + body.global_basis.x * body.aim_error.x + Vector3.UP * body.aim_error.y).normalized()
			_shoot(body,aim)

func _free_to_pursue(body: CharacterBody3D, f: Fighter) -> bool:
	if mode == "infection":
		return true
	return body != carrier and body != bot_objective_worker and device_status != "planted"

# Search only the last observed position, never the live location behind cover.
func _pursuit_goal(body: CharacterBody3D, _f: Fighter) -> Vector3:
	if elapsed <= float(body.get_meta("seen_until",-1.0)):
		return body.get_meta("last_seen",Vector3.INF)
	return Vector3.INF

func _bot_throw_grenade(body: CharacterBody3D, f: Fighter, target: CharacterBody3D) -> bool:
	var grenade: String = f.slots.get("grenade", "")
	if grenade == "" or f.infected or phase != "active" or f.reloading or f.action_time > 0.001:
		return false
	if elapsed < float(body.get_meta("bot_nade_at", 0.0)):
		return false
	var focus := Vector3.INF
	if is_instance_valid(target):
		focus = target.position
	elif body.last_seen.is_finite():
		focus = body.last_seen
	if not focus.is_finite():
		return false
	var distance := body.position.distance_to(focus)
	if distance < 6.0 or distance > 11.0:
		return false
	for mate: CharacterBody3D in state_by_body:
		if mate != body and state_by_body[mate].hp > 0 and state_by_body[mate].team == f.team and mate.position.distance_to(focus) < 6.0:
			return false
	body.set_meta("bot_nade_at", elapsed + body.rng.randf_range(9.0, 18.0))
	f.equip(grenade)
	_bot_visual(body)
	var origin := body.position + Vector3.UP * 1.2
	_shoot(body, (focus + Vector3.UP * 0.3 - origin).normalized())
	return true

func _destination(body: CharacterBody3D) -> Vector3:
	var f: Fighter = state_by_body[body]
	if mode == "survival": return survival.destination(self,body,f)
	if bio.enabled() and not f.infected and not bio.supplies.is_empty(): return bio.nearest_box(body)
	if bot_assignments.has(body): return _bot_goal(body, f)
	if mode == "objective":
		if device_status == "planted":
			if f.team == "CT" and interacting != null and interacting != body:
				return Vector3.INF if body.position.distance_to(device_position) < 5 else device_position
			return device_position
		if f.team == "T" and device_status == "dropped": return device_position
		if carrier == body or f.team == "CT":
			return _site_center((round_number-1)%sites.size())
		if is_instance_valid(carrier):
			return Vector3.INF if body.position.distance_to(carrier.position) < 2.6 else carrier.position
	var other := "T" if f.team == "CT" else "CT"
	if mode == "infection" and bio_started:
		for rival in state_by_body:
			if state_by_body[rival].hp > 0 and state_by_body[rival].faction != f.faction:
				other = state_by_body[rival].team
				break
	# Search the opposing spawn first, then cross the two sites and own spawn.
	# Hidden enemies provide no coordinates to the route follower.
	var patrol: Array[Vector3] = [spawns[other][(round_number-1)%spawns[other].size()].feet]
	if not sites.is_empty(): patrol.append(_site_center(0))
	patrol.append(spawns[f.team][(round_number+1)%spawns[f.team].size()].feet)
	for index in range(1, sites.size()): patrol.append(_site_center(index))
	var step := int(body.get_meta("patrol_waypoint",0))
	var offset: Vector3 = patrol[step]-body.position
	if Vector2(offset.x,offset.z).length() < 1.4 and absf(offset.y) < 3.0:
		step = (step+1)%patrol.size()
		body.set_meta("patrol_waypoint",step)
	return patrol[step]

func _site_center(index: int) -> Vector3:
	var area := sites[index]
	var center := area.get_center()
	center.y = area.position.y+0.2
	return center

func _at_site(body: CharacterBody3D) -> bool:
	for site in sites:
		if site.has_point(body.position+Vector3.UP*0.9): return true
	return false

func _give_device(body: CharacterBody3D) -> void:
	carrier = body
	device_status = "carried"
	var f: Fighter = state_by_body[body]
	f.slots["objective"] = "c4"
	f.clips["c4"] = 1

func _put_away_device(body: CharacterBody3D, remove: bool) -> void:
	var f: Fighter = state_by_body[body]
	if f.active == "c4":
		var next_id: String = prior_device_weapon if prior_device_weapon in f.slots.values() and prior_device_weapon != "c4" else f.slots.get("primary",f.slots.get("secondary","knife"))
		f.equip(next_id)
		if body == player: _refresh_weapon()
		else: _bot_visual(body)
	if remove:
		f.slots.erase("objective")
		f.clips.erase("c4")
	prior_device_weapon = ""

func _drop_device(body: CharacterBody3D) -> void:
	for plan: Dictionary in bot_assignments.values():
		plan.erase("loose_bomb_post")
	_put_away_device(body,true)
	carrier = null
	interacting = null
	progress = 0
	device_status = "dropped"
	device_position = body.position+Vector3.UP*0.08
	_show_device()

func _show_device() -> void:
	if is_instance_valid(device): device.queue_free()
	device = _world_item(catalog.weapons.get("c4",{}).get("world",""),device_position)

func _tick_objective(delta: float) -> void:
	var candidate: CharacterBody3D
	for body in state_by_body:
		var f: Fighter = state_by_body[body]
		if f.hp <= 0 or (ai_paused and body != player): continue
		if device_status == "dropped" and f.team == "T" and body.position.distance_to(device_position) < 1.55:
			_give_device(body)
			device.queue_free()
			device = null
			break
		var pressing: bool = body != player or (not third_person_mode and not menu.visible and (Input.is_physical_key_pressed(KEY_E) or (f.active == "c4" and Input.is_action_pressed("fire"))))
		if not pressing: continue
		if (device_status == "carried" and carrier == body and _at_site(body)) or (device_status == "planted" and f.team == "CT" and body.position.distance_to(device_position) < 1.8):
			if not candidate or body == interacting: candidate = body
	if candidate != interacting:
		if interacting and device_status == "carried": _put_away_device(interacting,false)
		interacting = candidate
		if candidate and device_status == "carried":
			var f: Fighter = state_by_body[candidate]
			prior_device_weapon = f.active
			f.equip("c4")
			if candidate == player:
				_refresh_weapon()
				_play_viewmodel_animation(catalog.weapons.c4.animations.plant)
			else: _bot_visual(candidate)
			_play_sound(candidate,catalog.weapons.c4.sounds.shoot)
		elif candidate and device_status == "planted":
			_play_sound(candidate,catalog.weapons.c4.sounds.disarm)
		progress = 0
	if device_status == "planted":
		if interacting and _defuse_time()-progress <= delta and _defuse_time()-progress < device_time:
			_world_sound(device_position,catalog.weapons.c4.sounds.disarmed)
			finish_round("CT","目标已解除")
			return
		device_time = maxf(0,device_time-delta)
		beep_at -= delta
		if beep_at <= 0:
			_world_sound(device_position,catalog.weapons.c4.sounds.beep)
			beep_at = clampf(device_time/DEVICE_SECONDS,0.15,1.0)
		if device_time <= 0.0001:
			_detonate()
			finish_round("T","目标倒计时结束")
			return
	if not interacting: return
	progress += delta
	if device_status == "carried" and progress >= 3:
		device_position = carrier.position+Vector3.UP*0.08
		_put_away_device(carrier,true)
		device_status = "planted"
		device_time = DEVICE_SECONDS
		carrier = null
		interacting = null
		progress = 0
		_show_device()
		say("目标已激活")
	elif device_status == "planted" and progress >= _defuse_time():
		_world_sound(device_position,catalog.weapons.c4.sounds.disarmed)
		finish_round("CT","目标已解除")

func _broadcast(stream: AudioStream, delay := 0.0) -> void:
	var audio := AudioStreamPlayer.new()
	add_child(audio)
	audio.add_to_group("match_one_shots")
	audio.stream = stream
	audio.finished.connect(audio.queue_free)
	if delay > 0: audio.create_tween().tween_callback(audio.play).set_delay(delay)
	else: audio.play()

func _detonate() -> void:
	if is_instance_valid(device): device.hide()
	device_status = "exploded"
	_broadcast(DETONATION)
	_effect_light(device_position,Color.ORANGE,16,0.45)
	_smoke(device_position)
	var strength := clampf(1.0 - camera.global_position.distance_to(device_position) / 60.0, 0.1, 1.0) * 0.06
	var shake := create_tween()
	for i in 10:
		shake.tween_property(camera,"h_offset",randf_range(-1,1)*strength*(1.0-i/10.0),0.05)
		shake.parallel().tween_property(camera,"v_offset",randf_range(-1,1)*strength*(1.0-i/10.0),0.05)
	shake.tween_property(camera,"h_offset",0.0,0.05)
	shake.parallel().tween_property(camera,"v_offset",0.0,0.05)
	var linked := ""
	for i in sites.size():
		if sites[i].grow(1.0).has_point(device_position): linked = site_targets[i]
	for brush in map_brushes:
		var matched := linked != "" and str(brush.definition.get("targetname","")) == linked
		if brush.definition.classname == "func_breakable" and (matched or brush.bounds.grow(7).has_point(device_position)):
			brush.damage(brush.health)
	for i in 4:
		var ball := Sprite3D.new()
		ball.texture = preload("res://assets/effects/fireball.res")
		ball.hframes = 7
		ball.vframes = 3
		ball.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		ball.pixel_size = 0.06
		add_child(ball)
		ball.position = device_position + Vector3(cos(i*2.1),1.2,sin(i*2.1))*float(i)
		var animation := ball.create_tween()
		animation.tween_interval(i*0.09)
		animation.tween_property(ball,"frame",20,1.1)
		animation.parallel().tween_property(ball,"position:y",ball.position.y+3,1.1)
		effects.append({"kind":"blast","node":ball,"time":1.1+i*0.09})

func _defuse_time() -> float:
	return 5.0 if interacting and state_by_body[interacting].kit else 10.0

func _infect(body: CharacterBody3D, first: bool, attacker: CharacterBody3D = null) -> void:
	if body==player and live_watch: _leave_watch()
	if bio.enabled():
		bio.infect_actor(body,first,attacker)
		return
	var f: Fighter = state_by_body[body]
	if f.infected and f.hp > 0: return
	var reviving := f.infected
	f.faction = "infected"
	f.infected = true
	f.hp = int(catalog.infected.founder_health) if first else (int(catalog.infected.health) if reviving else 1500)
	f.armor = 100
	f.slots = {"melee":"knife"}
	f.clips = {"knife":0}
	f.reserve.clear()
	f.equip("knife")
	_set_alive_collision(body,true)
	if body == player:
		menu.close()
		_clear_death_view()
		_set_camera_mode(false)
		_load_role_character()
		_refresh_weapon()
	else:
		_bot_visual(body)
	_play_sound(body,catalog.infected.get("sounds",{}).get("hurt",""))
	say("%s 已感染" % catalog.roles[f.role_id].name)

func _tick_rules(delta: float) -> void:
	if mode == "survival":
		survival.tick(self)
		if phase!="active": return
		if local.hp<=0: finish_round("ffa","你已阵亡")
		elif elapsed>=survival.MATCH_SECONDS: finish_round("ffa","超时未撤离")
		else:
			survival.events.tick(self,delta)
			survival.story.tick(self)
			if phase=="active": survival.horde.tick(self,delta)
			if phase=="active": survival.raid.tick(self,delta)
			if phase=="active": survival.radio.tick(self,delta)
		return
	if mode == "infection":
		if not bio_started and bio.enabled() and not bio.custom_mode(): bio.countdown(20-elapsed)
		if not bio_started and elapsed >= 20 and not ai_paused:
			bio_started = true
			if bio.enabled(): bio.start()
			else: _infect(state_by_body.keys()[rng.randi_range(0,state_by_body.size()-1)],true)
		if bio_started:
			var living := tally()
			if living.get("human",0) == 0: finish_round("infected","全员感染")
			elif living.get("infected",0) == 0: finish_round("human","感染者全部倒下")
			elif time_left <= 0: finish_round(menu.Arenas.MAPS[map_id].timeout,"地图时限")
			if phase != "active": return
			if bio.enabled(): bio.tick(delta)
			for body in revive_queue.keys():
				if ai_paused and body != player: continue
				revive_queue[body] -= delta
				if revive_queue[body] <= 0:
					body.position = spawns[state_by_body[body].team][rng.randi_range(0,spawns[state_by_body[body].team].size()-1)].feet
					_infect(body,false)
					revive_queue.erase(body)
		return
	if mode == "objective": _tick_objective(delta)
	if phase == "finished": return
	var alive := tally()
	if alive.get("CT",0) == 0: finish_round("T","警察全灭")
	elif alive.get("T",0) == 0 and device_status != "planted": finish_round("CT","匪徒全灭")
	elif time_left <= 0 and device_status != "planted": finish_round("CT","回合超时")

func _survivors() -> int:
	var count := 0
	for f in state_by_body.values():
		if f.hp>0: count+=1
	return count

func tally() -> Dictionary:
	var alive := {}
	for f: Fighter in state_by_body.values():
		if f.hp > 0: alive[f.faction] = int(alive.get(f.faction,0))+1
	return alive

func finish_round(side: String, why: String) -> void:
	if metrics: metrics.flush()
	if live_watch: _leave_watch()
	if phase != "active": return
	phase = "finished"
	winner = side
	reason = why
	if mode=="survival":
		bag_panel.hide()
		if map_open: _set_map_view(false)
		if local.hp<=0 and survival.story.succession(self): return
		if local.hp<=0 and is_instance_valid(killer_view):
			phase="killcam"
			replay_time=4.0
			menu.close()
			hud.hide()
			crosshair.hide()
			damage_overlay.hide()
			var who: String=catalog.roles[state_by_body[killer_view].role_id].name if state_by_body.has(killer_view) else killer_view.get_meta("survival_zombie","巡警")
			banner.text="击败者 %s　距离 %.0f 米　位置 X %.0f / Z %.0f" % [who,killer_view.position.distance_to(player.position),killer_view.position.x,killer_view.position.z]
			_spectate()
			return
		survival.stop(self)
		phase = "results"
		_show_survival_results()
		return
	if score.has(side): score[side] += 1
	elapsed = 0
	for f: Fighter in state_by_body.values():
		f.losses = 0 if f.faction == side else f.losses+1
		var award := 3250 if f.faction == side else mini(3400,1400+500*(f.losses-1))
		f.cash = mini(16000,f.cash+award)
		f.cancel_action()
	if mode == "infection":
		var win_cue: String = catalog.infected.sounds["human_win" if side == "human" else "infected_win"]
		if bio.enabled(): bio.announce(win_cue)
		else: _play_sound(player,win_cue)
	elif CUES.has(side):
		_broadcast(CUES[side],0.85 if device_status == "exploded" else 0.0)
	if menu.screen in ["shop","infection_class"]: menu.close()

func say(text: String) -> void:
	notice = text
	notice_time = 2.5

func _update_hud() -> void:
	if phase=="killcam": return
	if local == null: return
	var viewed := _viewed_fighter()
	var viewer := watched_bot if is_instance_valid(watched_bot) else player
	var seconds := maxf(0,survival.MATCH_SECONDS-elapsed) if mode=="survival" else (device_time if device_status == "planted" else time_left)
	if stage.to_int() >= 10:
		hud.contacts.clear()
		for other in state_by_body:
			if mode!="survival" and other != viewer and state_by_body[other].faction == local.faction and state_by_body[other].hp > 0:
				hud.add_contact(viewer.to_local(other.global_position),false)
		if mode == "objective":
			for site in sites: hud.add_contact(viewer.to_local(site.get_center()),true)
	hud.queue_redraw()
	hud.set_weapon_state(viewed.clips[viewed.active],viewed.spare(),viewed.definition().slot not in ["melee","grenade"],
		local.hp > 0 and _can_buy(player),ceili(seconds),viewed.hp,viewed.armor,viewed.cash)
	hud.winter_map=mode=="survival" and not map_open and phase=="active" and local.hp>0
	var cold:=clampf((45.0-survival.events.temperature.get(player,100.0))/45.0,0,1)
	hud.frost.visible=hud.winter_map and cold>0 and not bag_panel.visible
	if hud.frost.visible: hud.frost.material.set_shader_parameter("cold",cold)
	if hud.winter_map and not mini_terrain_ready and is_instance_valid(survival.district):
		_build_abstract_terrain(mini_terrain)
		mini_terrain_ready = true
	if map_id!="winter": hud.supply_offsets.clear()
	if hud.winter_map and Time.get_ticks_msec()>=mini_refresh:
		mini_refresh=Time.get_ticks_msec()+200
		mini_camera.position=player.position+Vector3.UP*620
		if map_id=="winter":
			hud.supply_offsets.clear()
			for item in drops:
				var p: Vector3=item.node.position
				if p.distance_squared_to(player.position)<40000:
					hud.supply_offsets.append(Vector2(p.x,p.z))
		mini_view.render_target_update_mode=SubViewport.UPDATE_ONCE
	hud.map_contacts.clear()
	if hud.winter_map:
		var rival := survival.tracked(self,player)
		if rival: hud.map_contacts.append(Vector2(rival.position.x-player.position.x,rival.position.z-player.position.z)*2)
	hud.map_player=player.global_position
	hud.map_yaw=player.rotation.y
	hud.map_destination=survival_destination
	hud.squad.clear()
	hud.chat=survival.radio.history
	hud.channel=survival.story.channel(self)
	hud.countdown=survival.raid.countdown
	if hud.winter_map:
		for b in state_by_body:
			var ally: Fighter=state_by_body[b]
			if b!=player and ally.hp>0 and ally.faction==local.faction:
				hud.squad.append({"icon":hud.portrait(catalog.roles[ally.role_id]),"offset":Vector2(b.position.x-player.position.x,b.position.z-player.position.z)*2,"down":survival.story.down.has(b)})
	hud.exit_offsets.clear()
	if mode=="survival":
		hud.exit_color=survival.raid.OPEN_COLOR if survival.raid.is_open(self) else survival.raid.LOCKED_COLOR
		for p in survival.raid.exits:
			hud.exit_offsets.append(Vector2(p.x-player.position.x,p.z-player.position.z)*2)
	var scoped := not live_watch and not map_open and local.hp > 0 and local.zoom_level > 0 and sight.texture != null and not third_person_mode
	sight.visible = scoped
	sight_back.visible = scoped
	sight_right.visible = scoped
	sight_top.visible = scoped
	sight_bottom.visible = scoped
	weapon_overlay.visible = viewed.hp > 0 and not scoped and not third_person_mode and not map_open
	hud.visible = not map_open
	weapon_icon.visible = local.hp > 0 and not menu.visible and not local.infected
	if scoped:
		var size := get_viewport().get_visible_rect().size
		var d := minf(size.x,size.y) * (0.875 if local.active=="awp" else 1.0)
		sight.size = Vector2(d,d)
		sight.position = (size-sight.size)/2
		sight_back.size = Vector2(sight.position.x,size.y)
		sight_right.size = sight_back.size
		sight_right.position = Vector2(size.x-sight_back.size.x,0)
		sight_top.size = Vector2(d,sight.position.y)
		sight_top.position = Vector2(sight.position.x,0)
		sight_bottom.size = sight_top.size
		sight_bottom.position = Vector2(sight.position.x,size.y-sight.position.y)
	crosshair.visible = viewed.hp > 0 and not scoped and not third_person_mode and not menu.visible and not map_open
	if map_open and local.hp <= 0:
		_set_map_view(false)
	if map_open:
		marks.queue_redraw()
		map_hint.text = "左键拖动　滚轮缩放　[M] 关闭"
		if mode=="survival" and phase=="active":
			var wait := ceili(survival.blink_at-elapsed)
			var action := "瞬移冷却 %ds"%wait if wait>0 else "黄点为 200 米内物资　左键标记／选瞬移点　[X] 瞬移"
			map_hint.text += "\n"+survival.scan_label(self)+"　"+action+"　"+survival.blink_note
	if scoreboard.visible and Time.get_ticks_msec() >= board_refresh:
		_fill_scoreboard()
	var scoreline := "CT %d  :  %d T" % [score.CT,score.T]
	if mode == "infection": scoreline = "人类 %d  :  %d 感染者" % [score.human,score.infected]
	var hint := str(local.definition().name)
	if local.definition().has("launcher") and local.active != "m79":
		hint += "　榴弹 %d" % int(local.launcher_rounds.get(local.active,0))
		hint += "　右键切换枪弹／榴弹"
	if local.definition().special in ["launcher","dual_mode"] and not _optic_levels().is_empty(): hint += "　中键瞄准"
	if local.infected:
		hint = "感染者"
		if bio.enabled() and local.custom_id == "":
			hint = "%s Lv.%d　进化 %d/10　[G] 技能 %s" % [bio.entry(local).name,local.bio_level,local.evolution,("%d 秒" % ceili(local.skill_wait)) if local.skill_wait > 0 else "就绪"]
	elif bio.enabled() and local.hero: hint = "英雄　"+hint
	if bio.enabled() and local.custom_id != "":
		hint = "自定义 · ZP "+str(bio.data.custom[local.custom_id].name_label)+("　[G] 跃击" if local.custom_id == "nemesis" else "")
	if bio.enabled() and not local.infected and not bio.supplies.is_empty():
		hint += "　补给 %.0fm" % player.position.distance_to(bio.nearest_box(player))
	if phase == "freeze": hint += "　准备 %d 秒" % ceili(-elapsed) + ("　[B] 购买" if mode != "survival" else "")
	elif mode == "survival" and phase == "active" and local.hp>0:
		hint += survival.district.city.hint(player.position,player) if is_instance_valid(survival.district) else "　[F] 门 / 手电筒"
		hint += "　补给 %d 秒　" % ceili(survival.next_wave-elapsed)+survival.scan_label(self)
	elif phase == "finished": hint = ("平局" if winner == "平局" else winner+" 胜")+"  ·  "+reason
	elif local.hp <= 0: hint = "观战　%s" % catalog.roles[viewed.role_id].name if is_instance_valid(watched_bot) else "已阵亡"
	elif mode == "infection" and not bio_started: hint += "　感染倒计时 %d" % ceili(20-elapsed)
	elif device_status == "planted": hint += "　目标已激活　CT 靠近后按住 E 解除"
	elif carrier == player: hint += "　携带任务道具　[5] 取出　到目标区按住 E"
	elif device_status == "dropped": hint += "　任务道具已掉落"
	if mode=="survival" and survival_destination.is_finite() and local.hp>0:
		var offset := survival_destination-player.global_position
		var angle := wrapf(rad_to_deg(atan2(-offset.x,-offset.z)-player.rotation.y),-180,180)
		hint += "　导航 %s %.0fm" % ["←" if angle>20 else ("→" if angle< -20 else "↑"),offset.length()]
	if interacting == player:
		hint += "　%d%%" % clampi(roundi(100*progress/(_defuse_time() if device_status == "planted" else 3)),0,100)
	if mode == "objective" and phase == "active" and local.hp > 0:
		var poi := device_position if device_status in ["planted","dropped"] else _site_center(0)
		var offset := poi-player.position
		var angle := wrapf(rad_to_deg(atan2(-offset.x,-offset.z)-player.rotation.y),-180,180)
		if absf(offset.y) > 2.5: hint += "　上层" if offset.y > 0 else "　下层"
		hint += "　%s %.0fm" % ["←" if angle > 20 else ("→" if angle < -20 else "↑"),offset.length()]
	if live_watch:
		hint = "队友视角　%s　本人 HP %d　[左键] 换人　[空格] 视角　[N] 返回" % [catalog.roles[viewed.role_id].name,local.hp]
	var round_label := "15 分钟" if mode=="survival" else ("%d / %d" % [round_number,menu.round_limit] if stage.to_int() >= 7 else str(round_number))
	var text := "%s   /   第 %s 回合   /   %s\n%s" % [MODE_NAMES[mode],round_label,scoreline,hint]
	if ai_paused: text += "　[P] AI 已暂停"
	if notice_time > 0: text += "\n"+notice
	if mode=="survival":
		text="生存歼灭　存活 %d　%s\n%s"%[_survivors(),survival.raid.schedule(self),hint]
		if phase=="active": text+="\n"+survival.raid.hint(self)+("　僵尸 %ds"%ceili(60-elapsed) if elapsed<60 else "　僵尸 %d"%survival.horde.living.size())
		if phase=="active":
			text+="　[Z] 无线电　"+survival.story.hint(self)
			var event_hint:=survival.events.hint(self)
			if event_hint!="": text+="\n"+event_hint
		if survival.allies.pending:
			var applicant := survival.allies.pending
			text+="\n%s 持刀请求投奔 · %.0f 米　[Y] 收留　[U] 拒绝"%[catalog.roles[state_by_body[applicant].role_id].name,player.position.distance_to(applicant.position)]
		if notice_time>0: text+="\n"+notice
	banner.text = "" if map_open else text
