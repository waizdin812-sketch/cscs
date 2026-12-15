extends Control

const Inventory=preload("res://scripts/survival_inventory.gd")
const SLOTS:={"primary":"主武器 1","primary2":"主武器 2","secondary":"副武器","melee":"近战武器","grenade":"投掷物"}
var game
var portrait: TextureRect
var canvas:=Control.new()
var shade:=ColorRect.new()
var board:=Control.new()
const SAFE_PITCH:=62
var safe_board:=Control.new()
var totals:=Label.new()
var pack_actions:=VBoxContainer.new()
var loot_scroll:=ScrollContainer.new()
var stats: Array[Label]=[Label.new(),Label.new(),Label.new()]
var load_label:=Label.new()
var gear:=Control.new()
var chest:=Panel.new()
var chest_title:=Label.new()
var details:=VBoxContainer.new()
var ammo_popup:=PanelContainer.new()
var ghost:=Panel.new()
var ghost_art:=TextureRect.new()
var thumbnails:={}
var slots:={}
var drag:={}
var pitch:=72
var dims:=Vector2i.ZERO
var source_pos:=Vector2.ZERO

func panel_style(bg: Color,border: Color,width:=1) -> StyleBoxFlat:
	var style:=StyleBoxFlat.new()
	style.bg_color=bg
	style.border_color=border
	style.set_border_width_all(width)
	style.set_corner_radius_all(4)
	return style

func put(parent,c: Control,x: float,y: float,w: float,h: float) -> void:
	parent.add_child(c)
	c.position=Vector2(x,y)
	c.size=Vector2(w,h)

func label_in(parent,text: String,font_size:=15) -> Label:
	var label:=Label.new()
	label.text=text
	label.mouse_filter=MOUSE_FILTER_IGNORE
	label.add_theme_font_size_override("font_size",font_size)
	parent.add_child(label)
	return label

func button_in(parent,caption: String,action: Callable) -> Button:
	var b:=Button.new()
	b.text=caption
	b.focus_mode=FOCUS_NONE
	b.custom_minimum_size.y=32
	b.pressed.connect(action)
	parent.add_child(b)
	return b

func setup(g,model_view) -> void:
	game=g
	g.bag_panel.add_theme_stylebox_override("panel",StyleBoxEmpty.new())
	shade.color=Color(0.014,0.029,0.042,.48)
	add_child(shade)
	add_child(canvas)
	var main:=Panel.new()
	put(canvas,main,0,0,950,650)
	main.add_theme_stylebox_override("panel",panel_style(Color("#101c28f9"),Color("#486071")))
	for i in stats.size():
		var column:=stats[i]
		column.z_index=1
		put(canvas,column,10+75*i,12,75,46)
		column.add_theme_font_size_override("font_size",14)
		column.add_theme_color_override("font_color",Color("#c5e8ed"))
	portrait=model_view
	portrait.mouse_filter=MOUSE_FILTER_STOP
	portrait.tooltip_text="滚轮缩放 · 按住左键旋转 · 右键复位"
	portrait.gui_input.connect(preview_input)
	put(canvas,portrait,1,50,238,591)
	put(canvas,gear,240,15,225,482)
	put(canvas,g.bag_title,485,17,451,30)
	g.bag_title.add_theme_font_size_override("font_size",17)
	g.bag_title.clip_text=true
	canvas.add_child(board)
	board.draw.connect(_draw_cells)
	put(canvas,safe_board,342,510,SAFE_PITCH*2,SAFE_PITCH*2)
	safe_board.draw.connect(func():
		for i in 4:
			var r:=Rect2(Vector2(i%2,i/2)*SAFE_PITCH,Vector2.ONE*(SAFE_PITCH-2))
			safe_board.draw_rect(r,Color("#18373b"))
			safe_board.draw_rect(r,Color("#57a599"),false,1))
	var safe_label:=label_in(canvas,"安全箱",18)
	safe_label.position=Vector2(244,535)
	safe_label.modulate=Color("#83e2cd")
	label_in(canvas,"撤离失败\n仍可保留",13).position=Vector2(244,565)
	put(canvas,totals,485,595,448,42)
	totals.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	totals.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	totals.add_theme_color_override("font_color",Color("#f3d296"))
	put(canvas,load_label,485,418,450,25)
	load_label.add_theme_font_size_override("font_size",15)
	put(canvas,details,485,448,450,101)
	put(canvas,g.gift_target,485,555,320,36)
	g.gift_target.hide()
	g.gift_target.fit_to_longest_item=false
	var close:=button_in(canvas,"返回  [Tab]",g._toggle_bag)
	close.position=Vector2(811,554)
	close.size=Vector2(122,36)
	put(canvas,chest,962,0,306,650)
	chest.add_theme_stylebox_override("panel",panel_style(Color("#18232dfc"),Color("#ae956b")))
	put(chest,chest_title,12,16,280,40)
	chest_title.add_theme_color_override("font_color",Color("#ffda98"))
	chest_title.clip_text=true
	put(chest,pack_actions,12,60,282,96)
	put(chest,loot_scroll,10,65,288,530)
	loot_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	g.bag_grid.columns=4
	loot_scroll.add_child(g.bag_grid)
	label_in(chest,"拖入左侧背包  ·  单击快速拾取",15).position=Vector2(16,607)
	put(canvas,ammo_popup,484,202,451,337)
	ammo_popup.add_theme_stylebox_override("panel",panel_style(Color("#142432"),Color("#83a7b4"),6))
	ammo_popup.hide()
	canvas.add_child(ghost)
	ghost.mouse_filter=MOUSE_FILTER_IGNORE
	ghost.z_index=10
	ghost.draw.connect(draw_target)
	ghost.add_child(ghost_art)
	ghost.hide()
	get_viewport().size_changed.connect(arrange)
	visibility_changed.connect(cancel_drag)
	visibility_changed.connect(close_context)

func preview_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT and drag.is_empty():
		game.bag_pivot.rotation.y+=event.relative.x*.012
	elif event is InputEventMouseButton and event.pressed:
		var cam: Camera3D=game.bag_camera
		var full:=31.0 if game.local.role_id=="sas" else 29.0
		if event.button_index==MOUSE_BUTTON_RIGHT:
			cam.fov=full
			game.bag_pivot.rotation.y=0
		elif event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			cam.fov=clampf(cam.fov+(-3 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 3),10,full)
		cam.position.y=.79+(1-cam.fov/full)*.89

func arrange() -> void:
	var extent:=Vector2(1268 if chest.visible else 950,650)
	var screen:=get_viewport_rect().size
	var factor:=minf((screen.x-16)/extent.x,(screen.y-30)/extent.y)
	factor=minf(factor,screen.y/720.0)
	canvas.scale=Vector2.ONE*factor
	# Match the final physical pixels, even at fractional UI scales.
	var pixels:=(Vector2(238,591)*factor).round()
	portrait.size=pixels/factor
	portrait.position=(Vector2(1,50)*factor).round()/factor
	game.bag_viewport.size=Vector2i(pixels)
	game.bag_panel.size=extent*factor
	game.bag_panel.position=((screen-game.bag_panel.size)*.5).round()
	shade.position=-game.bag_panel.position
	shade.size=screen

func _draw_cells() -> void:
	for y in dims.y:
		for x in dims.x:
			var r:=Rect2(Vector2(x,y)*pitch,Vector2.ONE*(pitch-2))
			board.draw_rect(r,Color("#192b3a"))
			board.draw_rect(r,Color("#455968"),false,1)

func clear_children(parent) -> void:
	for c in parent.get_children():
		parent.remove_child(c)
		c.queue_free()

func _process(_delta: float) -> void:
	if not is_visible_in_tree() or game.local==null: return
	var f=game.local
	var events=game.survival.events
	stats[0].text="生命 %d\n体温 %d"%[f.hp,events.temperature.get(game.player,100)]
	stats[1].text="护甲 %d\n体力 %d%%"%[f.armor,roundi(events.stamina.get(game.player,100))]
	stats[2].text="头盔 %d\n$%d"%[f.helmet_hp,f.cash]
	var worth:=Inventory.carried(f,game.survival_bag,game.survival.homes.safe_for(game))
	totals.text="本局带入价值  $%d　　本局收获价值  $%d"%[f.entry_value,maxi(0,worth-f.entry_value)]
	var mass: float=events.mass(game,game.player)
	var limit: int=events.limit(game.player)
	load_label.text="负重  %.1f / %d kg"%[mass,limit]
	load_label.modulate=Color("#ffcb85") if mass>limit else Color("#c5e8ed")

func build(g) -> void:
	close_context()
	cancel_drag()
	ammo_popup.hide()
	clear_children(ammo_popup)
	clear_children(board)
	clear_children(safe_board)
	clear_children(pack_actions)
	clear_children(gear)
	clear_children(details)
	slots.clear()
	chest.visible=not g.opened_crate.is_empty()
	arrange()
	var f=g.local
	var bag: Array=g.survival_bag
	dims=Inventory.size_for(f.pack_perks)
	pitch=mini(86,mini(450/dims.x,360/dims.y))
	board.size=Vector2(dims*pitch)
	board.position=Vector2(709,236)-board.size*.5
	board.queue_redraw()
	var cells:=Inventory.layout(g.catalog,bag,f.pack_perks)
	for i in cells.size():
		var r: Rect2i=cells[i]
		item(board,Vector2(r.position*pitch),Vector2(r.size*pitch)-Vector2.ONE*2,bag[i],{"from":"bag","index":i},r.size.y>r.size.x)
	var safe: Array=g.survival.homes.safe_for(g)
	var protected_cells:=Inventory.layout(g.catalog,safe,Inventory.SAFE)
	for i in protected_cells.size():
		var r: Rect2i=protected_cells[i]
		item(safe_board,Vector2(r.position*SAFE_PITCH),Vector2(r.size*SAFE_PITCH)-Vector2.ONE*2,safe[i],{"from":"safe","index":i},r.size.y>r.size.x)
	for slot in SLOTS:
		var e:=Inventory.weapon_entry(f,f.slots[slot]) if f.slots.has(slot) else {}
		var panel:=item(gear,Vector2(0,slots.size()*98),Vector2(225,91),e,{"from":"slot","slot":slot})
		slots[slot]=panel
		var label:=label_in(panel,SLOTS[slot],14)
		label.position=Vector2(8,4)
		label.modulate=Color("#ffda98") if e.get("id")==f.active else Color("#a0bfcd")
	if chest.visible:
		var box: Dictionary=g.opened_crate
		chest_title.text="%s  ·  %d 件"%[box.owner,box.items.size()]+("  ＋ 铜钥匙" if box.get("key",false) else "")
		pack_actions.visible=box.has("pack")
		loot_scroll.position.y=160 if pack_actions.visible else 65
		loot_scroll.size.y=595-loot_scroll.position.y
		if pack_actions.visible:
			var frame:=Inventory.size_for(box.pack)
			var name_label:=label_in(pack_actions,"%s　%d × %d"%[g.survival.pack_name("fieldpack",box.pack),frame.y,frame.x])
			name_label.clip_text=true
			name_label.tooltip_text=name_label.text
			var row:=HBoxContainer.new()
			pack_actions.add_child(row)
			var swap:=button_in(row,"一键换包",g._loot_pack.bind(false))
			swap.disabled=box.pack==g.local.pack_perks
			swap.tooltip_text="只交换背包，双方的物品留在原处"
			var stow:=button_in(row,"收纳空包  2 × 2",g._loot_pack.bind(true))
			stow.disabled=not box.items.is_empty()
			label_in(pack_actions,"取空物品后可收纳" if stow.disabled else "背包已空，可以收纳",13)
		for e in box.items: item(g.bag_grid,Vector2.ZERO,Vector2(64,86),e,{"from":"chest"})
	g.bag_title.text="%s    %d × %d    %d / %d 格"%[g.survival.pack_name("fieldpack",f.pack_perks),dims.y,dims.x,Inventory.used(g.catalog,bag),dims.x*dims.y]
	label_in(details,"拖到边缘自动转向  ·  R 旋转  ·  右键操作")
	var row:=HBoxContainer.new()
	details.add_child(row)
	button_in(row,"自动整理",organize)
	if f.pack_perks: button_in(row,"换回标准背包",g._unequip_pack)
	var style:=Inventory.frame(f.pack_perks)
	if style: label_in(details,Inventory.PRODUCTS[style].detail,14)

func organize() -> void:
	game.survival_bag.assign(game.survival_bag.map(Inventory.loose))
	game._refresh_bag()

func art_in(art: TextureRect,extent: Vector2,turned: bool) -> void:
	art.mouse_filter=MOUSE_FILTER_IGNORE
	art.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.size=(Vector2(extent.y,extent.x) if turned else extent)-Vector2(8,8)
	art.pivot_offset=art.size*.5
	art.position=(extent-art.size)*.5
	art.rotation=PI*.5 if turned else 0.0

func item(parent,pos: Vector2,extent: Vector2,e: Dictionary,data: Dictionary,turned:=false) -> Panel:
	var panel:=Panel.new()
	put(parent,panel,pos.x,pos.y,extent.x,extent.y)
	panel.custom_minimum_size=extent
	var equipped: bool=data.from=="slot" and e.get("id")==game.local.active
	panel.add_theme_stylebox_override("panel",panel_style(Color("#1c3040") if parent==gear else Color("#29465a"),Color("#efbf74") if equipped else Color("#597887")))
	if e.is_empty(): return panel
	if Inventory.TREASURE.has(e.id):
		var color:=Color(Inventory.Collection.COLORS[Inventory.Collection.tier(e.id)])
		panel.add_theme_stylebox_override("panel",panel_style(Color("#142435").lerp(color,.18),color,2))
	data.entry=e
	data.turned=turned
	panel.tooltip_text=item_name(game,e)+"  ·  $%d"%Inventory.value(game.catalog,e)
	panel.mouse_default_cursor_shape=CURSOR_DRAG
	var art:=TextureRect.new()
	art.texture=texture(game,e)
	panel.add_child(art)
	var caption: bool=(parent!=board and parent!=safe_board) or extent.x>100 or not art.texture
	art_in(art,extent-Vector2(0,36 if parent==gear else (19 if caption and not turned else 0)),turned)
	if parent==gear: art.position.y+=18
	if caption:
		var name_label:=label_in(panel,Inventory.TREASURE[e.id][0] if Inventory.TREASURE.has(e.id) else item_name(game,e),12)
		name_label.clip_text=true
		name_label.size.x=extent.x-6
		name_label.position=Vector2(3,extent.y-20)
		name_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		name_label.add_theme_constant_override("outline_size",3)
	panel.gui_input.connect(begin.bind(data,panel))
	return panel

func begin(event: InputEvent,data: Dictionary,panel: Panel) -> void:
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_RIGHT and event.pressed:
		panel.accept_event()
		context(data)
		return
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and event.pressed:
		drag=data.duplicate(false)
		drag.source=panel
		source_pos=canvas.get_global_transform().affine_inverse()*panel.get_global_transform()*event.position
		ghost_art.texture=texture(game,data.entry)

func draw_target() -> void:
	if not drag.get("over_board",false): return
	var line:=Color(1,1,1,.27)
	var step:=SAFE_PITCH if drag.get("over_safe",false) else pitch
	for x in range(step,int(ghost.size.x),step):
		ghost.draw_line(Vector2(x,0),Vector2(x,ghost.size.y),line)
	for y in range(step,int(ghost.size.y),step):
		ghost.draw_line(Vector2(0,y),Vector2(ghost.size.x,y),line)

func cancel_drag() -> void:
	if is_instance_valid(drag.get("source")): drag.source.modulate.a=1
	drag={}
	ghost.hide()

func candidate(at: Vector2,d: Vector2i,turned: bool,auto: bool,grid_size:=Vector2i.ZERO) -> Rect2i:
	if grid_size==Vector2i.ZERO: grid_size=dims
	if auto and d.x!=d.y:
		var edge:=at.min(Vector2(grid_size)-at)
		if minf(edge.x,edge.y)<.85: turned=edge.x<edge.y
	if turned: d=Vector2i(d.y,d.x)
	var cell:=Vector2i((at-Vector2(d)*.5).round()).clamp(Vector2i.ZERO,(grid_size-d).max(Vector2i.ZERO))
	return Rect2i(cell,d)

func destination(pos: Vector2) -> Dictionary:
	var e: Dictionary=drag.entry
	var index: int=drag.get("index",-1)
	var invalid:={"valid":false,"box":Rect2(pos-Vector2(48,32),Vector2(96,64))}
	if drag.from=="bag" and (index>=game.survival_bag.size() or not is_same(game.survival_bag[index],e)): return invalid
	if drag.from=="slot" and (e.id=="knife" or game.local.slots.get(drag.slot)!=e.id): return invalid
	if drag.from=="safe":
		var safe: Array=game.survival.homes.safe_for(game)
		if index>=safe.size() or not is_same(safe[index],e): return invalid
	if safe_board.get_rect().has_point(pos):
		var shape:=Inventory.shape(game.catalog,e.id)
		if maxi(shape.x,shape.y)>2:
			return {"valid":false,"box":safe_board.get_rect()}
		var r:=candidate((pos-safe_board.position)/SAFE_PITCH,shape,drag.turned,not drag.get("manual",false),Vector2i(2,2))
		drag.turned=r.size.y>r.size.x
		var next:=Inventory.staged(game.catalog,game.survival.homes.safe_for(game),Inventory.SAFE,e,r,index if drag.from=="safe" else -1)
		return {"valid":not next.is_empty(),"safe":true,"cell":r,"box":Rect2(safe_board.position+Vector2(r.position*SAFE_PITCH),Vector2(r.size*SAFE_PITCH)-Vector2.ONE*2)}
	if board.get_rect().has_point(pos):
		var r:=candidate((pos-board.position)/pitch,Inventory.shape(game.catalog,e.id),drag.turned,not drag.get("manual",false))
		drag.turned=r.size.y>r.size.x
		return {"valid":Inventory.vacant(game.local,game.survival_bag,e.id,r,index if drag.from=="bag" else -1),"cell":r,"box":Rect2(board.position+Vector2(r.position*pitch),Vector2(r.size*pitch)-Vector2.ONE*2)}
	for slot in slots:
		var rect: Rect2=slots[slot].get_rect()
		rect.position+=gear.position
		if rect.has_point(pos):
			return {"valid":drag.from=="bag" and game._can_equip(index,slot),"slot":slot,"box":rect}
	return invalid

func commit(target: Dictionary) -> void:
	if not target.valid: return
	if target.get("safe",false) or drag.from=="safe":
		if drag.from=="chest":
			game._take_loot(drag.entry,true,target.cell,true)
			return
		if drag.from=="slot":
			game._stow_slot(drag.slot,drag.entry.id,target.cell,true)
			return
		game.survival.homes.transfer_safe(game,drag.from,drag.index,drag.entry,target.get("safe",false),target.cell)
		return
	if target.has("slot"):
		game._equip_bag_item(drag.index,target.slot)
		return
	match drag.from:
		"chest": game._take_loot(drag.entry,true,target.cell)
		"slot": game._stow_slot(drag.slot,drag.entry.id,target.cell)
		"bag":
			Inventory.pin_layout(game.local,game.survival_bag)
			Inventory.pin(drag.entry,target.cell,dims.x)
			game._refresh_bag()

func _input(event: InputEvent) -> void:
	if drag.is_empty(): return
	var pos: Vector2=canvas.get_global_transform_with_canvas().affine_inverse()*event.position if event is InputEventMouse else canvas.get_local_mouse_position()
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode!=KEY_R:
			cancel_drag()
			return
		drag.turned=not drag.turned
		drag.manual=true
	elif event is InputEventMouseMotion:
		if not ghost.visible and pos.distance_to(source_pos)<5: return
	elif event is InputEventMouseButton and not event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		if ghost.visible or pos.distance_to(source_pos)>=5: commit(destination(pos))
		elif drag.from=="bag": context(drag)
		elif drag.from=="chest": game._take_loot(drag.entry)
		cancel_drag()
		get_viewport().set_input_as_handled()
		return
	else: return
	var target:=destination(pos)
	drag.source.modulate.a=.12 if drag.from=="bag" else .55
	drag.over_board=target.has("cell")
	drag.over_safe=target.get("safe",false)
	ghost.queue_redraw()
	ghost.position=target.box.position
	ghost.size=target.box.size
	var hue:=Color("#57ffb2") if target.valid else Color("#ff6066")
	var style:=panel_style(Color(hue,.34),hue,3)
	style.shadow_color=Color(hue,.36)
	style.shadow_size=6
	ghost.add_theme_stylebox_override("panel",style)
	art_in(ghost_art,ghost.size,target.has("cell") and drag.turned)
	ghost.show()
	get_viewport().set_input_as_handled()

func texture(game,e: Dictionary) -> Texture2D:
	if game.survival.LABEL.has(e.id): return Inventory.icon(e.id,e.clip)
	var path: String=game.catalog.weapons[e.id].get("preview","")
	if path=="" or not ResourceLoader.exists(path): return null
	if not thumbnails.has(path):
		var cropped:=AtlasTexture.new()
		cropped.atlas=load(path)
		cropped.region=cropped.atlas.get_image().get_used_rect()
		thumbnails[path]=cropped
	return thumbnails[path]

func item_name(game,e: Dictionary) -> String:
	if game.survival.LABEL.has(e.id): return game.survival.pack_name(e.id,e.clip)
	return game.catalog.weapons[e.id].name

func choose_ammo(game,pack: Dictionary) -> void:
	clear_children(ammo_popup)
	var choices:=VBoxContainer.new()
	ammo_popup.add_child(choices)
	ammo_popup.show()
	label_in(choices,Inventory.SHOP[pack.id][0]+" · 选择目标",17)
	var scroll:=ScrollContainer.new()
	scroll.custom_minimum_size=Vector2(420,250)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	choices.add_child(scroll)
	var options:=VBoxContainer.new()
	options.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	scroll.add_child(options)
	var f=game.local
	for slot in ["primary","primary2","secondary"]:
		if not f.slots.has(slot): continue
		var id: String=f.slots[slot]
		var tag: String="手持" if f.active==id else {"primary":"主 1","primary2":"主 2","secondary":"副"}[slot]
		target(game,options,pack,Inventory.weapon_entry(f,id),tag,slot)
	var bag: Array=game.survival_bag
	for i in bag.size():
		if game.catalog.weapons.get(bag[i].id,{}).get("slot","") in ["primary","secondary"]:
			target(game,options,pack,bag[i],"包内 %d"%(i+1),"")
	if not options.get_child_count(): label_in(options,"暂无可补给的枪")
	button_in(choices,"取消",game._refresh_bag)

func target(game,options,pack: Dictionary,e: Dictionary,tag: String,slot: String) -> void:
	if not Inventory.matches_ammo(game.catalog,pack.id,e.id): return
	var w: Dictionary=game.catalog.weapons[e.id]
	var count: int=w.reserve if e.get("full",false) else e.get("reserve",0)
	var b:=button_in(options,"%s · %s　弹匣 %d　备弹 %d"%[tag,w.name,e.clip,count],game._apply_ammo.bind(pack,slot,e.id,e))
	b.disabled=not Inventory.needs_ammo(game.catalog,e)
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.tooltip_text=w.name

var actions: PopupMenu

func close_context() -> void:
	if is_instance_valid(actions):
		actions.hide()
		actions.queue_free()
	actions=null

func context(data: Dictionary) -> void:
	close_context()
	var e: Dictionary=data.entry
	var index: int=data.get("index",-1)
	actions=PopupMenu.new()
	add_child(actions)
	var callbacks: Array[Callable]=[]
	var option:=func(caption: String,action: Callable):
		actions.add_item(caption,callbacks.size())
		callbacks.append(action)
	match data.from:
		"bag":
			if Inventory.TREASURE.has(e.id):
				option.call("丢弃",game._discard_treasure.bind(index))
			else:
				option.call(("选择补给目标" if e.id in Inventory.AMMO.values() else "使用") if game.survival.LABEL.has(e.id) else "装备",game._equip_bag_item.bind(index))
			if game.survival.events.bank.near(game):
				option.call("银行暂存 · 仅撤离可带出",game.survival.events.bank.store.bind(game,e))
			option.call("出售  $%d"%Inventory.sale(game.catalog,e),game._sell_bag_item.bind(index))
			preload("res://scripts/survival_exchange.gd").options(game,actions,e)
			var recipients:=PopupMenu.new()
			recipients.name="Recipients"
			actions.add_child(recipients)
			for i in game.gift_target.item_count:
				recipients.add_item(game.gift_target.get_item_text(i).trim_prefix("赠送给 "),i)
				recipients.set_item_metadata(i,game.gift_target.get_item_metadata(i))
			if recipients.item_count:
				actions.add_submenu_item("赠送","Recipients",100)
				recipients.id_pressed.connect(func(i):
					if index<game.survival_bag.size() and is_same(game.survival_bag[index],e):
						game.survival.allies.recipient=recipients.get_item_metadata(i)
						game._gift(index))
			else:
				actions.add_item("赠送（暂无队友）",100)
				actions.set_item_disabled(actions.item_count-1,true)
		"chest": option.call("拾取",game._take_loot.bind(e))
		"slot","safe":
			if e.id=="knife":
				close_context()
				return
			option.call("放回背包",auto_move.bind(data.duplicate(false),false))
	if data.from!="safe" and Inventory.shape(game.catalog,e.id).x<=2 and Inventory.shape(game.catalog,e.id).y<=2:
		option.call("放入安全箱",auto_move.bind(data.duplicate(false),true))
	actions.id_pressed.connect(func(id):
		if data.from=="bag" and (index>=game.survival_bag.size() or not is_same(game.survival_bag[index],e)): return
		if id>=0 and id<callbacks.size(): callbacks[id].call())
	actions.position=Vector2i(get_viewport().get_mouse_position()) if actions.is_embedded() else DisplayServer.mouse_get_position()
	actions.popup()

func auto_move(data: Dictionary,to_safe: bool) -> void:
	var size:=Vector2i(2,2) if to_safe else dims
	var d:=Inventory.shape(game.catalog,data.entry.id)
	var items: Array=game.survival.homes.safe_for(game) if to_safe else game.survival_bag
	for shape in [d,Vector2i(d.y,d.x)]:
		for y in size.y-shape.y+1:
			for x in size.x-shape.x+1:
				var cell:=Rect2i(Vector2i(x,y),shape)
				if Inventory.staged(game.catalog,items,Inventory.SAFE if to_safe else game.local.pack_perks,data.entry,cell).is_empty(): continue
				drag=data
				commit({"valid":true,"cell":cell,"safe":to_safe})
				cancel_drag()
				return
	game.bag_title.text="没有连续的可用格子"
