extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	RenderingServer.set_render_loop_enabled(false)
	var game = load("res://scenes/match.tscn").instantiate()
	game.stage = "36"
	root.add_child(game)
	game.menu.select_mode("survival")
	game.menu.ct_players = 1
	game.menu.t_players = 1
	game.menu.arena = "winter"
	await process_frame
	await game._load_match("survival","gsg9")
	game.set_physics_process(false)
	game.phase = "active"
	game.survival.weather.apply("sunny")
	game.survival.weather.change_at = 500
	game.survival.tick(game)
	var d = game.survival.district
	var city = d.city
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.current = true
	cam.far = 180
	RenderingServer.set_render_loop_enabled(true)
	for layer in game.find_children("*","CanvasLayer",true,false): layer.hide()
	game.weapon_overlay.hide()
	game.get_node("ContactOcclusion").hide()
	root.msaa_3d = Viewport.MSAA_DISABLED
	game.player.position = Vector3(135,2.5,-23)
	city.suspect = game.player
	city.dispatch(game.player.position)
	for i in 65: city.tick(game,.1)
	var body = city.officer
	body.rotation.y = -PI/2
	body.animation.advance(.1)
	var foot: Vector3 = body.position
	print("officer ",foot,city.patrol.position)
	d.set_physics_process(false)
	for walker in d.walkers:
		walker.actor.position = walker.base
		walker.actor.rotation.y = 0
		walker.anim.seek(.23,true)
		walker.anim.speed_scale = 0
	print("landmarks ",d.landmarks)
	var shots = [
		["pool",Vector3(175,4.6,67.6),Vector3(170,2.4,60),63],
		["pool_people",Vector3(174.74,3.45,66),Vector3(174.74,3.04,61),26],
		["pool_detail",Vector3(175.74,3.59,62.55),Vector3(175.62,3.54,61),24],
		["officer",foot+Vector3(1.9,1.38,1.65),foot+Vector3.UP*1.02,50],
		["patrol",foot+Vector3(6,1.8,3.5),city.patrol.position.lerp(foot,.45)+Vector3.UP,32],
		["resident",Vector3(175.62,4.04,-19),Vector3(175.62,3.68,-23),28],
		["citizens",Vector3(175.62,3.7,23),Vector3(175.62,3.4,19),30],
		["snow",Vector3(188,5,3),Vector3(174,7,-22),62],
		["stairs",Vector3(175,4,-16),Vector3(179,4.8,-24),51],
		["staff",Vector3(172,4.1,-16),Vector3(175,3.53,-23),63],
		["rain",Vector3(188,5,3),Vector3(174,7,-22),62]]
	for shot in shots:
		if "--indoor" in OS.get_cmdline_user_args() and shot[0] in ["officer","patrol","snow","rain"]: continue
		if shot[0]=="resident":
			var walker = d.walkers[0]
			walker.actor.rotation.y = 0
			walker.anim.seek(.23,true)
		if shot[0] in ["snow","rain"]: game.survival.weather.apply(shot[0])
		cam.position = shot[1]
		cam.look_at(shot[2])
		cam.fov = shot[3]
		game.survival.weather._physics_process(.3)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("res://docs/winter/"+shot[0]+".jpg",.95)
		print("saved ",shot[0])
	quit()
