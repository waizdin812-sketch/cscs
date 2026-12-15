extends RefCounted

# Each source area is a rectangle with independently sloped corners. Routes
# cross the shared portal of adjacent areas instead of cutting across walls.
const PATH := "res://assets/maps/cf_dust_routes.json"
var graph := AStar3D.new()
var bounds := {}
var heights := {}
var hiding_spots := {}
var outdoor := false
var transit_only := {}
# 冬季图有三万多个导航点，全量最近点查询每次约 0.3 毫秒；按 16 米网格索引后只查邻近格子。
const CELL := 16.0
var cells := {}


func _init(path := PATH) -> void:
	var data: Array = JSON.parse_string(FileAccess.get_file_as_string(path))
	outdoor = path.ends_with("_outdoor.json") or path.ends_with("winter_routes.json")
	graph.reserve_space(data.size())
	var isolated: Array = preload("res://assets/maps/isolated.json").data.get(path.get_file().get_basename(),[])
	for row: Array in data:
		var id := int(row[0])
		if row[0] in isolated: continue
		if row.size() > 11 and not row[11].is_empty():
			hiding_spots[id] = row[11]
		var low := Vector2(row[2], row[3])
		var high := Vector2(row[4], row[5])
		bounds[id] = Rect2(low, high - low)
		heights[id] = Vector4(row[6], row[7], row[8], row[9])
		var center := (low + high) * 0.5
		var flags := int(row[1])
		if outdoor and flags & 4: transit_only[id] = true
		# Prefer standing routes over crouch or jump surfaces from the NAV.
		var cost := 4.0 if flags & 3 else 1.0
		graph.add_point(id, surface(id, center), cost)
	for row: Array in data:
		if not graph.has_point(int(row[0])): continue
		for next in row[10]:
			if not graph.has_point(int(next)): continue
			graph.connect_points(int(row[0]), int(next), false)
	for id: int in bounds:
		var center: Vector2 = (bounds[id] as Rect2).get_center()
		var key := Vector2i(floori(center.x / CELL), floori(center.y / CELL))
		if not cells.has(key): cells[key] = []
		cells[key].append(id)


func surface(id: int, point: Vector2) -> Vector3:
	var rect: Rect2 = bounds[id]
	var p := point.clamp(rect.position, rect.end)
	var uv := (p - rect.position) / rect.size.max(Vector2(0.001, 0.001))
	var h: Vector4 = heights[id]
	var y := lerpf(lerpf(h.x, h.y, uv.x), lerpf(h.z, h.w, uv.x), uv.y)
	return Vector3(p.x, y, p.y)


func covers(point: Vector3) -> bool:
	var p := Vector2(point.x, point.z)
	var center := Vector2i(floori(p.x / CELL), floori(p.y / CELL))
	for cx in range(center.x - 1, center.x + 2):
		for cz in range(center.y - 1, center.y + 2):
			var key := Vector2i(cx, cz)
			if not cells.has(key): continue
			for id: int in cells[key]:
				var rect: Rect2 = bounds[id]
				if rect.grow(1.0).has_point(p):
					return true
	return false


func area_at(position: Vector3) -> int:
	if outdoor:
		var center := Vector2i(floori(position.x / CELL), floori(position.z / CELL))
		var nearest := -1
		var nearest_cost := INF
		for cx in range(center.x - 1, center.x + 2):
			for cz in range(center.y - 1, center.y + 2):
				var key := Vector2i(cx, cz)
				if not cells.has(key): continue
				for id: int in cells[key]:
					var cost := graph.get_point_position(id).distance_squared_to(position)
					if cost < nearest_cost:
						nearest_cost = cost
						nearest = id
		if nearest >= 0 and nearest_cost <= CELL * CELL * 2.0:
			return nearest
		return graph.get_closest_point(position)
	var point := Vector2(position.x, position.z)
	var best := -1
	var distance := INF
	for id: int in bounds:
		var offset := surface(id, point) - position
		var cost := offset.length_squared()
		if cost < distance:
			distance = cost
			best = id
	return best


func recovery_point(position: Vector3) -> Vector3:
	var center:=Vector2i(floori(position.x/CELL),floori(position.z/CELL))
	var best:=Vector3.INF
	var distance:=INF
	for x in range(center.x-1,center.x+2):
		for z in range(center.y-1,center.y+2):
			for id in cells.get(Vector2i(x,z),[]):
				var p:=graph.get_point_position(id)+Vector3.UP*.08
				var d:=position.distance_squared_to(p)
				if d>16 and d<distance and not transit_only.has(id) and graph.get_point_connections(id).size()>=2:
					best=p
					distance=d
	return best

func path(start: Vector3, goal: Vector3, crossing_fraction := 0.5) -> PackedVector3Array:
	var start_id := area_at(start)
	var goal_id := area_at(goal)
	var ids := graph.get_id_path(start_id, goal_id)
	var points := PackedVector3Array()
	if ids.is_empty():
		return points
	if outdoor:
		for i in range(1,ids.size()): points.append(graph.get_point_position(ids[i]))
		points.append(goal)
		return points
	for i in range(1, ids.size()):
		var a: Rect2 = bounds[ids[i-1]]
		var b: Rect2 = bounds[ids[i]]
		# The same midpoint also works for adjacent rectangles separated by a
		# gap: project it onto each side to get a departure and arrival point.
		var low := a.position.max(b.position)
		var high := a.end.min(b.end)
		var middle := (low + high) * 0.5
		# Leave a standing hull of clearance at each end of a wide portal.
		var room := (high - low - Vector2.ONE * (32.0 * 0.0254)).max(Vector2.ZERO)
		middle += room * (crossing_fraction - 0.5)
		var entry := surface(ids[i-1], middle)
		var exit_point := surface(ids[i], middle)
		points.append(entry)
		if entry.distance_to(exit_point) > 0.35:
			points.append(exit_point)
	var arrival := surface(goal_id, Vector2(goal.x, goal.z))
	points.append(arrival)
	# 目标在导航覆盖之外时，最后一段直接走向真实目标点。
	if not covers(goal) and arrival.distance_to(goal) > 1.0:
		points.append(goal)
	return points


# Choose a reachable approach between the spawn and objective. A bot can
# choose the same entrance as a teammate on a later round.
func opening_approach(start: Vector3, goal: Vector3, rng: RandomNumberGenerator) -> Vector3:
	var start_id := area_at(start)
	var goal_id := area_at(goal)
	var direct := graph.get_point_path(start_id, goal_id)
	if direct.size() < 3:
		return goal
	var distance_budget := _route_length(direct) * 1.55
	var ids := graph.get_point_ids()
	for attempt in 48:
		var candidate := ids[rng.randi_range(0, ids.size() - 1)]
		var point := graph.get_point_position(candidate)
		if point.distance_to(start) < 6.0 or point.distance_to(goal) < 5.0:
			continue
		if point.distance_to(start) + point.distance_to(goal) > distance_budget:
			continue
		var outward := graph.get_point_path(start_id, candidate)
		var onward := graph.get_point_path(candidate, goal_id)
		if outward.is_empty() or onward.is_empty():
			continue
		if _route_length(outward) + _route_length(onward) <= distance_budget:
			return point
	return direct[direct.size() / 2]


func _route_length(points: PackedVector3Array) -> float:
	var length := 0.0
	for i in range(1, points.size()):
		length += points[i - 1].distance_to(points[i])
	return length


# Original GuardLooseBomb calls the hiding-place search with a 750-unit radius.
func guard_hiding_spot(start: Vector3, focus: Vector3, rng: RandomNumberGenerator) -> Vector3:
	var choices := PackedVector3Array()
	var start_id := area_at(start)
	for area: int in hiding_spots:
		for spot: Array in hiding_spots[area]:
			var point := Vector3(spot[0], spot[1], spot[2])
			if point.distance_squared_to(focus) > pow(750.0 * 0.0254, 2):
				continue
			if not graph.get_id_path(start_id, area).is_empty():
				choices.append(point)
	if choices.is_empty():
		return Vector3.INF
	return choices[rng.randi_range(0, choices.size() - 1)]
