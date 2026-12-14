extends Control

const SHEET := preload("res://assets/hud/640hud7.png")
const RADAR := preload("res://assets/hud/radar640.png")
const DIGIT_X := [0, 23, 47, 70, 95, 119, 144, 169, 192, 216]
const GOLD := Color(1.0, 0.72, 0.22, 0.9)
var map_texture: Texture2D
var map_destination_direction := Vector2.ZERO
var map_contacts: Array[Vector2]=[]
var radar := Control.new()
var map_font: Font
const COMPASS_ORDER := ["N","E","S","W"]
const COMPASS := {"N":"北","E":"东","S":"南","W":"西"}

var ammo := 30
var reserve := 90
var has_rifle := true
var buy_zone := false
var round_started := Time.get_ticks_msec()
var round_seconds := 300


var health := 100
var armor := 0
var cash := 800
var damage_time := 0.0
var damage_direction := Vector2.UP
var winter_map := false
var map_player := Vector3.ZERO
var map_yaw := 0.0
var map_destination := Vector3.INF
var zone_offset := Vector2.ZERO
var zone_radius := 0.0

func show_damage(relative: Vector3, amount: int) -> void:
	var direction := Vector2(relative.x, relative.z)
	damage_direction = direction.normalized() if direction.length_squared() > 0.001 else Vector2.UP
	damage_time = maxf(damage_time, clampf(0.22 + float(amount) / 140.0, 0.25, 0.62))
	queue_redraw()

func tick_damage(delta: float) -> void:
	if damage_time > 0:
		damage_time = maxf(0.0, damage_time - delta)
		queue_redraw()


func _ready() -> void:
	var additive := CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = additive
	# 雷达单独用普通混合，才能保持纯色底板，不被加色混合冲淡。
	radar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	radar.draw.connect(_draw_radar)
	add_child(radar)
	radar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if ResourceLoader.exists("res://assets/ui/InterfaceFont.tres"):
		map_font = load("res://assets/ui/InterfaceFont.tres")


func set_weapon_state(rounds: int, spare: int, rifle: bool, inside_zone: bool, remaining := -1, life := 100, protection := 0, funds := 800) -> void:
	var seconds := maxi(0, 300 - floori((Time.get_ticks_msec() - round_started) / 1000.0))
	if remaining >= 0:
		seconds = remaining
	if [health, armor, cash] != [life, protection, funds]:
		health = life
		armor = protection
		cash = funds
		queue_redraw()
	if ammo != rounds or reserve != spare or has_rifle != rifle or buy_zone != inside_zone or round_seconds != seconds:
		buy_zone = inside_zone
		round_seconds = seconds
		ammo = rounds
		reserve = spare
		has_rifle = rifle
		queue_redraw()


var contacts: Array[Dictionary] = []

func add_contact(relative: Vector3, objective: bool) -> void:
	var offset := Vector2(relative.x,relative.z).limit_length(42)
	contacts.append({"pos":Vector2(RADAR.get_size())*0.5+offset, "height":relative.y,"objective":objective})

func _draw_radar() -> void:
	if winter_map:
		var rect := Rect2(12,12,528,352)
		var center := rect.get_center()
		radar.draw_rect(rect,Color("#203a2c"))
		if map_texture:
			radar.draw_texture_rect(map_texture,rect,false)
		radar.draw_rect(rect,Color.BLACK,false,2.0)
		# 雷达纵向 352 像素对应 176 米，即每米 2 像素。
		if zone_radius > 0.0:
			var ring := PackedVector2Array()
			for i in 193:
				ring.append(center+2.0*(zone_offset+Vector2.from_angle(TAU*i/192.0)*zone_radius))
			for arc in Geometry2D.intersect_polyline_with_polygon(ring,PackedVector2Array([rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)])):
				if arc.size()>1: radar.draw_polyline(arc,Color("#ff674d"),3,true)
		var font: Font = map_font if map_font != null else ThemeDB.fallback_font
		for side in COMPASS_ORDER:
			var dir := Vector2.UP.rotated(PI*.5*COMPASS_ORDER.find(side))
			var pos := center+dir*(rect.size*.5-Vector2(20,20))
			radar.draw_string(font,pos+Vector2(-10,8),COMPASS[side],HORIZONTAL_ALIGNMENT_LEFT,-1,21,Color.WHITE)
		var facing := Vector2(-sin(map_yaw),-cos(map_yaw))
		radar.draw_colored_polygon(PackedVector2Array([center+facing*18,center+facing.rotated(2.45)*14,center+facing.rotated(-2.45)*14]),Color.WHITE)
		for contact: Vector2 in map_contacts:
			if rect.grow(-5).has_point(center+contact):
				radar.draw_circle(center+contact,5,Color("#ff4940"))
			else:
				var dir := contact.normalized()
				var tip := center+dir*minf(258/maxf(absf(dir.x),.001),170/maxf(absf(dir.y),.001))
				radar.draw_colored_polygon(PackedVector2Array([tip,tip+dir.rotated(2.68)*25,tip+dir.rotated(-2.68)*25]),Color("#ff4940"))
		if map_destination_direction.length_squared()>.1:
			var direction:=map_destination_direction.normalized()
			var edge:=center+direction*minf(230/maxf(absf(direction.x),.001),142/maxf(absf(direction.y),.001))
			radar.draw_colored_polygon(PackedVector2Array([edge+direction*16,edge+direction.rotated(2.45)*12,edge+direction.rotated(-2.45)*12]),Color.WHITE)
		if map_destination.is_finite():
			var offset := Vector2(map_destination.x-map_player.x,map_destination.z-map_player.z)
			if offset.length()>1:
				var direction := offset.normalized()
				var edge := center+direction*minf(232/maxf(absf(direction.x),.001),144/maxf(absf(direction.y),.001))
				radar.draw_colored_polygon(PackedVector2Array([edge+direction*16,edge+direction.rotated(2.45)*12,edge+direction.rotated(-2.45)*12]),Color.WHITE)
		return
	radar.draw_texture(RADAR, Vector2.ZERO, Color(1, 1, 1, 0.28))
	for contact in contacts:
		var pos: Vector2 = contact.pos
		var color := Color.ORANGE if contact.objective else Color.SKY_BLUE
		radar.draw_circle(pos,2.5,color)
		if absf(contact.height)>2.5:
			var sign_y := -signf(contact.height)
			radar.draw_line(pos+Vector2(-3,0),pos+Vector2(0,sign_y*5),color,1.5)
			radar.draw_line(pos+Vector2(3,0),pos+Vector2(0,sign_y*5),color,1.5)

func _draw() -> void:
	radar.queue_redraw()
	if damage_time > 0:
		var center := size * 0.5
		var radius := minf(size.x, size.y) * 0.19
		var angle := damage_direction.angle()
		var alpha := minf(0.85, damage_time * 2.4)
		draw_arc(center, radius, angle - 0.36, angle + 0.36, 24, Color(0.94, 0.05, 0.025, alpha), 5, true)
		draw_arc(center, radius + 6, angle - 0.42, angle + 0.42, 24, Color(0.65, 0.02, 0.01, alpha * 0.34), 3, true)
	var baseline := size.y - 34
	draw_texture_rect_region(SHEET, Rect2(10, baseline, 24, 24), Rect2(48, 25, 24, 24), GOLD)
	_number(health, Vector2(41, baseline))
	var armor_x := roundf(size.x * 0.20)
	draw_texture_rect_region(SHEET, Rect2(armor_x, baseline, 24, 24), Rect2(24, 25, 24, 24), GOLD)
	_number(armor, Vector2(armor_x + 42, baseline))
	var clock_x := roundf(size.x * 0.45)
	draw_texture_rect_region(SHEET, Rect2(clock_x, baseline, 24, 24), Rect2(144, 72, 24, 24), GOLD)
	_number(floori(round_seconds / 60.0), Vector2(clock_x + 40, baseline))
	for offset in [7, 17]:
		draw_rect(Rect2(clock_x + 61, baseline + offset, 3, 3), GOLD)
	_number(round_seconds % 60, Vector2(clock_x + 70, baseline), 2)
	draw_texture_rect_region(SHEET, Rect2(size.x-132, baseline-39, 18, 25), Rect2(192, 25, 18, 25), GOLD)
	_number(cash, Vector2(size.x-80, baseline-39))
	if buy_zone:
		draw_texture_rect_region(SHEET, Rect2(12, size.y/2-37, 32, 32), Rect2(96, 148, 32, 32), Color.LIME_GREEN)
	if has_rifle:
		_number(ammo, Vector2(size.x - 170, baseline))
		draw_rect(Rect2(size.x - 112, baseline, 2, 24), GOLD)
		_number(reserve, Vector2(size.x - 99, baseline))
		draw_texture_rect_region(SHEET, Rect2(size.x - 34, baseline, 24, 24), Rect2(0, 96, 24, 24), GOLD)


func _number(value: int, origin: Vector2, digits := 1) -> void:
	for digit in str(value).pad_zeros(digits):
		var region := Rect2(DIGIT_X[digit.to_int()], 0, 20, 25)
		draw_texture_rect_region(SHEET, Rect2(origin, region.size), region, GOLD)
		origin.x += 20
