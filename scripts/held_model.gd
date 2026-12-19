extends Node3D

# GoldSrc's p_ models use a subset of the owning character's Studio bones.
# Transfer poses by name; weapon-only bones then inherit from their parents.
var instance: Node3D
var owner_skeleton: Skeleton3D
var weapon_skeleton: Skeleton3D
var pairs := PackedInt32Array()
var current_path := ""
var muzzle_points := {}


func equip(character: Node3D, path: String) -> void:
	if path == current_path and is_instance_valid(instance):
		return
	if is_instance_valid(instance):
		remove_child(instance)
		instance.queue_free()
	instance = null
	current_path = path
	pairs.clear()
	muzzle_points.clear()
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
	instance = preload("res://scripts/studio_pose.gd").instantiate_model(scene)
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

# Third-person Studio models often have no muzzle attachment. Project the
# skinned weapon mesh along the barrel and centre the flash on its end face.
func attach_flash(sprite: Sprite3D, direction: Vector3) -> void:
	if not is_instance_valid(weapon_skeleton): return
	if muzzle_points.is_empty():
		for mesh: MeshInstance3D in instance.find_children("*","MeshInstance3D",true,false):
			if not mesh.skin: continue
			for surface in mesh.mesh.get_surface_count():
				var arrays := mesh.mesh.surface_get_arrays(surface)
				var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
				var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
				if joints.size() != vertices.size()*4: continue
				for i in vertices.size():
					var bind := joints[i*4]
					var bone := mesh.skin.get_bind_bone(bind)
					if bone < 0: bone = weapon_skeleton.find_bone(mesh.skin.get_bind_name(bind))
					if bone < 0: continue
					if not muzzle_points.has(bone): muzzle_points[bone]=PackedVector3Array()
					muzzle_points[bone].append(mesh.skin.get_bind_pose(bind)*vertices[i])
	var maximum := -INF
	var end := Vector3.ZERO
	var count := 0
	var end_bone := -1
	for bone: int in muzzle_points:
		var pose := weapon_skeleton.global_transform*weapon_skeleton.get_bone_global_pose(bone)
		var axis := pose.basis.transposed()*direction
		var base := pose.origin.dot(direction)
		for vertex: Vector3 in muzzle_points[bone]:
			var along := base+axis.dot(vertex)
			if along > maximum+0.003:
				maximum=along
				end=vertex
				end_bone=bone
				count=1
			elif end_bone==bone and absf(along-maximum)<=0.003:
				end+=vertex
				count+=1
	if count==0: return
	var attachment := BoneAttachment3D.new()
	weapon_skeleton.add_child(attachment)
	attachment.bone_idx=end_bone
	sprite.reparent(attachment,false)
	sprite.top_level=false
	sprite.position=end/count
	sprite.tree_exited.connect(attachment.queue_free, CONNECT_ONE_SHOT)
