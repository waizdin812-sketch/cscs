extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var game=load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	await physics_frame
	var body=game.player
	var space=game.get_world_3d().direct_space_state
	var faces:PackedVector3Array=game.get_node("MapCollision").get_child(0).shape.get_faces()
	var tried := {}
	var slope_ok := false
	var step_ok := false
	for i in range(0,faces.size(),3):
		var mid=(faces[i]+faces[i+1]+faces[i+2])/3
		var key=Vector3i(mid.round())
		if tried.has(key):continue
		tried[key]=true
		var foot=ray(space,body,mid+Vector3.UP*0.18,mid-Vector3.UP*0.18)
		if foot.is_empty() or foot.normal.y < .72:continue
		for direction in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
			var forward=foot.position+direction*1.0
			var target=ray(space,body,forward+Vector3.UP*.58,forward-Vector3.UP*.06)
			if target.is_empty(): continue
			var rise=target.position.y-foot.position.y
			if rise<.12 or rise>.46:continue
			var slope=foot.normal.y <.98 and target.normal.y <.98
			var step=foot.normal.y >.995 and target.normal.y >.995
			if not ((slope and not slope_ok) or (step and not step_ok)):continue
			body.position=foot.position+Vector3.UP*.035
			body.velocity=Vector3.ZERO
			body.rotation.y=atan2(-direction.x,-direction.z)
			for t in 20:await physics_frame
			var start:Vector3=body.position
			if not body.is_on_floor() or start.distance_to(foot.position)>.1:continue
			Input.action_press("move_forward")
			for t in 18:await physics_frame
			Input.action_release("move_forward")
			if body.is_on_floor() and body.position.y-start.y>.10 and (body.position-start).dot(direction)>.72:
				if slope:slope_ok=true
				if step:step_ok=true
				print("Walked uphill: ", "slope" if slope else "step", " start=",start," end=",body.position)
			if slope_ok and step_ok:
				quit(0)
				return
	print("Map probes complete: slope=",slope_ok," step=",step_ok)
	quit(0 if slope_ok and step_ok else 1)
func ray(space,body,a,b):
	var q=PhysicsRayQueryParameters3D.create(a,b)
	q.exclude=[body.get_rid()]
	return space.intersect_ray(q)
