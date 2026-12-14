extends AnimatableBody3D

var locked:=false
var opened := false
var occupants: Area3D


func _ready() -> void:
	set_physics_process(false)


func toggle() -> void:
	if locked: return
	if opened and occupants.has_overlapping_bodies():
		return
	opened = not opened
	set_physics_process(true)


func reset_door() -> void:
	locked=false
	opened = false
	rotation.y = 0
	set_physics_process(false)


func _physics_process(delta: float) -> void:
	if not opened and occupants.has_overlapping_bodies():
		opened = true
	var target := -PI * 0.51 if opened else 0.0
	rotation.y = move_toward(rotation.y, target, 4.2 * delta)
	if is_equal_approx(rotation.y, target):
		set_physics_process(false)
