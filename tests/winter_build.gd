extends SceneTree

func _initialize() -> void:
	call_deferred("_verify")

func _verify() -> void:
	# Fail closed even when a nested script aborts with a runtime error.
	var map = load("res://assets/maps/winter/winter.gd").new()
	root.add_child(map)
	var district = map.get("district")
	var ok := false
	if is_instance_valid(district):
		# 车辆有总数上限，允许部分道路没有车队。
		ok = district.landmarks.has_all(["世贸大厦","雪原学校","游泳馆"]) and not district.ramps.is_empty() and not district.floors.is_empty() and district.city.traffic.fleets.size()<=district.PLAN.data.roads.size() and not district.find_children("*","MultiMeshInstance3D",false,false).is_empty()
		print("Winter landmarks ",district.landmarks," roads ",district.city.traffic.fleets.size())
	map.free()
	quit(0 if ok else 1)
