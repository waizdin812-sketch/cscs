extends Node

const FULL_WEIGHT_CLIPS := [&"ref_aim_onehanded", &"duck_ref_aim_onehanded"]
const BLEND_SPEED := 8.0

@export var animation_player_path: NodePath
@onready var body := get_parent() as MeshInstance3D
@onready var player := get_node(animation_player_path) as AnimationPlayer

var weight := 0.0

func _process(delta: float) -> void:
	var target := 1.0 if player.assigned_animation in FULL_WEIGHT_CLIPS else 0.0
	var next := move_toward(weight, target, BLEND_SPEED * delta)
	if next == weight and body.get_blend_shape_value(0) == next:
		return
	weight = next
	body.set_blend_shape_value(0, weight)
