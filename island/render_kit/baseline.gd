extends Node

signal changed(local_lamps: bool)
const DAY = preload("res://island/render_kit/daylight.tres")
const WET = preload("res://island/render_kit/wet_morning.tres")
@export var world: NodePath = ^"../Woodland"
@export var sunlight: NodePath = ^"../Sunrise"
@export var morning := false
@export var shadow_distance := 24.0
var native_sky: Sky
var studio := Sky.new()

func _ready():
    var mount: WorldEnvironment = get_node(world)
    var env: Environment = mount.environment.duplicate() if mount.environment else Environment.new()
    mount.environment = env
    native_sky = env.sky
    var neutral := ProceduralSkyMaterial.new()
    neutral.sky_top_color = Color(0.58,0.58,0.58)
    neutral.sky_horizon_color = Color(0.72,0.72,0.72)
    neutral.ground_horizon_color = neutral.sky_horizon_color
    neutral.ground_bottom_color = Color(0.24,0.24,0.24)
    neutral.sun_angle_max = 0.0
    studio.sky_material = neutral
    env.background_mode = Environment.BG_SKY
    env.tonemap_mode = Environment.TONE_MAPPER_ACES
    env.tonemap_exposure = 1.04
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
    env.glow_enabled = false
    var sun: DirectionalLight3D = get_node(sunlight)
    sun.shadow_enabled = true
    sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
    sun.directional_shadow_max_distance = shadow_distance
    sun.shadow_bias = 0.085
    sun.shadow_normal_bias = 1.55
    apply(morning)

func apply(wet: bool):
    morning = wet
    var p = WET if wet else DAY
    var env: Environment = get_node(world).environment
    var sun: DirectionalLight3D = get_node(sunlight)
    env.sky = native_sky if wet and native_sky else studio
    env.ambient_light_color = p.sky_fill
    env.ambient_light_energy = p.fill_energy
    env.fog_enabled = p.haze > 0.0
    env.fog_density = p.haze
    env.fog_light_color = p.haze_color
    env.fog_sun_scatter = 0.29
    env.fog_sky_affect = 0.03
    sun.rotation.x = -deg_to_rad(p.elevation)
    sun.light_color = p.sun_tint
    sun.light_energy = p.direct_energy
    sun.light_specular = p.specular
    apply_lamps(wet)

# The island owns the environment when the lodge is streamed in.
func apply_lamps(wet: bool):
    morning = wet
    var p = WET if wet else DAY
    var fill = get_node_or_null("../Daylight")
    if fill:
        for lamp in fill.get_children():
            if lamp is Light3D:
                lamp.light_color = p.bounce if lamp.name.begins_with("Floor") else p.window_fill
    changed.emit(p.indoor_lamps)

func _unhandled_key_input(event: InputEvent):
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode == KEY_F1: apply(false)
        if event.keycode == KEY_F2: apply(true)
