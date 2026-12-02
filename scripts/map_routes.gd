extends RefCounted

# Each source area is a rectangle with independently sloped corners. Routes
# cross the shared portal of adjacent areas instead of cutting across walls.
const PATH := "res://assets/maps/cf_dust_routes.json"
var graph := AStar3D.new()
var bounds := {}
var heights := {}


func _init(path := PATH) -> void:
	var data: Array = JSON.parse_string(FileAccess.get_file_as_string(path))
	graph.reserve_space(data.size())
	for row: Array in data:
		var id := int(row[0])
		var low := Vector2(row[2], row[3])
		var high := Vector2(row[4], row[5])
		bounds[id] = Rect2(low, high - low)
		heights[id] = Vector4(row[6], row[7], row[8], row[9])
		var center := (low + high) * 0.5
		var flags := int(row[1])
		# Prefer standing routes over crouch or jump surfaces from the NAV.
		var cost := 4.0 if flags & 3 else 1.0
		graph.add_point(id, surface(id, center), cost)
	for row: Array in data:
		for next in row[10]:
			graph.connect_points(int(row[0]), int(next), false)


func surface(id: int, point: Vector2) -> Vector3:
	var rect: Rect2 = bounds[id]
	var p := point.clamp(rect.position, rect.end)
	var uv := (p - rect.position) / rect.size.max(Vector2(0.001, 0.001))
	var h: Vector4 = heights[id]
	var y := lerpf(lerpf(h.x, h.y, uv.x), lerpf(h.z, h.w, uv.x), uv.y)
	return Vector3(p.x, y, p.y)


func area_at(position: Vector3) -> int:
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


func path(start: Vector3, goal: Vector3) -> PackedVector3Array:
	var start_id := area_at(start)
	var goal_id := area_at(goal)
	var ids := graph.get_id_path(start_id, goal_id)
	var points := PackedVector3Array()
	if ids.is_empty():
		return points
	for i in range(1, ids.size()):
		var a: Rect2 = bounds[ids[i-1]]
		var b: Rect2 = bounds[ids[i]]
		# The same midpoint also works for adjacent rectangles separated by a
		# gap: project it onto each side to get a departure and arrival point.
		var middle := (a.position.max(b.position) + a.end.min(b.end)) * 0.5
		var entry := surface(ids[i-1], middle)
		var exit_point := surface(ids[i], middle)
		points.append(entry)
		if entry.distance_to(exit_point) > 0.35:
			points.append(exit_point)
	points.append(surface(goal_id, Vector2(goal.x, goal.z)))
	return points
