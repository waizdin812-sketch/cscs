extends SceneTree

const Inventory=preload("res://scripts/survival_inventory.gd")

func _initialize():
	call_deferred("run")

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	var db=s.homes
	db.path="user://inventory_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	var names=["ammo","hegrenade","medkit","armor","usp","elite","mp5navy","ak47","awp","m249"]
	var sizes=[Vector2i.ONE,Vector2i.ONE,Vector2i(2,2),Vector2i(2,2),Vector2i.ONE,Vector2i(2,1),Vector2i(3,2),Vector2i(4,2),Vector2i(5,1),Vector2i(5,2)]
	for i in names.size(): assert(Inventory.shape(g.catalog,names[i])==sizes[i])
	var loadout=[{"id":"m249"},{"id":"m249"}]
	assert(Inventory.fits(g.catalog,loadout,0))
	assert(not Inventory.fits(g.catalog,loadout+[{"id":"ammo"}],0))
	assert(not Inventory.fits(g.catalog,[{"id":"m249"},{"id":"ak47"},{"id":"medkit"}],66))
	for code in [0,33,66,101]:
		assert(Inventory.icon("fieldpack",code)!=null)
		var grid=Inventory.size_for(code)
		var cells=[]
		for j in grid.x*grid.y: cells.append({"id":"ammo"})
		assert(Inventory.fits(g.catalog,cells,code))
		assert(not Inventory.fits(g.catalog,cells+[{"id":"usp"}],code))
	print("GRID PASS")
	var h=db.home("player")
	h.cash=1500
	db.switch_tab(g.menu,"商城")
	db.purchase(g.menu,3)
	assert(h.items.is_empty())
	db.purchase(g.menu,0)
	db.purchase(g.menu,2)
	db.read_save()
	h=db.home("player")
	assert(h.cash==250 and h.items.size()==2)
	db.selected.assign([0,1])
	db.wallet=100
	g.menu.lobby()
	g.menu.arena="foundry"
	g.menu.survival_players=3
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	var f=g.local
	assert(f.cash==100 and f.pack_perks==66 and g.survival_bag[0].id=="ammo")
	assert(g.role_character.find_child("TravelPack",true,false)==null)
	assert(h.items.is_empty() and h.cash==150)
	for id in ["m4a1","aug","ak47"]: assert(g._accept_item(f,id,2))
	assert(g.survival_bag.size()==2)
	var pack=g.survival_bag[0]
	g._toggle_bag()
	g._equip_bag_item(0)
	assert(g.survival_bag.size()==2)
	g._apply_ammo(pack,"primary2","aug")
	assert(f.clips.aug==g.catalog.weapons.aug.clip and f.clips.m4a1==2)
	assert(f.reserve.aug==g.catalog.weapons.aug.reserve and f.reserve.m4a1==0)
	assert(g._store_entry(f,{"id":"ammo","clip":0}))
	var stored=g.survival_bag[0]
	g._apply_ammo(g.survival_bag[1],"","ak47",stored)
	assert(stored.full and stored.clip==g.catalog.weapons.ak47.clip and g.survival_bag.size()==1)
	g._equip_bag_item(0)
	assert(f.active=="ak47" and f.spare()==g.catalog.weapons.ak47.reserve)
	assert(g.survival_bag[0].id=="aug" and g.survival_bag[0].reserve==g.catalog.weapons.aug.reserve)
	g._toggle_bag()
	print("ONE TARGET PASS")
	f.hp=600
	var node=Node3D.new()
	g.add_child(node)
	node.position=g.player.position
	g.opened_crate={"node":node,"owner":"测试","items":[{"id":"armor","clip":300},{"id":"medkit","clip":0},{"id":"ammo","clip":0}]}
	g.bag_panel.show()
	for e in g.opened_crate.items.duplicate(): g._take_loot(e)
	assert(g.survival_bag.size()==4 and f.hp==600 and f.armor==0)
	g._equip_bag_item(1)
	assert(f.armor==300 and f.hp==600)
	g._equip_bag_item(1)
	assert(f.hp==700)
	while g._store_entry(f,{"id":"ammo","clip":0}): pass
	assert(Inventory.used(g.catalog,g.survival_bag)==30)
	g._unequip_pack()
	assert(f.pack_perks==66 and Inventory.used(g.catalog,g.survival_bag)==30)
	f.cash+=650
	g.elapsed=300
	g.player.position=s.raid.exits[0]
	s.raid.extract(g,g.player)
	db.read_save()
	h=db.home("player")
	assert(h.cash==900 and h.returns==1)
	assert(h.items.any(func(e):return e.id=="fieldpack" and e.clip==66))
	assert(h.items.any(func(e):return e.id=="aug" and e.reserve>0))
	db.selected.append(h.items.find_custom(func(e):return e.id=="fieldpack"))
	g.start_round()
	g.set_physics_process(false)
	assert(g.local.pack_perks==66)
	g.elapsed=900
	g.local.cash=3000
	g._tick_rules(.016)
	db.read_save()
	assert(db.home("player").cash==900)
	assert(not db.home("player").items.any(func(e):return e.id=="fieldpack"))
	g.start_round()
	assert(g.local.pack_perks==0 and g.local.cash==0)
	g.return_lobby()
	if g.menu.music: g.menu.music.stop()
	g.queue_free()
	await process_frame
	await create_timer(.25).timeout
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	print("INVENTORY PASS")
	quit()
