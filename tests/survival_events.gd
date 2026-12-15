extends SceneTree
func _initialize(): call_deferred("run")

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	var db=s.homes
	db.path="user://events_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	g.menu.survival_players=5
	g.menu.arena="foundry" if "--foundry" in OS.get_cmdline_user_args() else "winter"
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	await physics_frame
	var e=s.events
	var p=g.player
	var f=g.local
	var b=g.state_by_body.keys()[1]
	var npc=g.state_by_body[b]
	g._tick_rules(.016)
	print("LOCK ",e.door," ",e.chest_point)
	assert(is_instance_valid(e.door) and e.door.locked)
	var keyed=g.drops.filter(func(d):return d.get("key",false))
	assert(keyed.size()==3 and keyed[0].node.position.distance_to(e.chest_point)>24)
	assert(not e.unseal(g,e.vault))
	e.loot(g,p,keyed[0])
	p.position=e.door.global_position+Vector3(.85,0,1)
	assert(e.unlock(g) and not e.door.locked and e.unseal(g,e.vault))
	assert(f.cash==350 and not e.keys.has(p))
	print("VAULT PASS")
	var target=e.site(g,p.position,INF)
	assert(target.is_finite())
	p.position=target+Vector3.RIGHT
	b.position=target+Vector3.LEFT
	e.start(g,"停电",target)
	if s.district: assert(not s.district.city.powered)
	assert(e.interact(g,p,KEY_F) and f.cash==750)
	if s.district: assert(s.district.city.powered)
	e.start(g,"医疗援助",target)
	e.interact(g,p,KEY_F)
	e.interact(g,p,KEY_F)
	assert(g.survival_bag.size()==1 and e.stock==5)
	e.start(g,"黑市",target)
	assert(e.interact(g,p,KEY_K) and f.cash==770 and g.survival_bag.is_empty())
	e.interact(g,p,KEY_I)
	assert(f.cash==670 and e.stored==100)
	e.interact(g,p,KEY_O)
	npc.cash=200
	e.stock=1
	e.interact(g,b,KEY_F)
	e.interact(g,p,KEY_F)
	assert(e.stock==0 and npc.armor==300 and f.cash==770)
	e.start(g,"赏金",target)
	for i in 3: e.kill(g,p)
	assert(f.cash==1270)
	print("ECONOMY PASS")
	e.start(g,"暴风雪",target)
	for i in 9: g.survival_bag.append({"id":"armor","clip":300,"value":0})
	g.elapsed=151
	e.tick(g,12)
	s._daylight(g,g.elapsed)
	e.check(g)
	assert(e.speed(p)<1 and e.load_kg[p]>=36)
	g._set_map_view(true)
	g._update_hud()
	await process_frame
	g._set_map_view(false)
	e.close(g)
	for t in [160,350,510,690,830]:
		g.elapsed=t
		e.tick(g,.016)
		g._update_hud()
		g._tick_bots(.016)
		await physics_frame
	print("DIRECTOR PASS")
	g.elapsed=120
	e.start(g,"公路列车",target)
	assert(e.transport.stopped and e.transport.cases.size()==3)
	p.position=e.transport.seat.position+Vector3.RIGHT
	assert(e.transport.board(g))
	var initial=p.position
	g.elapsed+=27
	e.transport.tick(g,e)
	assert(not e.transport.stopped and p.position.distance_to(initial)>5)
	g.elapsed+=9
	e.transport.tick(g,e)
	assert(e.transport.stopped and e.transport.board(g) and not e.transport.riding)
	e.close(g)
	e.start(g,"飞机迫降",target)
	if e.current=="飞机迫降":
		g.elapsed+=21
		e.transport.tick(g,e)
		assert(e.transport.landed and e.transport.cases.size()>0)
		print("LANDING PASS")
	else: print("NO FIELD · FALLBACK ",e.current)
	e.close(g)
	e.start(g,"流动黑市",target)
	assert(e.transport.merchant and e.stock==6)
	p.position=e.point
	f.cash=600
	assert(e.interact(g,p,KEY_6))
	e.close(g)
	e.start(g,"地震",target)
	assert(e.chain==["居民撤离"])
	e.tick(g,.01)
	e.start(g,"居民撤离",target)
	p.position=e.point
	g.survival_bag.append({"id":"medkit","clip":0})
	assert(e.interact(g,p,KEY_F) and e.transport.aided==1)
	assert(not e.interact(g,p,KEY_F))
	e.close(g)
	print("TRANSIT PASS")
	f.scavenged=3
	g.menu.survival_rule="极限寒冬"
	g.elapsed=299.99
	assert(not s.raid.can_extract(g,p))
	g.elapsed=300
	assert(s.raid.can_extract(g,p))
	g.menu.survival_rule="末日委托"
	assert(s.raid.can_extract(g,p))
	g.menu.survival_rule="自由撤离"
	f.hp=500
	s.consume(f,"fieldpack",7)
	s.consume(f,"medkit")
	assert(f.hp==620)
	assert(s.pack_name("fieldpack",7).contains("轻盈"))
	assert(e.mass(g,p)<36)
	print("PERKS PASS")
	g.return_lobby()
	g.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	print("EVENTS PASS")
	quit()
