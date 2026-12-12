extends SceneTree

const LOD = preload("res://scripts/lciay_lod.gd")
const OUTPUT := "res://tmp/character-views"
const SIZE := Vector2i(1440, 1600)
# Use the phase fourteen uniform camera directions, with the two side views at 90 degrees.
const VIEWS := {"front": Vector3.BACK, "left": Vector3.RIGHT, "right": Vector3.LEFT, "back": Vector3.FORWARD}
const TARGET := Vector3(0, 0.874, 0.02)
const CAMERA_DISTANCE := 3.0
const CAMERA_SIZE := 1.84 * SIZE.y / 1180.0
const ARM_SLOPE := PI / 3.0

var viewport := SubViewport.new()
var world := Node3D.new()
var camera := Camera3D.new()
var key := DirectionalLight3D.new()
var fill := DirectionalLight3D.new()
var failures: Array[String] = []

func _initialize() -> void:
	run.call_deferred()

func setup() -> void:
	viewport.size = SIZE
	viewport.world_3d = World3D.new()
	viewport.msaa_3d = Viewport.MSAA_2X
	viewport.mesh_lod_threshold = 0.0
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(viewport)
	viewport.add_child(world)
	var backdrop := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("#434f5a")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color.WHITE
	environment.ambient_light_energy = 0.65
	backdrop.environment = environment
	world.add_child(backdrop)
	world.add_child(key)
	world.add_child(fill)
	key.light_energy = 0.73
	fill.light_energy = 0.19
	world.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.near = 0.01
	camera.current = true

func roster(catalog: Dictionary) -> Dictionary:
	var subjects := {}
	for id: String in catalog.roles:
		var role: Dictionary = catalog.roles[id]
		var model: String = role.model
		if id == "lciay":
			model = LOD.PHASE15_UNIFORM
		elif id in ["gsg9", "jennifer"]:
			model = "res://assets/hd/%s_hands.glb" % id
		subjects["%s/%s" % [role.team, id]] = {"name": role.name, "model": model}
	var bio: Dictionary = catalog.bio
	subjects["bio/hero"] = {"name": bio.hero.name, "model": bio.hero.model}
	var seen := {}
	for id: String in bio.classes:
		var spec: Dictionary = bio.classes[id]
		for form: String in ["host", "origin"]:
			var variant: Dictionary = spec.host if form == "host" else spec
			subjects["bio/%s-%s" % [id, form]] = {"name": spec.name + ("（宿主）" if form == "host" else "（进化）"), "model": variant.model}
			seen[variant.model] = true
	for id: String in bio.custom:
		var spec: Dictionary = bio.custom[id]
		if id == "survivor":
			continue # Both models are in the selectable roster.
		for model: String in spec.get("models", [spec.model]):
			if not seen.has(model):
				subjects["bio/" + model.get_file().get_basename()] = {"name": str(spec.name_label), "model": model}
				seen[model] = true
	return subjects

func bone_direction(skeleton: Skeleton3D, bone: int, tip: int) -> Vector3:
	var start := skeleton.get_bone_global_pose(bone).origin
	var end := skeleton.get_bone_global_pose(tip).origin
	return (skeleton.global_basis * (end - start)).normalized()

func aim_bone(skeleton: Skeleton3D, bone: int, direction: Vector3, desired: Vector3) -> bool:
	if direction.is_zero_approx():
		return false
	var parent := skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.get_bone_parent(bone))
	var inverse_rotation := parent.basis.orthonormalized().transposed()
	var correction := Quaternion(inverse_rotation * direction, inverse_rotation * desired)
	skeleton.set_bone_pose_rotation(bone, correction * skeleton.get_bone_pose_rotation(bone))
	return true

func pose_arm(skeleton: Skeleton3D, side: String, extend_forearm := false) -> bool:
	var arm := skeleton.find_bone("Bip01 " + side + " UpperArm")
	var elbow := skeleton.find_bone("Bip01 " + side + " Forearm")
	if arm < 0 or elbow < 0:
		return false
	var direction := bone_direction(skeleton, arm, elbow)
	var outward := signf(direction.x)
	if is_zero_approx(outward):
		outward = 1.0 if side == "L" else -1.0
	var desired := Vector3(outward * cos(ARM_SLOPE), -sin(ARM_SLOPE), 0.0)
	if not aim_bone(skeleton, arm, direction, desired):
		return false
	if not extend_forearm:
		return true
	var wrist := skeleton.find_bone("Bip01 " + side + " Hand")
	return wrist >= 0 and aim_bone(skeleton, elbow, bone_direction(skeleton, elbow, wrist), desired)

func capture(subject: String, entry: Dictionary) -> void:
	var model := load(entry.model) as PackedScene
	if model == null:
		failures.append(subject + " (model)")
		return
	var actor := model.instantiate() as Node3D
	world.add_child(actor)
	LOD.attach(actor, entry.model)
	var posed_arms := 0
	for animation: AnimationPlayer in actor.find_children("*", "AnimationPlayer", true, false):
		animation.stop()
		animation.active = false
	for skeleton: Skeleton3D in actor.find_children("*", "Skeleton3D", true, false):
		skeleton.reset_bone_poses()
		for side: String in ["L", "R"]:
			# Chngirl01 binds with both elbows bent and the wrists held forward.
			if pose_arm(skeleton, side, subject == "CT/chngirl01"):
				posed_arms += 1
	if posed_arms != 2:
		failures.append(subject + " (A-pose bones not found)")
	var bounds := AABB()
	var has_bounds := false
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		if mesh.mesh == null or not mesh.is_visible_in_tree():
			continue
		mesh.lod_bias = 128.0
		var part := mesh.global_transform * mesh.get_aabb()
		bounds = bounds.merge(part) if has_bounds else part
		has_bounds = true
	if not has_bounds:
		failures.append(subject + " (bounds)")
		actor.free()
		return
	# Extend the canvas around the reference frame at its original pixels per unit.
	var center := TARGET
	camera.size = CAMERA_SIZE
	var folder := OUTPUT.path_join(subject)
	DirAccess.make_dir_recursive_absolute(folder)
	for name_: String in VIEWS:
		var direction: Vector3 = VIEWS[name_]
		var screen_right := Vector3.UP.cross(direction)
		key.look_at_from_position(direction * 0.72 - screen_right * 0.48 + Vector3.UP * 0.55, Vector3.ZERO)
		fill.look_at_from_position(direction * 0.38 + screen_right * 0.83 + Vector3.UP * 0.2, Vector3.ZERO)
		camera.look_at_from_position(center + direction * CAMERA_DISTANCE, center)
		viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		await RenderingServer.frame_post_draw
		var image := viewport.get_texture().get_image()
		image.convert(Image.FORMAT_RGB8)
		if image.get_size() != SIZE or image.save_png(folder.path_join(name_ + ".png")) != OK:
			failures.append(subject + "/" + name_)
	actor.free()
	print(subject, " ", entry.model, " A-pose arms=", posed_arms)

func run() -> void:
	var catalog: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/catalog.json"))
	var subjects := roster(catalog)
	var filter := OS.get_cmdline_user_args()
	setup()
	for subject: String in subjects:
		if filter.is_empty() or subject in filter:
			await capture(subject, subjects[subject])
	if filter.is_empty():
		var file := FileAccess.open(OUTPUT.path_join("models.json"), FileAccess.WRITE)
		file.store_string(JSON.stringify(subjects, "\t"))
	viewport.free()
	print("Failures: ", failures)
	quit(0 if failures.is_empty() else 1)
