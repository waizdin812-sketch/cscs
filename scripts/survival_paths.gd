extends RefCounted

# AStar3D searches mutate internal state. Only one worker uses this private graph.
var graph:=AStar3D.new()
var waiting:={}
var running:={}
var ready:={}
var task:=-1

func _init(source: AStar3D) -> void:
	var ids:=source.get_point_ids()
	if ids.size()>graph.get_point_capacity(): graph.reserve_space(ids.size())
	for id in ids:
		graph.add_point(id,source.get_point_position(id),source.get_point_weight_scale(id))
		if source.is_point_disabled(id): graph.set_point_disabled(id)
	for id in ids:
		for other in source.get_point_connections(id):
			graph.connect_points(id,other,false)

static func solve(nav: AStar3D, batch: Dictionary) -> void:
	for job in batch.values():
		var path:=nav.get_point_path(job.start,job.end)
		if not path.is_empty():
			path.remove_at(0)
			path.append(job.goal)
		job.path=path

func pump() -> void:
	if task>=0:
		if not WorkerThreadPool.is_task_completed(task): return
		WorkerThreadPool.wait_for_task_completion(task)
		task=-1
		ready.merge(running,true)
		running={}
	if waiting.is_empty(): return
	for actor in waiting.keys():
		running[actor]=waiting[actor]
		waiting.erase(actor)
		if running.size()==3: break
	task=WorkerThreadPool.add_task(solve.bind(graph,running),false,"Survival routes")

func request(actor: int,routes,origin: Vector3,goal: Vector3) -> Variant:
	if running.has(actor) or waiting.has(actor): return null
	if ready.has(actor):
		var job: Dictionary=ready[actor]
		ready.erase(actor)
		if origin.distance_squared_to(job.origin)<4 and goal.distance_squared_to(job.goal)<9:
			return job.path
	waiting[actor]={"origin":origin,"goal":goal,"start":routes.area_at(origin),"end":routes.area_at(goal)}
	return null

func stop() -> void:
	if task>=0: WorkerThreadPool.wait_for_task_completion(task)
	task=-1
	waiting.clear()
	running.clear()
	ready.clear()
