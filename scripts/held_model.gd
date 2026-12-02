extends Node3D

# GoldSrc's p_ models use a subset of the owning character's Studio bones.
# Transfer poses by name; weapon-only bones then inherit from their parents.
var instance: Node3D
var owner_skeleton: Skeleton3D
var weapon_skeleton: Skeleton3D
var pairs := PackedInt32Array()
var current_path := ""


func equip(character: Node3D, path: String) -> void:
	if path == current_path and is_instance_valid(instance):
		return
	if is_instance_valid(instance):
		remove_child(instance)
		instance.queue_free()
	instance = null
	current_path = path
	pairs.clear()
	set_process(false)
	if path.is_empty():
		return
	var owner_skeletons := character.find_children("*", "Skeleton3D", true, false)
	var source_meshes := character.find_children("*", "GeometryInstance3D", true, false)
	if owner_skeletons.is_empty():
		return
	var scene := load(path) as PackedScene
	if scene == null:
		return
	owner_skeleton = owner_skeletons[0] as Skeleton3D
	instance = scene.instantiate() as Node3D
	add_child(instance)
	for mesh: GeometryInstance3D in instance.find_children("*", "GeometryInstance3D", true, false):
		if not source_meshes.is_empty():
			mesh.layers = (source_meshes[0] as GeometryInstance3D).layers
	var skeletons := instance.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return
	weapon_skeleton = skeletons[0] as Skeleton3D
	for bone in weapon_skeleton.get_bone_count():
		var source := owner_skeleton.find_bone(weapon_skeleton.get_bone_name(bone))
		if source >= 0:
			pairs.append(source)
			pairs.append(bone)
	process_priority = 1 # Read the pose after the character's AnimationPlayer.
	set_process(true)
	_process(0)


func _process(_delta: float) -> void:
	if pairs.is_empty() or not is_visible_in_tree():
		return
	for i in range(0, pairs.size(), 2):
		weapon_skeleton.set_bone_global_pose(pairs[i+1], owner_skeleton.get_bone_global_pose(pairs[i]))
