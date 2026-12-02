extends StaticBody3D

var definition: Dictionary
var bounds: AABB
var start_position: Vector3
var travel := Vector3.ZERO
var turn := 0.0
var fraction := 0.0
var hold := 0.0
var health := 0.0

func configure(entity: Dictionary) -> void:
	definition = entity
	var lo: Array = entity.bounds_min
	var hi: Array = entity.bounds_max
	bounds = AABB(Vector3(lo[0],lo[1],lo[2]),Vector3(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2]))
	var coords := String(entity.get("origin","0 0 0")).split_floats(" ")
	start_position = Vector3(coords[0],coords[2],-coords[1])*0.0254
	position = start_position
	bounds.position += start_position
	var angles := String(entity.get("angles","0 0 0")).split_floats(" ")
	var yaw := float(entity.get("angle",angles[1]))
	var direction := Vector3(cos(deg_to_rad(yaw)),0,-sin(deg_to_rad(yaw)))
	if yaw == -1: direction = Vector3.UP
	if yaw == -2: direction = Vector3.DOWN
	travel = direction * maxf(0.0,direction.abs().dot(bounds.size)-float(entity.get("lip",0))*0.0254)
	turn = deg_to_rad(float(entity.get("distance",90)))
	reset_brush()

func reset_brush() -> void:
	position = start_position
	rotation = Vector3.ZERO
	fraction = 0
	hold = 0
	health = float(definition.get("health",1))
	collision_layer = 1
	show()

func damage(amount: float) -> void:
	if definition.classname == "func_breakable" and is_visible_in_tree():
		health -= amount
		if health <= 0:
			hide()
			collision_layer = 0

func tick_door(delta: float, fighters: Dictionary) -> void:
	if not definition.classname in ["func_door","func_door_rotating"]: return
	for body in fighters:
		if fighters[body].hp > 0 and bounds.grow(1.05).has_point(body.position+Vector3.UP):
			hold = maxf(0.25,float(definition.get("wait",3)))
			break
	var speed := float(definition.get("speed",100))
	var rate := speed / maxf(1.0,absf(rad_to_deg(turn))) if definition.classname == "func_door_rotating" else speed*0.0254/maxf(0.01,travel.length())
	fraction = move_toward(fraction,1.0 if hold>0 else 0.0,rate*delta)
	hold = maxf(0,hold-delta)
	if definition.classname == "func_door_rotating": rotation.y = turn*fraction
	else: position = start_position+travel*fraction
