extends CharacterBody3D

const Routes = preload("res://scripts/map_routes.gd")
const HeldModel = preload("res://scripts/held_model.gd")
const EYE := 1.35
const MELEE_RANGE := 1.45
const SIGHT_RANGE := 72.0
const REACTION := 0.4 # BotProfile.db, Template Normal.
const MEMORY := 3.0

var use_view_cone := false
var ladder_volumes: Array[AABB] = []
var routes: Routes
var state := "search"
var last_seen := Vector3.INF
var model: Node3D
var animation: AnimationPlayer
var animations := {}
var movement_speed := 0.0
var gravity_factor := 1.0
var impact_velocity := Vector3.ZERO
var held: HeldModel
var route := PackedVector3Array()
var waypoint := 0
var rng := RandomNumberGenerator.new()
var _model_path := ""
var _goal := Vector3.INF
var _seen_time := 0.0
var _memory_time := 0.0
var _contact_id := 0
var _progress := Vector3.INF
var _progress_time := 0.0
var _dodge_time := 0.0
var _dodge := Vector3.ZERO
var _stuck_count := 0
var _retry := 0.0
var _action_time := 0.0
var reaction_time := REACTION
var view_pitch := 0.0
var action_serial := 0
var last_action := ""



func setup(map_routes: Routes, role_path: String, held_path: String, seed_value: int) -> void:
	routes = map_routes
	rng.seed = seed_value
	if get_node_or_null("Collider") == null:
		var collider := CollisionShape3D.new()
		collider.name = "Collider"
		var capsule := CapsuleShape3D.new()
		capsule.radius = 0.32
		capsule.height = 1.8
		collider.shape = capsule
		collider.position.y = 0.9
		add_child(collider)
	collision_layer = 2
	collision_mask = 1
	floor_snap_length = 0.45
	set_visuals(role_path, held_path)
	stop()


func set_visuals(role_path: String, held_path: String) -> void:
	if role_path != _model_path:
		if is_instance_valid(model):
			remove_child(model)
			model.queue_free()
		model = null
		held = null
		animation = null
		_model_path = role_path
		if not role_path.is_empty():
			var scene := load(role_path) as PackedScene
			if scene:
				model = scene.instantiate()
				add_child(model)
				preload("res://scripts/lciay_lod.gd").attach(model,role_path)
				model.rotation.y = PI * 0.5
				model.position.y = 36.0 * 0.0254
				var players := model.find_children("*", "AnimationPlayer", true, false)
				if not players.is_empty():
					animation = players[0] as AnimationPlayer
				held = HeldModel.new()
				model.add_child(held)
	if held:
		held.equip(model, held_path)
	if animation:
		_play("idle" if held_path.is_empty() else "aim", "idle1")
		animation.advance(0.0)



func stop() -> void:
	state = "search"
	contact_lost()
	_goal = Vector3.INF
	_progress = Vector3.INF
	_progress_time = 0
	_dodge_time = 0
	_action_time = 0
	_retry = 0
	route.clear()
	waypoint = 0
	velocity = Vector3.ZERO
	view_pitch = 0.0
	impact_velocity = Vector3.ZERO


func contact_lost() -> void:
	last_seen = Vector3.INF
	_seen_time = 0
	_memory_time = 0
	_contact_id = 0


func has_sight(target: CharacterBody3D) -> bool:
	if not is_instance_valid(target) or not target.is_inside_tree():
		return false
	var eye := global_position + Vector3.UP * EYE
	var chest := target.global_position + Vector3.UP
	if eye.distance_squared_to(chest) > SIGHT_RANGE * SIGHT_RANGE:
		return false
	var offset := target.global_position - global_position
	var horizontal := Vector3(offset.x,0,offset.z)
	if use_view_cone and horizontal.length_squared() > 0.01 and (-global_basis.z).dot(horizontal.normalized()) < 0.5:
		return false
	var query := PhysicsRayQueryParameters3D.create(eye, chest)
	query.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return hit.get("collider") == target


func tick(delta: float, target: CharacterBody3D, destination: Vector3, melee: bool) -> bool:
	var sees_target := has_sight(target)
	var wants_attack := false
	var goal := destination
	var direction := Vector3.ZERO
	if sees_target:
		if target.get_instance_id() != _contact_id:
			_seen_time = 0.0
		_contact_id = target.get_instance_id()
		last_seen = target.global_position
		_memory_time = MEMORY
		_seen_time += delta
		var distance := global_position.distance_to(last_seen)
		var in_range := distance <= (MELEE_RANGE if melee else SIGHT_RANGE)
		wants_attack = in_range and _seen_time >= reaction_time
		state = "engage" if in_range else "pursue"
		if in_range:
			goal = Vector3.INF
		else:
			goal = last_seen
	elif _memory_time > 0.0:
		_seen_time = 0.0
		_memory_time -= delta
		state = "investigate"
		goal = last_seen
	else:
		contact_lost()
		state = "search"
	if goal.is_finite():
		direction = _walk_direction(goal, delta)
	else:
		_goal = Vector3.INF
	if sees_target:
		var aim := last_seen + Vector3.UP * (1.0 - EYE) - global_position
		view_pitch = move_toward(view_pitch, atan2(aim.y, Vector2(aim.x, aim.z).length()), 8.0 * delta)
		_face(last_seen - global_position, delta)
	elif direction.length_squared() > 0:
		_face(direction, delta)
	if not sees_target:
		view_pitch = move_toward(view_pitch, 0.0, delta * 4.0)
	var speed := movement_speed if movement_speed > 0.0 else (5.84 if melee else 4.7)
	velocity.x = direction.x * speed + impact_velocity.x
	velocity.z = direction.z * speed + impact_velocity.z
	impact_velocity = impact_velocity.move_toward(Vector3.ZERO,10.0*delta)
	velocity.y -= 20.32 * gravity_factor * delta
	if waypoint < route.size():
		for ladder in ladder_volumes:
			if ladder.has_point(global_position+Vector3.UP) and absf(route[waypoint].y-global_position.y)>0.4:
				velocity.y = signf(route[waypoint].y-global_position.y)*2.5
				break
	_step_and_slide(direction, delta)
	_action_time = maxf(0.0, _action_time - delta)
	if _action_time <= 0.0:
		if direction.length_squared() > 0.1:
			_play("run", "run")
		elif sees_target:
			_play("aim", "ref_aim_rifle")
		else:
			_play("idle", "idle1")
	return wants_attack


func action(kind: String) -> void:
	last_action = kind
	action_serial += 1
	var fallback := {"shoot":"ref_shoot_rifle", "reload":"ref_reload_rifle",
		"death":"death1", "hurt":"flinch"}.get(kind, "idle1") as String
	if _play(kind, fallback, true):
		_action_time = minf(animation.current_animation_length, 0.17 if kind == "shoot" else 1.0)


func _play(key: String, fallback: String, restart := false) -> bool:
	if animation == null:
		return false
	var sequence := str(animations.get(key, fallback))
	if not animation.has_animation(sequence):
		if not animation.has_animation("idle1"):
			return false
		sequence = "idle1"
	if restart and animation.current_animation == sequence:
		animation.seek(0.0)
	elif animation.current_animation != sequence:
		animation.play(sequence)
	return true


func _face(direction: Vector3, delta: float) -> void:
	if absf(direction.x) + absf(direction.z) > 0.001:
		rotation.y = rotate_toward(rotation.y, atan2(-direction.x, -direction.z), 8.0 * delta)


func _walk_direction(goal: Vector3, delta: float) -> Vector3:
	_retry -= delta
	if not _goal.is_finite() or _goal.distance_squared_to(goal) > 0.64 or (route.is_empty() and _retry <= 0.0):
		route = routes.path(global_position, goal)
		waypoint = 0
		_goal = goal
		_retry = 0.7
	while waypoint < route.size():
		var offset := route[waypoint] - global_position
		offset.y = 0
		if offset.length_squared() > 0.20 or (not ladder_volumes.is_empty() and absf(route[waypoint].y-global_position.y)>1.2 and ladder_volumes.any(func(box: AABB): return box.has_point(global_position+Vector3.UP))):
			break
		waypoint += 1
	if waypoint >= route.size():
		return Vector3.ZERO
	var direction := route[waypoint] - global_position
	direction.y = 0
	direction = direction.normalized()
	_progress_time += delta
	if _progress_time >= 0.9:
		if _progress.distance_squared_to(global_position) < 0.15:
			# Step away from a blocked portal or another body before replanning.
			_stuck_count += 1
			if is_on_floor() and _stuck_count % 2 == 1:
				velocity.y = 6.82
				_progress = global_position
				_progress_time = 0.0
				return direction
			_dodge = direction.cross(Vector3.UP) * (-1 if rng.randi_range(0, 1) else 1)
			_dodge_time = 0.36
			_goal = Vector3.INF
		else:
			_stuck_count = 0
		_progress = global_position
		_progress_time = 0.0
	if _dodge_time > 0.0:
		_dodge_time -= delta
		return _dodge
	return direction


func _step_and_slide(direction: Vector3, delta: float) -> void:
	if is_on_floor() and direction != Vector3.ZERO:
		var stride := Vector3(velocity.x, 0, velocity.z) * delta
		var collision := KinematicCollision3D.new()
		if test_move(global_transform, stride, collision) and collision.get_normal().y < 0.65:
			# GoldSrc step height is 18 units. Check head space and landing before ascending.
			var lift := Vector3.UP * 0.458
			var raised := global_transform.translated(lift)
			var landing := KinematicCollision3D.new()
			if not test_move(global_transform, lift) and not test_move(raised, stride):
				if test_move(raised.translated(stride), -lift, landing) and landing.get_normal().y > 0.65:
					global_position.y += lift.y + landing.get_travel().y + safe_margin
	move_and_slide()
