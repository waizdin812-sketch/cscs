extends SceneTree

# Use the imported meshoptimizer indices on every authored part. Joining surfaces in
# bind space keeps the character on one animated skeleton throughout the distance route.
const LEVELS := [0.00125, 0.0025, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64, 1.28]
const COMPACT_NEAR_ERROR := 0.005

func unpack_indices(bytes: PackedByteArray, wide: bool) -> PackedInt32Array:
	if wide: return bytes.to_int32_array()
	var indices := PackedInt32Array()
	indices.resize(bytes.size() / 2)
	for i in indices.size(): indices[i] = bytes.decode_u16(2 * i)
	return indices

func compact_vertices(arrays: Array, used: Dictionary, count: int) -> void:
	for channel in Mesh.ARRAY_INDEX:
		if arrays[channel] == null: continue
		var source = arrays[channel]
		if source.is_empty(): continue
		var packed = source.duplicate()
		var stride: int = source.size() / count
		packed.resize(used.size() * stride)
		for old: int in used:
			for c in stride: packed[int(used[old]) * stride + c] = source[old * stride + c]
		arrays[channel] = packed

func surface_data(mesh: ArrayMesh, index: int, compact: bool) -> Dictionary:
	var record: Dictionary = mesh.get("_surfaces")[index]
	var arrays := mesh.surface_get_arrays(index)
	var shapes := {}
	if mesh.get_blend_shape_count() > 0:
		if DisplayServer.get_name() == "headless":
			push_error("Build the Lciay distance mesh with a rendering driver to retain knee blend shapes.")
			return {}
		var shape_arrays := mesh.surface_get_blend_shape_arrays(index)
		if shape_arrays.size() != mesh.get_blend_shape_count():
			push_error("Could not read all Lciay blend shapes.")
			return {}
		for i in shape_arrays.size():
			shapes[mesh.get_blend_shape_name(i)] = shape_arrays[i]
	var current: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var lods: Array = record.get("lods", [])
	var cursor := 0
	var wide: bool = record.vertex_count > 65535
	var levels := {}
	for limit: float in LEVELS:
		while cursor < lods.size() and float(lods[cursor]) <= limit:
			current = unpack_indices(lods[cursor + 1], wide)
			cursor += 2
		if compact and limit <= COMPACT_NEAR_ERROR:
			arrays[Mesh.ARRAY_INDEX] = current
		else:
			levels[limit] = current
	if compact:
		# The original vertex streams also contain the discarded inspection triangles.
		var used := {}
		var streams: Array = [arrays[Mesh.ARRAY_INDEX]] + levels.values()
		var mapped_streams := []
		for source: PackedInt32Array in streams:
			var mapped := PackedInt32Array()
			mapped.resize(source.size())
			for i in source.size():
				var old := source[i]
				if not used.has(old): used[old] = used.size()
				mapped[i] = used[old]
			mapped_streams.append(mapped)
		arrays[Mesh.ARRAY_INDEX] = mapped_streams[0]
		var i := 1
		for level in levels:
			levels[level] = mapped_streams[i]
			i += 1
		compact_vertices(arrays, used, record.vertex_count)
		for shape: Array in shapes.values():
			compact_vertices(shape, used, record.vertex_count)
	return {"arrays": arrays, "levels": levels, "shapes": shapes}

func offset_indices(indices: PackedInt32Array, offset: int) -> PackedInt32Array:
	if offset == 0: return indices
	var result := indices.duplicate()
	for i in result.size(): result[i] += offset
	return result

func append_group(mesh: ArrayMesh, group: Dictionary) -> void:
	var output := []
	output.resize(Mesh.ARRAY_MAX)
	var shapes: Array[Array] = []
	for i in mesh.get_blend_shape_count():
		var shape := []
		shape.resize(Mesh.ARRAY_MAX)
		shapes.append(shape)
	var levels := {}
	var offset := 0
	for part: Dictionary in group.parts:
		var arrays: Array = part.arrays
		var count: int = arrays[Mesh.ARRAY_VERTEX].size()
		for channel in Mesh.ARRAY_MAX:
			var values = arrays[channel]
			if values == null and channel == Mesh.ARRAY_COLOR and group.has_color:
				values = PackedColorArray()
				values.resize(count)
				values.fill(Color.WHITE)
			if values == null: continue
			if channel == Mesh.ARRAY_INDEX: values = offset_indices(values, offset)
			if output[channel] == null: output[channel] = values.duplicate()
			else: output[channel].append_array(values)
		for i in shapes.size():
			var source: Array = part.shapes.get(mesh.get_blend_shape_name(i), arrays)
			for channel in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT]:
				var values = source[channel]
				if values == null: continue
				if shapes[i][channel] == null: shapes[i][channel] = values.duplicate()
				else: shapes[i][channel].append_array(values)
		for error in part.levels:
			if not levels.has(error): levels[error] = PackedInt32Array()
			levels[error].append_array(offset_indices(part.levels[error], offset))
		offset += count
	var previous: int = output[Mesh.ARRAY_INDEX].size()
	for error in levels.keys():
		var size_: int = levels[error].size()
		if size_ >= previous: levels.erase(error)
		else: previous = size_
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, output, shapes, levels, group.flags)
	mesh.surface_set_name(mesh.get_surface_count() - 1, group.material_name)

func same_bind(a: Skin, b: Skin) -> bool:
	if a == b: return true
	if a == null or b == null or a.get_bind_count() != b.get_bind_count(): return false
	for i in a.get_bind_count():
		if a.get_bind_name(i) != b.get_bind_name(i) or a.get_bind_bone(i) != b.get_bind_bone(i): return false
		if not a.get_bind_pose(i).is_equal_approx(b.get_bind_pose(i)): return false
	return true

func bake(character: Node3D, compact: bool) -> ArrayMesh:
	var groups := {}
	var names := PackedStringArray()
	var combined := ArrayMesh.new()
	combined.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	var instances := character.find_children("*", "MeshInstance3D", true, false)
	if instances.is_empty(): return null
	var anchor: MeshInstance3D = instances[0]
	for node: MeshInstance3D in instances:
		var space := character.global_transform.affine_inverse() * node.global_transform
		var reference := character.global_transform.affine_inverse() * anchor.global_transform
		if not same_bind(anchor.skin, node.skin) or not reference.is_equal_approx(space) or node.get_node(node.skeleton) != anchor.get_node(anchor.skeleton):
			push_error("Lciay part uses a different bind space: " + str(node.name))
			return null
		names.append(node.name)
		var mesh := node.mesh as ArrayMesh
		for i in mesh.get_blend_shape_count():
			var shape_name := mesh.get_blend_shape_name(i)
			var exists := false
			for j in combined.get_blend_shape_count():
				exists = exists or combined.get_blend_shape_name(j) == shape_name
			if not exists: combined.add_blend_shape(shape_name)
		for s in mesh.get_surface_count():
			var material_name := mesh.surface_get_material(s).resource_name
			var layout := mesh.surface_get_format(s)
			var flags := layout & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
			var key := "%s:%d" % [material_name, (layout & ((1 << Mesh.ARRAY_MAX) - 1) & ~Mesh.ARRAY_FORMAT_COLOR) | flags]
			if not groups.has(key):
				groups[key] = {"parts": [], "material_name": material_name, "flags": flags, "has_color": false}
			groups[key].has_color = groups[key].has_color or (layout & Mesh.ARRAY_FORMAT_COLOR) != 0
			var data := surface_data(mesh, s, compact)
			if data.is_empty(): return null
			groups[key].parts.append(data)
	for group: Dictionary in groups.values(): append_group(combined, group)
	combined.set_meta("rig", anchor.skin.duplicate())
	combined.set_meta("parts", names)
	return combined

func _initialize() -> void:
	call_deferred("run")

func part(character: Node3D, name_: String) -> MeshInstance3D:
	return character.find_child(name_, true, false) as MeshInstance3D

func fixed_indices(source: ArrayMesh, error: float) -> ArrayMesh:
	var copy := source.duplicate() as ArrayMesh
	var records: Array = copy.get("_surfaces")
	for record: Dictionary in records:
		var lods: Array = record.get("lods", [])
		for cursor in range(0, lods.size(), 2):
			if float(lods[cursor]) > error:
				break
			var indices: PackedByteArray = lods[cursor + 1]
			record.index_data = indices
			record.index_count = indices.size() / (4 if record.vertex_count > 65535 else 2)
		record.erase("lods")
	copy.set("_surfaces", records)
	return copy

func use_part(target: MeshInstance3D, source: MeshInstance3D, material_source: MeshInstance3D, error: float) -> bool:
	if not same_bind(target.skin, source.skin) or not target.transform.is_equal_approx(source.transform):
		push_error("Lciay distance asset uses a different bind space: " + str(target.name))
		return false
	var replacement := fixed_indices(source.mesh as ArrayMesh, error)
	if replacement.get_surface_count() != material_source.mesh.get_surface_count():
		push_error("Lciay distance asset has incompatible surface count: " + str(target.name))
		return false
	for surface in replacement.get_surface_count():
		replacement.surface_set_material(surface, material_source.mesh.surface_get_material(surface))
	target.mesh = replacement
	return true

func run() -> void:
	var folder := "res://assets/hd"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--destination="):
			folder = arg.trim_prefix("--destination=")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder))
	var inspection := (load("res://assets/hd/lciay_full_near.glb") as PackedScene).instantiate() as Node3D
	var middle := (load("res://assets/hd/lciay_full_mid.glb") as PackedScene).instantiate() as Node3D
	root.add_child(inspection)
	root.add_child(middle)
	var garment := part(inspection, "Uniform")
	var skin := part(inspection, "Skin")
	var shoes := part(inspection, "Footwear")
	var garment_error := {"near": .006, "mid": .022, "far": .075}
	for level: String in ["near", "mid", "far"]:
		var path := "res://assets/hd/lciay_full_" + str(level) + ".glb"
		var character := (load(path) as PackedScene).instantiate() as Node3D
		root.add_child(character)
		# Keep the authored knee cage. Generic reductions across differently
		# weighted rings can open long triangles when the knee flexes.
		var skin_source := part(middle if level == "near" else character, "Skin")
		if not (
			use_part(part(character, "Skin"), skin_source, skin, 0.0)
			and use_part(part(character, "Footwear"), part(character, "Footwear"), shoes, 0.0)
			and use_part(part(character, "Uniform"), garment, garment, garment_error[level])
		):
			quit(1)
			return
		var mesh := bake(character, true)
		character.free()
		if mesh == null:
			quit(1)
			return
		var destination := folder.path_join("lciay_" + level + "_mesh.res")
		var result := ResourceSaver.save(mesh, destination, ResourceSaver.FLAG_COMPRESS)
		if result != OK:
			push_error("Saving " + destination + " failed: " + error_string(result))
			quit(1)
			return
		var triangles := 0
		for surface in mesh.get_surface_count():
			triangles += mesh.surface_get_array_index_len(surface) / 3
		print(destination, " ", triangles, " triangles, ", mesh.get_surface_count(), " surfaces")
	inspection.free()
	middle.free()
	quit()
