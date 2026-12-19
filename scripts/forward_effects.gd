extends RefCounted


static func apply(env: Environment) -> void:
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.45
	env.ssao_light_affect = 0.25
	env.ssil_enabled = true
	env.ssil_radius = 3.0
	env.ssil_intensity = 0.7
	env.ssr_enabled = true
	env.ssr_max_steps = 96
	env.sdfgi_cascades = 2
	env.sdfgi_min_cell_size = 0.45
	env.sdfgi_use_occlusion = true
	env.sdfgi_energy = 0.55
	env.sdfgi_enabled = true
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.0016
	env.volumetric_fog_length = 105.0
	env.volumetric_fog_gi_inject = 0.35
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.04
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.06
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.025
