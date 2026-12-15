extends SceneTree
func _initialize():
	call_deferred("run")

func key(game,code):
	var event = InputEventKey.new()
	event.keycode = code
	event.pressed = true
	game._unhandled_input(event)

func run():
	var game = load("res://scenes/match.tscn").instantiate()
	game.stage = "36"
	root.add_child(game)
	game.survival.homes.path="user://legacy_test_%d.json"%Time.get_ticks_usec()
	game.survival.homes.read_save()
	game.menu.select_mode("survival")
	game.menu.survival_players = 6
	game.menu.t_players = 3
	await process_frame
	print("UI ",game.menu.panel.size," ",game.menu.model_frame.size)
	for arena in ["winter","foundry"]:
		game.menu.arena = arena
		await game._load_match("survival","gsg9")
		game.set_physics_process(false)
		await physics_frame
		var actors = game.state_by_body.keys()
		var bot = actors[1]
		assert(game.drops.is_empty() and game._can_buy(game.player))
		for b in actors:
			assert(game.state_by_body[b].slots.values() == ["knife"])
			assert(game.routes.graph.get_point_connections(game.routes.area_at(b.position)).size()>=2)
			for other in actors:
				if b != other: assert(b.position.distance_to(other.position)>2.5)
		game.phase = "active"
		assert(not bot.point_visible(bot.position+Vector3.UP*1.35+bot.global_basis.z*2))
		key(game,KEY_P)
		assert(bot.animation.speed_scale == 0)
		key(game,KEY_P)
		assert(bot.animation.speed_scale == 1)
		key(game,KEY_F)
		assert(game.survival.light.visible)
		key(game,KEY_M)
		assert(game.map_open)
		game._update_hud()
		await process_frame
		key(game,KEY_M)
		game._fill_scoreboard()
		var start_pos = game.player.position
		key(game,KEY_N)
		assert(not game.live_watch and game.player.position==start_pos)
		assert(actors.size()==6 and game.tally().size()==6 and game.local.cash==0)
		print("FFA PASS ",arena)
		game.elapsed = 0
		game._tick_rules(.016)
		key(game,KEY_C)
		var marked = game.survival.tracked(game,game.player)
		assert(marked and not game.map_open)
		for other in actors:
			if other!=game.player: assert(game.player.position.distance_to(other.position)>=game.player.position.distance_to(marked.position))
		game._update_hud()
		assert(game.survival.scan_label(game).contains("护甲") and not game.hud.map_contacts.is_empty())
		game.elapsed = 29.99
		assert(game.survival.tracked(game,game.player)==marked)
		game.elapsed = 30
		assert(not game.survival.tracked(game,game.player) and not game.survival.scan(game,game.player))
		game.elapsed = 60
		assert(game.survival.scan(game,game.player))
		game.survival.destination(game,bot,game.state_by_body[bot])
		assert(game.survival.tracked(game,bot)!=null)
		print("SCAN PASS ",arena)
		key(game,KEY_M)
		var saved = game.player.position
		for spot in game.survival.spots.slice(0,100):
			game.map_camera.position = spot+Vector3.UP*260
			for pressed in [true,false]:
				var select = InputEventMouseButton.new()
				select.position = game.marks.size*.5
				select.button_index = MOUSE_BUTTON_LEFT
				select.pressed = pressed
				game._unhandled_input(select)
			if game.survival.landing.is_finite(): break
		var target = game.survival.landing
		assert(target.is_finite())
		key(game,KEY_X)
		assert(game.player.position==target and not game.map_open and game.survival.blink_at==game.elapsed+60)
		key(game,KEY_M)
		game.survival.landing = saved
		key(game,KEY_X)
		assert(game.map_open and game.player.position==target)
		key(game,KEY_M)
		game.player.position = saved
		print("BLINK PASS ",arena)
		if arena=="winter":
			var w = game.survival.weather
			for kind in ["rain","snow","sunny","wind","cloudy"]:
				w.apply(kind)
				w.transition=0
				w.previous=kind
				w.change_at=60
				w.forecast(12)
				w._physics_process(.2)
				assert(w._precipitation.visible==(kind in ["rain","snow"]))
				assert(w._wind.playing and w._rain.playing==(kind=="rain"))
				w.forecast(w.change_at)
				assert(w.current!=kind)
			print("WEATHER PASS")
		game.elapsed = 30
		if arena == "winter":
			var d = game.survival.district
			var space = root.world_3d.direct_space_state
			for x in [-1,0,1]:
				for z in [-1,0,1]:
					if x==0 and z==0: continue
					var direction = Vector3(x,0,z)
					for y in [2,175]:
						var hit = space.intersect_ray(PhysicsRayQueryParameters3D.create(direction*613+Vector3.UP*y,direction*630+Vector3.UP*y,1))
						assert(hit.collider.name=="CoastBoundary" and abs(max(abs(hit.position.x),abs(hit.position.z))-618)<.05)
			print("BOUNDARY PASS")
			assert(game.drops.size()==game.survival.WAVE.values().reduce(func(a,b):return a+b,0))
			print("floors ",d.floors.size()," landmarks ",d.landmarks," doors ",d.doors.size())
			assert(d.walkers.size()==2*d.landmarks.size() and d.landmarks.size()==3)
			var residents := {}
			for walker in d.walkers:
				var source: String = walker.actor.get_child(0).scene_file_path
				assert(source.begins_with("res://assets/maps/winter/npc/"))
				assert(walker.anim.has_animation("stroll"))
				residents[source.get_file()] = true
			assert(residents.size()==6 and residents.has_all(["Tifa.scn","MHXX.scn","PillarWoman.scn"]))
			print("INDEPENDENT RESIDENTS PASS ",residents.keys())
			var city = d.city
			assert(city.lifts.size()==d.PLAN.data.plots.filter(func(row):return int(row[3]) in [2,4]).size() and city.streets.size()==d.PLAN.data.roads.size() and city.spawned==city.MAX_VEHICLES)
			var tower = d.landmarks["世贸大厦"]+Vector3(-5.9,0,5.65)
			game.player.position = tower
			key(game,KEY_F)
			assert(city.selecting)
			key(game,KEY_DOWN)
			key(game,KEY_DOWN)
			key(game,KEY_F)
			assert(city.riding and city.destination==10)
			for i in 100: city.tick(game,.1)
			assert(not city.riding and abs(game.player.position.y-tower.y-36)<.1)
			city.hurt(game,d.walkers[0].body,120,game.player)
			assert(d.walkers[0].hp<=0)
			city.suspect = game.player
			city.dispatch(game.player.position)
			for i in 70: city.tick(game,.1)
			assert(is_instance_valid(city.officer) and not game.state_by_body.has(city.officer))
			assert(city.officer_hp==30 and city.officer.held.instance)
			assert(city.officer.model.scene_file_path=="res://assets/maps/winter/npc/Police_Male_01.scn")
			assert(city.officer.held.get_parent() is BoneAttachment3D)
			for motion in ["aim","run","shoot","hurt","death"]:
				assert(city.officer.animation.has_animation(motion))
			print("INDEPENDENT PATROL PASS")
			var previous = game.player.position
			var pos = d.landmarks["世贸大厦"]+Vector3(0,36.06,0)
			game.player.position = pos
			city.officer.position = pos+Vector3(0,0,3)
			city.officer.rotation.y = 0
			city.officer.view_pitch = 0
			city.officer.velocity = Vector3.ZERO
			await physics_frame
			await physics_frame
			assert(city.officer.has_sight(game.player))
			for i in 90: city.tick(game,.016)
			assert(city.officer.last_action=="shoot")
			game.player.position = previous
			city.hurt(game,city.officer,29,game.player)
			assert(city.officer_hp==1)
			city.hurt(game,city.officer,1,game.player)
			assert(not is_instance_valid(city.officer))
			print("CITY PASS ",city.traffic.fleets.size()," routes")
			city.clear_report()
			game.rng.seed = 324
			var reported = 0
			for i in 200:
				city.report(game,bot)
				if city.calls.has(bot): reported += 1
				city.calls.clear()
			assert(reported>70 and reported<130)
			print("REPORT PASS ",reported,"/200")
			city.calls.append(bot)
			city.tick(game,.016)
			assert(city.suspect==bot)
			city.clear_report()
			var door = d.doors.filter(func(x):return not x.locked)[0]
			bot.position = door.position+Vector3(1,0,1.8)
			bot.rotation.y = 0
			d.assist(bot)
			assert(door.opened)
		else:
			var arch = game.foundry_architecture
			assert(game.drops.size()==game.survival.WAVE.values().reduce(func(a,b):return a+b,0))
			print("foundry floors ",arch.floors.size())
			for point in arch.floors:
				assert(game.routes.graph.get_point_position(game.routes.area_at(point)).distance_to(point)<.2)
			var door = arch.doors.filter(func(x):return not x.locked)[0]
			bot.position = door.global_position+Vector3(.75,0,1.8)
			bot.rotation.y = 0
			game.survival.destination(game,bot,game.state_by_body[bot])
			assert(door.opened)
		game._tick_bots(.016)
		game.local.give("awp")
		game._refresh_weapon()
		game.local.clips.awp = 3
		for level in [40,10,90]:
			game._cycle_optic()
			assert(game.camera.fov == level)
			var motion = InputEventMouseMotion.new()
			motion.relative = Vector2(150,75)
			var expected = {40:80,10:20,90:150}[level]
			assert(game._optic_motion(motion).relative.is_equal_approx(Vector2(expected,expected*.5)))
		var drag = InputEventMouseMotion.new()
		drag.relative = Vector2(40,20)
		drag.button_mask = MOUSE_BUTTON_MASK_LEFT
		key(game,KEY_M)
		var start = game.map_camera.position
		game._unhandled_input(drag)
		assert(game.map_camera.position != start)
		key(game,KEY_M)
		key(game,KEY_G)
		assert(game.local.active=="knife")
		key(game,KEY_G)
		assert(game.local.active=="awp" and game.local.clips.awp==3)
		var positions: Array[Vector3] = []
		var shortest = INF
		for i in 64:
			var spawn = game.survival.spawn_point(positions)
			for other in positions: shortest = min(shortest,other.distance_to(spawn))
			positions.append(spawn)
		print("64 spawn separation ",arena," ",shortest)
		assert(shortest>12)
		check_supplies(game,bot)
		game.start_round()
		assert(game.local.active=="knife" and game.drops.is_empty())
		game.elapsed=899
		game.time_left=1
		game._tick_rules(.016)
		assert(game.phase=="active")
		for id in ["ak47","m4a1","awp"]: assert(game._accept_item(game.local,id,3))
		key(game,KEY_1)
		assert(game.local.active=="ak47")
		key(game,KEY_2)
		assert(game.local.active=="m4a1")
		key(game,KEY_TAB)
		assert(game.bag_panel.visible)
		game._equip_bag_item(0)
		assert(game.local.slots.primary2=="awp")
		game._sell_bag_item(0)
		assert(game.local.cash==floori(game.catalog.weapons.m4a1.price*.1))
		key(game,KEY_TAB)
		game.local.cash=10000
		key(game,KEY_B)
		assert(game.menu.screen=="shop" and game.menu.allowed)
		game.menu.close()
		game.local.reserve[game.local.ammo_type("m4a1")]=game.catalog.weapons.m4a1.reserve
		assert(game.purchase("m4a1")=="无法购买" and game.local.cash==10000)
		for id in ["ammo","medkit","armor"]:
			assert(game.purchase(id).contains("已购买"))
			assert(game.survival_bag[0].id==id)
			game._sell_bag_item(0)
		assert(game.local.cash==9145)
		assert(game._accept_item(game.local,"m4a1",2))
		assert(game._accept_item(game.local,"m4a1",2))
		assert(not game._accept_item(game.local,"m4a1",2))
		game.local.hp=980
		game.survival.consume(game.local,"medkit")
		assert(game.local.hp==1000)
		game._damage(bot,game.player,5000,false)
		assert(game.phase=="killcam")
		game._physics_process(4.1)
		assert(game.phase=="results" and game.menu.info.text.contains("遗失"))
		print("SURVIVAL PASS ",arena)
		game.return_lobby()
		await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.survival.homes.path))
	if game.menu.music: game.menu.music.stop()
	game.queue_free()
	await process_frame
	await create_timer(.25).timeout
	quit()

func check_supplies(game,bot):
	var wave=game.drops.size()
	var first = game.drops[0].node
	var counts := {}
	for drop in game.drops:
		counts[drop.kind] = counts.get(drop.kind,0)+1
		assert(drop.node.has_node("Lid") and drop.expires_at==120)
	assert(counts==game.survival.WAVE)
	assert(game.drops.filter(func(d): return d.floor_item).size()==10)
	game._drop_item(game.player,"awp")
	var discarded = game.drops.back().node
	for t in [30,60,90,119.99,120,150,360]:
		game.elapsed = t
		game.survival.tick(game)
		assert(game.drops.size()==1+wave*mini(2,1+floori(t/60.0)))
		assert(first.is_queued_for_deletion()==(t>=120))
		assert(not discarded.is_queued_for_deletion())
		for drop in game.drops:
			if drop.get("supply",false): assert(drop.expires_at>t)
	discarded.position += Vector3.UP*10
	var f = game.local
	var ammo = game.drops.filter(func(d): return d.get("kind")=="ammo")[0]
	ammo.node.position = game.player.position+Vector3.UP*.3
	assert(not game._pickup(game.player,true))
	f.give("usp",1)
	f.give("awp",2)
	f.equip("knife")
	f.reserve.clear()
	assert(game._open_crate())
	game._take_loot(ammo.items[0])
	assert(f.active=="knife" and f.clips.awp==2)
	assert(game.survival_bag.back().id=="ammo" and f.reserve.is_empty())
	game._apply_ammo(game.survival_bag.back(),"primary","awp")
	assert(f.clips.awp==game.catalog.weapons.awp.clip and f.reserve[f.ammo_type("awp")]==game.catalog.weapons.awp.reserve)
	assert(f.clips.usp==1 and not f.reserve.get(f.ammo_type("usp"),0))
	assert(game.survival.useful(f,"side_ammo"))
	var med = game.drops.filter(func(d): return d.get("kind")=="medkit")[0]
	med.node.position = game.player.position+Vector3.UP*.3
	f.hp = 30
	assert(game._open_crate())
	game._take_loot(med.items[0])
	assert(f.hp==30 and game.survival_bag.back().id=="medkit")
	game._equip_bag_item(game.survival_bag.size()-1)
	assert(f.hp==130)
	var armor = game.drops.filter(func(d): return d.get("kind")=="armor")[0]
	armor.node.position = bot.position+Vector3.UP*.3
	assert(game._pickup(bot,true) and game.state_by_body[bot].armor==armor.clip)
	print("SUPPLIES PASS ",game.map_id)
