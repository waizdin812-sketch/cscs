extends SceneTree


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var scene := load("res://scenes/main.tscn") as PackedScene
	if scene == null:
		_fail("主场景无法载入")
		return
	var game := scene.instantiate()
	root.add_child(game)
	await physics_frame
	await physics_frame

	var player := game.get_node_or_null("Player") as CharacterBody3D
	if player == null:
		_fail("玩家节点未创建")
		return
	var weapon_animation := game.get("viewmodel_animation") as AnimationPlayer
	var character_animation := game.get("role_animation") as AnimationPlayer
	if weapon_animation == null or not weapon_animation.has_animation("idle_unsil"):
		_fail("GSG9 的 M4A1 待机动画没有导入")
		return
	if character_animation == null or not character_animation.has_animation("idle1"):
		_fail("GSG9 角色待机动画没有导入")
		return
	var starting_position := player.global_position
	Input.action_press("move_forward")
	await create_timer(0.6).timeout
	Input.action_release("move_forward")
	var moved_distance := Vector2(player.global_position.x - starting_position.x,
		player.global_position.z - starting_position.z).length()
	if moved_distance < 0.1:
		_fail("玩家未能在出生点移动，位移 %.3f 米" % moved_distance)
		return
	if not player.is_on_floor():
		_fail("玩家移动后没有站在地图表面")
		return

	var ground_height := player.position.y
	Input.action_press("jump")
	await create_timer(0.16).timeout
	Input.action_release("jump")
	if player.position.y <= ground_height + 0.15:
		_fail("跳跃没有离开地面")
		return
	await create_timer(0.75).timeout
	if not player.is_on_floor():
		_fail("跳跃后未落地")
		return

	var starting_ammo: int = game.get("ammo")
	Input.action_press("fire")
	await create_timer(0.2).timeout
	Input.action_release("fire")
	if game.impacts.is_empty():
		_fail("射线未在出生区墙面留下弹孔")
		return
	if game.get("ammo") >= starting_ammo:
		_fail("开火没有消耗弹药")
		return

	Input.action_press("reload")
	await create_timer(0.15).timeout
	Input.action_release("reload")
	if not game.reloading:
		_fail("换弹输入无效")
		return
	Input.action_press("weapon_knife")
	await create_timer(0.15).timeout
	Input.action_release("weapon_knife")
	if game.reloading or not game.viewmodel.scene_file_path.ends_with("knife_gsg9.glb"):
		_fail("切刀未取消换弹或男手刀未接入")
		return
	Input.action_press("role_anna")
	await create_timer(0.15).timeout
	Input.action_release("role_anna")
	await process_frame
	if game.get("weapon") != "knife" or game.get("role") != "anna":
		_fail("武器或角色切换未生效")
		return
	if game.get("viewmodel") == null or game.get("role_character") == null:
		_fail("切换后角色或第一人称模型未载入")
		return
	weapon_animation = game.get("viewmodel_animation") as AnimationPlayer
	character_animation = game.get("role_animation") as AnimationPlayer
	if weapon_animation == null or not weapon_animation.has_animation("idle"):
		_fail("安娜的默认刀待机动画没有导入")
		return
	if character_animation == null or not character_animation.has_animation("idle1"):
		_fail("安娜角色待机动画没有导入")
		return
	game.call("_set_camera_mode", true)
	if not (game.get("third_person_camera") as Camera3D).current:
		_fail("第三人称角色查看切换失败")
		return

	game.call("_set_camera_mode", false)
	Input.action_press("weapon_m4")
	await create_timer(0.15).timeout
	Input.action_release("weapon_m4")
	if not game.viewmodel.scene_file_path.ends_with("m4a1_anna.glb"):
		_fail("yuri2 的 M4A1 未接入")
		return
	await create_timer(0.85).timeout
	Input.action_press("reload")
	await create_timer(3.3).timeout
	Input.action_release("reload")
	if game.ammo != 30 or game.ammo + game.reserve_ammo >= 120:
		_fail("换弹后弹药数量不正确")
		return
	Input.action_press("fire")
	await create_timer(3.8).timeout
	Input.action_release("fire")
	if game.ammo != 0:
		_fail("持续射击没有耗尽弹匣")
		return
	var marks: int = game.impacts.size()
	Input.action_press("fire")
	await create_timer(0.2).timeout
	Input.action_release("fire")
	if game.impacts.size() != marks:
		_fail("空弹匣仍能命中地图")
		return
	Input.action_press("weapon_knife")
	await create_timer(0.12).timeout
	Input.action_release("weapon_knife")
	Input.action_press("fire")
	await create_timer(0.2).timeout
	Input.action_release("fire")
	if not String(game.viewmodel_animation.current_animation).begins_with("midslash"):
		_fail("刀攻击输入未播放挥刀动作")
		return
	print("Passed: grounded movement %.2f m, fire, interrupted and completed reloads, four loadouts." % moved_distance)
	game.queue_free()
	await process_frame
	quit(0)


func _fail(message: String) -> void:
	push_error(message)
	quit(1)
