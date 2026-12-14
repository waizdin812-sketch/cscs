extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	var s=game.survival
	s.homes.path="user://pursuit_%d.json"%Time.get_ticks_usec()
	s.homes.read_save()
	game.menu.select_mode("survival")
	game.menu.survival_players=2
	game.menu.arena="winter"
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	var bot=game.state_by_body.keys()[1]
	var f=game.state_by_body[bot]
	var platform=StaticBody3D.new()
	var shape=CollisionShape3D.new()
	shape.shape=BoxShape3D.new()
	shape.shape.size=Vector3(40,1,40)
	platform.add_child(shape)
	game.add_child(platform)
	platform.position=Vector3(0,249.5,0)
	var start=Vector3(0,250.01,0)
	bot.position=start
	bot.rotation.y=0
	bot.reaction_time=.15
	bot.set_meta("think_at",0)
	game.elapsed=65
	var h=s.horde
	h.next_wave=100
	var z=h.spawn(game,start+Vector3.FORWARD*8,"tank")
	z.rotation.y=PI
	await physics_frame
	assert(z.movement_speed>game._movement_speed())
	h.hurt(game,z,bot,1,Vector3.FORWARD,game.catalog.weapons.usp)
	var light=z.impact_velocity.length()
	var short_time=h.living[z].stagger
	z.impact_velocity=Vector3.ZERO
	h.hurt(game,z,bot,1,Vector3.FORWARD,game.catalog.weapons.awp)
	assert(z.impact_velocity.length()>light and h.living[z].stagger>short_time)
	h.tick(game,1.0/60)
	assert(z.staggered and z.position.z<start.z-8)
	print("IMPACT PASS ",light," ",z.impact_velocity.length())
	z.impact_velocity=Vector3.ZERO
	h.living[z].stagger=0
	await physics_frame
	s.horde.respond(game,bot,f,INF)
	assert(bot.retreat_direction.z>.8)
	game._accept_item(f,"ak47",30)
	game._accept_item(f,"usp",10)
	var hit=false
	for i in 50:
		await physics_frame
		game.elapsed+=1.0/60
		f.tick(1.0/60)
		game._tick_bots(1.0/60)
		if h.living[z].stagger>0:
			hit=true
			break
		h.tick(game,1.0/60)
	print("PURSUIT ",bot.position," ",z.position," ",f.active," ",f.clips)
	assert(hit and f.active=="ak47" and f.clips.ak47<30)
	assert(bot.position.z>start.z+.3 and z.position.z>start.z-8)
	assert(bot.retreat_direction.z>.8 and z.impact_velocity.z<0)
	f.clips.ak47=0
	f.reserve[f.ammo_type("ak47")]=0
	h.respond(game,bot,f,INF)
	assert(f.active=="usp" and bot.retreat_direction.z>.8)
	var wall=StaticBody3D.new()
	var obstacle=CollisionShape3D.new()
	obstacle.shape=BoxShape3D.new()
	obstacle.shape.size=Vector3(1,3,.3)
	wall.add_child(obstacle)
	game.add_child(wall)
	wall.position=bot.position+Vector3.BACK*1.05
	await physics_frame
	await physics_frame
	h.respond(game,bot,f,INF)
	assert(absf(bot.retreat_direction.x)>.6)
	assert(not bot.test_move(bot.global_transform,bot.retreat_direction*1.6))
	print("SIDESTEP PASS")
	bot.position=start
	for scenario in ["dodge","stagger","hit"]:
		z.position=start+Vector3.FORWARD*1.18
		z.rotation.y=PI
		z.velocity=Vector3.ZERO
		await physics_frame
		for i in 110:
			game.elapsed+=.016
			h.tick(game,.016)
			if h.living[z].swing: break
			await physics_frame
		assert(h.living[z].swing==bot and f.hp==1000)
		if scenario=="dodge": bot.position+=Vector3.RIGHT*3
		if scenario=="stagger": h.hurt(game,z,bot,1,Vector3.FORWARD,game.catalog.weapons.usp)
		for i in 19:
			game.elapsed+=.016
			h.tick(game,.016)
			if i<11: assert(f.hp==1000)
			await physics_frame
		assert(f.hp==(900 if scenario=="hit" else 1000))
		bot.position=start
	print("CONTACT DODGE STAGGER PASS")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(s.homes.path))
	game.return_lobby()
	await process_frame
	game.queue_free()
	await process_frame
	print("PURSUIT PASS")
	quit()
