extends CanvasLayer

signal start_requested(mode: String, role_id: String)
signal buy_requested(id: String)
signal resume_requested
signal lobby_requested

var panel := PanelContainer.new()
var title := Label.new()
var description := Label.new()
var footer := HBoxContainer.new()
var top := HFlowContainer.new()
var grid := GridContainer.new()
var info := Label.new()
var stage := 5
const Arenas = preload("res://scripts/arena_catalog.gd")

var detailed_hands := true
var lciay_base := false
var base_choice: CheckButton
var arena := "cf_dust"
var round_limit := 5
var start_cash := 800
var friendly_fire := false
var ct_players := 5
var t_players := 5
var survival_rule:="自由撤离"
var survival_players := 30
var radio_voice := true
var survival_roles := []
var homes
var warehouse: Control
var supplies
var spawn_region := "所有出生点"
var objective_players: int:
	get: return ct_players + t_players
	set(value):
		ct_players = value >> 1
		t_players = value - ct_players
var team_size: int:
	get: return objective_players >> 1
	set(value): objective_players = value * 2
const BOT_DIFFICULTIES := {"简单":"EASY", "普通":"NORMAL", "困难":"HARD", "专家":"EXPERT"}
var bot_difficulty := "普通"
var infection_players := 8
var custom_identity := ""
var match_options := HFlowContainer.new()
var modes := ["objective","infection"]
var mode := "objective"
var team := "CT"
var catalog: Dictionary
var selected_role := "gsg9"
var category := ""
var screen := ""
var scroll := ScrollContainer.new()
var preview := TextureRect.new()
var model_frame := PanelContainer.new()
var model_view := SubViewportContainer.new()
var model_viewport := SubViewport.new()
var model_pivot := Node3D.new()
var model_path := ""
var model_dragging := false
var fighter
var allowed := false
const MenuMusic = preload("res://scripts/menu_music.gd")
var music: MenuMusic
var music_started := false

func enable_music() -> void:
	music = MenuMusic.new()
	add_child(music)
	music.configure(catalog.menu_music)

func volume_control() -> void:
	if music == null:
		return
	var caption := Label.new()
	footer.add_child(caption)
	var slider := HSlider.new()
	slider.custom_minimum_size.x = 92
	slider.min_value = 0
	slider.max_value = 100
	slider.step = 1
	slider.value = roundf(music.level * 100)
	caption.text = "音乐 %d%%" % int(slider.value)
	footer.add_child(slider)
	slider.value_changed.connect(func(value):
		music.set_level(value / 100.0)
		caption.text = "音乐 %d%%" % int(value)
	)


const MENU_ART := "res://assets/ui/zbot_menu/"
var preview_frame := PanelContainer.new()
var original_role_order: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MENU_ART + "class_order.json"))

func _list_style(asset: String, tint := Color.WHITE) -> StyleBoxTexture:
	var style := StyleBoxTexture.new()
	style.texture = load(MENU_ART + asset + ".png")
	style.modulate_color = tint
	style.content_margin_left = 9
	style.content_margin_right = 9
	return style

func _ready() -> void:
	layer = 8
	var center := CenterContainer.new()
	add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	center.add_child(panel)
	panel.custom_minimum_size = Vector2(680, 420)
	var margin := MarginContainer.new()
	panel.add_child(margin)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 20)
	var box := VBoxContainer.new()
	var layout := HBoxContainer.new()
	margin.add_child(layout)
	layout.add_child(box)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.size_flags_stretch_ratio = 2.0
	model_frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row_layout_resize()
	get_viewport().size_changed.connect(row_layout_resize)
	box.add_theme_constant_override("separation", 9)
	title.add_theme_font_size_override("font_size", 26)
	title.modulate = Color("#ebcd84")
	box.add_child(title)
	box.add_child(description)
	box.add_child(top)
	box.add_child(match_options)
	var row := HBoxContainer.new()
	box.add_child(row)
	row.add_child(scroll)
	scroll.custom_minimum_size = Vector2(410, 218)
	scroll.follow_focus = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.add_child(grid)
	grid.columns = 2
	row.add_child(preview_frame)
	preview_frame.add_child(preview)
	preview.custom_minimum_size = Vector2(210, 218)
	preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	layout.add_child(model_frame)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	model_frame.add_child(model_view)
	model_view.custom_minimum_size = Vector2(210, 218)
	model_view.stretch = true
	model_view.gui_input.connect(_on_model_input)
	model_viewport.own_world_3d = true
	model_viewport.transparent_bg = true
	model_viewport.msaa_3d = Viewport.MSAA_4X
	model_viewport.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	model_view.add_child(model_viewport)
	var model_environment := WorldEnvironment.new()
	var environment_data := Environment.new()
	environment_data.background_mode = Environment.BG_CLEAR_COLOR
	environment_data.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment_data.ambient_light_color = Color("#d8dde2")
	environment_data.ambient_light_energy = 0.75
	model_environment.environment = environment_data
	model_viewport.add_child(model_environment)
	var model_light := DirectionalLight3D.new()
	model_light.rotation_degrees = Vector3(-35, 35, 0)
	model_light.light_energy = 1.1
	model_viewport.add_child(model_light)
	var model_camera := Camera3D.new()
	model_camera.position = Vector3(0.0, 0.84, 3.6)
	model_camera.fov = 32.0
	model_viewport.add_child(model_camera)
	model_viewport.add_child(model_pivot)
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(info)
	box.add_child(footer)

func row_layout_resize() -> void:
	panel.custom_minimum_size = (get_viewport().get_visible_rect().size - Vector2(24,24)).min(Vector2(1800,840))

func button(parent: Container, caption: String, callback: Callable) -> Button:
	var b := Button.new()
	b.text = caption
	if parent == grid:
		var texture := "blankslot_wpnmenu" if screen == "shop" else "blankslot_classmenu"
		b.add_theme_stylebox_override("normal", _list_style(texture))
		b.add_theme_stylebox_override("hover", _list_style(texture, Color(1.35, 1.35, 1.35)))
		b.add_theme_stylebox_override("disabled", _list_style(texture, Color(0.65, 0.65, 0.65)))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size.y = 26
		if screen in ["home","succession"]:
			b.custom_minimum_size=Vector2(194,38)
			b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			b.tooltip_text=caption
		b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	b.pressed.connect(callback)
	parent.add_child(b)
	return b

func clear(parent: Node) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()

func reset() -> void:
	if is_instance_valid(warehouse):
		warehouse.detach()
		warehouse=null
	match_options.hide()
	for row in [top, grid, footer, match_options]:
		clear(row)
	preview_frame.add_theme_stylebox_override("panel", _list_style("info_wpnmenu" if screen == "shop" else "info_classmenu"))
	model_frame.add_theme_stylebox_override("panel", _list_style("info_classmenu"))
	preview_frame.visible=screen not in ["home","succession","results"]
	model_frame.visible = screen == "lobby"
	scroll.scroll_vertical = 0
	preview.texture = null
	info.text = ""
	visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func lobby() -> void:
	if mode=="survival" and not selected_role in survival_roles and not survival_roles.is_empty(): selected_role=survival_roles[0]
	if music and not music_started:
		music.play()
		music_started = true
	var arenas := []
	for id in Arenas.MAPS:
		if stage >= int(Arenas.MAPS[id].get("min_stage", 0)) and mode in Arenas.MAPS[id].modes: arenas.append(id)
	if not arena in arenas: arena = arenas[0]
	screen = "lobby"
	reset()
	title.text = "本地游戏   /   " + arena
	description.text = "选择比赛和角色"
	var captions := {"survival":"生存歼灭", "objective":"爆破", "infection":"生化 · 4 人"}
	if stage >= 7: captions.objective = "爆破"
	if stage >= 8: captions.infection = "生化Ⅲ"
	for key in modes:
		button(top, captions[key], select_mode.bind(key)).disabled = mode == key
	for side in ([] if mode=="survival" else ["CT","T"]):
		button(top, side, select_team.bind(side)).disabled = team == side
	var role_ids: Array = original_role_order.get(team, []).duplicate()
	for id in catalog.roles:
		if id not in role_ids:
			role_ids.append(id)
	for id in role_ids:
		if not catalog.roles.has(id):
			continue
		var entry: Dictionary = catalog.roles[id]
		if (id in survival_roles if mode=="survival" else entry.team == team):
			var choice := button(grid, entry.name, select_role.bind(id))
			choice.set_meta("role_id", id)
			choice.tooltip_text = id
			choice.custom_minimum_size.x = 196
	if stage >= 7:
		match_options.show()
		if mode!="survival": _option("局数", [3,5,10,20], round_limit, func(v): round_limit = v)
		if mode != "survival": _option("初始资金", [800,3000,5000,8000,16000], start_cash, func(v): start_cash = v)
		if mode in ["objective","survival"]:
			if mode == "survival":
				survival_players=clampi(survival_players,1,survival_roles.size()+1)
				_population(survival_players, func(v): survival_players = v, "生存人数")
				description.text="含本人，最多 %d 人 · 1000 HP · 60 秒后出现僵尸 · 搜集 3 件或净赚 $600 · 4 个撤离点 05:00 开放"%(survival_roles.size()+1)
				_option("目标",["自由撤离","末日委托","极限寒冬","势力争霸","和平统一","财富战争","赏金猎人","城市霸主"],survival_rule,func(value): survival_rule=value)
				_option("出生区域",["所有出生点","荒野出生点","大厦出生点"],spawn_region,func(value): spawn_region=value)
			else:
				_population(ct_players, func(v): ct_players = v, "CT人数")
				_population(t_players, func(v): t_players = v, "T人数")
			if stage >= 13:
				_option("Bot 难度", BOT_DIFFICULTIES.keys(), bot_difficulty, func(v): bot_difficulty = v)
		if mode == "infection" and stage >= 8:
			_population(infection_players, func(v): infection_players = v)
		if stage >= 8:
			_option("地图", arenas, arena, func(v): arena = v; title.text = "本地游戏   /   " + arena)
	if stage >= 9 and mode == "infection" and catalog.get("bio",{}).has("custom"):
		var custom := OptionButton.new()
		footer.add_child(custom)
		var ids: Array = [""]
		ids.append_array(catalog.bio.custom.keys())
		custom.add_item("标准 NST 生化Ⅲ")
		for id in catalog.bio.custom:
			custom.add_item("自定义 · ZP " + catalog.bio.custom[id].name_label)
		custom.select(maxi(0,ids.find(custom_identity)))
		custom.item_selected.connect(func(index): custom_identity = ids[index])
	if stage >= 11:
		var quality := CheckButton.new()
		quality.text = "高清画质"
		quality.tooltip_text = "启用已重制的角色、M4A1 与地图局部素材"
		quality.button_pressed = detailed_hands
		top.add_child(quality)
		quality.toggled.connect(func(enabled: bool):
			detailed_hands = enabled
			if is_instance_valid(base_choice): base_choice.disabled = not enabled
			if selected_role=="lciay": load_role_model(catalog.roles.lciay)
		)
	if stage >= 14:
		base_choice = CheckButton.new()
		base_choice.text = "露西娅基础体"
		base_choice.button_pressed = lciay_base
		base_choice.disabled = not detailed_hands
		top.add_child(base_choice)
		base_choice.toggled.connect(func(enabled: bool):
			lciay_base = enabled
			if selected_role=="lciay": load_role_model(catalog.roles.lciay)
		)
	select_role(selected_role)
	var friendly := CheckButton.new()
	friendly.text = "友军伤害"
	friendly.button_pressed = friendly_fire
	friendly.toggled.connect(func(enabled): friendly_fire = enabled)
	if mode!="survival": top.add_child(friendly)
	else: friendly.free()
	if mode=="survival":
		var voice := CheckButton.new()
		voice.text="中文无线电"
		voice.button_pressed=radio_voice
		voice.tooltip_text="内置普通话语音，关闭后保留字幕。"
		voice.toggled.connect(func(value): radio_voice=value)
		top.add_child(voice)
		button(footer,"我的家园 · 仓库",func(): homes.open(self))
	button(footer, "开始比赛", func(): start_requested.emit(mode, selected_role)).disabled=mode=="survival" and survival_roles.is_empty()
	if stage >= 36:
		var island := button(footer, "XXXX · 海岛漫游", _enter_island)
		island.tooltip_text = "自由探索群岛  ·  Tab 选地点  ·  F 开关门 / 飞行  ·  Esc 返回大厅"
	button(footer, "退出游戏", func(): get_tree().quit())
	volume_control()

func _enter_island() -> void:
	description.text = "正在加载海岛…"
	if music:
		music.stop()
	await get_tree().process_frame
	if get_tree().change_scene_to_file("res://island/scenes/island.tscn") != OK:
		description.text = "海岛加载失败，请检查地图资源。"
		if music:
			music.play()


func _population(current: int, select: Callable, label := "总人数") -> void:
	var caption := Label.new()
	caption.text = label
	match_options.add_child(caption)
	var count := SpinBox.new()
	count.min_value = 2 if label=="总人数" or (label=="生存人数" and survival_roles.size()>1) else 1
	count.max_value = survival_roles.size()+1 if label == "生存人数" else 32
	count.value = current
	count.get_line_edit().select_all_on_focus = true
	count.value_changed.connect(func(value): select.call(int(value)))
	match_options.add_child(count)

func _option(label: String, values: Array, current: Variant, select: Callable) -> void:
	var caption := Label.new()
	caption.text = label
	match_options.add_child(caption)
	var options := OptionButton.new()
	match_options.add_child(options)
	for value in values: options.add_item("北欧雪原 · 冬" if str(value) == "winter" else ("铸造街区" if str(value) == "foundry" else str(value)))
	options.select(values.find(current))
	options.item_selected.connect(func(index): select.call(values[index]))

func results(sides: Array, left: int, right: int) -> void:
	screen = "results"
	reset()
	title.text = "比赛结束"
	description.text = "%s  %d  —  %d  %s" % [sides[0], left, right, sides[1]]
	info.text = "平局" if left == right else "%s 获胜" % sides[0 if left > right else 1]
	button(footer, "返回本地游戏", func(): lobby_requested.emit())
	volume_control()

func select_mode(value: String) -> void:
	mode = value
	lobby()

func select_team(value: String) -> void:
	team = value
	for id in catalog.roles:
		if catalog.roles[id].team == team:
			selected_role = id
			break
	lobby()

func select_role(id: String) -> void:
	selected_role = id
	if is_instance_valid(base_choice): base_choice.visible = id == "lciay"
	for item in grid.get_children():
		if item.has_meta("role_id"):
			item.add_theme_color_override("font_color", Color("#ebcd84") if item.get_meta("role_id") == id else Color.WHITE)
	var entry: Dictionary = catalog.roles[id]
	info.text = entry.name if mode=="survival" else "%s   ·   %s   ·   %s" % [entry.team, entry.name, id]
	var path := str(entry.get("preview", ""))
	preview.texture = load(path) if path != "" else null
	load_role_model(entry)

func character_path(entry: Dictionary, personal: bool) -> String:
	var path:=str(entry.get("model",""))
	var id:=str(entry.get("id",""))
	if not detailed_hands or stage<11 or path!="res://assets/catalog/players/%s.glb"%id: return path
	if id=="lciay":
		const Lod=preload("res://scripts/lciay_lod.gd")
		var base:=personal and lciay_base
		if stage>=19 and not base: return preload("res://assets/catalog/characters/character_models.gd").LCIAY
		if stage>=15: return Lod.PHASE15_BASE if base else Lod.PHASE15_UNIFORM
		if stage>=14 and base: return Lod.BASE
		Lod.prepare()
		return Lod.NEAR
	if id in ["jennifer","gsg9"]: return "res://assets/hd/%s_hands.glb"%id
	return path

func load_role_model(entry: Dictionary) -> void:
	var path := character_path(entry,true)
	if path == model_path:
		return
	model_path = path
	for child in model_pivot.get_children():
		model_pivot.remove_child(child)
		child.queue_free()
	populate_preview(model_pivot,entry,path)
	model_pivot.rotation.y = 0.0

func populate_preview(pivot: Node3D,entry: Dictionary,path: String) -> void:
	if path == "" or not ResourceLoader.exists(path):
		return
	var scene := load(path) as PackedScene
	if scene == null:
		return
	var model := preload("res://scripts/studio_pose.gd").instantiate_model(scene)
	model.rotation.y = -PI * 0.5
	model.position.y = 36.0 * 0.0254
	pivot.add_child(model)
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		mesh.lod_bias=8.0
		# Only override preview instances. World actors must still darken at night.
		for i in mesh.get_surface_override_material_count():
			var mat:=mesh.get_active_material(i) as ShaderMaterial
			if not mat or mat.shader not in [preload("res://assets/catalog/characters/character_color.gdshader"),preload("res://assets/catalog/characters/lciay/shoulder.gdshader")]: continue
			var preview_mat:=mat.duplicate() as ShaderMaterial
			preview_mat.set_shader_parameter("studio_preview",true)
			mesh.set_surface_override_material(i,preview_mat)
	preload("res://scripts/studio_pose.gd").male_pose(model,path.get_file().get_basename())
	var players := model.find_children("*", "AnimationPlayer", true, false)
	if not players.is_empty():
		var animation := players[0] as AnimationPlayer
		var idle := str(entry.get("animations", {}).get("idle", "idle1"))
		if animation.has_animation(idle):
			animation.play(idle)

func _on_model_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		model_dragging = event.pressed
	elif event is InputEventMouseMotion and model_dragging:
		model_pivot.rotation.y += event.relative.x * 0.01

func shop(state, can_buy: bool, message := "") -> void:
	screen = "shop"
	fighter = state
	allowed = can_buy
	reset()
	title.text = "购买装备   /   $%d" % fighter.cash
	description.text = "%s   ·   %s" % [fighter.team, "购买区" if can_buy else "当前无法购买"]
	if mode=="survival":
		title.text="战地补给   /   $%d"%fighter.cash
		description.text="购买后放入背包，按 Tab 选择使用或赠送"
		info.text=message
		for id in supplies.Inventory.SHOP:
			var product: Array=supplies.Inventory.SHOP[id]
			var b:=button(grid,"%s  $%d"%[product[0],product[1]],func():buy_requested.emit(id))
			b.custom_minimum_size=Vector2(200,62)
			b.icon=supplies.Inventory.icon(id,0)
			b.add_theme_constant_override("icon_max_width",48)
			b.tooltip_text=product[3]
			b.disabled=not allowed or fighter.cash<product[1]
			b.mouse_entered.connect(func():preview.texture=b.icon)
		button(footer,"返回对局 [B]",func():resume_requested.emit())
		return
	var choices := OptionButton.new()
	top.add_child(choices)
	var categories := [""]
	for w in catalog.weapons.values():
		if w.slot != "objective" and not w.category in categories:
			categories.append(w.category)
	for c in categories:
		var labels := {"":"全部类别","pistol":"手枪","rifle":"步枪","smg":"冲锋枪","sniper":"狙击步枪","machinegun":"机枪","shotgun":"霰弹枪","melee":"近战","grenade":"投掷物"}
		choices.add_item(labels.get(c,c))
	choices.select(maxi(0,categories.find(category)))
	choices.item_selected.connect(func(i): category = categories[i]; shop(fighter, allowed))
	for id in catalog.weapons:
		var w: Dictionary = catalog.weapons[id]
		if w.slot == "objective" or (id == "knife" and stage < 7) or w.team not in ["both", fighter.team] or (category != "" and category != w.category):
			continue
		var b := button(grid, "%s  $%d" % [w.name, w.price], func(): buy_requested.emit(id))
		b.custom_minimum_size.x = 194
		var show_preview := func():
			preview.texture = load(w.preview) if w.get("preview","") != "" else null
		b.mouse_entered.connect(show_preview)
		b.focus_entered.connect(show_preview)
		b.tooltip_text = fighter.purchase_error(id, allowed)
		b.disabled = b.tooltip_text != ""
	info.text = message
	if stage >= 7:
		match_options.show()
		button(match_options, "防弹衣与头盔  $1000", func(): buy_requested.emit("@helmet"))
		button(match_options, "夜视镜  $1250", func(): buy_requested.emit("@night"))
		if fighter.team == "CT":
			button(match_options, "战术盾牌  $2200", func(): buy_requested.emit("@shield"))
	if fighter.definition().has("launcher") and fighter.active != "m79":
		button(match_options,"榴弹  $300",func(): buy_requested.emit("@launcher"))
		if fighter.active=="m4a1_m203": button(match_options,"气体弹  $500",func(): buy_requested.emit("@gas"))
	button(footer, "护甲  $650", func(): buy_requested.emit("@armor"))
	button(footer, "补充弹药  $%d" % fighter.ammo_box()[1], func(): buy_requested.emit("@ammo"))
	if fighter.team == "CT": button(footer, "拆除工具  $200", func(): buy_requested.emit("@kit"))
	button(footer, "返回对局 [B]", func(): resume_requested.emit())

func pause_menu() -> void:
	screen = "pause"
	reset()
	title.text = "比赛暂停"
	description.text = "WASD 移动　1 至 5 切换装备　B 购买　R 换弹"
	info.text = "G 丢弃武器　E 拾取或执行任务　右键使用武器副功能"
	if stage >= 7: info.text += "　J 夜视　N 队友视角"
	if mode=="survival":
		description.text="目标 · "+survival_rule+"　　搜集 3 件或净赚 $600，开局满 5 分钟开放 4 个撤离点，按 M 查看"
		info.text="F 开箱 / 救援 / 互动　Tab 背包　C 侦测　Z 无线电　N 队友视角　E 按住撤离\n公共频道 · 1 招募　2 停战　3 集合　　Y 同意　U 拒绝　L 上下车\n返回大厅时仅保留安全箱中的物资。"
	if mode == "infection" and stage >= 8: info.text += "　F 感染技能"
	button(footer, "继续比赛", func(): resume_requested.emit())
	button(footer, "返回本地游戏", func(): lobby_requested.emit())
	volume_control()

func close() -> void:
	screen = ""
	visible = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func choose_infection_class(classes: Dictionary, select: Callable) -> void:
	screen = "infection_class"
	reset()
	title.text = "选择感染类别"
	description.text = "本次感染的外形和技能随类别改变"
	var labels := {"deimos":"震荡缴械","speed":"隐身","tank":"暴走","heavy":"陷阱","pc":"烟雾","heal":"治疗"}
	for id in ["deimos","tank","speed","heavy","pc","heal"]:
		button(grid, "%s　%s" % [classes[id].name,labels[id]], select.bind(id))
	button(footer, "保留已分配类别", close)
