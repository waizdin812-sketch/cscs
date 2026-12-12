extends Node

@export var near_mesh: ArrayMesh
@export var mid_mesh: ArrayMesh
@export var far_mesh: ArrayMesh
var tier := 0
var wait := 0.0

func _process(delta: float) -> void:
	wait -= delta
	if wait > 0.0 or not get_parent().is_visible_in_tree():
		return
	wait = 0.12
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		var model := get_parent() as MeshInstance3D
		update_distance(camera.global_position.distance_to(model.global_position))

func update_distance(distance: float) -> void:
	var next := 1
	if distance < 4.0 or (tier == 0 and distance < 4.8):
		next = 0
	elif distance > 13.0 or (tier == 2 and distance > 11.5):
		next = 2
	set_tier(next)

func set_tier(next: int) -> void:
	if next == tier:
		return
	tier = next
	var instance := get_parent() as MeshInstance3D
	instance.mesh = [near_mesh, mid_mesh, far_mesh][tier]
