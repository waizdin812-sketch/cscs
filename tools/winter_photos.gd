extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	seed(28)
	var map = load("res://assets/maps/winter/winter.gd").new()
	root.add_child(map)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38,32,0)
	sun.light_energy = .83
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 190
	root.add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = ProceduralSkyMaterial.new()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#d6e2f5")
	env.ambient_light_energy = .55
	env.sky.sky_material.ground_bottom_color = Color("#aabace")
	env.sky.sky_material.ground_horizon_color = Color("#bccfde")
	env.sky.sky_material.sky_horizon_color = Color("#bccfde")
	root.msaa_3d = Viewport.MSAA_2X
	seed(28)
	var cam := Camera3D.new()
	cam.environment = env
	cam.far = 1800
	root.add_child(cam)
	var city = map.district.city
	city.dispatch(Vector3(125,2.5,55))
	var car: Vector3 = city.patrol.position
	var shots := [
		["cliff",Vector3(689,64,213),Vector3(562,19,103)],
		["shore",Vector3(681,110,-372),Vector3(546,24,-246)],
		["lift",Vector3(168.1,3.94,-20.05),Vector3(168.1,4.1,-16)],
		["police",car+Vector3(6,2.4,5),car+Vector3.UP],
		["harbor",Vector3(600,113,476),Vector3(525,28,248)],
		["junction",Vector3(25,156,239),Vector3(-98,9,168)],
		["stairs",Vector3(175,4,-16),Vector3(179,4.8,-24)],
		["tower",Vector3(197,25,19),Vector3(174,20,-23)],
		["pool",Vector3(175,4.6,67.6),Vector3(170,2.4,60)],
		["school",Vector3(166.9,4.14,24.3),Vector3(168.4,3.5,15)],
		["staff",Vector3(172,4.1,-16),Vector3(175,3.53,-23)],
		["river",Vector3(-100,10,15),Vector3(-96,1,-115)],
		["pass",Vector3(330,211,486),Vector3(408,36,387)],
		["city",Vector3(248,238,251),Vector3(47,5,65)],
		["palace",Vector3(-470,10,130),Vector3(-456,7,103)],
		["bridge",Vector3(-56,46,212),Vector3(-82,10,125)],
		["campus",Vector3(186,8,43),Vector3(174,7,19)],
	]
	for shot in shots:
		if OS.get_cmdline_user_args().size() and shot[0] not in OS.get_cmdline_user_args(): continue
		cam.position = shot[1]
		cam.far = 170 if shot[0] in ["school","tower","campus","police"] else 550
		cam.look_at(shot[2])
		cam.fov = 63 if shot[0] in ["pool","school","staff"] else 51
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("res://docs/winter/"+shot[0]+".jpg",.94)
		print("saved ",shot[0])
	quit()
