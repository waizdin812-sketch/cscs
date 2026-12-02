extends CanvasLayer

signal start_requested(mode: String, role_id: String)
signal buy_requested(id: String)
signal resume_requested
signal lobby_requested

var panel := PanelContainer.new()
var title := Label.new()
var description := Label.new()
var footer := HBoxContainer.new()
var top := HBoxContainer.new()
var grid := GridContainer.new()
var info := Label.new()
var modes := ["duel","objective","infection"]
var mode := "objective"
var team := "CT"
var catalog: Dictionary
var selected_role := "gsg9"
var category := ""
var screen := ""
var scroll := ScrollContainer.new()
var preview := TextureRect.new()
var fighter
var allowed := false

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
	margin.add_child(box)
	box.add_theme_constant_override("separation", 9)
	title.add_theme_font_size_override("font_size", 26)
	title.modulate = Color("#ebcd84")
	box.add_child(title)
	box.add_child(description)
	box.add_child(top)
	var row := HBoxContainer.new()
	box.add_child(row)
	row.add_child(scroll)
	scroll.custom_minimum_size = Vector2(494, 218)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.add_child(grid)
	grid.columns = 2
	row.add_child(preview)
	preview.custom_minimum_size = Vector2(130, 130)
	preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	box.add_child(info)
	box.add_child(footer)

func button(parent: Container, caption: String, callback: Callable) -> Button:
	var b := Button.new()
	b.text = caption
	b.pressed.connect(callback)
	parent.add_child(b)
	return b

func clear(parent: Node) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()

func reset() -> void:
	for row in [top, grid, footer]:
		clear(row)
	scroll.scroll_vertical = 0
	preview.texture = null
	info.text = ""
	visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func lobby() -> void:
	screen = "lobby"
	reset()
	title.text = "本地游戏   /   cf_dust"
	description.text = "选择比赛和角色"
	var captions := {"duel":"歼灭 · 1 对 1", "objective":"爆破 · 2 对 2", "infection":"生化 · 4 人"}
	for key in modes:
		button(top, captions[key], select_mode.bind(key)).disabled = mode == key
	for side in ["CT","T"]:
		button(top, side, select_team.bind(side)).disabled = team == side
	for id in catalog.roles:
		var entry: Dictionary = catalog.roles[id]
		if entry.team == team:
			button(grid, entry.name, select_role.bind(id)).custom_minimum_size.x = 196
	select_role(selected_role)
	button(footer, "开始比赛", func(): start_requested.emit(mode, selected_role))
	button(footer, "退出游戏", func(): get_tree().quit())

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
	var entry: Dictionary = catalog.roles[id]
	info.text = "%s   ·   %s   ·   %s" % [entry.team, entry.name, id]
	var path := str(entry.get("preview", ""))
	preview.texture = load(path) if path != "" else null

func shop(state, can_buy: bool, message := "") -> void:
	screen = "shop"
	fighter = state
	allowed = can_buy
	reset()
	title.text = "购买装备   /   $%d" % fighter.cash
	description.text = "%s   ·   %s" % [fighter.team, "购买区" if can_buy else "当前无法购买"]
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
		if w.slot == "objective" or id == "knife" or w.team not in ["both", fighter.team] or (category != "" and category != w.category):
			continue
		var b := button(grid, "%s  $%d" % [w.name, w.price], func(): buy_requested.emit(id))
		b.custom_minimum_size.x = 210
		var show_preview := func():
			preview.texture = load(w.preview) if w.get("preview","") != "" else null
		b.mouse_entered.connect(show_preview)
		b.focus_entered.connect(show_preview)
		b.tooltip_text = fighter.purchase_error(id, allowed)
		b.disabled = b.tooltip_text != ""
	info.text = message
	button(footer, "护甲  $650", func(): buy_requested.emit("@armor"))
	button(footer, "补充弹药  $%d" % fighter.ammo_box()[1], func(): buy_requested.emit("@ammo"))
	if fighter.team == "CT": button(footer, "拆除工具  $200", func(): buy_requested.emit("@kit"))
	button(footer, "返回对局 [B]", func(): resume_requested.emit())

func pause_menu() -> void:
	screen = "pause"
	reset()
	title.text = "比赛暂停"
	description.text = "WASD 移动　1 / 2 / 3 切换武器　B 购买　R 换弹"
	info.text = "G 丢弃武器　E 拾取或执行任务　右键使用武器副功能"
	button(footer, "继续比赛", func(): resume_requested.emit())
	button(footer, "返回本地游戏", func(): lobby_requested.emit())

func close() -> void:
	screen = ""
	visible = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
