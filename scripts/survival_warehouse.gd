extends Control

const Inv=preload("res://scripts/survival_inventory.gd")
const Prep=preload("res://scripts/survival_preparation.gd")
const GOLD:=Color("#f4ce85")
const MINT:=Color("#7ae2c4")
const MUTED:=Color("#a1b5c3")
const WIDTH:=1200.0
const HEIGHT:=460.0
var menu
var db
var prep: Prep
var home: Dictionary
var canvas:=Control.new()
var strip:=Control.new()
var detail:=Control.new()
var cards:=GridContainer.new()
var scroll:=ScrollContainer.new()
var filters:={}
var zones:={}
var grids:={}
var marks:=[]
var tiles:={}
var icons:={}
var original_parent: Control
var toggle: Button
var sell: Button
var secure: Button
var moving: Tween
var drag:={}
var ghost:=TextureRect.new()
var highlight:=Panel.new()
var start:=Vector2.ZERO
var turned:=false

func place(parent: Control,c: Control,x,y,w,h) -> void:
	parent.add_child(c)
	c.position=Vector2(x,y)
	c.size=Vector2(w,h)

func style(fill: Color,line: Color) -> StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=fill
	s.border_color=line
	s.set_border_width_all(1)
	s.set_corner_radius_all(5)
	return s

func frame(parent: Control,x,y,w,h,fill:="#132332",line:="#405464") -> Panel:
	var c:=Panel.new()
	place(parent,c,x,y,w,h)
	c.add_theme_stylebox_override("panel",style(Color(fill),Color(line)))
	return c

func label(parent: Control,text: String,x,y,w,h,color:=MUTED,px:=15) -> Label:
	var l:=Label.new()
	l.mouse_filter=MOUSE_FILTER_IGNORE
	l.text=text
	l.clip_text=true
	l.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size",px)
	l.add_theme_color_override("font_color",color)
	place(parent,l,x,y,w,h)
	return l

func setup(m,houses) -> void:
	menu=m
	db=houses
	prep=db.prep
	home=db.home("player")
	var row: Control=menu.scroll.get_parent()
	row.hide()
	var box: Container=row.get_parent()
	box.add_child(self)
	box.move_child(self,row.get_index()+1)
	size_flags_vertical=SIZE_EXPAND_FILL
	clip_contents=true
	resized.connect(arrange)
	add_child(canvas)
	canvas.add_child(strip)
	frame(strip,0,0,473,HEIGHT,"#0f1b26")
	var tabs:=HBoxContainer.new()
	place(strip,tabs,9,7,455,32)
	tabs.add_theme_constant_override("separation",2)
	for category in ["全部","主武器","副武器","装备","防具","补给","藏品","估价"]:
		var filter: Button=menu.button(tabs,category,filter_by.bind(category))
		filter.add_theme_font_size_override("font_size",14)
		filter.size_flags_horizontal=SIZE_EXPAND_FILL
		filters[category]=filter
	place(strip,scroll,9,47,456,406)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	cards.columns=4
	cards.add_theme_constant_override("h_separation",5)
	cards.add_theme_constant_override("v_separation",6)
	scroll.add_child(cards)
	var model:=frame(strip,482,0,214,HEIGHT,"#12212e")
	original_parent=menu.model_frame.get_parent()
	menu.model_frame.reparent(model,false)
	menu.model_frame.position=Vector2(2,2)
	menu.model_view.custom_minimum_size=Vector2(180,180)
	menu.model_frame.size=Vector2(210,422)
	menu.model_frame.show()
	menu.load_role_model(menu.catalog.roles[menu.selected_role])
	label(model,menu.catalog.roles[menu.selected_role].name,7,423,200,32,GOLD,18).horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	strip.add_child(detail)
	detail.position=Vector2(706,0)
	canvas.add_child(highlight)
	canvas.add_child(ghost)
	highlight.mouse_filter=MOUSE_FILTER_IGNORE
	ghost.mouse_filter=MOUSE_FILTER_IGNORE
	ghost.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	ghost.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ghost.modulate.a=.8
	cancel()
	var amount:=SpinBox.new()
	amount.prefix="带入 $"
	amount.custom_minimum_size.x=143
	amount.max_value=home.cash
	amount.value=db.wallet
	amount.value_changed.connect(func(v): db.wallet=int(v))
	menu.top.add_child(amount)
	toggle=menu.button(menu.footer,"战前准备",expand)
	toggle.add_theme_color_override("font_color",GOLD)
	secure=menu.button(menu.footer,"存入安全箱",func():db.store_selection(menu,marks.duplicate()))
	sell=menu.button(menu.footer,"出售所选…",func():db.community.confirm_sale(db,menu,marks.duplicate()))
	menu.button(menu.footer,"全部卸下",unload_all)
	menu.button(menu.footer,"管理与预设",manage)
	refresh()
	arrange()

func detach() -> void:
	if moving: moving.kill()
	cancel()
	menu.model_frame.reparent(original_parent,false)
	menu.model_view.custom_minimum_size=Vector2(210,218)
	menu.scroll.get_parent().show()
	get_parent().remove_child(self)
	queue_free()

func arrange() -> void:
	if size.x<=0 or size.y<=0: return
	var factor:=minf(size.x/WIDTH,size.y/HEIGHT)
	canvas.scale=Vector2.ONE*factor
	canvas.position=((size-Vector2(WIDTH,HEIGHT)*factor)*.5).round()
	if not moving or not moving.is_running():
		strip.position.x=0 if prep.expanded else (WIDTH-696)/2
		detail.visible=prep.expanded

func expand() -> void:
	if moving and moving.is_running(): return
	prep.expanded=not prep.expanded
	status()
	detail.show()
	moving=create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	moving.tween_property(strip,"position:x",0.0 if prep.expanded else (WIDTH-696)/2,.28)
	moving.tween_property(detail,"modulate:a",1.0 if prep.expanded else 0.0,.25)
	moving.finished.connect(func():detail.visible=prep.expanded)

func unload_all() -> void:
	prep.clear()
	refresh()

func status() -> void:
	var d:=Inv.size_for(prep.code())
	menu.description.text="存款 $%d　可选 %d 件　勾选 %d 件　备战 %d 件　背包 %d / %d 格　撤离 %d 次"%[home.cash,home.items.size()-prep.entries().size(),marks.size(),prep.entries().size(),Inv.used(menu.catalog,prep.bag),d.x*d.y,home.returns]
	toggle.text="收起备战" if prep.expanded else "战前准备"
	secure.disabled=marks.is_empty() or not db.writable
	sell.disabled=marks.is_empty() or not db.writable or marks.any(func(i):return home.items[i].get("locked",false))
	secure.disabled=sell.disabled
	menu.info.text="拖放装备或物资 · R 旋转 · 双击已备物品退回仓库 · 安全箱即时保存" if prep.expanded else "单击勾选出售或存入安全箱 · 双击智能备战 · 点击「战前准备」指定位置"
	if not db.writable: menu.info.text="存档无法写入，已禁止物资转移。"

func filter_by(category: String) -> void:
	if category=="估价": db.community.descending=not db.community.descending
	else: db.community.filter_name=category
	scroll.scroll_vertical=0
	refresh()

func texture(e: Dictionary) -> Texture2D:
	if menu.supplies.LABEL.has(e.id): return Inv.icon(e.id,e.clip)
	var path: String=menu.catalog.weapons.get(e.id,{}).get("preview","")
	if path.is_empty(): return null
	if not icons.has(path):
		if not ResourceLoader.exists(path): return null
		var art:=AtlasTexture.new()
		art.atlas=load(path)
		art.region=art.atlas.get_image().get_used_rect()
		icons[path]=art
	return icons[path]

func art(parent: Control,e: Dictionary,area: Rect2,rotate:=false) -> void:
	var icon:=TextureRect.new()
	icon.texture=texture(e)
	icon.mouse_filter=MOUSE_FILTER_IGNORE
	icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	parent.add_child(icon)
	icon.size=Vector2(area.size.y,area.size.x) if rotate else area.size
	icon.position=area.get_center()-icon.size*.5
	icon.pivot_offset=icon.size*.5
	if rotate: icon.rotation=PI/2

func caption(e: Dictionary) -> String:
	if menu.supplies.LABEL.has(e.id): return menu.supplies.pack_name(e.id,e.clip)
	return menu.catalog.weapons.get(e.id,{}).get("name",e.id)

func bind_item(c: Control,source: String,e: Dictionary) -> void:
	c.tooltip_text=caption(e)+"  ·  $%d"%db.community.value(menu,e)
	if menu.catalog.weapons.has(e.id): c.tooltip_text+="  ·  %d / %d"%[e.clip,e.get("reserve",0)]
	c.mouse_default_cursor_shape=CURSOR_POINTING_HAND
	c.gui_input.connect(press.bind(source,e))

func paint(i: int) -> void:
	var c: Panel=tiles[i]
	c.add_theme_stylebox_override("panel",style(Color("#244a4c") if i in marks else Color("#1d3243"),MINT if i in marks else Color("#385163")))
	c.get_node("Check").visible=i in marks

func refresh() -> void:
	menu.clear(cards)
	menu.clear(detail)
	tiles.clear()
	zones.clear()
	grids.clear()
	for category in filters:
		filters[category].disabled=category==db.community.filter_name
		filters[category].add_theme_color_override("font_disabled_color",GOLD)
	filters["估价"].text="价↓" if db.community.descending else "估价"
	var stacks:={}
	for i in db.community.indices(db,menu,home.items):
		var e: Dictionary=home.items[i]
		if prep.reserved(e): continue
		var grouped: bool=home.get("grouped",false) and e.id in ["ammo","side_ammo","medkit"]
		if grouped and stacks.has(e.id) and stacks[e.id].count<10:
			var row: Dictionary=stacks[e.id]
			row.count+=1
			row.label.text="×%d"%row.count
			continue
		var c:=Panel.new()
		c.custom_minimum_size=Vector2(105,104)
		cards.add_child(c)
		tiles[i]=c
		var tint:=Color(Inv.Collection.COLORS[Inv.Collection.tier(e.id)]) if Inv.TREASURE.has(e.id) else Color("#e0e9f0")
		var title:=caption(e)
		if Inv.TREASURE.has(e.id): title=title.get_slice("】",1).strip_edges()
		if e.get("locked",false): title="锁 · "+title
		label(c,title,5,2,95,22,tint,14)
		art(c,e,Rect2(6,25,93,54))
		label(c,"$%d"%db.community.value(menu,e),6,80,91,21,GOLD,14)
		if grouped:
			stacks[e.id]={"count":1,"label":label(c,"",65,23,38,20,MINT,14)}
		var check:=label(c,"✓",81,78,23,22,MINT,18)
		check.name="Check"
		paint(i)
		bind_item(c,"stock",e)
	if tiles.is_empty():
		var empty:=Label.new()
		empty.mouse_filter=MOUSE_FILTER_IGNORE
		empty.text="仓库为空，撤离后战利品会自动入库。" if home.items.is_empty() else "当前分类没有可用物品"
		cards.add_child(empty)
	var gear:=frame(detail,0,0,174,HEIGHT)
	var n:=0
	for slot in Prep.SLOTS:
		var c:=frame(gear,7,7+n*61,160,57,"#1c3141")
		zones[slot]=c
		label(c,Prep.SLOTS[slot],6,2,148,18,GOLD,13)
		if prep.gear.has(slot):
			var e: Dictionary=prep.gear[slot]
			art(c,e,Rect2(6,19,148,35))
			bind_item(c,slot,e)
		elif slot=="melee":
			art(c,{"id":"knife","clip":0},Rect2(6,19,148,35))
		n+=1
	label(gear,"安全箱   2 × 2",11,309,150,22,MINT)
	grid(gear,"safe",home.get("safe",[]),Inv.SAFE,23,331,62)
	var panel:=frame(detail,184,0,310,HEIGHT)
	var code:=prep.code()
	var d:=Inv.size_for(code)
	var head:=frame(panel,7,7,296,62,"#1c3141")
	zones.pack=head
	var pack: Dictionary=prep.gear.get("pack",{"id":"fieldpack","clip":0})
	art(head,pack,Rect2(5,4,54,54))
	label(head,Inv.PRODUCTS[Inv.frame(code)].name if Inv.frame(code)>0 else "标准背包",65,6,225,24,GOLD,16)
	label(head,"%d × %d   ·   %d / %d 格"%[d.y,d.x,Inv.used(menu.catalog,prep.bag),d.x*d.y],65,32,225,21)
	if prep.gear.has("pack"): bind_item(head,"pack",pack)
	grid(panel,"bag",prep.bag,code,10,82,floori(290.0/d.x))
	label(panel,"拖到包名换包 · 拖到方格收纳",12,404,290,25,MUTED,14)
	label(panel,"未撤离仅保留安全箱内物品",12,430,290,25,GOLD,14)
	detail.modulate.a=1 if prep.expanded else 0
	status()

func grid(parent: Control,key: String,items: Array,code: int,x:int,y:int,pitch:int) -> void:
	var d:=Inv.size_for(code)
	var board:=Control.new()
	place(parent,board,x,y,pitch*d.x,pitch*d.y)
	grids[key]={"node":board,"pitch":pitch,"size":d}
	for i in d.x*d.y: frame(board,i%d.x*pitch,i/d.x*pitch,pitch-2,pitch-2,"#172b39")
	var layout:=Inv.layout(menu.catalog,items,code)
	for i in layout.size():
		var rect: Rect2i=layout[i]
		var e: Dictionary=items[i]
		var tile:=frame(board,rect.position.x*pitch,rect.position.y*pitch,rect.size.x*pitch-2,rect.size.y*pitch-2,"#284558","#79a0b8")
		art(tile,e,Rect2(Vector2.ONE*3,tile.size-Vector2.ONE*6),rect.size.y>rect.size.x)
		bind_item(tile,key,e.get("origin",e))

func press(event: InputEvent,source: String,e: Dictionary) -> void:
	if not event is InputEventMouseButton or event.button_index!=MOUSE_BUTTON_LEFT or not event.pressed: return
	cancel()
	drag={"source":source,"entry":e}
	start=get_viewport().get_mouse_position()
	turned=false
	if event.double_click:
		if source=="stock" and not prep.expanded: expand()
		apply_move("auto" if source=="stock" else "stock",Rect2i())

func cancel() -> void:
	drag.clear()
	highlight.hide()
	ghost.hide()

func destination(pos: Vector2) -> Dictionary:
	var target:=""
	var rect:=Rect2()
	var cell:=Rect2i()
	if scroll.get_global_rect().has_point(pos):
		target="stock"
		rect=scroll.get_global_rect()
	if prep.expanded:
		for key in zones:
			if zones[key].get_global_rect().has_point(pos):
				target=key
				rect=zones[key].get_global_rect()
		for key in grids:
			var g: Dictionary=grids[key]
			var area: Rect2=g.node.get_global_rect()
			if not area.has_point(pos): continue
			target=key
			var d:=Inv.shape(menu.catalog,drag.entry.id)
			if turned: d=Vector2i(d.y,d.x)
			var pitch: float=g.pitch*canvas.scale.x
			var at:=Vector2i(((pos-area.position)/pitch-Vector2(d)*.5).round())
			cell=Rect2i(at.clamp(Vector2i.ZERO,(g.size-d).max(Vector2i.ZERO)),d)
			rect=Rect2(area.position+Vector2(cell.position)*pitch,Vector2(d)*pitch).intersection(area)
	return {"target":target,"cell":cell,"rect":rect}

func apply_move(target: String,cell: Rect2i) -> void:
	var ok: bool=prep.move(db,menu.catalog,drag.source,drag.entry,target,cell)
	cancel()
	if ok:
		marks.clear()
		refresh()
	else:
		menu.info.text="无法放入，请检查栏位类型、重复装备、可用空间或存档写入状态。"

func _input(event: InputEvent) -> void:
	if drag.is_empty() or not is_visible_in_tree(): return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_R: turned=not turned
		else:
			cancel()
			return
	elif not event is InputEventMouse: return
	var pos: Vector2=event.position if event is InputEventMouse else get_viewport().get_mouse_position()
	var dest:=destination(pos)
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and not event.pressed:
		if ghost.visible and dest.target!="":
			apply_move(dest.target,dest.cell)
		elif not ghost.visible and drag.source=="stock":
			var i: int=home.items.find_custom(func(e):return is_same(e,drag.entry))
			if tiles.has(i):
				if i in marks: marks.erase(i)
				else: marks.append(i)
				paint(i)
				status()
		cancel()
		get_viewport().set_input_as_handled()
		return
	if not ghost.visible and start.distance_to(pos)<5: return
	ghost.texture=texture(drag.entry)
	ghost.size=Vector2(94,60)
	ghost.position=canvas.get_global_transform().affine_inverse()*pos-ghost.size*.5
	ghost.show()
	highlight.visible=dest.target!=""
	if highlight.visible:
		var valid: bool=prep.move(db,menu.catalog,drag.source,drag.entry,dest.target,dest.cell,false)
		var color:=MINT if valid else Color("#ff6c75")
		highlight.add_theme_stylebox_override("panel",style(Color(color,.26),color))
		highlight.position=canvas.get_global_transform().affine_inverse()*dest.rect.position
		highlight.size=dest.rect.size/canvas.scale
	get_viewport().set_input_as_handled()

func manage() -> void:
	var ui=menu
	var store=db
	var selected:=marks.duplicate()
	var profile:=home
	ui.reset()
	ui.title.text="仓库管理  /  出发预设"
	ui.description.text="已勾选 %d 件 · 锁定保护藏品免于出售、带入和赠送。预设只保存普通备战配置及现金，不改动安全箱。"%selected.size()
	for n in ["一","二","三"]:
		var preset: Dictionary=profile.get("presets",{}).get(n,{})
		ui.button(ui.grid,"保存到方案"+n,store.manage_stock.bind(ui,"保存",selected,n))
		ui.button(ui.grid,"应用方案%s · %d件  $%d"%[n,preset.get("rows",[]).size(),preset.get("wallet",0)],store.manage_stock.bind(ui,"应用",selected,n)).disabled=preset.is_empty()
	var level:=int(profile.get("storage",1))
	ui.info.text="仓库 Lv.%d · %d / %d 格 · 超容暂停商城购入，撤离战利品照常入库。堆叠时每次操作一件。"%[level,store.usage(ui.catalog),store.capacity()]
	ui.button(ui.grid,"展开同类补给" if profile.get("grouped",false) else "堆叠同类补给",store.manage_stock.bind(ui,"堆叠",[],""))
	if level<store.CAPACITY.size():
		ui.button(ui.grid,"扩容至 %d 格 · $%d + %d 建材"%[store.CAPACITY[level],level*500,level],store.manage_stock.bind(ui,"扩容",[],"")).disabled=profile.cash<level*500 or profile.get("materials",0)<level
	ui.button(ui.grid,"一键整理",store.manage_stock.bind(ui,"整理",selected,""))
	ui.button(ui.grid,"锁定 / 解锁所选藏品",store.manage_stock.bind(ui,"锁定",selected,"")).disabled=selected.is_empty()
	for role in store.community.members(store):
		if not ui.catalog.roles.has(role): continue
		ui.button(ui.grid,"赠送给 "+ui.catalog.roles[role].name,store.manage_stock.bind(ui,"赠送",selected,role)).disabled=selected.is_empty() or not store.community.available(store,role)
	ui.button(ui.footer,"返回仓库",store.open.bind(ui))
