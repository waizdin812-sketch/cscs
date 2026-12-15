extends "res://tests/survival_drag.gd"

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var db=g.survival.homes
	db.path="user://safe_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	var h=db.home("player")
	h.items=[{"id":"medkit","clip":0},{"id":"ak47","clip":4},{"id":"ammo","clip":0}]
	db.selected.assign([1])
	assert(not db.store_selected(g.catalog) and h.items.size()==3)
	db.selected.assign([0])
	assert(db.store_selected(g.catalog) and h.safe.size()==1 and h.items.size()==2)
	db.selected.assign([1])
	assert(not db.store_selected(g.catalog))
	db.selected.clear()
	db.switch_tab(g.menu,"安全箱")
	db.read_save()
	assert(db.home("player").safe[0].id=="medkit")
	db.withdraw_safe(g.menu,0)
	assert(db.home("player").items.size()==3)
	db.selected.assign([2])
	assert(db.store_selected(g.catalog))
	db.selected.assign([1])
	g.menu.lobby()
	g.menu.arena="foundry"
	g.menu.survival_players=3
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	await physics_frame
	var f=g.local
	var bot=g.state_by_body.keys()[1]
	var ai=g.state_by_body[bot]
	var bag=g.survival_bag
	var v=g.bag_view
	var safe=db.safe_for(g)
	assert(f.pack_perks==0 and f.entry_value==350 and safe[0].id=="medkit" and bag[0].id=="ammo")
	assert(Inventory.value(g.catalog,{"id":"fieldpack","clip":0,"value":500})==0)
	g._toggle_bag()
	await process_frame
	var first=v.board.position+Vector2(22,22)
	var secure=v.safe_board.position+Vector2(26,26)
	drag(v,v.board.get_child(0),secure,false)
	drag(v,v.safe_board.get_child(0),first,false)
	drag(v,v.safe_board.get_child(0),v.board.position+v.board.size-Vector2(10,10))
	assert(safe.is_empty() and bag.size()==2)
	db.writable=false
	drag(v,v.board.get_child(0),secure)
	assert(safe.is_empty() and bag.size()==2)
	db.writable=true
	drag(v,v.board.get_child(0),secure)
	assert(safe[0].id=="ammo" and bag.size()==1)
	drag(v,v.safe_board.get_child(0),secure+Vector2(64,64))
	assert(safe[0].cell==3)
	assert(g._store_entry(f,{"id":"diamond","clip":0}))
	g._refresh_bag()
	drag(v,v.board.get_child(1),secure)
	assert(safe.size()==2 and Inventory.carried(f,bag,safe)-f.entry_value==25000)
	db.read_save()
	assert(db.safe_for(g).size()==2)
	print("SAFE TRANSFER PASS")
	ai.pack_perks=33
	g._bot_visual(bot)
	assert(bot.model.find_child("TravelPack",true,false)==null)
	assert(g._store_entry(ai,{"id":"ammo","clip":0}))
	g._drop_crate(bot,ai)
	var box=g.crates.back()
	box.node.position=g.player.position+Vector3.FORWARD*.7
	assert(box.pack==33 and box.node.has_node("Shell") and box.items.size()==1)
	g._toggle_bag()
	assert(g._open_crate())
	g._loot_pack(true)
	assert(box.items.size()==1 and bag.size()==1 and g.crates.has(box))
	g._loot_pack(false)
	assert(f.pack_perks==33 and box.pack==0 and bag.size()==1 and box.items.size()==1)
	assert(g.role_character.find_child("TravelPack",true,false)==null)
	assert(g.bag_pivot.find_child("TravelPack",true,false)==null)
	while g._store_entry(f,{"id":"ammo","clip":0}): pass
	g._loot_pack(false)
	assert(f.pack_perks==33 and box.pack==0 and Inventory.used(g.catalog,bag)==30)
	bag.resize(1)
	g._loot_pack(false)
	assert(f.pack_perks==0 and box.pack==33)
	await process_frame
	var free_cell=secure+Vector2(64,0)
	db.writable=false
	drag(v,g.bag_grid.get_child(0),free_cell)
	assert(box.items.size()==1 and db.safe_for(g).size()==2)
	db.writable=true
	drag(v,g.bag_grid.get_child(0),free_cell)
	assert(db.safe_for(g).size()==3 and db.safe_for(g).back().cell==1)
	var empty=first
	for i in 20:
		if Inventory.vacant(f,bag,"ammo",Rect2i(i%5,i/5,1,1)):
			empty=first+Vector2(i%5,i/5)*v.pitch
			break
	drag(v,v.safe_board.get_child(2),empty)
	assert(db.safe_for(g).size()==2)
	print("DIRECT SAFE PASS")
	assert(g.bag_panel.visible and box.items.is_empty() and g.crates.has(box))
	g._loot_pack(true)
	assert(not g.crates.has(box) and bag.back().id=="fieldpack" and bag.back().clip==33)
	assert(Inventory.used(g.catalog,bag)==9)
	print("DEATH PACK PASS")
	g._toggle_bag()
	g._damage(bot,g.player,3000,false)
	assert(g.crates.back().pack==0 and not g.crates.back().items.any(func(e):return e.id=="diamond"))
	db.read_save()
	assert(db.home("player").safe.size()==2 and db.home("player").items.size()==1)
	g.start_round()
	g.set_physics_process(false)
	assert(g.local.entry_value==25150 and g.local.pack_perks==0)
	g.elapsed=900
	g._tick_rules(.016)
	db.read_save()
	assert(db.home("player").safe.size()==2)
	g.start_round()
	g.set_physics_process(false)
	assert(not db.deposit(g,g.player))
	g.elapsed=300
	assert(db.deposit(g,g.player))
	db.read_save()
	assert(db.home("player").safe.size()==2 and db.home("player").items.size()==1)
	g.return_lobby()
	g.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	print("SAFE SETTLEMENT PASS")
	quit()
