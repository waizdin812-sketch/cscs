extends Node3D
## M1911 第一人称模型、手部与动作，全部由代码生成，不读取任何已有模型或动画。
## 换弹时序参考 B 站《CSOL全二战武器换弹合集》0.6–2.3 s：枪身侧倾、左手抽出旧弹匣并甩开、
## 取新弹匣对准弹匣井推入、枪身回正，全程不拉套筒。子节点坐标为相机空间，单位米，-Z 朝前。

const RELOAD_TIME := 2.0
const FPS := 30.0
const GRIP_ANGLE := -18.0
const MAG_SEAT := Vector3(0.0, -0.052, 0.003)
const IDLE_POS := Vector3(0.105, -0.118, -0.215)
const IDLE_ROT := Vector3(5.0, 8.0, -3.0)
const REST_POS := Vector3(-0.16, -0.38, -0.12)
const REST_ROT := Vector3(-35.0, -10.0, 30.0)
const TILT_POS := Vector3(0.075, -0.095, -0.22)
const TILT_ROT := Vector3(24.0, 22.0, -38.0)

var player := AnimationPlayer.new()
var space := Node3D.new()
var gun := Node3D.new()
var grip := Node3D.new()
var slide := Node3D.new()
var hammer := Node3D.new()
var mag_in := Node3D.new()
var left := Node3D.new()
var mag_new := Node3D.new()
var flash := Node3D.new()
var steel: StandardMaterial3D
var dark: StandardMaterial3D
var wood: StandardMaterial3D
var glove: StandardMaterial3D
var cuff: StandardMaterial3D
var sleeve: StandardMaterial3D
var brass: StandardMaterial3D


func _init() -> void:
	steel = _mat(Color(0.64, 0.63, 0.58), 0.85, 0.34)
	dark = _mat(Color(0.12, 0.12, 0.13), 0.55, 0.48)
	wood = _mat(Color(0.40, 0.18, 0.08), 0.0, 0.52)
	glove = _mat(Color(0.93, 0.93, 0.91), 0.0, 0.86)
	cuff = _mat(Color(0.86, 0.64, 0.20), 0.75, 0.33)
	sleeve = _mat(Color(0.86, 0.86, 0.84), 0.0, 0.8)
	brass = _mat(Color(0.82, 0.62, 0.30), 0.9, 0.3)
	space.name = "Space"
	add_child(space)
	gun.name = "Gun"
	space.add_child(gun)
	left.name = "LeftHand"
	space.add_child(left)
	_build_gun()
	_build_right_hand()
	_build_left_hand()
	for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		g.layers = 4
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	player.name = "AnimationPlayer"
	add_child(player)
	var lib := AnimationLibrary.new()
	lib.add_animation("idle", _bake(2.0, true, _idle))
	lib.add_animation("draw", _bake(0.7, false, _draw))
	lib.add_animation("shoot", _bake(0.32, false, _shoot))
	lib.add_animation("reload", _bake(RELOAD_TIME, false, _reload))
	player.add_animation_library("", lib)


# ---------- 建模 ----------

func _mat(c: Color, metal: float, rough: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = metal
	m.roughness = rough
	return m


func _box(parent: Node3D, size: Vector3, pos: Vector3, m: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.position = pos
	n.rotation_degrees = rot
	parent.add_child(n)
	return n


func _cyl(parent: Node3D, r: float, h: float, pos: Vector3, m: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = r
	mesh.bottom_radius = r
	mesh.height = h
	mesh.radial_segments = 20
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.position = pos
	n.rotation_degrees = rot
	parent.add_child(n)
	return n


func _blob(parent: Node3D, half: Vector3, pos: Vector3, m: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = 1.0
	mesh.height = 2.0
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.position = pos
	n.rotation_degrees = rot
	n.scale = half
	parent.add_child(n)
	return n


func _limb(parent: Node3D, a: Vector3, b: Vector3, r: float, m: Material) -> MeshInstance3D:
	var mesh := CapsuleMesh.new()
	mesh.radius = r
	mesh.height = (b - a).length() + 2.0 * r
	mesh.radial_segments = 16
	mesh.rings = 4
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	var y := (b - a).normalized()
	var x := y.cross(Vector3.FORWARD) if absf(y.dot(Vector3.FORWARD)) < 0.95 else y.cross(Vector3.RIGHT)
	x = x.normalized()
	n.transform = Transform3D(Basis(x, y, x.cross(y)), (a + b) * 0.5)
	parent.add_child(n)
	return n


func _chain(parent: Node3D, points: Array, r: float, m: Material) -> void:
	for i in range(1, points.size()):
		_limb(parent, points[i - 1], points[i], r * (1.0 - 0.08 * i), m)


func _build_mag(n: Node3D) -> void:
	_box(n, Vector3(0.020, 0.115, 0.031), Vector3.ZERO, dark)
	_box(n, Vector3(0.023, 0.007, 0.035), Vector3(0, -0.0595, 0.0), dark)
	_box(n, Vector3(0.0205, 0.004, 0.024), Vector3(0, 0.055, -0.002), steel)
	_cyl(n, 0.0057, 0.022, Vector3(0, 0.061, -0.004), brass, Vector3(90, 0, 0))


func _build_gun() -> void:
	# 套筒、枪管衬套、准星照门
	slide.name = "Slide"
	gun.add_child(slide)
	_box(slide, Vector3(0.023, 0.029, 0.212), Vector3(0, 0.021, -0.088), steel)
	_box(slide, Vector3(0.019, 0.006, 0.205), Vector3(0, 0.0375, -0.088), steel)
	for i in 8:
		_box(slide, Vector3(0.0236, 0.02, 0.0016), Vector3(0, 0.019, 0.012 - i * 0.0042), dark)
	_box(slide, Vector3(0.004, 0.008, 0.009), Vector3(0, 0.043, -0.186), steel)
	_box(slide, Vector3(0.016, 0.007, 0.007), Vector3(0, 0.0425, 0.009), dark)
	_box(slide, Vector3(0.0035, 0.0045, 0.0075), Vector3(0, 0.0455, 0.009), _mat(Color.BLACK, 0, 1))
	_cyl(slide, 0.0088, 0.007, Vector3(0, 0.017, -0.196), steel, Vector3(90, 0, 0))
	_cyl(slide, 0.0058, 0.0075, Vector3(0, 0.017, -0.197), _mat(Color(0.02, 0.02, 0.02), 0, 1), Vector3(90, 0, 0))
	_box(slide, Vector3(0.0238, 0.006, 0.05), Vector3(0, 0.03, -0.12), steel)
	# 枪身框架、扳机护圈、扳机、空仓挂机柄
	_box(gun, Vector3(0.021, 0.014, 0.108), Vector3(0, -0.001, -0.128), steel)
	_box(gun, Vector3(0.021, 0.016, 0.075), Vector3(0, -0.001, -0.035), steel)
	_box(gun, Vector3(0.0032, 0.006, 0.032), Vector3(-0.0118, 0.004, -0.058), dark)
	_cyl(gun, 0.0035, 0.004, Vector3(-0.012, 0.004, -0.075), dark, Vector3(0, 0, 90))
	_box(gun, Vector3(0.007, 0.0045, 0.044), Vector3(0, -0.031, -0.046), steel)
	_box(gun, Vector3(0.007, 0.028, 0.005), Vector3(0, -0.019, -0.068), steel, Vector3(-8, 0, 0))
	_box(gun, Vector3(0.006, 0.018, 0.005), Vector3(0, -0.016, -0.034), dark, Vector3(10, 0, 0))
	_box(gun, Vector3(0.0032, 0.007, 0.012), Vector3(-0.0118, -0.006, -0.01), dark)
	# 击锤与握把保险
	hammer.name = "Hammer"
	hammer.position = Vector3(0, 0.026, 0.024)
	gun.add_child(hammer)
	_box(hammer, Vector3(0.008, 0.016, 0.006), Vector3(0, 0.007, 0.0), dark)
	_cyl(hammer, 0.005, 0.008, Vector3(0, 0.015, 0.003), dark, Vector3(0, 0, 90))
	_box(gun, Vector3(0.02, 0.006, 0.026), Vector3(0, 0.006, 0.028), steel, Vector3(12, 0, 0))
	# 握把（向后倾斜 18°）、木质握片、主簧座
	grip.name = "Grip"
	grip.position = Vector3(0, -0.006, 0.006)
	grip.rotation_degrees = Vector3(GRIP_ANGLE, 0, 0)
	gun.add_child(grip)
	_box(grip, Vector3(0.026, 0.108, 0.044), Vector3(0, -0.054, 0.0), steel)
	for s in [-1.0, 1.0]:
		_box(grip, Vector3(0.0045, 0.084, 0.036), Vector3(s * 0.0145, -0.051, 0.0), wood)
		for y in [-0.022, -0.082]:
			_cyl(grip, 0.0028, 0.002, Vector3(s * 0.0168, y, 0.0), dark, Vector3(0, 0, 90))
		for i in 7:
			_box(grip, Vector3(0.0049, 0.0012, 0.032), Vector3(s * 0.0146, -0.018 - i * 0.0095, 0.0), _mat(Color(0.28, 0.12, 0.05), 0, 0.7))
	_box(grip, Vector3(0.022, 0.092, 0.006), Vector3(0, -0.058, 0.024), dark)
	mag_in.name = "MagIn"
	mag_in.position = MAG_SEAT
	grip.add_child(mag_in)
	_build_mag(mag_in)
	# 枪口焰
	flash.name = "Flash"
	flash.position = Vector3(0, 0.017, -0.215)
	slide.add_child(flash)
	var tex := GradientTexture2D.new()
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(0.5, 0.0)
	var grad := Gradient.new()
	grad.colors = PackedColorArray([Color(1, 0.95, 0.7, 1), Color(1, 0.55, 0.12, 0.8), Color(1, 0.3, 0.0, 0)])
	grad.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	tex.gradient = grad
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	fm.albedo_texture = tex
	fm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for k in 3:
		var q := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2(0.075, 0.075) if k == 0 else Vector2(0.03, 0.11)
		q.mesh = qm
		q.material_override = fm
		q.rotation_degrees = Vector3(0, 0, 0) if k == 0 else Vector3(90, 0, 60.0 * k)
		q.position.z = 0.0 if k == 0 else -0.04
		flash.add_child(q)
	var light := OmniLight3D.new()
	light.light_color = Color(1, 0.7, 0.35)
	light.light_energy = 3.0
	light.omni_range = 1.2
	flash.add_child(light)
	flash.visible = false


func _build_right_hand() -> void:
	# 手掌包住握把右侧，三指绕到握把前方，食指搭在扳机上，拇指压在左侧
	_blob(grip, Vector3(0.015, 0.05, 0.036), Vector3(0.022, -0.05, 0.008), glove)
	for y in [-0.033, -0.056, -0.078]:
		_chain(grip, [Vector3(0.022, y, -0.014), Vector3(0.008, y, -0.031), Vector3(-0.012, y - 0.002, -0.029), Vector3(-0.019, y - 0.003, -0.012)], 0.0088, glove)
	_chain(gun, [Vector3(0.017, -0.012, -0.012), Vector3(0.009, -0.016, -0.036), Vector3(-0.002, -0.017, -0.035)], 0.0085, glove)
	_chain(gun, [Vector3(0.004, -0.016, 0.022), Vector3(-0.016, -0.007, 0.0), Vector3(-0.0175, -0.003, -0.028)], 0.0095, glove)
	_limb(gun, Vector3(0.02, -0.006, 0.03), Vector3(0.026, -0.06, 0.044), 0.02, glove)
	_limb(gun, Vector3(0.026, -0.06, 0.044), Vector3(0.045, -0.115, 0.09), 0.024, glove)
	var arm := (Vector3(0.14, -0.36, 0.36) - Vector3(0.045, -0.115, 0.09)).normalized()
	var ring := _cyl(gun, 0.029, 0.014, Vector3(0.045, -0.115, 0.09) + arm * 0.012, cuff)
	ring.basis = Basis(arm.cross(Vector3.FORWARD).normalized(), arm, arm.cross(Vector3.FORWARD).normalized().cross(arm))
	_limb(gun, Vector3(0.045, -0.115, 0.09) + arm * 0.02, Vector3(0.14, -0.36, 0.36), 0.03, sleeve)


func _build_left_hand() -> void:
	# 左手坐标系与弹匣重合：掌心托住弹匣底，四指从左侧绕到前方，拇指扣在后方
	mag_new.name = "MagNew"
	left.add_child(mag_new)
	_build_mag(mag_new)
	_blob(left, Vector3(0.03, 0.012, 0.034), Vector3(-0.008, -0.074, 0.002), glove, Vector3(0, 0, 18))
	for i in 4:
		var h := -0.066 + i * 0.006
		_chain(left, [Vector3(-0.026, h, 0.012 - i * 0.009), Vector3(-0.018, h + 0.008, -0.022 + i * 0.0), Vector3(0.0, h + 0.012, -0.027), Vector3(0.013, h + 0.012, -0.02)], 0.0078, glove)
	_chain(left, [Vector3(-0.02, -0.07, 0.022), Vector3(-0.004, -0.058, 0.026), Vector3(0.012, -0.05, 0.021)], 0.009, glove)
	var a := Vector3(-0.03, -0.08, 0.012)
	var b := Vector3(-0.085, -0.15, 0.05)
	_limb(left, a, b, 0.024, glove)
	var arm := (Vector3(-0.3, -0.42, 0.26) - b).normalized()
	var ring := _cyl(left, 0.029, 0.014, b + arm * 0.01, cuff)
	var x := arm.cross(Vector3.FORWARD).normalized()
	ring.basis = Basis(x, arm, x.cross(arm))
	_limb(left, b + arm * 0.018, Vector3(-0.3, -0.42, 0.26), 0.03, sleeve)


# ---------- 动作 ----------

static func _ease(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


func _xf(pos: Vector3, rot: Vector3) -> Transform3D:
	return Transform3D(Basis.from_euler(rot * (PI / 180.0)), pos)


func _track(keys: Array, t: float) -> Variant:
	if t <= keys[0][0]:
		return keys[0][1]
	for i in range(1, keys.size()):
		if t <= keys[i][0]:
			var w := _ease((t - keys[i - 1][0]) / maxf(keys[i][0] - keys[i - 1][0], 1e-5))
			var a = keys[i - 1][1]
			var b = keys[i][1]
			if a is Transform3D:
				return a.interpolate_with(b, w)
			return lerp(a, b, w)
	return keys[-1][1]


func _gun_idle(t: float) -> Transform3D:
	var breath := sin(TAU * t / 2.0)
	return _xf(IDLE_POS + Vector3(0.0, 0.0016 * breath, 0.0006 * breath), IDLE_ROT + Vector3(0.5 * breath, 0.0, 0.3 * breath))


func _frame(g: Transform3D, slide_z: float, hammer_deg: float, mag_off: float, mag_vis: bool,
		hand: Transform3D, new_vis: bool, flash_on: bool) -> Dictionary:
	return {"Space/Gun": g, "Space/Gun/Slide": Transform3D(Basis(), Vector3(0, 0, slide_z)),
		"Space/Gun/Hammer": Transform3D(Basis.from_euler(Vector3(deg_to_rad(hammer_deg), 0, 0)), hammer.position),
		"Space/Gun/Grip/MagIn": Transform3D(Basis(), MAG_SEAT + Vector3(0, -mag_off, 0)),
		"Space/Gun/Grip/MagIn:visible": mag_vis, "Space/LeftHand": hand,
		"Space/LeftHand/MagNew:visible": new_vis, "Space/Gun/Slide/Flash:visible": flash_on}


func _rest() -> Transform3D:
	return _xf(REST_POS, REST_ROT)


func _idle(t: float) -> Dictionary:
	return _frame(_gun_idle(t), 0, -32, 0, true, _rest(), false, false)


func _draw(t: float) -> Dictionary:
	var g = _track([[0.0, _xf(IDLE_POS + Vector3(0.03, -0.17, 0.06), IDLE_ROT + Vector3(-55, 25, -35))],
		[0.42, _xf(IDLE_POS + Vector3(0, 0.008, 0.004), IDLE_ROT + Vector3(4, -2, 2))],
		[0.7, _gun_idle(0.0)]], t)
	var h: float = _track([[0.0, 0.0], [0.3, 0.0], [0.45, -38.0], [0.6, -32.0]], t)
	return _frame(g, 0, h, 0, true, _rest(), false, false)


func _shoot(t: float) -> Dictionary:
	var kick: float = _track([[0.0, 0.0], [0.035, 1.0], [0.3, 0.0]], t)
	var g := _gun_idle(0.0) * _xf(Vector3(0, 0.004 * kick, 0.022 * kick), Vector3(9.0 * kick, -1.5 * kick, 1.0 * kick))
	var s: float = _track([[0.0, 0.0], [0.03, 0.032], [0.085, 0.0]], t)
	var h: float = _track([[0.0, -32.0], [0.012, 0.0], [0.03, -45.0], [0.09, -32.0]], t)
	return _frame(g, s, h, 0, true, _rest(), false, t < 0.05)


# 换弹：枪身动作关键帧（时间, 位置, 欧拉角）
func _gun_reload(t: float) -> Transform3D:
	return _track([
		[0.0, _gun_idle(0.0)],
		[0.26, _xf(TILT_POS, TILT_ROT)],
		[0.36, _xf(TILT_POS + Vector3(0, 0.004, 0), TILT_ROT + Vector3(-3, 0, 0))],
		[0.62, _xf(TILT_POS + Vector3(-0.004, 0.012, 0), TILT_ROT + Vector3(-6, 2, 4))],
		[0.78, _xf(TILT_POS, TILT_ROT)],
		[1.3, _xf(TILT_POS + Vector3(0.002, -0.004, 0), TILT_ROT + Vector3(2, 0, -2))],
		[1.47, _xf(TILT_POS + Vector3(0, 0.002, 0), TILT_ROT)],
		[1.53, _xf(TILT_POS + Vector3(0.0, 0.016, 0.004), TILT_ROT + Vector3(-7, 0, 0))],
		[1.66, _xf(TILT_POS + Vector3(0, 0.004, 0), TILT_ROT + Vector3(-2, 0, 0))],
		[2.0, _gun_idle(0.0)]], t)


# 弹匣下移量：按卡榫后自落一小段，左手抽出；新弹匣从 0.13 m 推到位
func _mag_offset(t: float) -> float:
	if t < 0.8:
		return _track([[0.0, 0.0], [0.28, 0.0], [0.34, 0.022], [0.4, 0.022], [0.62, 0.135]], t)
	return _track([[1.3, 0.135], [1.46, 0.026], [1.52, 0.0]], t)


func _attached(t: float) -> Transform3D:
	return _gun_reload(t) * grip.transform * Transform3D(Basis(), MAG_SEAT + Vector3(0, -_mag_offset(t), 0))


func _reload(t: float) -> Dictionary:
	var toss := _xf(Vector3(-0.3, -0.34, -0.16), Vector3(-20, 30, 75))
	var fetch := _xf(Vector3(-0.12, -0.36, -0.2), Vector3(-10, -15, 10))
	var free = _track([
		[0.0, _rest()], [0.12, _rest()],
		[0.62, _attached(0.62)], [0.9, toss], [1.0, fetch],
		[1.24, _attached(1.3) * _xf(Vector3(-0.012, -0.03, 0.004), Vector3(0, 0, 6))],
		[1.55, _attached(1.55)], [1.66, _attached(1.55) * _xf(Vector3(-0.03, -0.045, 0.01), Vector3(0, 0, 12))],
		[1.95, _rest()], [2.0, _rest()]], t)
	var w: float = _track([[0.1, 0.0], [0.34, 1.0], [0.62, 1.0], [0.7, 0.0], [1.22, 0.0], [1.3, 1.0], [1.55, 1.0], [1.62, 0.0]], t)
	var hand: Transform3D = free.interpolate_with(_attached(t), w)
	var in_vis := t < 0.62 or t >= 1.3
	var new_vis := (t >= 0.62 and t < 0.86) or (t >= 0.98 and t < 1.3)
	return _frame(_gun_reload(t), 0, -32, _mag_offset(t), in_vis, hand, new_vis, false)


func _bake(length: float, loop: bool, sampler: Callable) -> Animation:
	var a := Animation.new()
	a.length = length
	a.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
	var tracks := {}
	var n := int(round(length * FPS))
	for i in n + 1:
		var t := minf(i / FPS, length)
		var frame: Dictionary = sampler.call(t)
		for path: String in frame:
			var v = frame[path]
			if v is Transform3D:
				if not tracks.has(path):
					var p := a.add_track(Animation.TYPE_POSITION_3D)
					a.track_set_path(p, NodePath(path))
					var r := a.add_track(Animation.TYPE_ROTATION_3D)
					a.track_set_path(r, NodePath(path))
					tracks[path] = [p, r]
				a.position_track_insert_key(tracks[path][0], t, v.origin)
				a.rotation_track_insert_key(tracks[path][1], t, v.basis.get_rotation_quaternion())
			else:
				if not tracks.has(path):
					var k := a.add_track(Animation.TYPE_VALUE)
					a.track_set_path(k, NodePath(path))
					a.value_track_set_update_mode(k, Animation.UPDATE_DISCRETE)
					tracks[path] = k
				a.track_insert_key(tracks[path], t, v)
	return a
