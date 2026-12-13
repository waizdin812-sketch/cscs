extends RefCounted

const LCIAY := "res://assets/catalog/characters/lciay/lciay_v3.scn"
const NINA := "res://assets/catalog/characters/nina/nina_v3.scn"
# In release order. The asset name differs from the legacy roster ID for two roles.
const RELEASE_ROLES := [
	["natasha", "natasha"], ["yangning", "yangning"], ["chngirl01", "mengyao"],
	["choijiyoon", "choijiyoon"], ["jennifer", "jennifer"], ["runan", "runan"],
	["qianyu", "qianyu"], ["lie", "lie"], ["ritsuka", "ritisuka"], ["criss", "criss"],
	["gsg9", "gsg9"], ["gign", "gign"], ["pc", "pc"], ["white", "white"],
	["blue", "blue"], ["double", "double"],
]
static var body_names := {LCIAY: "LciayV2Body", NINA: "NinaBody"}

static func register_roles(roles: Dictionary, stage: int) -> void:
	var donor: Dictionary = roles.lciay
	for i in range(clampi(stage - 20, 0, RELEASE_ROLES.size())):
		var id: String = RELEASE_ROLES[i][0]
		var asset: String = RELEASE_ROLES[i][1]
		var dir := "res://assets/catalog/characters/" + asset + "/"
		var scene := dir + asset + "_v3.scn"
		var role: Dictionary
		if roles.has(id):
			role = roles[id]
		else:
			role = roles.natasha.duplicate(true)
			role.merge({"id": id, "name": id.capitalize(), "config_name": id, "original_menu": {}}, true)
			roles[id] = role
		role.model = scene
		role.preview = dir + "portrait.res"
		role.animations = donor.animations.duplicate()
		role.weapon_animations = donor.weapon_animations.duplicate(true)
		role.weapon_animations["m4a1"] = role.weapon_animations["carbine"]
		body_names[scene] = asset + "Body"

const FLOOR := preload("res://scripts/lciay_floor_ik.gd")
static var supports_by_body := {}

static func attach(character: Node3D, body_name: String) -> void:
	if character.find_child("LciayFloorIK", true, false):
		return
	var body := character.find_child(body_name, true, false) as MeshInstance3D
	if body == null:
		return
	preload("res://scripts/studio_pose.gd").male_pose(character,body_name.trim_suffix("Body")+"_v3")
	var modifier = FLOOR.attach(character)
	if modifier == null:
		return
	# A one-shot stance leaves one frame without floor IK each time it ends.
	var player: AnimationPlayer = modifier.animation
	for clip in player.get_animation_list():
		if clip in ["idle1","crouch_idle"] or clip.begins_with("ref_aim_") or clip.begins_with("duck_ref_aim_"):
			player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	var skeleton: Skeleton3D = modifier.get_skeleton()
	if not supports_by_body.has(body_name):
		var measured := {}
		_collect(body, skeleton, modifier.legs, measured)
		supports_by_body[body_name] = measured
	var supports: Dictionary = supports_by_body[body_name]
	for index in modifier.legs.size():
		var leg: Dictionary = modifier.legs[index]
		for label in ["heel", "sole"]:
			var data: Dictionary = supports.get(Vector2i(index, 0 if label == "heel" else 1), {})
			for key in data:
				leg[key] = data[key]

static func _collect(body: MeshInstance3D, skeleton: Skeleton3D, legs: Array[Dictionary], supports: Dictionary) -> void:
	var arrays := body.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	for index in legs.size():
		var leg: Dictionary = legs[index]
		var foot: Transform3D = skeleton.get_bone_global_rest(leg.ankle).affine_inverse()
		var side := -1.0 if index == 0 else 1.0
		var toe := int(leg.toe)
		var cells := [{}, {}]
		for i in points.size():
			var p := points[i]
			if p.y > .095 or p.x * side <= 0.09:
				continue
			var region := 0 if p.z < -.022 else 1
			var cell := Vector2i(floori(p.x * 85.0), floori(p.z * 85.0))
			var current: int = cells[region].get(cell, -1)
			if current < 0 or points[current].y > p.y:
				cells[region][cell] = i
		for region in 2:
			if cells[region].is_empty():
				continue
			var name_ := "heel" if region == 0 else "sole"
			var positions := PackedVector3Array()
			var toe_weights := PackedFloat32Array()
			var center := Vector3.ZERO
			var toe_sum := Vector4.ZERO
			for j: int in cells[region].values():
				var point := foot * points[j]
				var toe_weight := 0.0
				for blend in 4:
					var bind := joints[j * 4 + blend]
					var bone := body.skin.get_bind_bone(bind)
					if bone < 0:
						bone = skeleton.find_bone(body.skin.get_bind_name(bind))
					if bone == toe and toe >= 0:
						toe_weight += weights[j * 4 + blend]
				positions.append(point)
				toe_weights.append(toe_weight)
				center += point
				toe_sum += Vector4(point.x, point.y, point.z, 1.0) * toe_weight
			supports[Vector2i(index, region)] = {
				name_: positions,
				name_ + "_weights": toe_weights,
				name_ + "_center": center / positions.size(),
				name_ + "_toe_probe": toe_sum / positions.size(),
				name_ + "_axis": Vector3.INF,
				name_ + "_toe_axis": Vector3.INF,
				name_ + "_toe_offset": INF,
				name_ + "_support": 0.0,
			}
