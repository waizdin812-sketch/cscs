extends RefCounted

# The collision body and moving BSP brushes are built from the original map.
# The side passage and street trim are render-only children.
static func apply(map: Node3D, enabled: bool) -> void:
	var patch := map.get_node_or_null("PassageDetail") as Node3D
	if not patch:
		if not enabled:
			return
		patch = (load("res://assets/hd/cf_dust/passage.glb") as PackedScene).instantiate()
		patch.name = "PassageDetail"
		for mesh: MeshInstance3D in patch.find_children("*", "MeshInstance3D", true, false):
			var original := map.find_child(str(mesh.name), true, false) as MeshInstance3D
			if not original:
				mesh.hide()
				continue
			var base := original.get_surface_override_material(0) as ShaderMaterial
			var detail := base.duplicate() as ShaderMaterial
			detail.set_shader_parameter("diffuse_map", load("res://assets/hd/cf_dust/%s.png" % mesh.name))
			for surface in mesh.mesh.get_surface_count():
				var source := mesh.mesh.surface_get_material(surface)
				mesh.set_surface_override_material(surface, detail if source.resource_name == "Detail" else base)
			mesh.set_meta("original_mesh", original.get_path())
		map.add_child(patch)
		var trim := (load("res://assets/hd/cf_dust/street_trim.glb") as PackedScene).instantiate()
		trim.name = "StreetTrim"
		for piece: MeshInstance3D in trim.find_children("*", "MeshInstance3D", true, false):
			var original := map.find_child(str(piece.name), true, false) as MeshInstance3D
			piece.set_surface_override_material(0, original.get_surface_override_material(0))
		patch.add_child(trim)
	patch.visible = enabled
	for mesh: MeshInstance3D in patch.find_children("*", "MeshInstance3D", true, false):
		if mesh.has_meta("original_mesh"):
			var original := map.get_node(mesh.get_meta("original_mesh")) as MeshInstance3D
			original.visible = not enabled
	if not map.has_meta("hd_surface_bindings"):
		map.set_meta("hd_surface_bindings", _surface_bindings(map, patch))
	for binding: Dictionary in map.get_meta("hd_surface_bindings"):
		binding.mesh.set_surface_override_material(binding.index, binding.hd if enabled else binding.base)


static func _surface_bindings(map: Node3D, patch: Node3D) -> Array[Dictionary]:
	const DIR := "res://assets/hd/cf_dust/surfaces/"
	var bindings: Array[Dictionary] = []
	var materials := {}
	for mesh: MeshInstance3D in map.find_children("*", "MeshInstance3D", true, false):
		for index in mesh.mesh.get_surface_count():
			var base := mesh.get_surface_override_material(index) as ShaderMaterial
			if not base:
				continue
			var key := String(mesh.name) if patch.is_ancestor_of(mesh) else mesh.mesh.surface_get_material(index).resource_name
			var color_path := DIR + key + ".png"
			if not ResourceLoader.exists(color_path):
				continue
			if not materials.has(key):
				var hd := base.duplicate() as ShaderMaterial
				hd.set_shader_parameter("diffuse_map", load(color_path))
				hd.set_shader_parameter("surface_map", load(DIR + key + "_surface.png"))
				hd.set_shader_parameter("use_surface_map", true)
				materials[key] = hd
			bindings.append({"mesh": mesh, "index": index, "base": base, "hd": materials[key]})
	return bindings
