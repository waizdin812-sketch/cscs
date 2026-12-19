extends CharacterBody3D

const Routes = preload("res://scripts/map_routes.gd")
const HeldModel = preload("res://scripts/held_model.gd")
const EYE := 1.35
const MELEE_RANGE := 1.45
const SIGHT_RANGE := 72.0
var night_sight_range := SIGHT_RANGE
var combat_range := SIGHT_RANGE
const REACTION := 0.4 # BotProfile.db, Template Normal.
const MEMORY := 3.0

var use_view_cone := false
var ladder_volumes: Array[AABB] = []
var long_paths: RefCounted
var routes: Routes
var state := "search"
var last_seen := Vector3.INF
var heard_position := Vector3.INF
var safe_time := 15.0
var noise_age := INF
var noise_priority := 0
var investigating_noise := false
var noise_check := 0.0
var model: Node3D
var animation: AnimationPlayer
var animations := {}
var movement_speed := 0.0
var gravity_factor := 1.0
var retreat_direction := Vector3.ZERO
var staggered := false
var impact_velocity := Vector3.ZERO
var held: HeldModel
var route := PackedVector3Array()
var waypoint := 0
var crossing_fraction := 0.5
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
var _friend_check := 0.0
var _friend_wait := 0.0
var _waiting_for_friend := false
var profile: Dictionary = {}
var reaction_time := REACTION
var easy := false
var aim_error := Vector2.ZERO
var aim_timer := 0.0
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
				model = preload("res://scripts/studio_pose.gd").instantiate_model(scene)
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



func freeze_pose(paused: bool) -> void:
	if not animation: return
	animation.speed_scale = 1.0
	if paused:
		velocity = Vector3.ZERO
		_action_time = 0
		_play("aim","idle1",true)
		animation.advance(0)
		animation.speed_scale = 0.0

func stop() -> void:
	deferred_move=0.0
	if animation: animation.speed_scale = 1.0
	set_meta("last_seen",Vector3.INF)
	set_meta("seen_until",-1.0)
	set_meta("wander_until",-1.0)
	_detour_time = 0
	heard_position = Vector3.INF
	noise_age = INF
	investigating_noise = false
	noise_check = 0.0
	state = "search"
	contact_lost()
	_goal = Vector3.INF
	_progress = Vector3.INF
	_progress_time = 0
	_dodge_time = 0
	_action_time = 0
	_retry = 0
	_friend_check = 0
	_waiting_for_friend = false
	_stuck_count = 0
	route.clear()
	waypoint = 0
	velocity = Vector3.ZERO
	view_pitch = 0.0
	retreat_direction = Vector3.ZERO
	impact_velocity = Vector3.ZERO


func contact_lost() -> void:
	last_seen = Vector3.INF
	_seen_time = 0
	_memory_time = 0
	_contact_id = 0


func has_sight(target: CharacterBody3D) -> bool:
	if not is_instance_valid(target) or not target.is_inside_tree():
		return false
	return point_visible(target.global_position + Vector3.UP, target)


func point_visible(point: Vector3, target: CharacterBody3D = null, peripheral := false) -> bool:
	var eye := global_position + Vector3.UP * EYE
	var offset := point - eye
	if offset.length_squared() > night_sight_range * night_sight_range:
		return false
	var horizontal := Vector3(offset.x, 0, offset.z)
	if not peripheral and horizontal.length_squared() > 0.0001 and (-global_basis.z).dot(horizontal.normalized()) < cos(PI/4):
		return false
	if absf(atan2(offset.y,horizontal.length()) - view_pitch) > deg_to_rad(36.0) and horizontal.length() > 0.65:
		return false
	var query := PhysicsRayQueryParameters3D.create(eye, point)
	query.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if target:
		return hit.get("collider") == target
	return hit.is_empty()



func hear(position_heard: Vector3, area: int, priority: int) -> void:
	var distance := global_position.distance_to(position_heard)
	if noise_age < 3.0 and (priority < noise_priority or distance >= global_position.distance_to(heard_position)):
		return
	var error := distance * 0.2
	var guess := Vector2(position_heard.x + rng.randf_range(-error, error), position_heard.z + rng.randf_range(-error, error))
	heard_position = routes.surface(area, guess)
	noise_age = 0.0
	noise_priority = priority
	investigating_noise = false


func wait_for_friend(delta: float, goal: Vector3, teammates: Array[CharacterBody3D], attacking: bool) -> bool:
	_friend_check -= delta
	_friend_wait -= delta
	if attacking or not goal.is_finite() or _friend_check > 0.0:
		if attacking or not goal.is_finite():
			_waiting_for_friend = false
		return _waiting_for_friend and _friend_wait > 0.0
	_friend_check = 0.5
	var move := goal - global_position
	var length := move.length()
	if length <= 0.001:
		_waiting_for_friend = false
		return false
	move /= length
	var blocked := false
	for teammate in teammates:
		if teammate == self or not is_instance_valid(teammate) or not teammate.is_inside_tree():
			continue
		var offset := teammate.global_position - global_position
		if offset.length() > 100.0 * 0.0254:
			continue
		var along := offset.dot(move)
		if along <= 0.0:
			continue
		var nearest := global_position + move * minf(along, length)
		if nearest.distance_to(teammate.global_position) < 30.0 * 0.0254:
			blocked = true
			break
	if blocked:
		if not _waiting_for_friend:
			_waiting_for_friend = true
			var aggression := float(profile.get("aggression", 0.5))
			if aggression > 1.0:
				aggression *= 0.01
			_friend_wait = 0.45 - 0.3 * clampf(aggression, 0.0, 1.0)
		elif _friend_wait <= 0.0:
			_waiting_for_friend = false
			_friend_check = 1.5
			return false
		return _friend_wait > 0.0
	_waiting_for_friend = false
	return false


func update_noise(delta: float, can_investigate: bool, friends: int) -> void:
	noise_age += delta
	noise_check -= delta
	if noise_age > 20.0:
		heard_position = Vector3.INF
	if not can_investigate or not heard_position.is_finite():
		investigating_noise = false
		return
	var distance := global_position.distance_to(heard_position)
	if distance < 1.5:
		heard_position = Vector3.INF
		investigating_noise = false
		return
	if investigating_noise or noise_check > 0.0 or noise_age < reaction_time:
		return
	noise_check = 0.25
	if absf(heard_position.y - global_position.y) > 120.0 * 0.0254:
		var path := routes.path(global_position, heard_position)
		if path.is_empty():
			return
		var travel := global_position.distance_to(path[0]) + routes._route_length(path)
		if travel > 1500.0 * 0.0254:
			return
		distance = maxf(distance, travel)
	var chance := 1.0 - distance / (2000.0 * 0.0254)
	if friends >= 3:
		chance -= minf(0.5, friends * 0.05)
	investigating_noise = rng.randf() <= chance


var deferred_move:=0.0

func tick(delta: float, target: CharacterBody3D, destination: Vector3, melee: bool, teammates: Array[CharacterBody3D] = [], step_scale:=1.0) -> bool:
	var sees_target := has_sight(target)
	var wants_attack := false
	var goal := destination
	var direction := Vector3.ZERO
	if sees_target:
		if target.get_instance_id() != _contact_id:
			_seen_time = 0.0
			aim_timer = 0.0
		_contact_id = target.get_instance_id()
		last_seen = target.global_position
		_memory_time = MEMORY
		_seen_time += delta
		var distance := global_position.distance_to(last_seen)
		var in_range := distance <= (MELEE_RANGE if melee else (18.0 if easy else combat_range))
		aim_timer -= delta
		if not melee and aim_timer <= 0:
			var skill := clampf(float(profile.get("skill", 60)) * .01,0,1)
			var radius := (.115 if easy else .038) * (1.0 - skill)
			aim_error = Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * radius
			aim_timer = rng.randf_range(.28,.6)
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
	elif investigating_noise:
		contact_lost()
		state = "investigate_noise"
		goal = heard_position
	else:
		contact_lost()
		state = "search"
	if wait_for_friend(delta, goal, teammates, sees_target):
		goal = Vector3.INF
	if retreat_direction != Vector3.ZERO:
		direction = retreat_direction
		_goal = Vector3.INF
	elif sees_target and melee and goal.is_finite() and has_meta("survival_zombie") and global_position.distance_squared_to(goal)<100 and absf(goal.y-global_position.y)<.5 and not test_move(global_transform,global_position.direction_to(goal)*.55):
		direction = (goal-global_position).slide(Vector3.UP).normalized()
		_goal = Vector3.INF
	elif goal.is_finite():
		direction = _walk_direction(goal, delta)
	else:
		_goal = Vector3.INF
	if sees_target:
		var aim := last_seen + Vector3.UP * (1.0 - EYE) - global_position
		view_pitch = move_toward(view_pitch, atan2(aim.y, Vector2(aim.x, aim.z).length()), 8.0 * delta)
		_face(last_seen - global_position, delta)
	elif retreat_direction != Vector3.ZERO and target:
		_face(target.position-position,delta)
	elif direction.length_squared() > 0:
		_face(direction, delta)
	if not sees_target:
		view_pitch = move_toward(view_pitch, 0.0, delta * 4.0)
	var speed := movement_speed if movement_speed > 0.0 else (5.84 if melee else 4.7)
	if staggered:
		direction = Vector3.ZERO
		wants_attack = false
	velocity.x = direction.x * speed + impact_velocity.x
	velocity.z = direction.z * speed + impact_velocity.z
	impact_velocity = impact_velocity.move_toward(Vector3.ZERO,10.0*delta)
	velocity.y -= 20.32 * gravity_factor * delta
	if waypoint < route.size():
		for ladder in ladder_volumes:
			if ladder.has_point(global_position+Vector3.UP) and absf(route[waypoint].y-global_position.y)>0.4:
				velocity.y = signf(route[waypoint].y-global_position.y)*2.5
				break
	_step_and_slide(direction, delta,step_scale)
	_action_time = maxf(0.0, _action_time - delta)
	if _action_time <= 0.0:
		if direction.length_squared() > 0.1:
			_play("run", "run")
		elif sees_target or (held and held.instance):
			_play("aim", "ref_aim_rifle")
		else:
			_play("idle", "idle1")
	return wants_attack


func action(kind: String, hold_seconds := -1.0) -> void:
	last_action = kind
	action_serial += 1
	var fallback := {"shoot":"ref_shoot_rifle", "reload":"ref_reload_rifle",
		"death":"death1", "hurt":"flinch"}.get(kind, "idle1") as String
	if _play(kind, fallback, true):
		var duration := hold_seconds if hold_seconds > 0 else (0.17 if kind == "shoot" else 1.0)
		_action_time = minf(animation.current_animation_length, duration)


func _play(key: String, fallback: String, restart := false) -> bool:
	if animation == null:
		return false
	var sequence := str(animations.get(key, fallback))
	if key == "run" and held and held.instance:
		sequence = preload("res://scripts/studio_pose.gd").stride(animation,sequence,animations.get("aim",""))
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


var _detour_time := 0.0
var _detour := Vector3.ZERO

func _walk_direction(goal: Vector3, delta: float) -> Vector3:
	if _detour_time > 0:
		_detour_time -= delta
		goal = _detour
	_retry -= delta
	var tolerance:=9.0 if routes.outdoor and waypoint<route.size() and global_position.distance_squared_to(goal)>400 else .64
	if not _goal.is_finite() or _goal.distance_squared_to(goal)>tolerance or (route.is_empty() and _retry <= 0.0):
		if long_paths and global_position.distance_squared_to(goal)>10000:
			var result=long_paths.request(get_instance_id(),routes,global_position,goal)
			if result==null: return Vector3.ZERO
			route=result
		else:
			route = routes.path(global_position, goal, crossing_fraction)
		waypoint = 0
		_goal = goal
		_retry = 0.7
	while waypoint < route.size():
		var offset := route[waypoint] - global_position
		offset.y = 0
		if offset.length_squared() > 0.20 or (not ladder_volumes.is_empty() and absf(route[waypoint].y-global_position.y)>1.2 and ladder_volumes.any(func(box: AABB): return box.has_point(global_position+Vector3.UP))):
			break
		waypoint += 1
	var direction := goal - global_position
	if waypoint < route.size():
		direction = route[waypoint] - global_position
	elif not route.is_empty() or direction.length_squared() < 0.25:
		return Vector3.ZERO
	direction.y = 0
	direction = direction.normalized()
	_progress_time += delta
	if _progress_time >= 0.9:
		if _progress.distance_squared_to(global_position) < 0.15:
			# Step away from a blocked portal or another body before replanning.
			_stuck_count += 1
			if _stuck_count >= 2:
				# Choose a clear exit instead of retrying the same portal.
				var area := routes.area_at(global_position)
				var best := -INF
				for id in routes.graph.get_point_connections(area):
					var point := routes.graph.get_point_position(id)
					var exit_dir := (point-global_position).normalized()
					var score := rng.randf() - direction.dot(exit_dir)
					if score > best and not test_move(global_transform,exit_dir*0.85):
						best = score
						_detour = point
				if best > -INF: _detour_time = 2.2
				set_meta("wander_until",-1.0)
				crossing_fraction = rng.randf_range(0.2,0.8)
				_goal = Vector3.INF
			if is_on_floor() and _stuck_count == 1:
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


var step_collision:=KinematicCollision3D.new()
var step_landing:=KinematicCollision3D.new()

func _step_and_slide(direction: Vector3, delta: float,step_scale:=1.0) -> void:
	# A distant actor only needs the step-up probes after contacting a wall.
	if is_on_floor() and direction != Vector3.ZERO and (step_scale<=1.0 or is_on_wall()):
		var stride := Vector3(velocity.x, 0, velocity.z) * delta
		var collision := step_collision
		if test_move(global_transform, stride, collision) and collision.get_normal().y < 0.65:
			# GoldSrc step height is 18 units. Check head space and landing before ascending.
			var lift := Vector3.UP * 0.458
			var raised := global_transform.translated(lift)
			var landing := step_landing
			if not test_move(global_transform, lift) and not test_move(raised, stride):
				if test_move(raised.translated(stride), -lift, landing) and landing.get_normal().y > 0.65:
					global_position.y += lift.y + landing.get_travel().y + safe_margin
	# Godot uses one physics step for move_and_slide even after a deferred update.
	velocity*=step_scale
	move_and_slide()
	velocity/=step_scale
