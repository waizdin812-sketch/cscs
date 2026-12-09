extends Node3D

# Stage 14 studio preset. Directions are expressed in the standing model's frame.
const DIRECTIONS := [Vector3(-.68,.74,.70),Vector3(-.37,.49,1),Vector3(1,.58,-.99)]
const ENERGIES := [.815,.2608,.656]
const PHASE15_AMBIENT_ENERGY := .54

static func install(parent: Node3D, phase15 := false) -> void:
	var rig := Node3D.new()
	rig.name = "LciayReferenceLight"
	parent.add_child(rig)
	for i in DIRECTIONS.size():
		var lamp := DirectionalLight3D.new()
		lamp.light_color = Color("#f7f3ef")
		lamp.light_specular = .37
		lamp.light_energy = ENERGIES[i]
		if phase15:
			lamp.layers = 8
			lamp.light_color = [Color("#fff2eb"), Color("#ded8f1"), Color("#eee8ff")][i]
			lamp.light_energy = [1.24,.41,.95][i]
			lamp.light_specular = .30
		lamp.light_cull_mask = 8
		lamp.basis = Basis.looking_at(-DIRECTIONS[i],Vector3.UP)
		rig.add_child(lamp)

static func environment(source: Environment, phase15 := false) -> Environment:
	var calibrated := source.duplicate() as Environment
	calibrated.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	calibrated.ambient_light_color = Color("#e9eaf0")
	calibrated.ambient_light_energy = .1
	calibrated.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	if phase15:
		calibrated.ambient_light_color = Color("#e0d8e9")
		calibrated.ambient_light_energy = PHASE15_AMBIENT_ENERGY
		calibrated.tonemap_exposure = 1.0
	return calibrated
