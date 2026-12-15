extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	game.survival.homes.path="user://test_revision_%d.json"%Time.get_ticks_usec()
	game.survival.homes.read_save()
	game.menu.select_mode("survival")
	game.menu.survival_players=6
	game.menu.arena="foundry" if "--foundry" in OS.get_cmdline_user_args() else "winter"
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	await physics_frame
	var s=game.survival
	var bot=game.state_by_body.keys()[1]
	var f=game.state_by_body[bot]
	print("LOADED ",game.phase," ",game.map_id," ",game.state_by_body.size())
	if game.map_id=="winter": assert(s.ground)
	assert(s.brightness(12)==1 and s.brightness(18)==.1 and s.brightness(20)==0 and s.brightness(4)==0)
	game.elapsed=0
	s.tick(game)
	for item in game.drops:
		assert(item.node.has_node("Lid") and item.id not in s.Cargo.PREMIUM)
	assert(s.scan(game,game.player))
	game._update_hud()
	assert(not game.map_open and game.hud.map_contacts.size()==1)
	if s.weather:
		s.weather.forecast(s.weather.change_at-.01)
		var initial=s.weather.blended.duplicate()
		var change=s.weather.change_at
		s.weather.forecast(change)
		assert(is_equal_approx(initial[6],s.weather.blended[6]))
		s.weather.forecast(change+12)
		assert(is_equal_approx(s.weather.blended[6],s.weather.PROFILES[s.weather.current][6]))
	var gun=game.drops.filter(func(d): return d.kind=="primary")[0]
	var saved=game.drops
	game.drops=[gun] as Array[Dictionary]
	var start=gun.node.position
	var origin=game.player.position
	var spawn=bot.position
	bot.position=start+Vector3.RIGHT*4
	game.player.position=start+Vector3.RIGHT*9
	bot.set_meta("threat",game.player)
	assert(s.destination(game,bot,f)==start)
	game.player.position=start+Vector3.RIGHT*2
	bot.set_meta("loot_check",-1)
	assert(s.destination(game,bot,f)!=start)
	bot.remove_meta("threat")
	game.player.position=origin
	bot.position=spawn
	game.drops=saved
	print("LOOT RACE PASS")
	var supply=game.drops[0]
	supply.node.position=game.player.position-game.player.global_basis.z*.7
	assert(not game._pickup(game.player,true))
	assert(game._open_crate() and game.bag_grid.columns==4)
	game._take_loot(supply.items[0])
	assert(not game.drops.has(supply))
	print("SUPPLY PASS")
	game.local.slots={"primary":"ak47","primary2":"m4a1","melee":"knife"}
	game.local.clips={"ak47":25,"m4a1":24,"knife":0}
	game.local.equip("m4a1")
	game.survival_bag.clear()
	game._accept_item(game.local,"awp",8)
	game._equip_bag_item(0)
	assert(game.local.slots.primary2=="awp" and game.local.slots.primary=="ak47")
	s.allies.ask(game,bot,game.player)
	s.allies.answer(game,bot,true)
	assert(f.faction==game.local.faction)
	game._toggle_bag()
	game._gift(0)
	assert(f.active=="m4a1" and s.allies.traits[bot].favor==10)
	game._toggle_bag()
	var opponent=game.state_by_body.keys()[2]
	game._damage(opponent,game.player,1,false)
	assert(bot.get_meta("last_attacker")==opponent)
	game._damage(game.player,bot,800,false)
	assert(s.allies.leaders.has(bot))
	game._damage(game.player,bot,1,false)
	assert(not s.allies.leaders.has(bot))
	var other=game.state_by_body.keys()[3]
	s.allies.ask(game,other,game.player)
	s.allies.answer(game,other,false)
	assert(not s.allies.leaders.has(other) and not s.allies.pending)
	game._drop_crate(bot,f)
	var death=game.crates.back()
	assert(death.node.has_node("Lid") and death.items[0].id=="m4a1")
	death.node.position=game.player.position-game.player.global_basis.z*.7
	assert(game._open_crate())
	game._take_loot(death.items[0],true)
	assert(game.survival_bag.back().id=="m4a1")
	if game.bag_panel.visible: game._toggle_bag()
	print("ALLY PASS")
	game.elapsed=300
	s.tick(game)
	assert(not s.cargo.flight.is_empty())
	game.elapsed=s.cargo.flight.at+1
	s.tick(game)
	assert(s.cargo.flight.loads[0].box.has_node("Rig"))
	game.elapsed+=35
	s.tick(game)
	assert(game.crates.back().items.size()==7)
	print("AIR PASS")
	assert(s.raid.exits.size()==4 and s.raid.markers.size()==4)
	var fixed_exits=s.raid.exits.duplicate()
	var original_pos=game.player.position
	game.local.scavenged=3
	for i in 4:
		game.player.position=fixed_exits[i]
		assert(s.raid.nearest(game,game.player)==fixed_exits[i])
		for j in i:
			assert(not s.raid.near(game.player,fixed_exits[j]))
		for t in [0,299.99,300,450,599,839,899,900]:
			game.elapsed=t
			s.raid.tick(game,.01)
			assert(s.raid.can_extract(game,game.player)==(t>=300 and t<900))
			assert(s.raid.exits==fixed_exits)
			if t<300: assert(s.raid.timers.is_empty())
	game.player.position=original_pos
	game.elapsed=301
	game.player.position=fixed_exits[2]
	s.raid.tick(game,.25)
	assert(s.raid.countdown==10)
	game.player.position=fixed_exits[1]
	s.raid.tick(game,.25)
	assert(s.raid.timers[game.player]==.25)
	game.player.position+=Vector3.RIGHT*7
	s.raid.tick(game,.25)
	assert(s.raid.countdown==0)
	game.player.position=original_pos
	print("FOUR EXITS PASS")
	game.elapsed=355
	for i in 30:
		game.elapsed+=.2
		game._tick_bots(.016)
		game._update_hud()
		s.tick(game)
		await physics_frame
	print("SURVIVAL REVISION PASS")
	game.return_lobby()
	if game.menu.music: game.menu.music.stop()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.survival.homes.path))
	game.queue_free()
	await process_frame
	await create_timer(.5).timeout
	quit()
