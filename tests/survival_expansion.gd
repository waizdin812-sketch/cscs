extends SceneTree

const Inv=preload("res://scripts/survival_inventory.gd")

func _initialize():
	call_deferred("run")

func run():
	root.size=Vector2i(1280,720)
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	var db=s.homes
	db.path="user://expansion_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	var h=db.home("player")
	h.cash=900
	h.items=[{"id":"usp","clip":2},{"id":"side_ammo","clip":0},{"id":"diamond","clip":0},{"id":"ammo","clip":0}]
	h.furniture=["储物柜","床"]
	db.home("ai/nina").resident=true
	db.home("ai/nina").favor=80
	db.home("ai/nina").furniture=["木桌"]
	h.materials=1
	h.cash+=500
	db.switch_tab(g.menu,"仓库")
	db.manage_stock(g.menu,"扩容",[],"")
	assert(db.capacity()==200 and h.cash==900 and h.materials==0)
	db.manage_stock(g.menu,"堆叠",[],"")
	h.items.append({"id":"ammo","clip":0})
	assert(db.usage(g.catalog)==4)
	g.menu.warehouse.refresh()
	assert(g.menu.warehouse.tiles.size()==4)
	h.items.pop_back()
	g.menu.warehouse.manage()
	db.manage_stock(g.menu,"锁定",[2],"")
	assert(h.items[2].locked and not db.prep.move(db,g.catalog,"stock",h.items[2],"auto"))
	assert(db.prep.move(db,g.catalog,"stock",h.items[0],"auto"))
	assert(db.prep.move(db,g.catalog,"stock",h.items[1],"bag",Rect2i(4,3,1,1)))
	db.wallet=300
	db.manage_stock(g.menu,"保存",[],"一")
	db.manage_stock(g.menu,"赠送",[3],"nina")
	assert(db.home("ai/nina").items[0].id=="ammo")
	db.read_save()
	h=db.home("player")
	db.manage_stock(g.menu,"应用",[],"一")
	assert(db.prep.gear.secondary.id=="usp" and db.prep.bag.front().cell==19)
	assert(not db.prep.restore(db,g.catalog,{"wallet":0,"rows":[{"id":"missing","slot":"bag","clip":0}]}))
	assert(db.prep.gear.secondary.id=="usp")
	db.community.book(db,"nina")
	h.appointment.at=0
	db.home("ai/nina").cash=100
	db.visit(g.menu,"")
	await process_frame
	var room=g.menu.get_child(-1)
	room.doorbell()
	assert(room.nearby()=="开门迎接")
	room.welcome()
	assert(room.guest and h.food==1 and not h.has("appointment"))
	room.cam.position=Vector3(3,1.6,2.64)
	assert(room.nearby()=="打开仓库")
	var ev=InputEventKey.new()
	ev.pressed=true
	ev.keycode=KEY_F
	room._input(ev)
	await process_frame
	db.visit(g.menu,"nina",true)
	await process_frame
	room=g.menu.get_child(-1)
	assert(room.away and room.furniture.has("木桌") and not room.furniture.has("床"))
	room.cam.position=room.guest.position+Vector3.BACK
	room._input(ev)
	assert(room.nearby()=="交付 1 份建材")
	h.materials=1
	room._input(ev)
	assert(h.materials==0 and room.house.repair_done and room.house.furniture.has("储物柜"))
	var check=db.get_script().new()
	check.path=db.path
	check.read_save()
	assert(check.home("ai/nina").repair_done and check.home("player").food==1 and not check.home("player").has("appointment"))
	print("VISITOR PASS")
	ev.keycode=KEY_ESCAPE
	room._input(ev)
	await process_frame
	print("PRESETS AND HOUSE PASS")
	g.menu.lobby()
	g.menu.arena="foundry"
	g.menu.survival_players=4
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	await physics_frame
	if g.metrics:
		g.metrics.capture()
		await process_frame
		g.metrics.capture()
		assert(g.metrics.frames.size()>1)
		g.metrics.flush()
	var b=g.state_by_body.keys()[1]
	var c=g.state_by_body.keys()[2]
	var f=g.local
	assert(g.survival_bag[0].id=="side_ammo" and f.cash==300)
	assert(Inv.icon("side_ammo",0)!=null)
	g._quick_ammo()
	assert(f.clips.usp==g.catalog.weapons.usp.clip and g.survival_bag.is_empty())
	assert(g._store_entry(f,{"id":"usp","clip":1}))
	assert(g._store_entry(f,{"id":"ammo","clip":0}))
	var stored=g.survival_bag[0]
	g._apply_ammo(g.survival_bag[1],"","usp",stored)
	assert(stored.clip==1 and g.survival_bag.size()==2)
	g.purchase("side_ammo")
	g._apply_ammo(g.survival_bag.back(),"","usp",stored)
	assert(stored.full and g.survival_bag.size()==2 and f.cash==210)
	print("SIDE AMMO PASS")
	var network=s.story.network
	network.together(g,b,c,"共同作战",8)
	network.hit(g,b,c)
	assert(network.affinity(g,c,b)==-6 and network.affinity(g,b,c)==8)
	assert(db.save())
	var e=s.events
	var p=g.player
	e.check(g)
	assert(e.limit(p)==20)
	f.pack_perks=66
	e.check(g)
	assert(e.limit(p)==27)
	e.stamina[p]=0
	assert(e.speed(p)<1)
	f.pack_perks=0
	assert(not e.bank.machines.is_empty())
	p.position=e.bank.machines[0].position+Vector3.RIGHT
	assert(e.bank.interact(g,KEY_I) and e.stored==100)
	assert(e.bank.interact(g,KEY_O) and e.stored==0)
	e.bank.store(g,g.survival_bag[1])
	assert(e.bank.contents.size()==1)
	assert(e.bank.interact(g,KEY_6) and g.survival_bag.size()==2)
	assert(e.bank.interact(g,KEY_8) and f.cash==60)
	f.hp=280
	e.bank.tick(g)
	e.bank.tick(g)
	assert(f.hp==480 and e.bank.premium_until==0)
	f.hp=1000
	print("BANK PASS")
	b.position=p.position+Vector3.RIGHT
	s.story.truce[b]=g.elapsed+100
	var other=g.state_by_body[b]
	g.bot_bags[other]=[{"id":"medkit","clip":0}]
	var trade=load("res://scripts/survival_exchange.gd")
	var want=g.bot_bags[other][0]
	var give=g.survival_bag[0]
	var price=trade.quote(g,b,want)
	assert(trade.exchange(g,b,give,want,price,true))
	assert(g.bot_bags[other][0].id=="usp" and g.survival_bag.back().id=="medkit")
	assert(not trade.exchange(g,b,give,want,price,true))
	print("BARTER PASS")
	s.story.truce.clear()
	var target=e.site(g,p.position,INF)
	e.jobs.accept(g)
	assert(e.jobs.current=="调查" and e.jobs.target.is_finite())
	p.position=e.jobs.target
	assert(e.jobs.interact(g))
	p.position=e.jobs.target
	assert(e.jobs.interact(g) and e.jobs.current=="")
	e.jobs.next=0
	e.jobs.count=2
	e.jobs.accept(g)
	assert(e.jobs.passenger)
	p.position=e.jobs.target
	assert(e.jobs.interact(g))
	for i in 2400:
		p.position=e.jobs.passenger.position
		e.jobs.tick(g,.05)
		if e.jobs.step>=e.jobs.path.size(): break
	assert(e.jobs.interact(g) and e.jobs.current=="")
	assert(e.passes.has(p))
	print("CONTRACT PASS")
	e.start(g,"黑市",target)
	p.position=target
	f.cash=900
	assert(e.interact(g,p,KEY_7) and f.cash==820)
	assert(e.interact(g,p,KEY_8) and f.cash==580)
	assert(e.interact(g,p,KEY_8) and f.cash==580)
	e.start(g,"紧急空投",target)
	assert(s.cargo.flight.loads.size()==3)
	g.elapsed=s.cargo.flight.at+36
	s.cargo.tick(g,s.drop_points)
	assert(g.crates.filter(func(box):return box.get("air",false)).size()==3)
	print("EVENTS AND RELATIONS PASS")
	g.menu.survival_rule="赏金猎人"
	for i in 6: e.kill(g,p)
	assert(s.raid.restriction(g,p)=="")
	g.menu.survival_rule="城市霸主"
	for i in 2:
		p.position=s.raid.exits[i]
		for j in 8: e.check(g)
	assert(s.raid.restriction(g,p)=="")
	g.menu.survival_rule="财富战争"
	f.cash=2300
	assert(s.raid.restriction(g,p)=="")
	g.elapsed=360
	e.start(g,"接驳航班",target)
	assert(e.lift.node)
	g.elapsed+=16
	e.lift.tick(g)
	p.position=e.lift.point
	s.allies.leaders[b]=p
	s.allies.traits[b].obedience=5
	other.scavenged=3
	other.cash=3000
	assert(e.lift.ticket(g,p)==0 and e.lift.ticket(g,b)==500)
	assert(e.lift.request(g) and e.lift.boarding and s.raid.nearest(g,p)==p.position)
	assert(e.lift.passenger(g,b) and s.raid.nearest(g,b)==p.position)
	p.position+=Vector3.RIGHT*12
	e.lift.tick(g)
	assert(not e.lift.boarding and not e.lift.passenger(g,b))
	p.position=e.lift.point
	e.passes.clear()
	other.cash=0
	assert(e.lift.request(g) and not e.lift.passenger(g,b))
	e.stored=100
	db.writable=false
	s.raid.extract(g,p)
	db.writable=true
	assert(f.cash==2300 and not f.extracted and e.stored==100)
	h=db.home("player")
	assert(h.returns==0)
	e.close(g)
	print("AIRLIFT PASS")
	b.position=p.position+Vector3.RIGHT
	s.allies.leaders.erase(b)
	s.allies.traits[b].sociability=5
	c.position=p.position+Vector3.RIGHT*10
	s.story.down[p]={"medic":c,"source":c,"until":g.elapsed+40,"since":-1}
	s.allies.traits[b].obedience=5
	g.rng.seed=42
	network.request_help(g,KEY_9)
	assert(s.story.aid_target(g,b)==p)
	assert(s.story.revive(g,p,b) and f.hp==350)
	print("VOLUNTEER PASS")
	s.story.sample(g,"目标")
	s.story.finish(g)
	assert(h.routes[0].marks.size()>=2)
	db.show_route(g.menu,h.routes[0],h.stories[0])
	await process_frame
	print("ROUTE AND GOALS PASS")
	g.return_lobby()
	if g.menu.music: g.menu.music.stop()
	g.queue_free()
	await process_frame
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	quit()
