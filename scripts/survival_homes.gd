extends RefCounted

const Inventory=preload("res://scripts/survival_inventory.gd")

# The human owns one home across cosmetic choices. Each AI owns its role's home.
var community:=preload("res://scripts/survival_community.gd").new()
var path := "user://survival_homes_v1.json"
var records := {}
var selected := []
var wallet := 0
var writable := true
var page := 0
var tab := "仓库"

func read_save() -> void:
	records={}
	writable=true
	if not FileAccess.file_exists(path): return
	var data=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary or data.get("version")!=1 or not data.get("homes") is Dictionary:
		writable=false
		push_error("无法读取家园存档，已停止写入")
		return
	for h in data.homes.values():
		if not h is Dictionary or not h.get("items") is Array or not h.has("cash"):
			writable=false
			return
		h.cash=int(h.cash)
		if not h.get("safe",[]) is Array:
			writable=false
			return
		for e in h.items+h.get("safe",[]):
			if not e is Dictionary or not e.has("id") or not e.has("clip"):
				writable=false
				return
			e.clip=int(e.clip)
			if e.has("cell"): e.cell=int(e.cell)
			e.value=int(e.get("value",0))
	records=data.homes

func save() -> bool:
	if not writable: return false
	var tmp := path+".tmp"
	var file := FileAccess.open(tmp,FileAccess.WRITE)
	if not file: return false
	file.store_string(JSON.stringify({"version":1,"homes":records}))
	file.flush()
	var ok := file.get_error()==OK
	file.close()
	return ok and DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp),ProjectSettings.globalize_path(path))==OK

func home(key: String) -> Dictionary:
	if not records.has(key): records[key]={"items":[],"cash":0,"trips":0,"returns":0,"favor":0,"furniture":[]}
	return records[key]

func key_for(game,body) -> String:
	var story=game.survival.story
	if body==(story.former_body if story.taken else game.player): return "player"
	return "ai/"+str(game.state_by_body[body].role_id)

func safe_for(game) -> Array:
	return home(key_for(game,game.player)).get_or_add("safe",[])

# Save the safe itself during the match. Death, extraction and abandonment
# never have to merge or recover it from an owner's ordinary backpack.
func transfer_safe(game,source: String,index: int,entry: Dictionary,to_safe: bool,cell: Rect2i) -> bool:
	if game.phase!="active" or game.local.hp<=0 or game.local.extracted or not cell.has_area(): return false
	var safe:=safe_for(game)
	var bag: Array=game.survival_bag
	var from_safe:=source=="safe"
	var origin: Array=safe if from_safe else bag
	if index<0 or index>=origin.size() or not is_same(origin[index],entry): return false
	if not from_safe and (source!="bag" or not to_safe): return false
	var next:=Inventory.staged(game.catalog,safe if to_safe else bag,Inventory.SAFE if to_safe else game.local.pack_perks,entry,cell,index if from_safe and to_safe else -1)
	if next.is_empty(): return false
	var old:=safe.duplicate()
	if to_safe: safe.assign(next)
	else: safe.remove_at(index)
	if not save():
		safe.assign(old)
		game.bag_title.text="保存失败，物品仍在原处"
		return false
	if not to_safe: bag.assign(next)
	elif not from_safe: bag.remove_at(index)
	game._refresh_bag()
	return true

func store_selected(catalog: Dictionary) -> bool:
	if selected.is_empty(): return false
	var h:=home("player")
	var safe: Array=h.get_or_add("safe",[])
	var next:=safe.map(Inventory.loose)
	var items: Array=h.items.duplicate()
	var indices:=selected.duplicate()
	indices.sort()
	indices.reverse()
	for index in indices:
		if index<0 or index>=items.size(): return false
		next.append(Inventory.loose(items.pop_at(index)))
	if not Inventory.fits(catalog,next,Inventory.SAFE): return false
	var original: Array=h.items
	h.items=items
	h.safe=next
	if not save():
		h.items=original
		h.safe=safe
		return false
	selected.clear()
	return true

func store_selection(menu) -> void:
	if store_selected(menu.catalog): tab="安全箱"
	else: community.notice="安全箱空间不足或保存失败，物品仍在仓库。"
	open(menu)

func withdraw_safe(menu,index: int) -> void:
	var h:=home("player")
	var safe: Array=h.get_or_add("safe",[])
	if index<0 or index>=safe.size(): return
	var entry: Dictionary=safe.pop_at(index)
	h.items.append(Inventory.loose(entry))
	if not save():
		h.items.pop_back()
		safe.insert(index,entry)
		community.notice="保存失败，物品仍在安全箱。"
	open(menu)

func show_safe(menu) -> void:
	var safe: Array=home("player").get_or_add("safe",[])
	menu.description.text="安全箱　2 × 2　已用 %d / 4 格　每局自动携带，未撤离也保留。"%Inventory.used(menu.catalog,safe)
	menu.info.text="在仓库勾选物品，点击「存入安全箱」。点击下方物品可取回仓库。\n局内按 Tab 在安全箱和背包之间拖放，移出安全箱后不再受保护。"
	menu.button(menu.footer,"前往仓库",switch_tab.bind(menu,"仓库"))
	var grid:=Control.new()
	grid.custom_minimum_size=Vector2(268,268)
	menu.grid.add_child(grid)
	for i in 4:
		var tile:=ColorRect.new()
		tile.position=Vector2(i%2,i/2)*134
		tile.size=Vector2(131,131)
		tile.color=Color("#20383e")
		grid.add_child(tile)
	var cells:=Inventory.layout(menu.catalog,safe,Inventory.SAFE)
	for i in cells.size():
		var e: Dictionary=safe[i]
		var rect: Rect2i=cells[i]
		var b:=Button.new()
		b.position=Vector2(rect.position*134)
		b.size=Vector2(rect.size*134)-Vector2.ONE*3
		var supply: bool=menu.supplies.LABEL.has(e.id)
		var w: Dictionary=menu.catalog.weapons.get(e.id,{})
		var name: String=menu.supplies.pack_name(e.id,e.clip) if supply else w.get("name",e.id)
		b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		b.text=name
		b.add_theme_font_size_override("font_size",13)
		b.tooltip_text="取回 · "+name
		b.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
		b.vertical_icon_alignment=VERTICAL_ALIGNMENT_TOP
		b.expand_icon=true
		if supply: b.icon=Inventory.icon(e.id,e.clip)
		elif w.get("preview","")!="": b.icon=load(w.preview)
		b.pressed.connect(withdraw_safe.bind(menu,i))
		grid.add_child(b)

# Predict the same auto-equipped slots as deploy, before debiting any home.
func loadout(catalog: Dictionary) -> Dictionary:
	var items: Array=home("player").items
	var code:=0
	var slots:={"melee":"knife"}
	var carried:=[]
	for i in selected:
		if i<0 or i>=items.size(): return {"valid":false,"code":0,"used":0}
		var e: Dictionary=items[i]
		if e.id=="fieldpack" and e.clip and code==0:
			code=e.clip
			continue
		if catalog.weapons.has(e.id):
			var slot:=Inventory.free_slot(slots,catalog.weapons[e.id])
			if slot!="":
				slots[slot]=e.id
				continue
		carried.append(e)
	return {"valid":Inventory.fits(catalog,carried,code),"code":code,"used":Inventory.used(catalog,carried)}

func deploy(game,body,f) -> void:
	var h := home(key_for(game,body))
	h.trips+=1
	var human: bool=body==game.player
	if human:
		game.survival.events.warm=h.get("warm",false)
		game.survival.events.rested=h.get("rested",false)
		h.erase("warm")
		h.erase("rested")
	var indices := selected.duplicate() if human else []
	if not human:
		var t: Dictionary=game.survival.allies.traits[body]
		if not h.has("traits"):
			h.traits={}
			for k in ["courage","accuracy","obedience","sociability","patience","exploration"]: h.traits[k]=t[k]
		t.merge(h.traits,true)
		t.favor=int(h.favor)
		game.survival.allies.update_skill(body)
		# Take one item per equipment slot, leaving the rest at home.
		var slots := {}
		for i in h.items.size():
			var item: Dictionary=h.items[i]
			var slot: String=game.catalog.weapons.get(item.id,{}).get("slot",item.id)
			if slots.has(slot): continue
			if slot not in ["primary","secondary","armor","helmet","fieldpack","medkit","ammo","grenade"]: continue
			slots[slot]=true
			indices.append(i)
	var bag: Array=game.survival_bag if human else game.bot_bags.get_or_add(f,[])
	var deployed:=[]
	# Equip the first backpack before testing any other item against its shape.
	for i in indices:
		if i<h.items.size() and h.items[i].id=="fieldpack" and h.items[i].clip:
			f.pack_perks=int(h.items[i].clip)
			deployed.append(i)
			break
	for i in indices:
		if i>=h.items.size() or i in deployed: continue
		var e: Dictionary=h.items[i]
		if game.survival.LABEL.has(e.id):
			if not human and game.survival.useful(f,e.id,e.clip):
				game.survival.consume(f,e.id,e.clip)
			elif Inventory.can_add(f,bag,e): bag.append(e)
			else: continue
		elif not game.catalog.weapons.has(e.id) or not game._accept_item(f,e.id,e.clip,e): continue
		deployed.append(i)
	deployed.sort()
	deployed.reverse()
	for i in deployed: h.items.remove_at(i)
	if not human: game.survival.allies.arm(game,body)
	f.cash=mini(h.cash,wallet if human else 0)
	h.cash-=f.cash
	body.set_meta("start_cash",f.cash)
	f.entry_value=Inventory.carried(f,bag,h.get("safe",[]))

func commit_deployment(game) -> bool:
	# One durable debit for the whole roster before anyone can move.
	for role in game.menu.survival_roles: home("ai/"+role)
	if not save():
		read_save()
		return false
	selected.clear()
	wallet=0
	return true

func deposit(game,body) -> bool:
	if game.phase!="active" or game.elapsed>=game.survival.MATCH_SECONDS: return false
	if not game.state_by_body.has(body) or game.survival.story.down.has(body): return false
	var f=game.state_by_body[body]
	if f.extracted or f.hp<=0: return false
	var key := key_for(game,body)
	var h := home(key)
	var old := h.duplicate(true)
	var bag: Array=game.survival_bag if body==game.player else game.bot_bags.get(f,[])
	for entry in bag: h.items.append(Inventory.loose(entry))
	for id in f.slots.values():
		if id!="knife": h.items.append(Inventory.weapon_entry(f,id))
	if f.pack_perks: h.items.append({"id":"fieldpack","clip":f.pack_perks,"value":0})
	for slot in ["armor","helmet"]:
		var points: int=f.armor if slot=="armor" else f.helmet_hp
		if points>0: h.items.append({"id":slot,"clip":points,"value":0})
	h.cash+=f.cash
	h.returns+=1
	if not save():
		records[key]=old
		return false
	f.extracted=true
	return true

func toggle_item(menu,index: int) -> void:
	if index in selected: selected.erase(index)
	else: selected.append(index)
	open(menu)

func open(menu) -> void:
	community.settle(self,int(Time.get_unix_time_from_system()))
	menu.screen="home"
	menu.reset()
	var h := home("player")
	menu.title.text="局外家园   /   "+tab
	var plan:=loadout(menu.catalog)
	var d:=Inventory.size_for(plan.code)
	menu.description.text="存款 $%d　库存 %d　已选 %d 件　背包 %d / %d 格　成功撤离 %d 次"%[h.cash,h.items.size(),selected.size(),plan.used,d.x*d.y,h.returns]
	menu.info.text="安全箱保留。其余携带物品及现金未撤离不返还。"
	if h.get("warm",false) or h.get("rested",false): menu.description.text+="　"+("热餐 " if h.get("warm",false) else "")+("精力充沛" if h.get("rested",false) else "")
	if not plan.valid: menu.info.text="背包放不下这组物品，请调整已选物品或先选更大背包。可继续批量出售。"
	if not writable: menu.info.text="存档读取失败，已保护原文件，无法出发。"
	for name in ["仓库","安全箱","商城","展台","外观","好友","布置","记录"]:
		menu.button(menu.top,name,switch_tab.bind(menu,name)).disabled=tab==name
	menu.button(menu.footer,"返回大厅",menu.lobby)
	if tab=="仓库":
		menu.info.text+=" 默认使用免费 20 格包，勾选其他背包可换装。" if plan.valid and writable else ""
		menu.preview_frame.show()
		var amount := SpinBox.new()
		amount.prefix="带入 $"
		amount.custom_minimum_size.x=145
		amount.max_value=h.cash
		amount.value=wallet
		amount.value_changed.connect(func(v): wallet=int(v))
		menu.top.add_child(amount)
		for name in ["全部","装备","防具","补给","藏品","估价"]:
			menu.button(menu.top,name,community.sort_by.bind(self,menu,name)).disabled=community.filter_name==name
		menu.button(menu.footer,"存入安全箱",store_selection.bind(menu)).disabled=selected.is_empty()
		menu.button(menu.footer,"出售所选…",community.confirm_sale.bind(self,menu)).disabled=selected.is_empty()
		var indices:=community.indices(self,menu,h.items)
		var pages := maxi(1,ceili(indices.size()/20.0))
		page=clampi(page,0,pages-1)
		menu.button(menu.footer,"上一页",turn.bind(menu,-1)).disabled=page==0
		menu.button(menu.footer,"下一页",turn.bind(menu,1)).disabled=page>=pages-1
		if h.items.is_empty(): menu.info.text="仓库为空 · 安全箱单独保留，撤离后物资自动入库。"
		for i in indices.slice(page*20,page*20+20):
			var e: Dictionary=h.items[i]
			var w: Dictionary=menu.catalog.weapons.get(e.id,{})
			var name: String=menu.supplies.pack_name(e.id,e.clip) if menu.supplies.LABEL.has(e.id) else str(w.get("name",e.id))+" ×"+str(e.clip)
			var b: Button=menu.button(menu.grid,("✓ " if i in selected else "")+name,toggle_item.bind(menu,i))
			if Inventory.TREASURE.has(e.id): b.add_theme_color_override("font_color",Color(Inventory.Collection.COLORS[Inventory.Collection.tier(e.id)]))
			b.custom_minimum_size.x=194
			b.tooltip_text=name+" · 估价 $%d · 点击切换携带"%community.value(menu,e)
			var preview: String=w.get("preview","")
			if menu.supplies.LABEL.has(e.id) or (preview!="" and ResourceLoader.exists(preview)):
				b.icon=Inventory.icon(e.id,e.clip) if menu.supplies.LABEL.has(e.id) else load(preview)
				b.add_theme_constant_override("icon_max_width",32)
				b.mouse_entered.connect(func(): menu.preview.texture=b.icon)
				if not menu.preview.texture: menu.preview.texture=b.icon
	elif tab=="安全箱":
		show_safe(menu)
	elif tab=="展台":
		gallery(menu)
	elif tab=="商城":
		shop(menu)
	elif tab=="外观":
		menu.model_frame.show()
		for id in menu.survival_roles:
			var choice: Button=menu.button(menu.grid,menu.catalog.roles[id].name,menu.select_role.bind(id))
			choice.set_meta("role_id",id)
		menu.select_role(menu.selected_role)
		menu.description.text="外观用于小屋和下一局。你的仓库、现金和伙伴关系保持不变。"
	elif tab=="好友":
		community.social(self,menu)
	elif tab=="记录":
		menu.description.text="信誉 %d · 最近三局行动记录"%int(h.get("reputation",0))
		for record in h.get("stories",[]):
			for line in record:
				var row:=Label.new()
				row.text=line
				menu.grid.add_child(row)
				menu.grid.add_child(Control.new())
	else:
		var level:=int(h.get("level",1))
		menu.info.text="家园 Lv.%d　常住成员 %d / %d"%[level,community.members(self).size(),community.BEDS[level-1]]
		if level<community.BEDS.size():
			menu.button(menu.top,"扩建 $%d"%[level*600],community.action.bind(self,menu,community.upgrade.bind(self))).disabled=h.cash<level*600
		for id in FURNITURE:
			var cost: int=FURNITURE[id]
			menu.button(menu.grid,"%s  $%d"%[id,cost],buy.bind(menu,id)).disabled=h.cash<cost or id in h.furniture
	if community.notice!="":
		menu.info.text=community.notice+"\n"+menu.info.text
		community.notice=""
	menu.button(menu.footer,"进入小屋",visit.bind(menu,""))

# Exhibition holds real items outside the sellable / deployable inventory.
func move_exhibit(id: String,placing: bool) -> bool:
	if not Inventory.TREASURE.has(id) or Inventory.Collection.tier(id)!=5: return false
	var h:=home("player")
	var display: Array=h.get("exhibit",[])
	var index:=display.find_custom(func(e):return e.id==id)
	var old:=h.duplicate(true)
	var old_selection:=selected.duplicate()
	if placing:
		if index>=0: return false
		var source: int=h.items.find_custom(func(e):return e.id==id)
		if source<0: return false
		display.append(h.items.pop_at(source))
		selected.erase(source)
		for i in selected.size():
			if selected[i]>source: selected[i]-=1
	else:
		if index<0: return false
		h.items.append(display.pop_at(index))
	h.exhibit=display
	if save(): return true
	records["player"]=old
	selected.assign(old_selection)
	return false

func change_display(menu,id: String,placing: bool) -> void:
	if not move_exhibit(id,placing): community.notice="未能变更展台，物品保留在原处。"
	open(menu)

func gallery(menu) -> void:
	var h:=home("player")
	var display: Array=h.get("exhibit",[])
	var total:=0
	for entry in display: total+=Inventory.value(menu.catalog,entry)
	menu.preview_frame.show()
	var red:=Inventory.TREASURE.keys().filter(func(id):return Inventory.Collection.tier(id)==5)
	menu.description.text="红色典藏　%d / %d　展品总值 $%d"%[display.size(),red.size(),total]
	menu.info.text="撤离后可从仓库上架红色藏品。每款展示一件，取回后才可出售或带入对局。\n进入小屋，在左侧展台查看实物。"
	for id in red:
		var shown:=display.any(func(e):return e.id==id)
		var available: bool=h.items.any(func(e):return e.id==id)
		var action: String="取回" if shown else ("上架" if available else "未入藏")
		var spec: Array=Inventory.TREASURE[id]
		var b: Button=menu.button(menu.grid,"%s　%s"%[action,spec[0]],change_display.bind(menu,id,not shown))
		b.icon=Inventory.icon(id,0)
		b.custom_minimum_size=Vector2(248,78)
		b.add_theme_constant_override("icon_max_width",65)
		b.tooltip_text="%s　$%d"%[spec[0],spec[1]]
		b.disabled=not shown and not available
		b.mouse_entered.connect(func():menu.preview.texture=b.icon)
		if not menu.preview.texture or shown: menu.preview.texture=b.icon

const FURNITURE := {"木桌":150,"椅子":100,"床":300,"灶台":400}

func turn(menu,amount: int) -> void:
	page+=amount
	open(menu)

func switch_tab(menu,name: String) -> void:
	community.focus=""
	tab=name
	open(menu)

func buy(menu,id: String) -> void:
	var h := home("player")
	if id in h.furniture or h.cash<FURNITURE[id]: return
	h.cash-=FURNITURE[id]
	h.furniture.append(id)
	if not save(): read_save()
	wallet=mini(wallet,home("player").cash)
	open(menu)

func visit(menu,id: String) -> void:
	var room=preload("res://scripts/survival_room.gd").new()
	menu.add_child(room)
	menu.panel.hide()
	room.setup(menu,self,id)

func shop(menu) -> void:
	menu.info.text="购买后存入仓库，勾选后带入。默认 20 格包免费。未撤离时仅保留安全箱内的物品。"
	var h:=home("player")
	for i in Inventory.PRODUCTS.size():
		var product: Dictionary=Inventory.PRODUCTS[i]
		var card:=HBoxContainer.new()
		card.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		menu.grid.add_child(card)
		var image:=TextureRect.new()
		image.texture=Inventory.icon(product.id,product.clip)
		image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		image.custom_minimum_size=Vector2(118,146)
		card.add_child(image)
		var text:=VBoxContainer.new()
		text.alignment=BoxContainer.ALIGNMENT_CENTER
		card.add_child(text)
		for caption in [product.name,product.detail]:
			var label:=Label.new()
			label.text=caption
			label.add_theme_font_size_override("font_size",18 if caption==product.name else 14)
			text.add_child(label)
		var action: Button=menu.button(text,"购买  $%d"%product.price,purchase.bind(menu,i))
		action.disabled=not writable or h.cash<product.price

func purchase(menu,index: int) -> void:
	if not writable or index<0 or index>=Inventory.PRODUCTS.size(): return
	var product: Dictionary=Inventory.PRODUCTS[index]
	var h:=home("player")
	if h.cash<product.price: return
	h.cash-=product.price
	h.items.append({"id":product.id,"clip":product.clip,"value":product.price})
	if save():
		wallet=mini(wallet,h.cash)
		community.notice=product.name+" 已入库"
	else:
		h.items.pop_back()
		h.cash+=product.price
		community.notice="写入失败，已取消购买"
	open(menu)
