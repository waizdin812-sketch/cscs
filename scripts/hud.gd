extends Control

const SHEET := preload("res://assets/hud/640hud7.png")
const RADAR := preload("res://assets/hud/radar640.png")
const DIGIT_X := [0, 23, 47, 70, 95, 119, 144, 169, 192, 216]
const GOLD := Color(1.0, 0.72, 0.22, 0.9)
var map_texture: Texture2D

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

func _draw() -> void:
	if winter_map:
		var rect := Rect2(12,12,528,352)
		var center := rect.get_center()
		draw_texture_rect(map_texture,rect,false)
		draw_rect(rect,Color.BLACK,false,2.0)
		for side in ["N","E","S","W"]:
			var dir := Vector2.UP.rotated(PI*.5*["N","E","S","W"].find(side))
			var pos := center+dir*(rect.size*.5-Vector2(20,20))
			draw_circle(pos,16,Color.WHITE)
			draw_string(ThemeDB.fallback_font,pos+Vector2(-8,8),side,HORIZONTAL_ALIGNMENT_LEFT,-1,21,Color.BLACK)
		draw_circle(center,16,Color.WHITE)
		var facing := Vector2(-sin(map_yaw),-cos(map_yaw))
		draw_colored_polygon(PackedVector2Array([center+facing*11,center+facing.rotated(2.45)*9,center+facing.rotated(-2.45)*9]),Color.BLACK)
		if map_destination.is_finite():
			var offset := Vector2(map_destination.x-map_player.x,map_destination.z-map_player.z)
			if offset.length()>1:
				var direction := offset.normalized()
				var edge := center+direction*minf(232/maxf(absf(direction.x),.001),144/maxf(absf(direction.y),.001))
				draw_circle(edge,15,Color.WHITE)
				draw_colored_polygon(PackedVector2Array([edge+direction*12,edge+direction.rotated(2.45)*8,edge+direction.rotated(-2.45)*8]),Color.BLACK)
	if damage_time > 0:
		var center := size * 0.5
		var radius := minf(size.x, size.y) * 0.19
		var angle := damage_direction.angle()
		var alpha := minf(0.85, damage_time * 2.4)
		draw_arc(center, radius, angle - 0.36, angle + 0.36, 24, Color(0.94, 0.05, 0.025, alpha), 5, true)
		draw_arc(center, radius + 6, angle - 0.42, angle + 0.42, 24, Color(0.65, 0.02, 0.01, alpha * 0.34), 3, true)
	if not winter_map: draw_texture(RADAR, Vector2.ZERO, Color(1, 1, 1, 0.28))
	for contact in contacts:
		var pos: Vector2 = contact.pos
		var color := Color.ORANGE if contact.objective else Color.SKY_BLUE
		draw_circle(pos,2.5,color)
		if absf(contact.height)>2.5:
			var sign_y := -signf(contact.height)
			draw_line(pos+Vector2(-3,0),pos+Vector2(0,sign_y*5),color,1.5)
			draw_line(pos+Vector2(3,0),pos+Vector2(0,sign_y*5),color,1.5)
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
