extends SceneTree

const Inventory=preload("res://scripts/survival_inventory.gd")

func _initialize():
	call_deferred("run")

func mouse(point: Vector2,kind: String):
	var ev=InputEventMouseMotion.new() if kind=="move" else InputEventMouseButton.new()
	if kind!="move":
		ev.pressed=kind=="press"
		ev.button_index=MOUSE_BUTTON_LEFT
	ev.button_mask=0 if kind=="release" else MOUSE_BUTTON_MASK_LEFT
	ev.position=point
	ev.global_position=point
	root.push_input(ev,true)

func drag(view,source,target,valid=true):
	var pos=view.canvas.get_global_transform_with_canvas()*target
	mouse(source.get_global_rect().get_center(),"press")
	mouse(pos,"move")
	assert(view.ghost.visible)
	assert(view.destination(target).valid==valid)
	mouse(pos,"release")
	assert(not view.ghost.visible)

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	s.homes.path="user://drag_%d.json"%Time.get_ticks_usec()
	s.homes.read_save()
	g.menu.select_mode("survival")
	g.menu.arena="foundry"
	g.menu.survival_players=3
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	await physics_frame
	var f=g.local
	var bag=g.survival_bag
	var bot=g.state_by_body.keys()[1]
	var ai=g.state_by_body[bot]
	var v=g.bag_view
	assert(g._store_entry(f,{"id":"ak47","clip":12,"reserve":31}))
	g._toggle_bag()
	await process_frame
	var left=v.board.position+Vector2(4,166)
	var top=v.board.position+Vector2(172,5)
	drag(v,v.board.get_child(0),left)
	assert(bag[0].turned and bag[0].cell==0)
	drag(v,v.board.get_child(0),top)
	assert(not bag[0].turned and bag[0].cell==0)
	drag(v,v.board.get_child(0),v.gear.position+v.slots.secondary.get_rect().get_center(),false)
	assert(not f.slots.has("secondary") and bag.size()==1)
	drag(v,v.board.get_child(0),v.gear.position+v.slots.primary2.get_rect().get_center())
	assert(f.slots.primary2=="ak47" and bag.is_empty())
	drag(v,v.slots.primary2,left)
	assert(not f.slots.has("primary2") and bag[0].reserve==31 and bag[0].turned)
	assert(g._accept_item(f,"m249",21))
	while g._store_entry(f,{"id":"ammo","clip":0}): pass
	g._refresh_bag()
	drag(v,v.board.get_child(0),v.gear.position+v.slots.primary.get_rect().get_center(),false)
	assert(f.slots.primary=="m249" and f.clips.m249==21 and bag[0].id=="ak47")
	bag.resize(1)
	g._stow_slot("primary","m249",Rect2i(0,0,5,2))
	assert(f.slots.primary=="m249" and bag.size()==1)
	f.slots.erase("primary")
	f.equip("knife")
	print("DRAG PASS")
	var node=Node3D.new()
	g.add_child(node)
	node.position=g.player.position
	var e={"id":"diamond","clip":0}
	g.opened_crate={"owner":"测试","node":node,"items":[e,e.duplicate()]}
	g._refresh_bag()
	await process_frame
	await process_frame
	drag(v,g.bag_grid.get_child(0),left,false)
	assert(g.opened_crate.items.size()==2)
	var end=v.board.position+v.board.size-Vector2(20,20)
	drag(v,g.bag_grid.get_child(0),end)
	assert(bag[1].cell==19 and g.opened_crate.items.size()==1)
	g._take_loot(e)
	assert(g.opened_crate.items.size()==1)
	g._sell_bag_item(1)
	assert(f.cash==2500)
	g._toggle_bag()
	print("CHEST PASS")
	var piles=s.valuables.piles
	assert(piles.size()>0 and piles.size()<=40)
	var point=piles[0].node.position
	bot.position=point
	g.player.position=point+Vector3.RIGHT*10
	var before=piles.size()
	while g._store_entry(ai,{"id":"ammo","clip":0}): pass
	s.valuables.collect(g,bot)
	assert(piles.size()==before)
	g.bot_bags[ai].pop_back()
	s.valuables.collect(g,bot)
	assert(piles.size()==before-1 and Inventory.TREASURE.has(g.bot_bags[ai].back().id))
	bot.position+=Vector3.RIGHT*10
	g.player.position=point
	assert(s.valuables.place(g,point,"ruby"))
	while g._store_entry(f,{"id":"ammo","clip":0}): pass
	s.valuables.collect(g,g.player)
	assert(piles.size()==before)
	var gun=Node3D.new()
	g.add_child(gun)
	gun.position=point+Vector3.UP*.2
	g.drops.append({"node":gun,"id":"m4a1","clip":15})
	assert(not g._pickup(g.player,true) and not f.slots.has("primary"))
	assert(g.purchase("ammo")=="背包空间不足" and f.cash==2500)
	bag.clear()
	assert(g._pickup(g.player,true) and f.slots.primary=="m4a1")
	s.valuables.collect(g,g.player)
	assert(bag.back().id=="ruby")
	assert(s.homes.community.value(g.menu,bag[0])==14500)
	g._discard_treasure(0)
	s.valuables.collect(g,g.player)
	assert(bag.is_empty())
	g.player.position+=Vector3.RIGHT*5
	s.valuables.collect(g,g.player)
	g.player.position=point
	s.valuables.collect(g,g.player)
	assert(bag.back().id=="ruby")
	g.bot_bags[ai].clear()
	s.allies.ask(g,bot,g.player)
	s.allies.answer(g,bot,true)
	g._toggle_bag()
	v.context({"from":"bag","index":0,"entry":bag[0]})
	assert(v.actions.has_node("Recipients"))
	v.actions.get_node("Recipients").id_pressed.emit(0)
	g._toggle_bag()
	assert(bag.is_empty() and g.bot_bags[ai].back().id=="ruby")
	print("TREASURE PASS")
	g.return_lobby()
	g.queue_free()
	await process_frame
	quit()
