extends Control

const SHEET := preload("res://assets/hud/640hud7.png")
const RADAR := preload("res://assets/hud/radar640.png")
const DIGIT_X := [0, 23, 47, 70, 95, 119, 144, 169, 192, 216]
const GOLD := Color(1.0, 0.72, 0.22, 0.9)
var map_texture: Texture2D
var map_destination_direction := Vector2.ZERO
var map_contacts: Array[Vector2]=[]
var frost:=ColorRect.new()
var radar := Control.new()
var radio_layer:=Control.new()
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
var exit_offsets: Array[Vector2]=[]
var exit_color:=Color.WHITE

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
	frost.material=ShaderMaterial.new()
	frost.material.shader=preload("res://scripts/survival_frost.gdshader")
	frost.mouse_filter=Control.MOUSE_FILTER_IGNORE
	frost.hide()
	add_child(frost)
	frost.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(radar)
	radar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	radio_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(radio_layer)
	radio_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	radio_layer.draw.connect(messages)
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
		for p in supply_offsets:
			var dot:=center+(p-Vector2(map_player.x,map_player.z))*2
			if rect.grow(-4).has_point(dot): radar.draw_circle(dot,3,Color.WHITE)
		for ally in squad:
			var offset: Vector2=ally.offset
			var extent:=rect.size*.5-Vector2.ONE*16
			var ratio:=maxf(absf(offset.x)/extent.x,absf(offset.y)/extent.y)
			var point:=center+offset/maxf(1.0,ratio)
			# Keep markers clear of the centered match status on narrower screens.
			if point.x>size.x*.5-175 and point.y<132:
				point.x=size.x*.5-175
			badge(radar,point,ally.icon,13,ally.down)
		for offset in exit_offsets:
			if rect.grow(-10).has_point(center+offset):
				radar.draw_arc(center+offset,9,0,TAU,32,exit_color,2,true)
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
	radio_layer.queue_redraw()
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

var supply_offsets: Array[Vector2]=[]
var squad:=[]
var chat: Array[String]=[]
var channel:=""
var countdown:=0
var portraits:={}

# Poster face centers and crop widths measured with the long edge at 120 px.
const FACES:={
	"terror":Vector3i(27, 19, 34),
	"leet":Vector3i(49, 22, 40),
	"jpngirl01":Vector3i(71, 18, 33),
	"jpngirl02":Vector3i(60, 24, 41),
	"pirategirl":Vector3i(54, 30, 45),
	"arctic":Vector3i(51, 20, 37),
	"guerilla":Vector3i(78, 26, 31),
	"militia":Vector3i(49, 19, 35),
	"ara":Vector3i(18, 23, 33),
	"jennifer":Vector3i(48, 54, 75),
	"nlc":Vector3i(45, 18, 33),
	"rbc":Vector3i(86, 22, 39),
	"ritsuka":Vector3i(47, 54, 75),
	"ritsuka2":Vector3i(60, 21, 29),
	"lucy":Vector3i(83, 28, 38),
	"yuri":Vector3i(81, 29, 40),
	"black_anna":Vector3i(60, 20, 34),
	"yuri2":Vector3i(37, 31, 38),
	"yuri3":Vector3i(60, 18, 31),
	"yuri4":Vector3i(67, 24, 38),
	"yuri5":Vector3i(60, 22, 34),
	"yuri6":Vector3i(52, 20, 33),
	"fox":Vector3i(45, 20, 37),
	"lie":Vector3i(49, 53, 75),
	"sonya":Vector3i(77, 26, 40),
	"kiska":Vector3i(63, 21, 35),
	"ada":Vector3i(98, 16, 31),
	"vc":Vector3i(29, 15, 28),
	"davidblack":Vector3i(83, 20, 36),
	"idolgirl":Vector3i(86, 27, 35),
	"pirategirl2":Vector3i(42, 20, 37),
	"urban":Vector3i(78, 21, 38),
	"chirgirl":Vector3i(60, 24, 37),
	"gsg9":Vector3i(48, 54, 80),
	"white_girl":Vector3i(58, 23, 37),
	"policegirl":Vector3i(59, 21, 37),
	"lciay":Vector3i(78, 28, 40),
	"sas":Vector3i(78, 20, 38),
	"gign":Vector3i(49, 55, 80),
	"spetsnaz":Vector3i(42, 20, 39),
	"707":Vector3i(85, 24, 41),
	"choijiyoon":Vector3i(49, 52, 77),
	"criss":Vector3i(49, 53, 73),
	"magui":Vector3i(39, 21, 41),
	"natasha":Vector3i(47, 55, 77),
	"sat":Vector3i(58, 20, 37),
	"sozo":Vector3i(29, 20, 35),
	"gerrard":Vector3i(79, 28, 38),
	"chngirl01":Vector3i(48, 55, 77),
	"nina":Vector3i(41, 51, 72),
	"yangning":Vector3i(49, 52, 72),
	"runan":Vector3i(48, 53, 76),
	"qianyu":Vector3i(48, 52, 75),
	"pc":Vector3i(48, 55, 78),
	"white":Vector3i(49, 54, 80),
	"blue":Vector3i(48, 58, 74),
	"double":Vector3i(47, 53, 78),
}
func portrait(role: Dictionary) -> Texture2D:
	if portraits.has(role.id): return portraits[role.id]
	var path: String=role.preview
	if role.id in ["betty","olga","ailsa","bloodelf","chri"]:
		path="res://assets/survival/portraits/head_"+role.id+".res"
	if path.is_empty() or not ResourceLoader.exists(path): return null
	var tex:=load(path) as Texture2D
	if not tex: return null
	var image:=tex.get_image()
	if image.is_compressed(): image.decompress()
	var region: Vector3i=FACES.get(role.id,Vector3i(60,52,102))
	var scale_px:=maxi(image.get_width(),image.get_height())/120.0
	var side:=mini(roundi(region.z*scale_px),mini(image.get_width(),image.get_height()))
	var offset_x:=clampi(roundi(region.x*scale_px)-side/2,0,image.get_width()-side)
	var offset_y:=clampi(roundi(region.y*scale_px)-side/2,0,image.get_height()-side)
	var cut:=image.get_region(Rect2i(offset_x,offset_y,side,side))
	cut.resize(72,72,Image.INTERPOLATE_LANCZOS)
	cut.convert(Image.FORMAT_RGBA8)
	for y in 72:
		for x in 72:
			if Vector2(x-35.5,y-35.5).length()>35.5: cut.set_pixel(x,y,Color.TRANSPARENT)
	portraits[role.id]=ImageTexture.create_from_image(cut)
	return portraits[role.id]

func badge(panel: Control,pos: Vector2,icon: Texture2D,r: float,down: bool) -> void:
	panel.draw_circle(pos,r+2,Color.SALMON if down else Color("#69f0d4"),true,-1,true)
	panel.draw_circle(pos,r,Color("#112434"))
	if icon: panel.draw_texture_rect(icon,Rect2(pos-Vector2.ONE*r,Vector2.ONE*r*2),false)

func messages() -> void:
	if not winter_map: return
	var font: Font=map_font if map_font else ThemeDB.fallback_font
	var y:=size.y-108
	var step:=minf(44,(size.x*.68)/maxi(1,squad.size()))
	for i in squad.size():
		badge(radio_layer,Vector2(31+step*i,size.y-67),squad[i].icon,minf(18,step*.42),squad[i].down)
	for i in chat.size():
		var msg:=chat[chat.size()-1-i]
		var pos:=Vector2(16,y-26*i)
		var w:=minf(size.x-32,font.get_string_size(msg,HORIZONTAL_ALIGNMENT_LEFT,-1,18).x+15)
		radio_layer.draw_rect(Rect2(pos-Vector2(5,19),Vector2(w,25)),Color(0.02,.05,.09,.70))
		radio_layer.draw_string(font,pos,msg,HORIZONTAL_ALIGNMENT_LEFT,w-8,18,Color("#ffdda0") if msg.begins_with("系统提示") else Color("#bcfff0"))
	if channel!="":
		var at:=Vector2(16,y-26*chat.size())
		radio_layer.draw_string_outline(font,at,channel,HORIZONTAL_ALIGNMENT_LEFT,-1,18,5,Color.BLACK)
		radio_layer.draw_string(font,at,channel,HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color.GOLD)
	if countdown>0:
		var at:=size*.5+Vector2(-155,-49)
		for text in [str(countdown),"撤离中 · 离开区域取消"]:
			var px:=58 if text.length()<3 else 20
			radio_layer.draw_string_outline(font,at,text,HORIZONTAL_ALIGNMENT_CENTER,310,px,8,Color.BLACK)
			radio_layer.draw_string(font,at,text,HORIZONTAL_ALIGNMENT_CENTER,310,px,Color("#92ffd4"))
			at.y+=32
