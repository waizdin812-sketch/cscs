extends RefCounted

# The collision body and moving BSP brushes are built from the original map.
# Only the static draw meshes along the side passage change.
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
	patch.visible = enabled
	for mesh: MeshInstance3D in patch.find_children("*", "MeshInstance3D", true, false):
		if mesh.has_meta("original_mesh"):
			var original := map.get_node(mesh.get_meta("original_mesh")) as MeshInstance3D
			original.visible = not enabled
