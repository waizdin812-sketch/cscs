extends "res://tests/survival_drag.gd"

func twice(c: Control):
	var ev:=InputEventMouseButton.new()
	ev.position=c.get_global_rect().get_center()
	ev.button_index=MOUSE_BUTTON_LEFT
	ev.pressed=true
	ev.double_click=true
	root.push_input(ev,true)
	ev.pressed=false
	root.push_input(ev,true)

func run():
	root.size=Vector2i(1280,720)
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var db=g.survival.homes
	db.path="user://prepare_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	var h=db.home("player")
	var p=db.prep
	for id in ["ak47","m4a1","aug","ammo","medkit","fieldpack","usp","hegrenade","ammo","diamond"]:
		h.items.append({"id":id,"clip":33 if id=="fieldpack" else 7,"reserve":21})
	for i in 20: h.items.append({"id":"ammo","clip":0})
	assert(db.save())
	db.switch_tab(g.menu,"仓库")
	var w=g.menu.warehouse
	await process_frame
	await process_frame
	assert(w.cards.columns==4 and w.tiles.size()==30)
	w.filter_by("副武器")
	assert(w.tiles.size()==1 and w.tiles.has(6))
	w.filter_by("主武器")
	assert(w.tiles.size()==3)
	w.filter_by("全部")
	await process_frame
	await process_frame
	var point=w.tiles[1].get_global_rect().get_center()
	mouse(point,"press")
	mouse(point,"release")
	assert(w.marks==[1] and p.entries().is_empty())
	twice(w.tiles[0])
	await create_timer(.4).timeout
	assert(p.gear.primary.id=="ak47" and p.expanded)
	assert(w.strip.position.x<1)
	print("WAREHOUSE PASS")
	mouse(w.tiles[1].get_global_rect().get_center(),"press")
	var target=w.zones.primary2.get_global_rect().get_center()
	mouse(target,"move")
	assert(w.highlight.visible)
	mouse(target,"release")
	assert(p.gear.primary2.id=="m4a1")
	await process_frame
	await process_frame
	twice(w.tiles[2])
	assert(p.bag.size()==1 and p.bag[0].id=="aug")
	assert(p.move(db,g.catalog,"primary",h.items[0],"primary2"))
	assert(p.gear.primary.id=="m4a1" and p.gear.primary2.id=="ak47")
	assert(not p.move(db,g.catalog,"stock",h.items[6],"primary"))
	assert(p.move(db,g.catalog,"stock",h.items[5],"auto"))
	assert(p.move(db,g.catalog,"stock",h.items[6],"auto"))
	assert(p.move(db,g.catalog,"stock",h.items[7],"auto"))
	assert(p.move(db,g.catalog,"stock",h.items[3],"bag",Rect2i(5,4,1,1)))
	assert(not p.move(db,g.catalog,"stock",h.items[4],"bag",Rect2i(4,3,2,2)))
	assert(not p.move(db,g.catalog,"stock",h.items[4],"safe",Rect2i(1,1,2,2)))
	var filename=db.path
	db.path="user://missing_%d/save.json"%Time.get_ticks_usec()
	assert(not p.move(db,g.catalog,"stock",h.items[8],"safe",Rect2i(1,1,1,1)))
	assert(h.items.size()==30 and h.safe.is_empty())
	db.path=filename
	assert(p.move(db,g.catalog,"stock",h.items[8],"safe",Rect2i(1,1,1,1)))
	assert(h.safe[0].cell==3 and h.items.size()==29)
	assert(p.move(db,g.catalog,"safe",h.safe[0],"stock"))
	assert(h.safe.is_empty())
	assert(p.move(db,g.catalog,"stock",h.items[8],"safe",Rect2i(0,0,1,1)))
	assert(p.plan(g.catalog,h.items).valid)
	assert(p.move(db,g.catalog,"bag",h.items[2],"bag",Rect2i(1,0,2,4)))
	var other=load("res://scripts/survival_preparation.gd").new()
	for i in range(9,29):
		assert(other.move(db,g.catalog,"stock",h.items[i],"auto"))
	assert(not other.move(db,g.catalog,"stock",h.items[8],"auto"))
	assert(other.bag.size()==20)
	other.clear()
	assert(other.move(db,g.catalog,"stock",h.items[1],"primary2"))
	assert(not other.gear.has("primary") and other.gear.primary2.id=="m4a1")
	var copy=h.items[1].duplicate()
	h.items.append(copy)
	assert(other.move(db,g.catalog,"stock",copy,"auto") and other.bag.size()==1)
	h.items.pop_back()
	print("PREPARE PASS")
	var previous=weakref(w)
	db.switch_tab(g.menu,"商城")
	await process_frame
	assert(previous.get_ref()==null and g.menu.warehouse==null)
	db.switch_tab(g.menu,"仓库")
	assert(g.menu.warehouse!=null and p.plan(g.catalog,h.items).valid)
	print("SWITCH PASS")
	g.menu.lobby()
	g.menu.arena="foundry"
	g.menu.survival_players=3
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	var f=g.local
	assert(f.pack_perks==33 and f.slots.primary=="m4a1" and f.slots.primary2=="ak47")
	assert(f.slots.secondary=="usp" and f.slots.grenade=="hegrenade")
	assert(f.clips.ak47==7 and f.reserve.ak47==21)
	assert(g.survival_bag.size()==2 and g.survival_bag[0].cell==29 and g.survival_bag[1].turned)
	assert(g.survival_bag[1].cell==1 and not g.survival_bag[1].has("origin"))
	assert(h.items.size()==22 and h.safe[0].id=="diamond" and p.entries().is_empty())
	db.read_save()
	assert(db.home("player").items.size()==22 and db.home("player").safe.size()==1)
	print("PREPARED DEPLOY PASS")
	g.return_lobby()
	if g.menu.music: g.menu.music.stop()
	g.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	await process_frame
	quit()
