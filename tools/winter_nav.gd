extends SceneTree
var points := []
var cells := {}
var space: PhysicsDirectSpaceState3D
var q := PhysicsShapeQueryParameters3D.new()

func _initialize():
	call_deferred("run")

func sample(p: Vector3, distance: float, tag: int) -> void:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p,p-Vector3.UP*distance,1))
	if hit.is_empty() or hit.normal.y < .81 or hit.position.y < -.09: return
	var pos: Vector3 = hit.position
	q.transform.origin = pos+Vector3.UP*1.01
	if space.intersect_shape(q,1): return
	var id := points.size()
	var cell := Vector2i(floori(pos.x/8),floori(pos.z/8))
	if not cells.has(cell): cells[cell] = []
	cells[cell].append(id)
	points.append([pos,tag,[]])

func run():
	var map = load("res://assets/maps/winter/winter.gd").new()
	root.add_child(map)
	for door in map.district.doors: door.collision_layer = 0
	await physics_frame
	await physics_frame
	print("doors ",map.district.doors.size())
	space = root.world_3d.direct_space_state
	var hull := CapsuleShape3D.new()
	hull.radius=.43
	hull.height=1.82
	q.shape=hull
	q.collision_mask=1
	for x in range(-612,613,8):
		for z in range(-612,613,8):
			sample(Vector3(x,160,z),165,0)
	for x in range(-66,68,3):
		for z in range(-75,75,3): sample(Vector3(x,5,z),6,0)
	for p: Vector3 in map.district.anchors: sample(p+Vector3.UP*.48,1.0,1)
	# Sample both lanes around columns and crossings.
	for route in map.district.PLAN.data.roads:
		var line: Array = route[1]
		for i in range(1,line.size()):
			var a := Vector3(line[i-1][0],line[i-1][1],line[i-1][2])
			var b := Vector3(line[i][0],line[i][1],line[i][2])
			if not route[0] and b.y-line[i][3]<1.25: continue
			var side := (b-a).cross(Vector3.UP).normalized()*2.15
			for sign_side in [-1,1]: sample((a+b)*.5+side*sign_side+Vector3.UP*.48,1.0,1)
			if absf(b.z+374)<1:
				for s in [-1,0,1]: sample(b+side*s+Vector3.UP*.48,1.0,1)
	for r in map.district.PLAN.data.plots:
		# Also sample the front approach so AI can use either entrance.
		var p := Vector3(r[0],r[1],r[2])
		sample(p+Vector3(0,1,8.8),2,2)
		sample(p+Vector3(0,1,11.3),3,2)
		sample(p+Vector3(0,1,-8.8),2,2)
		sample(p+Vector3(0,1,-11.3),3,2)
		for level in int([2,3,6,3,10,3,1][int(r[3])]):
			for i in 6:
				sample(p+Vector3(4.5,level*3.6+.8+i*.6,4.5-i*1.8),1.3,2)
	print("candidates ",points.size())
	var rows := []
	for i in points.size():
		var a: Vector3 = points[i][0]
		var cell := Vector2i(floori(a.x/8),floori(a.z/8))
		for x in range(cell.x-2,cell.x+3):
			for z in range(cell.y-2,cell.y+3):
				for j in cells.get(Vector2i(x,z),[]):
					if j<=i: continue
					var b: Vector3 = points[j][0]
					var d := b-a
					var length := d.length()
					if length>11.6 or length<.45 or absf(d.y)>length*.48+.29: continue
					q.transform.origin = a+Vector3.UP*1.22
					q.motion = d
					if space.cast_motion(q)[0]<1: continue
					var valid := true
					var steps := ceili(length/1.6)
					for k in range(1,steps):
						var p := a.lerp(b,float(k)/steps)
						var h := space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.4,p-Vector3.UP*.52,1))
						if h.is_empty() or h.normal.y<.73:
							valid = false
							break
					if valid:
						points[i][2].append(j)
						points[j][2].append(i)
		rows.append([i,points[i][1],a.x,a.y,a.z,points[i][2]])
	FileAccess.open("/tmp/winter_nodes.json",FileAccess.WRITE).store_string(JSON.stringify(rows))
	print("DONE ",rows.size())
	map.queue_free()
	await process_frame
	quit()
