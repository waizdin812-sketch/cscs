extends SceneTree

class LineMap:
	func area_at(p: Vector3) -> int:
		return roundi(p.x/120)

func _initialize():
	call_deferred("run")

func run():
	var map:=LineMap.new()
	var source:=AStar3D.new()
	for i in 4:
		source.add_point(i,Vector3.RIGHT*i*120)
		if i>0: source.connect_points(i-1,i,false)
	var queues=preload("res://scripts/survival_paths.gd").new(source)
	for i in 10:
		assert(queues.request(i,map,Vector3.ZERO,Vector3.RIGHT*360)==null)
	for tick in 100:
		queues.pump()
		if queues.ready.size()==10: break
		await process_frame
	assert(queues.ready.size()==10)
	assert(queues.request(0,map,Vector3.ZERO,Vector3.RIGHT*360)==PackedVector3Array([Vector3.RIGHT*120,Vector3.RIGHT*240,Vector3.RIGHT*360,Vector3.RIGHT*360]))
	# Reject obsolete destinations, and cancel safely on lobby return.
	assert(queues.request(1,map,Vector3.ZERO,Vector3.RIGHT*240)==null)
	queues.pump()
	queues.stop()
	assert(queues.task==-1 and queues.running.is_empty())
	print("BACKGROUND ROUTES PASS")
	quit()
