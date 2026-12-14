extends SceneTree
# Bake inventory portraits in catalog order after changes to the collection.
func _initialize(): call_deferred("run")

func run():
	var studio=preload("res://scripts/survival_collectible_model.gd").new()
	var view=SubViewport.new()
	view.size=Vector2i(1600,1600)
	view.transparent_bg=true
	view.msaa_3d=Viewport.MSAA_4X
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=10
	camera.position.z=6
	view.add_child(camera)
	camera.environment=Environment.new()
	camera.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	camera.environment.ambient_light_energy=.52
	camera.environment.ambient_light_color=Color("#d5edff")
	for i in 2:
		var light=DirectionalLight3D.new()
		view.add_child(light)
		light.rotation_degrees=Vector3(-43,-34 if i else 39,0)
		light.light_energy=.42 if i else .89
	var index=0
	for id in studio.Catalog.ITEMS:
		var model=studio.make(id)
		view.add_child(model)
		var tilt=53 if studio.Catalog.ITEMS[id][2] in ["medal","badge","stone","dial","key","ring","book","device","pen"] else 23
		model.rotation_degrees=Vector3(tilt,-24,0)
		var bounds=model.transform*model.get_aabb()
		var factor=.88/bounds.size[bounds.size.max_axis_index()]
		model.scale=Vector3.ONE*factor
		model.position=Vector3(index%10-4.5,4.5-index/10,0)-bounds.get_center()*factor
		index+=1
	await process_frame
	await RenderingServer.frame_post_draw
	var img=view.get_texture().get_image()
	assert(img.save_png("res://assets/survival/collection.png")==OK)
	print("BAKED ",index)
	quit()
