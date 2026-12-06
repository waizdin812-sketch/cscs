extends RefCounted

const ASSETS := "res://assets/hd/de_dust2/"
const SHADER := preload("res://scripts/dust2_surface.gdshader")
# Tile width in metres, snow coverage, normal strength, tint, emissive gain.
const FINISHES := {
	"wall": ["brick", 2.65, 0.0, 0.38, Color("#dfd6cb"), 0.0],
	"render": ["plaster", 2.7, 0.0, 0.31, Color("#d0d7d4"), 0.0],
	"trim": ["stone", 2.1, 0.35, 0.28, Color("#9daeb0"), 0.0],
	"stone": ["stone", 3.0, 0.87, 0.31, Color("#d7d6cf"), 0.0],
	"setts": ["setts", 3.4, 0.95, 0.40, Color("#d9d8d1"), 0.0],
	"earth": ["soil", 3.45, 1.0, 0.28, Color("#d9d4c8"), 0.0],
	"wood": ["wood", 2.4, 0.24, 0.42, Color("#ddc9aa"), 0.0],
	"gate": ["wood", 2.8, 0.0, 0.43, Color("#aea89b"), 0.0],
	"shutter": ["shutter", 2.5, 0.0, 0.36, Color("#9eaeb0"), 0.0],
	"iron": ["iron", 2.65, 0.35, 0.36, Color("#a9bcb0"), 0.0],
	"dark": ["iron", 2.0, 0.0, 0.20, Color("#515955"), 0.0],
	"lamp": ["iron", 2.0, 0.0, 0.12, Color("#f1dbb6"), 0.58],
}
const SURFACES := {
	"sandtrim": "trim", "-0cssandwall": "wall", "sandcrtsmsd": "wood",
	"white": "render", "sandwllwndw": "shutter", "sandroad": "setts",
	"-0sand": "earth", "sandwlldoor": "gate", "cssandwalldj1": "render",
	"sandcrtsmtp": "wood", "sandccrete": "stone", "-0sandrock2": "wall",
	"sandcrtlrgsd": "wood", "cssandwallgh1a": "render", "cssandwallgh1b": "render",
	"sandccrete2": "stone", "cssandwallbta": "render", "sandcrtlrgtp": "wood",
	"black": "dark", "djcredit1": "dark", "mltrycrtesd": "iron",
	"mltrycrtetp": "iron", "-2sand": "earth", "sandwlldoordj1": "gate",
	"djcredit2": "dark", "sandroadtgtb": "setts", "sandwlldoorbtb": "gate",
	"cssandwallbtb": "render", "sandwlldoordj2": "gate", "sandwlldoorbta": "gate",
	"sandwlldoor2": "gate", "mltrycrtesd2": "iron", "generic011": "dark",
	"+0~fifties_lgt2": "lamp",
}

static func apply(map_root: Node3D, enabled: bool) -> void:
	var finishes := {}
	for node: MeshInstance3D in map_root.find_children("*", "MeshInstance3D", true, false):
		for index in node.mesh.get_surface_count():
			var original: Material = node.get_meta("dust2_original_%d" % index,
				node.get_surface_override_material(index))
			var key := "dust2_original_%d" % index
			node.set_meta(key, original)
			if not enabled:
				node.set_surface_override_material(index, original)
				continue
			var source := node.mesh.surface_get_material(index)
			var finish: String = SURFACES.get(source.resource_name, "render")
			if not finishes.has(finish):
				finishes[finish] = make_finish(FINISHES[finish], original)
			node.set_surface_override_material(index, finishes[finish])

static func make_finish(settings: Array, original: ShaderMaterial) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("albedo_map", load(ASSETS + settings[0] + "_diff.jpg"))
	material.set_shader_parameter("normal_tile", load(ASSETS + settings[0] + "_nor_gl.jpg"))
	material.set_shader_parameter("snow_map", load(ASSETS + "snow_diff.jpg"))
	material.set_shader_parameter("snow_normal", load(ASSETS + "snow_nor_gl.jpg"))
	material.set_shader_parameter("light_map", original.get_shader_parameter("light_map"))
	material.set_shader_parameter("tile_m", settings[1])
	material.set_shader_parameter("snow_amount", settings[2])
	material.set_shader_parameter("detail_strength", settings[3])
	material.set_shader_parameter("tint", settings[4])
	material.set_shader_parameter("emissive", settings[5])
	return material
