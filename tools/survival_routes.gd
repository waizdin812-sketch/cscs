extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game = load("res://scenes/match.tscn").instantiate()
	game.stage = "36"
	root.add_child(game)
	game._switch_arena("foundry")
	await physics_frame
	await physics_frame
	var space = root.world_3d.direct_space_state
	var rows = JSON.parse_string(FileAccess.get_file_as_string("res://assets/maps/foundry_routes.json"))
	var cells = {}
	var hull = CapsuleShape3D.new()
	hull.radius = .5
	hull.height = 1.9
	var q = PhysicsShapeQueryParameters3D.new()
	q.collision_mask = 1
	q.shape = hull
	for r in rows:
		var p = Vector3(r[2]+3,r[6],r[3]+3)
		var h = space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*70,p-Vector3.UP*1.2,1))
		if h.is_empty() or h.normal.y < .84 or abs(h.position.y-p.y) > .65: continue
		q.transform.origin = h.position+Vector3.UP*1.03
		if space.intersect_shape(q,1): continue
		for i in range(6,10): r[i] = h.position.y
		cells[r[0]] = r
	for r in cells.values():
		var valid = []
		for id in r[10]:
			if not cells.has(id): continue
			var n = cells[id]
			q.transform.origin = Vector3(r[2]+3,r[6]+1.1,r[3]+3)
			q.motion = Vector3(n[2]+3,n[6]+1.1,n[3]+3)-q.transform.origin
			if space.cast_motion(q)[0] == 1: valid.append(id)
		r[10] = valid
	# Append interior corridors, stair landings and the door approach.
	var next_id := 100000
	var streets = cells.values()
	var arch = game.foundry_architecture
	for i in arch.buildings.size():
		var house = arch.buildings[i]
		var entrance: Vector3 = arch.doors[i].global_position+Vector3.RIGHT*.75
		var front := entrance+Vector3(0,0,2.7)
		var best = null
		var dist := 100.0
		for street in streets:
			var delta := Vector3(street[2]+3,street[6],street[3]+3)-front
			if delta.length_squared() >= dist: continue
			q.transform.origin = front+Vector3.UP*1.1
			q.motion = delta
			if space.cast_motion(q)[0]<1: continue
			best = street
			dist = delta.length_squared()
		assert(best != null)
		var points := [front,entrance,entrance-Vector3(0,0,1.1)]
		var stair: float = house.get_meta("stair_x")
		for level in house.get_meta("storeys"):
			var base: Vector3 = house.global_position+Vector3.UP*level*arch.STOREY
			if level>0: points.append(base+Vector3(0,0,-4.45))
			points.append(base)
			if level+1<house.get_meta("storeys"):
				points.append(base+Vector3(0,0,4.18))
				points.append(base+Vector3(stair,0,4.18))
				for step in 4: points.append(base+Vector3(stair,arch.STOREY*(step+.5)/4,2.64-step*1.8))
				points.append(base+Vector3(stair,arch.STOREY,-4.45))
		for point: Vector3 in points:
			var y := point.y
			var row := [next_id,4,point.x-.5,point.z-.5,point.x+.5,point.z+.5,y,y,y,y,[best[0]]]
			best[10].append(next_id)
			cells[next_id] = row
			best = row
			next_id += 1
	FileAccess.open("/tmp/foundry_grid.json",FileAccess.WRITE).store_string(JSON.stringify(cells.values()))
	print("FOUND ",cells.size())
	game.queue_free()
	await process_frame
	quit()
