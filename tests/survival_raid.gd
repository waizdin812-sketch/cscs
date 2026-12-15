extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	var s=game.survival
	var db=s.homes
	db.path="user://test_raid_%d.json"%Time.get_ticks_usec()
	db.read_save()
	game.menu.select_mode("survival")
	var roster=game.menu.survival_roles
	var models={}
	for id in roster:
		var path=game.catalog.roles[id].model
		assert(not models.has(path) and ResourceLoader.exists(path))
		models[path]=true
	print("AVAILABLE ROLES ",models.size())
	var full="--full" in OS.get_cmdline_user_args()
	game.menu.survival_players=150 if full else 6
	game.menu.arena="foundry" if "--foundry" in OS.get_cmdline_user_args() else "winter"
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	await physics_frame
	var actors=game.state_by_body.keys()
	assert(actors.size()==(roster.size()+1 if full else 6))
	var ids={}
	for person in actors:
		var state=game.state_by_body[person]
		assert(person==game.player or not ids.has(state.role_id))
		if person!=game.player: ids[state.role_id]=true
		assert(state.hp==1000 and state.slots.values()==["knife"])
		assert(db.home(db.key_for(game,person)).items.is_empty())
	var bot=actors[1]
	var f=game.state_by_body[bot]
	var key=db.key_for(game,bot)
	assert(is_equal_approx(bot.movement_speed,game._movement_speed()))
	print("UNIQUE SPAWN PASS ",actors.size())
	s.consume(f,"armor",1000)
	s.consume(f,"helmet",200)
	game._damage(game.player,bot,100,true,Vector3.INF,Vector3.ZERO,"head")
	assert(f.hp==950 and f.helmet_hp==150 and f.armor==1000)
	s.consume(f,"medkit")
	assert(f.hp==1000)
	game.elapsed=59.99
	game._tick_rules(.016)
	assert(s.horde.living.is_empty())
	game.elapsed=60
	game._tick_rules(.016)
	assert(not s.horde.living.is_empty())
	print("WAVE PASS ",s.horde.living.size())
	var z=s.horde.living.keys()[0]
	z.position=game.player.position+Vector3.BACK*1.2
	z.rotation.y=0
	s.horde.living[z].next=0
	for i in 55:
		game.elapsed+=.016
		s.horde.tick(game,.016)
		if game.local.hp<1000: break
		await physics_frame
	assert(game.local.hp<1000 and not game.local.infected)
	s.horde.hurt(game,z,game.player,1000)
	assert(game.local.cash==200 and not s.horde.living.has(z))
	print("CLAW PASS")
	game._accept_item(f,"usp",7)
	f.scavenged=3
	var first_exits=s.raid.exits.duplicate()
	assert(first_exits.size()==4)
	for i in 4:
		var evacuee=actors[i+1]
		evacuee.position=first_exits[i]
		game.state_by_body[evacuee].scavenged=3
		game.state_by_body[evacuee].cash=100+i
		s.raid.seekers[evacuee]=true
	game.elapsed=299.99
	s.raid.extract(game,bot)
	assert(not f.extracted)
	s.raid.tick(game,5)
	assert(s.raid.timers.is_empty())
	game.elapsed=300
	s.raid.tick(game,5)
	game.elapsed=309.75
	s.raid.tick(game,9.75)
	for i in 4:
		assert(s.raid.timers[actors[i+1]]==9.75)
	game.elapsed=310
	s.raid.tick(game,.25)
	db.read_save()
	for i in 4:
		assert(game.state_by_body[actors[i+1]].extracted)
		assert(db.home(db.key_for(game,actors[i+1])).cash==100+i)
	print("FOUR EXIT DEPOSITS PASS")
	assert(f.extracted and not bot.visible)
	assert(db.home(key).items.size()==3)
	game.player.position=s.raid.exits[0]
	s.raid.extract(game,game.player)
	assert(game.phase=="active")
	game._accept_item(game.local,"ak47",17)
	game.survival_bag.append({"id":"medkit","clip":0,"value":0})
	game.local.scavenged=3
	s.raid.extract(game,game.player)
	assert(game.phase=="results" and game.local.extracted)
	db.read_save()
	assert(db.home(key).items.size()==3 and db.home("player").items.size()==2)
	assert(db.home("player").cash==200)
	print("DEPOSIT PASS")
	db.selected=[1]
	db.wallet=80
	game.start_round()
	assert(s.raid.exits.size()==4 and s.raid.exits!=first_exits)
	assert(game.local.active=="ak47" and game.local.clips.ak47==17)
	var returned: Array=db.home(key).items
	assert((f.active=="usp" and f.clips.usp==7) or returned.any(func(e):return e.id=="usp"))
	assert(f.helmet_hp==150 or returned.any(func(e):return e.id=="helmet"))
	assert(f.armor==1000 or returned.any(func(e):return e.id=="armor"))
	var left_at_home:=returned.size()
	db.read_save()
	assert(db.home(key).items.size()==left_at_home and db.home("player").items.size()==1)
	assert(db.home("player").cash==120)
	game._damage(game.player,bot,5000,false)
	assert(not f.extracted and f.hp==0)
	game.elapsed=900
	game.local.scavenged=3
	game.player.position=s.raid.exits[0]
	s.raid.extract(game,game.player)
	assert(not game.local.extracted)
	game._tick_rules(.016)
	assert(game.phase=="results" and not game.local.extracted)
	game.return_lobby()
	db.read_save()
	assert(db.home(key).items.size()==left_at_home)
	assert(db.home("player").items.size()==1 and db.home("player").items[0].id=="medkit")
	assert(db.home("player").cash==120)
	db.wallet=40
	game.menu.survival_players=3
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	assert(game.local.cash==40)
	game.return_lobby()
	db.read_save()
	assert(db.home("player").cash==80 and db.home("player").items.size()==1)
	print("LOSS PASS")
	db.open(game.menu)
	db.switch_tab(game.menu,"布置")
	db.buy(game.menu,"椅子")
	db.visit(game.menu,"nina")
	await process_frame
	var room=game.menu.get_child(-1)
	assert(room.guest and room.cam)
	var esc=InputEventKey.new()
	esc.keycode=KEY_ESCAPE
	esc.pressed=true
	room._input(esc)
	await process_frame
	assert(game.menu.panel.visible)
	print("HOME PASS")
	game.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	print("RAID PASS")
	quit()
