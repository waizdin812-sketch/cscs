extends Node3D

const Traffic := preload("res://scripts/foundry/traffic.gd")
const HOUSE_PLOTS := [
	Vector2(158,53), Vector2(178,59), Vector2(158,111), Vector2(178,113),
	Vector2(158,165), Vector2(178,171), Vector2(102,111), Vector2(122,113),
]
const ROAD_X := 196.0
const ROAD_Z := [-110.0, -64.0, -53.0, 79.0, 96.0, 140.0]
const ROAD_Y := [.03, 6.56, 6.74, 6.74, 6.46, .03]
var traffic: Traffic
var cottages: Node3D
var roads: Node3D
var _arch


func build(architecture: Node3D, district: Node3D) -> void:
	_arch = architecture
	cottages = Node3D.new()
	cottages.name = "TileRoofNeighborhood"
	add_child(cottages)
	for piece in district.get_children():
		if not String(piece.name).begins_with("Factory"): continue
		var plot := Vector2(piece.position.x, piece.position.z)
		var index := HOUSE_PLOTS.find(plot)
		if index < 0: continue
		# The original footprint still supplies the indoor exclusion for these exterior houses.
		var body: StaticBody3D = district.get_parent().get_node("MapCollision")
		var collision: CollisionShape3D = _arch._matching_collision(body, plot)
		var width: float = collision.shape.size.x
		var depth: float = collision.shape.size.z
		_cottage(piece.position, width, depth, index, district)
		piece.free()
	roads = Node3D.new()
	roads.name = "RoadsAndOverpass"
	add_child(roads)
	_build_bridge(district)
	traffic = Traffic.new()
	traffic.name = "CityTraffic"
	add_child(traffic)
	_create_routes()


func bridge_height(z: float) -> float:
	for section in ROAD_Z.size()-1:
		if z < ROAD_Z[section+1]:
			return lerpf(ROAD_Y[section],ROAD_Y[section+1],inverse_lerp(ROAD_Z[section],ROAD_Z[section+1],maxf(z,ROAD_Z[0])))
	return ROAD_Y[-1]


func _cottage(origin: Vector3, width: float, depth: float, index: int, district: Node3D) -> void:
	var house := Node3D.new()
	house.name = "TileHouse_%02d" % (index+1)
	house.position = origin
	cottages.add_child(house)
	var wall: Material = _arch._painted("fired_brick" if index % 3 != 1 else "lime_render",
		[Color("#d4b9a7"),Color("#e1dccb"),Color("#936c5f"),Color("#c3a192")][index % 4])
	var tile: Material = _arch._painted("clay_tile", [Color("#e3ac91"),Color("#8c9aab"),Color("#c17f67")][index % 3])
	var stone: Material = _arch._painted("lime_render", Color("#b5b2a4"))
	var oak: Material = _arch._painted("oak_door", Color("#b4abb2"))
	var glass: Material = _arch._surface("", Color("#35464b"))
	var path: Material = _arch._surface("cobblestone_04", Color("#c0ada0"))
	var height := 3.4 + .77*(index%3)
	var ridge := 1.50 + .44*(index%3)
	var roof_run := depth*.5+.54
	var angle := atan2(ridge,roof_run)
	var roof_edge := depth*.5
	var pitch := Vector2(roof_run,ridge).length()
	_arch._begin(house)
	_arch._box(wall,Vector3(0,height*.5,0),Vector3(width,height,depth))
	_arch._box(stone,Vector3(0,.24,0),Vector3(width+.12,.48,depth+.11))
	for side: int in [-1,1]:
		_arch._box(tile,Vector3(0,height+ridge*.5,side*roof_run*.5),Vector3(width+.84,.17,pitch+.13),
			true,2.3,side*angle,true)
		_arch._box(stone,Vector3(0,height-.07,side*(roof_edge+.27)),Vector3(width+.66,.14,.19))
		# Fill the triangular gable in the same masonry as the walls.
		for row in 8:
			var t := float(row+1)/8
			var span := maxf(.15,depth*(1.0-t))
			_arch._box(wall,Vector3(side*(width*.5-.10),height+ridge*(t-.0625),0),Vector3(.25,ridge*.126,span))
	_arch._box(tile,Vector3(0,height+ridge+.049,0),Vector3(width+.87,.17,.28),false,1.8,0.0,true)
	_arch._box(wall,Vector3(width*.22,height+ridge*.55,-depth*.16),Vector3(.70,1.76,.67),true)
	_arch._box(stone,Vector3(width*.22,height+ridge*.55+.87,-depth*.16),Vector3(.84,.13,.83))
	_arch._box(path,Vector3(0,.225,roof_edge+.96),Vector3(2.42,.45,2.2),true,1.5,0.0,true)
	_arch._box(oak,Vector3(0,1.38,roof_edge+.055),Vector3(1.03,2.27,.14),false,.92)
	_arch._box(stone,Vector3(0,2.62,roof_edge+.10),Vector3(1.23,.19,.22))
	_arch._box(tile,Vector3(0,2.70,roof_edge+.64),Vector3(2.38,.14,1.56),false,1.65,.11,true)
	for side: int in [-1,1]:
		_arch._box(oak,Vector3(side*1.02,1.46,roof_edge+1.17),Vector3(.13,2.53,.13))
		for front: int in [-1,1]:
			var x := side*width*.29
			var z := front*(roof_edge+.083)
			for y: float in ([1.80,3.62] if height>4.3 else [1.80]):
				_arch._box(glass,Vector3(x,y,z),Vector3(1.37,1.45,.12))
				_arch._box(stone,Vector3(x,y-.73,z+front*.13),Vector3(1.61,.115,.32))
				for border: int in [-1,1]:
					_arch._box(oak,Vector3(x+border*.67,y,z+front*.071),Vector3(.09,1.45,.09))
					_arch._box(oak,Vector3(x,y+border*.69,z+front*.071),Vector3(1.36,.097,.09))
				_arch._box(stone,Vector3(x,y,z+front*.075),Vector3(1.31,.048,.065))
				_arch._box(stone,Vector3(x,y,z+front*.072),Vector3(.061,1.38,.065))
		var planter := origin+Vector3(side*(width*.5-1),0,roof_edge+.88)
		_arch._reuse_prop(district,cottages,"shrub_02",planter+Vector3.UP*.3,.66)
		_arch._box(wall,planter-origin+Vector3.UP*.17,Vector3(2.22,.34,.85))
	for side: int in [-1,1]:
		var edge := side*(width*.5-.36)
		_arch._box(stone,Vector3(edge,.48,roof_edge+2.4),Vector3(.28,.96,3.8),true,1.9)
		_arch._box(tile,Vector3(edge,.99,roof_edge+2.4),Vector3(.42,.14,3.86),false,1.1,0.0,true)
		if index % 2 == 0:
			_arch._reuse_prop(district,cottages,"shrub_02",origin+Vector3(edge-side*.7,0,roof_edge+2.85),.82)
	# Add irregular planted beds along the facade, leaving the doorway and walk open.
	var soil: Material = _arch._surface("forest_floor", Color("#8f826c"))
	for side: int in [-1,1]:
		_arch._box(soil, Vector3(side*width*.31,.013,roof_edge+.46),
			Vector3(width*.31,.034,.72),false,1.8,0.0,true)
		for plant in 3:
			var offset := (float(plant)-1.0)*width*.095
			_arch._reuse_prop(district,cottages,"shrub_02",
				origin+Vector3(side*width*.32+offset,-.10,roof_edge+.49),
				.35+float((index+plant*3)%5)*.075)
	_arch._finish(house)
	_arch.ground_detail.frontage(origin, width*.5, depth*.5)
	_arch.ground_detail.pavement(origin + Vector3(0, .012, roof_edge+3.7), 11)


func _build_bridge(district: Node3D) -> void:
	_arch._begin(roads)
	var asphalt: Material = _arch._surface("asphalt_04", Color("#6a7174"))
	var concrete: Material = _arch._surface("concrete_pavement_03", Color("#c1c6c2"))
	var gray: Material = _arch._surface("painted_steel", Color("#637074"))
	var white: Material = _arch._surface("", Color("#e3e1cc"))
	var amber: Material = _arch._surface("", Color("#c6a65a"))
	for section in ROAD_Z.size()-1:
		var a := Vector3(ROAD_X,ROAD_Y[section],ROAD_Z[section])
		var b := Vector3(ROAD_X,ROAD_Y[section+1],ROAD_Z[section+1])
		_deck(a,b,11.2,asphalt,concrete,gray,white,amber)
	for z: float in [-61,-38,-11,11,43,64,101]:
		var y := bridge_height(z)
		for side: float in [-3.83,3.83]:
			_arch._box(concrete,Vector3(ROAD_X+side,(y-.65)*.5,z),Vector3(1.12,y-.65,1.26),true,2.1)
		_arch._box(concrete,Vector3(ROAD_X,y-1.0,z),Vector3(10.5,.64,1.34),true,2.1)
	# The east-west collector at z=84 passes beneath the bridge.
	# Both ends of the bridge join ground roads on long approaches.
	for z: float in [-107,-80,-52,-24,4,39,66,93,124,141]:
		var y := bridge_height(z)
		for side: int in [-1,1]:
			_arch._box(gray,Vector3(ROAD_X+side*5.22,y+1.5,z),Vector3(.11,3,.11))
			_arch._box(gray,Vector3(ROAD_X+side*4.90,y+3.0,z),Vector3(.73,.07,.09))
			_arch._box(white,Vector3(ROAD_X+side*4.60,y+2.96,z),Vector3(.26,.09,.35))
	_sign(roads,Vector3(188,7.5,58),Vector3(0,.5,0),"东区高架   ↑")
	_sign(roads,Vector3(185,.14,77),Vector3.ZERO,"砖瓦住宅区   ←")
	var verge: Material = _arch._surface("leafy_grass", Color("#a1aa87"))
	_arch._box(verge, Vector3(244,-.79,16), Vector3(68,1.55,430),false,4.9,0.0,true)
	for index in 24:
		var z := -182.0+index*16.3
		var x := 222.0+(index*17)%22
		_arch._reuse_prop(district, roads, "jacaranda_tree", Vector3(x,-.02,z),.58+float(index%5)*.09)
	var seam: Material = _arch._surface("", Color("#363739"))
	var patch: Material = _arch._surface("asphalt_04", Color("#56595b"))
	for station in range(-95,133,14):
		var z := float(station)
		var slope := -atan2(bridge_height(z+.2)-bridge_height(z-.2),.4)
		if station % 3 == 0:
			_arch._box(seam,Vector3(ROAD_X,bridge_height(z)+.014,z),Vector3(10.0,.014,.065),false,3.0,slope)
		var lane := float(posmod(station*11,59)-29)*.14
		_arch._box(patch,Vector3(ROAD_X+lane,bridge_height(z)+.012,z),Vector3(.55+absf(lane)*.15,.012,1.1+absf(lane)),false,2.7,slope)
	for index in 37:
		var z := -172.0+index*10.4
		var x := 212.0+float((index*37)%31)*.27
		_arch._reuse_prop(district,roads,"shrub_02",Vector3(x,-.16,z),.70+float(index%4)*.19)
	for i in 85:
		var z := -160.0 + i*4.0
		_arch.ground_detail.verge(Vector3(210.5 + float((i*17)%19)*.12, -.006, z))
	for z: float in [-38, -11, 11, 43, 64]:
		for side: float in [-1, 1]:
			_arch.ground_detail.verge(Vector3(ROAD_X+side*4.50, .015, z+.70))
	for position: Vector3 in [Vector3(149,0,82),Vector3(189,0,82),Vector3(189,0,87),Vector3(148,0,87)]:
		_crossing_light(position, gray, amber)
	_arch._finish(roads)


func _crossing_light(base: Vector3, steel: Material, stripe: Material) -> void:
	_arch._box(steel, base+Vector3(0,1.67,0), Vector3(.11,3.3,.11))
	_arch._box(stripe, base+Vector3(0,1.32,0), Vector3(.13,.22,.13))
	_arch._box(steel, base+Vector3(0,3.17,0), Vector3(.24,.55,.23))
	for side: int in [-1,1]:
		for index in 3:
			var color: Color = [Color("#8e2e25"),Color("#ae8745"),Color("#549077")][index]
			var lens: Material = _arch._surface("",color)
			_arch._box(lens,base+Vector3(0,3.33-index*.155,side*.124),Vector3(.13,.108,.028))


func _deck(a: Vector3,b: Vector3,width: float,asphalt: Material,concrete: Material,
		steel: Material,white: Material,amber: Material) -> void:
	var connection := b-a
	var slope := -atan2(connection.y,connection.z)
	var length := connection.length()
	var center := (a+b)*.5
	_arch._box(concrete,center-Vector3.UP*.41,Vector3(width+.42,.65,length+.045),false,3.0,slope)
	_arch._box(asphalt,center-Vector3.UP*.075,Vector3(width,.15,length+.035),true,3.4,slope,true)
	for side: int in [-1,1]:
		var edge := Vector3(side*(width*.5-.23),0,0)
		_arch._box(concrete,center+edge+Vector3.UP*.27,Vector3(.40,.54,length+.07),true,2.1,slope)
		_arch._box(steel,center+edge+Vector3.UP*.63,Vector3(.075,.085,length+.07),false,1.0,slope)
		_arch._box(white,center+Vector3(side*(width*.5-.84),.013,0),Vector3(.075,.014,length),false,4.0,slope)
		for step in ceili(length/5.0):
			var along := (float(step)+.5)/ceili(length/5.0)
			_arch._box(steel,a.lerp(b,along)+edge+Vector3.UP*.64,Vector3(.092,.21,.096))
	for step in ceili(length/7.0):
		var along := (float(step)+.5)/ceili(length/7.0)
		_arch._box(amber,a.lerp(b,along)+Vector3.UP*.012,Vector3(.105,.012,2.75),false,2.0,slope)


func _sign(parent: Node3D, site: Vector3, rotation_degrees: Vector3, caption: String) -> void:
	var anchor := Node3D.new()
	anchor.position = site
	anchor.rotation_degrees = rotation_degrees
	parent.add_child(anchor)
	var panel := MeshInstance3D.new()
	var board := BoxMesh.new()
	board.size = Vector3(2.75,.65,.095)
	board.material = _arch._surface("", Color("#305c53"))
	panel.mesh = board
	panel.position.y = 2.25
	anchor.add_child(panel)
	var label := Label3D.new()
	label.text = caption
	label.font = preload("res://assets/ui/NotoSansSC.ttf")
	label.font_size = 60
	label.outline_size = 0
	label.pixel_size = .006
	label.position = Vector3(0,2.25,.053)
	anchor.add_child(label)
	var pole := MeshInstance3D.new()
	var support := CylinderMesh.new()
	support.top_radius = .063
	support.bottom_radius = .072
	support.height = 2.3
	support.material = _arch._surface("",Color("#677071"))
	pole.mesh = support
	pole.position.y = 1.15
	anchor.add_child(pole)


func _create_routes() -> void:
	# One circuit uses the east flyover and returns down the collector at x=140.
	var elevated := PackedVector3Array([Vector3(138,.026,-140),Vector3(193.4,.026,-140)])
	for z: float in ROAD_Z:
		elevated.append(Vector3(193.4,bridge_height(z),z))
	elevated.append_array(PackedVector3Array([Vector3(193.4,.026,197),Vector3(138,.026,197)]))
	traffic.add_route(elevated,10,10.6,0)
	# This circuit runs under the bridge at z=84, with turns entirely on the public roads.
	var ground := PackedVector3Array([
		Vector3(142.1,.026,30.1),Vector3(206.2,.026,30.1),
		Vector3(206.2,.026,82.0),Vector3(142.1,.026,82.0),
	])
	traffic.add_route(ground,5,6.1,1)
