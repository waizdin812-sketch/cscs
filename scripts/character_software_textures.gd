extends RefCounted

# Mesa's software rasterizer spends time decoding block-compressed texture
# samples during shading. Expand each shared texture once on these drivers.
# Hardware renderers continue to sample the original compressed mip chains.
static var backend_checked := false
static var uses_cpu := false
static var prepared := {}
static var expanded := {}

static func prepare(mesh: Mesh) -> void:
	if DisplayServer.get_name() == "headless": return
	if not backend_checked:
		var adapter := RenderingServer.get_video_adapter_name().to_lower()
		uses_cpu = RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_CPU or "llvmpipe" in adapter or "softpipe" in adapter or "swiftshader" in adapter
		backend_checked = true
	if not uses_cpu: return
	for surface in mesh.get_surface_count():
		var mat := mesh.surface_get_material(surface) as BaseMaterial3D
		if not mat or prepared.has(mat): continue
		prepared[mat] = true
		for slot in [BaseMaterial3D.TEXTURE_ALBEDO, BaseMaterial3D.TEXTURE_NORMAL, BaseMaterial3D.TEXTURE_METALLIC, BaseMaterial3D.TEXTURE_ROUGHNESS, BaseMaterial3D.TEXTURE_AMBIENT_OCCLUSION]:
			var source := mat.get_texture(slot)
			if not source: continue
			if not expanded.has(source):
				var pixels := source.get_image()
				expanded[source] = source
				if pixels and pixels.is_compressed() and pixels.decompress() == OK:
					expanded[source] = ImageTexture.create_from_image(pixels)
			if expanded[source] != source: mat.set_texture(slot, expanded[source])
