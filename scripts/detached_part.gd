extends RefCounted

# Split indexed triangles in bind space. The body keeps its original skin.
static func detach(model: Node3D, host: Node3D, direction: Vector3, part_name := "head") -> RigidBody3D:
	if not is_instance_valid(model): return null
	var skeletons := model.find_children("*","Skeleton3D",true,false)
	if skeletons.is_empty(): return null
	var sk := skeletons[0] as Skeleton3D
	var bone_names := {"head":["Bip01 Head"],"left_arm":["Bip01 L UpperArm"],"right_arm":["Bip01 R UpperArm"],"left_leg":["Bip01 L Thigh"],"right_leg":["Bip01 R Thigh"],"waist":["Bip01 Spine"]}
	var target_bone := -1
	for bone_name in bone_names.get(part_name,[]):
		target_bone=sk.find_bone(bone_name)
		if target_bone>=0: break
	if target_bone < 0: return null
	var part := RigidBody3D.new()
	part.collision_layer = 0
	part.collision_mask = 1
	for node: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		if not node.skin or not node.mesh or node.get_node_or_null(node.skeleton) != sk: continue
		var binding := -1
		var bones := {}
		for i in node.skin.get_bind_count():
			var b := node.skin.get_bind_bone(i)
			if b < 0: b = sk.find_bone(node.skin.get_bind_name(i))
			if b == target_bone: binding = i
			while b >= 0 and b != target_bone: b = sk.get_bone_parent(b)
			if b == target_bone: bones[i] = true
		if binding < 0: continue
		var rest := ArrayMesh.new()
		var detached := ArrayMesh.new()
		for surface in node.mesh.get_surface_count():
			var arrays := node.mesh.surface_get_arrays(surface)
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			if indices.is_empty() or not arrays[Mesh.ARRAY_BONES]: continue
			var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
			var count: int = arrays[Mesh.ARRAY_VERTEX].size()
			var stride := joints.size()/count
			var mask := PackedByteArray()
			mask.resize(count)
			for v in count:
				var influence := 0.0
				for k in stride:
					var j := v*stride+k
					if bones.has(joints[j]): influence += weights[j]
				mask[v] = int(influence >= .5)
			var keep := PackedInt32Array()
			var split := PackedInt32Array()
			for i in range(0,indices.size(),3):
				var a := indices[i]
				var b := indices[i+1]
				var c := indices[i+2]
				var target := split if mask[a]+mask[b]+mask[c] >= 2 else keep
				target.append(a)
				target.append(b)
				target.append(c)
			var material := node.get_active_material(surface)
			if not keep.is_empty():
				arrays[Mesh.ARRAY_INDEX] = keep
				rest.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
				rest.surface_set_material(rest.get_surface_count()-1,material)
			if not split.is_empty():
				arrays[Mesh.ARRAY_INDEX] = split
				arrays[Mesh.ARRAY_BONES] = null
				arrays[Mesh.ARRAY_WEIGHTS] = null
				detached.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
				detached.surface_set_material(detached.get_surface_count()-1,material)
		if not detached.get_surface_count(): continue
		var piece := MeshInstance3D.new()
		piece.mesh = detached
		piece.transform = node.skin.get_bind_pose(binding)
		part.add_child(piece)
		if not node.has_meta("whole_mesh"): node.set_meta("whole_mesh",node.mesh)
		node.mesh = rest
	if not part.get_child_count():
		part.free()
		return null
	var collider := CollisionShape3D.new()
	var ball := SphereShape3D.new()
	ball.radius = .135
	collider.shape = ball
	part.add_child(collider)
	host.add_child(part)
	part.global_transform = sk.global_transform * sk.get_bone_global_pose(target_bone)
	part.continuous_cd = true
	part.angular_damp = 2.5
	if part_name=="head":
		part.linear_velocity = direction.normalized()*.7
		part.angular_velocity = Vector3(1,0,-1)
	else:
		part.lock_rotation = true
		part.axis_lock_linear_x = true
		part.axis_lock_linear_z = true
	return part

static func restore(model: Node3D) -> void:
	if not is_instance_valid(model): return
	for node: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		if node.has_meta("whole_mesh"):
			node.mesh = node.get_meta("whole_mesh")
			node.remove_meta("whole_mesh")
