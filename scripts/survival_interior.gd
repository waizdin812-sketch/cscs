extends RefCounted

const Form=preload("res://scripts/survival_shapes.gd")
const WOOD=preload("res://assets/maps/winter/scans/weathered_planks_Diffuse.jpg")
const WALL=preload("res://assets/maps/winter/scans/plastered_wall_03_Diffuse.jpg")
var oak:=Form.material(Color(1.10,.92,.76))
var iron:=Form.material(Color("#292d31"),.52,.32)
var brass:=Form.material(Color("#c29a63"),.58,.28)
var linen:=Form.material(Color("#f5eee0"))
var teal:=Form.material(Color("#38626b"))
var seam:=Form.material(Color("#c8b492"))

func _init():
	oak.albedo_texture=WOOD
	oak.uv1_triplanar=true
	oak.uv1_scale=Vector3.ONE*.52
	for cloth in [linen,teal,seam]:
		cloth.roughness=.95
		cloth.albedo_texture=WALL
		cloth.albedo_color*=Color(1.33,1.43,1.54)
		cloth.uv1_scale=Vector3(2,2,2)

func pillow(parent,pos: Vector3,angle: float) -> void:
	var cushion:=Node3D.new()
	parent.add_child(cushion)
	cushion.position=pos
	cushion.rotation=Vector3(.05,angle,-.19)
	for side in [-1,1]:
		Form.patch(cushion,48,52,func(u,v):
			var x: float=u*2-1
			var z: float=v*2-1
			var puff:=pow(maxf(0,(1-x*x)*(1-z*z)),.43)
			var crease:=.009*sin(z*34+x*8)*pow(absf(x),5)+.007*sin(x*31-z*6)*pow(absf(z),4)
			return Vector3(x*(.255-.021*(1-z*z)),side*(.007+.125*puff)+crease,z*(.383-.025*(1-x*x))),linen)
	Form.patch(cushion,120,6,func(u,v):
		var a: float=u*TAU
		var x:=cos(a)/maxf(absf(cos(a)),absf(sin(a)))
		var z:=sin(a)/maxf(absf(cos(a)),absf(sin(a)))
		return Vector3(x*(.256-.021*(1-z*z)),.009*(2*v-1)+.009*sin(z*34+x*8)*pow(absf(x),5)+.007*sin(x*31-z*6)*pow(absf(z),4),z*(.384-.025*(1-x*x))),seam)

func duvet(u: float,v: float) -> Vector3:
	var x: float=u*1.73-.62+.018*sin(8*v)+.011*cos(v*23)
	var z: float=(v-.5)*2.28
	var edge:=maxf(0,absf(z)-.73)
	var foot:=maxf(0,x-.94)
	var sag:=Vector2(edge,foot).length()
	var folds:=.009*sin(18*x+4*z)+.006*sin(27*z+9*x)+.004*cos(31*x-23*z)
	var tuft:=.014*absf(sin(u*PI*6)*sin(v*PI*8))
	var y:=.69+folds+tuft+.04*exp(-pow((u-.1)*22,2))-sag+.11*(1-exp(-sag*10))
	z=signf(z)*(minf(absf(z),.73)+.14*(1-exp(-edge*9))+edge*.036*sin(35*x+edge*5))
	x=minf(x,.94)+.148*(1-exp(-foot*10))
	return Vector3(x,y,z)

func bed(world: Node3D,pos: Vector3) -> void:
	var frame:=Node3D.new()
	world.add_child(frame)
	frame.position=pos
	for x in [-.94,.94]:
		for z in [-.72,.72]:
			Form.rail(frame,Vector3(x,0,z),Vector3(x,.26,z),.038,oak,.065)
			Form.rail(frame,Vector3(x,.01,z),Vector3(x,.052,z),.042,brass)
	Form.rounded(frame,Vector3(0,.24,0),Vector3(2.16,.19,1.74),.035,oak)
	Form.rounded(frame,Vector3(-1.085,.68,0),Vector3(.11,1.24,1.8),.042,oak)
	for i in 8:
		Form.rounded(frame,Vector3(-1.02,.92,(i-3.5)*.204),Vector3(.105,.64,.204),.05,teal)
	Form.rounded(frame,Vector3(-1.08,1.31,0),Vector3(.16,.055,1.85),.024,oak)
	Form.rounded(frame,Vector3(0,.48,0),Vector3(2.05,.29,1.63),.085,linen)
	for y in [.395,.56]:
		Form.rounded(frame,Vector3(0,y,0),Vector3(2.056,.012,1.638),.005,seam)
	pillow(frame,Vector3(-.718,.751,-.38),-.04)
	pillow(frame,Vector3(-.71,.754,.38),.048)
	Form.patch(frame,112,144,duvet,teal)
	Form.patch(frame,20,144,func(u,v): return duvet(u*.105,v)+Vector3.UP*(.01+.018*sin(PI*u)),linen)
	for edge in [.11,.13,.73,.76,.79]:
		Form.patch(frame,3,144,func(u,v): return duvet(edge+u*.009,v)+Vector3.UP*.005,seam)
	for side in [0,1]:
		Form.patch(frame,112,4,func(u,v): return duvet(u,side)-Vector3.UP*v*.018,seam)

func stove(world: Node3D,p: Vector3) -> void:
	var base:=Node3D.new()
	world.add_child(base)
	base.position=p
	var enamel:=Form.material(Color("#b7c3ba"),.2,.36)
	var stone:=Form.material(Color("#737778"))
	stone.albedo_texture=preload("res://assets/maps/winter/scans/slate_floor_02_Diffuse.jpg")
	Form.rounded(base,Vector3(0,.08,0),Vector3(1.74,.16,.73),.015,iron)
	Form.rounded(base,Vector3(0,.51,0),Vector3(1.8,.79,.82),.02,oak)
	Form.rounded(base,Vector3(0,.94,0),Vector3(1.88,.08,.95),.018,stone)
	for x in [-.62,.62]:
		for y in [.25,.5,.75]:
			Form.rounded(base,Vector3(x,y,.43),Vector3(.544,.24,.054),.016,enamel)
			Form.rail(base,Vector3(x-.1,y+.045,.48),Vector3(x+.1,y+.045,.48),.013,brass)
	Form.rounded(base,Vector3(0,.5,.433),Vector3(.67,.76,.05),.02,iron)
	Form.rounded(base,Vector3(0,.446,.46),Vector3(.55,.43,.02),.01,Form.material(Color("#101921"),.32,.1))
	Form.rail(base,Vector3(-.29,.68,.51),Vector3(.29,.68,.51),.021,brass)
	for x in [-.24,-.08,.08,.24]:
		Form.rail(base,Vector3(x,.8,.45),Vector3(x,.8,.505),.038,brass)
	for x in [-.21,.21]:
		for z in [-.19,.19]:
			Form.rail(base,Vector3(x,.975,z),Vector3(x,1,z),.16,iron)
			Form.rail(base,Vector3(x,1,z),Vector3(x,1.014,z),.11,brass)
	Form.rail(base,Vector3(.21,1.013,.19),Vector3(.21,1.24,.19),.146,teal,.168)
	var lid:=Node3D.new()
	lid.name="PotLid"
	base.add_child(lid)
	Form.rail(lid,Vector3(.21,1.24,.19),Vector3(.21,1.277,.19),.18,brass,.11)
	Form.rail(lid,Vector3(.21,1.275,.19),Vector3(.21,1.32,.19),.036,iron)
	var soup:=Form.material(Color("#aa5025"),0,.25)
	Form.rail(base,Vector3(.21,1.24,.19),Vector3(.21,1.243,.19),.155,soup)
	var herbs:=[Form.material(Color("#ed9640")),Form.material(Color("#699140")),Form.material(Color("#fdd89f"))]
	for i in 17:
		var a:=i*2.4
		var loc:=Vector3(.21,1.245,.19)+Vector3(cos(a),0,sin(a))*sqrt(i/16.0)*.132
		Form.rounded(base,loc,Vector3(.027,.01,.015),.005,herbs[i%3]).rotation.y=a
	for x in [-.67,.67]:
		Form.rounded(base,Vector3(x,1.94,-.23),Vector3(.53,.81,.42),.018,oak)
		Form.rounded(base,Vector3(x,1.94,0),Vector3(.518,.796,.054),.01,enamel)
		Form.rail(base,Vector3(x-.08,1.62,.052),Vector3(x+.08,1.62,.052),.013,brass)
	Form.rounded(base,Vector3(0,1.86,-.16),Vector3(.8,.1,.56),.026,iron)
	Form.rounded(base,Vector3(0,2.65,-.26),Vector3(.36,1.55,.29),.02,iron)

func shell(world: Node3D) -> void:
	var plaster:=Form.material(Color(1.14,1.22,1.32))
	plaster.albedo_texture=WALL
	plaster.uv1_triplanar=true
	plaster.uv1_scale=Vector3.ONE*.35
	var paint:=plaster.duplicate() as StandardMaterial3D
	paint.albedo_color=Color(.68,1.11,1.23)
	var boards:=oak.duplicate() as StandardMaterial3D
	boards.albedo_color=Color(1.28,1.18,1.05)
	boards.uv1_scale=Vector3.ONE*.31
	rounded_wall(world,Vector3(0,-.05,0),Vector3(9,.1,8),boards)
	rounded_wall(world,Vector3(0,3.5,0),Vector3(9,.12,8),plaster)
	for side in [-1,1]:
		rounded_wall(world,Vector3(side*4.5,1.75,0),Vector3(.1,3.5,8),plaster)
		rounded_wall(world,Vector3(0,1.75,side*4),Vector3(9,3.5,.1),paint)
		for y in [.09,3.39]:
			rounded_wall(world,Vector3(0,y,side*3.94),Vector3(9,.15,.11),oak)
			rounded_wall(world,Vector3(side*4.41,y,0),Vector3(.11,.15,8),oak)
	Form.rounded(world,Vector3(0,1.16,3.87),Vector3(1.22,2.32,.15),.035,oak)
	Form.rounded(world,Vector3(0,1.12,3.79),Vector3(1.06,2.24,.07),.015,teal)
	for x in [-.218,.218]:
		for h in [.54,1.64]:
			Form.rounded(world,Vector3(x,h,3.757),Vector3(.385,.91,.042),.019,oak)
			Form.rounded(world,Vector3(x,h,3.739),Vector3(.324,.844,.027),.012,teal)
	Form.rail(world,Vector3(.439,1.08,3.77),Vector3(.439,1.08,3.65),.039,brass)
	Form.rail(world,Vector3(.439,1.08,3.65),Vector3(.268,1.08,3.65),.025,brass)
	Form.rail(world,Vector3(0,1.62,3.76),Vector3(0,1.62,3.721),.018,brass)
	var sky:=Form.material(Color.WHITE)
	sky.albedo_texture=preload("res://assets/sky/greenft.png")
	sky.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	sky.uv1_scale=Vector3(1,.55,1)
	sky.uv1_offset=Vector3(0,.14,0)
	var pane:=MeshInstance3D.new()
	pane.mesh=QuadMesh.new()
	pane.mesh.size=Vector2(3.85,1.87)
	pane.material_override=sky
	world.add_child(pane)
	pane.position=Vector3(-.97,1.94,-3.92)
	for i in 5:
		rounded_wall(world,Vector3(-.97+(i-2)*.96,1.94,-3.85),Vector3(.069,1.93,.12),oak)
	for y in [1.0,2.22,2.89]:
		rounded_wall(world,Vector3(-.97,y,-3.84),Vector3(3.96,.08,.15),oak)
	rounded_wall(world,Vector3(-.97,.94,-3.77),Vector3(4.13,.09,.32),oak)
	Form.rail(world,Vector3(-3.46,3.12,-3.58),Vector3(1.52,3.12,-3.58),.025,brass)
	for x in [-3.06,1.12]:
		Form.patch(world,96,48,func(u,v):
			return Vector3(x+(u-.5)*(.64+.24*v),3.12-v*2.94+.018*sin(31*u)*v,-3.58+.076*sin(38*u+v*.8)+.02*cos(14*u+v)),linen)
	var warm:=Form.material(Color("#fff1c0"))
	warm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	Form.rail(world,Vector3(0,2.93,0),Vector3(0,3.45,0),.016,iron)
	Form.rail(world,Vector3(0,2.76,0),Vector3(0,3.03,0),.39,teal,.14)
	Form.rail(world,Vector3(0,2.74,0),Vector3(0,2.759,0),.378,warm)
	var sun:=DirectionalLight3D.new()
	world.add_child(sun)
	sun.rotation_degrees=Vector3(-48,152,0)
	sun.light_energy=.56
	sun.shadow_enabled=true
	sun.light_color=Color("#fff1de")
	var fill:=WorldEnvironment.new()
	fill.environment=Environment.new()
	fill.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	fill.environment.ambient_light_color=Color("#e8efff")
	fill.environment.ambient_light_energy=.46
	world.add_child(fill)

func rounded_wall(world,pos,size,mat) -> void:
	Form.rounded(world,pos,size,.008,mat).cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func showcase(world: Node3D,pos: Vector3,entries: Array) -> void:
	var stand:=Node3D.new()
	stand.name="Exhibition"
	world.add_child(stand)
	stand.position=pos
	stand.rotation.y=PI*.5
	var studio:=preload("res://scripts/survival_collectible_model.gd").new()
	var red:=studio.Catalog.ITEMS.keys().filter(func(id):return studio.Catalog.tier(id)==5)
	var felt:=Form.material(Color("#192d36"))
	Form.rounded(stand,Vector3(0,.49,0),Vector3(2.15,.91,.58),.027,oak)
	Form.rounded(stand,Vector3(0,1.45,-.27),Vector3(2.15,1.1,.06),.015,felt)
	for side in [-1,1]:
		Form.rounded(stand,Vector3(side*1.055,1.45,0),Vector3(.051,1.1,.59),.011,oak)
		for i in 2:
			var x: float=side*(.265+i*.523)
			Form.rounded(stand,Vector3(x,.47,.291),Vector3(.505,.795,.05),.012,oak)
			Form.rounded(stand,Vector3(x,.754,.327),Vector3(.165,.018,.029),.008,brass)
	for level in 3:
		var y:=.93+.51*level
		Form.rounded(stand,Vector3(0,y,0),Vector3(2.22,.06,.63),.014,oak)
		Form.rounded(stand,Vector3(0,y,.317),Vector3(2.18,.009,.01),.003,brass)
		if level==2: break
		for i in 4:
			var id: String=red[level*4+i]
			var base:=Vector3((i-1.5)*.514,y+.032,.018)
			Form.rounded(stand,base+Vector3.UP*.034,Vector3(.405,.068,.37),.019,felt)
			Form.rounded(stand,base+Vector3(0,.036,.189),Vector3(.279,.049,.008),.003,brass)
			if not entries.any(func(e):return e.id==id): continue
			var model:=studio.make(id)
			stand.add_child(model)
			model.position=base+Vector3.UP*.07
			if studio.Catalog.ITEMS[id][2] in ["medal","ring","stone","case","dial"]:
				model.rotation.x=.55
				model.position.y-=(model.transform.basis*model.get_aabb().get_center()).y
				model.position.y+=.065
			var label:=Label3D.new()
			label.text=studio.Catalog.ITEMS[id][0]
			label.font=preload("res://assets/ui/InterfaceFont.tres")
			label.pixel_size=.00086
			label.font_size=32
			label.outline_size=0
			label.modulate=Color("#22160f")
			label.position=base+Vector3(0,.036,.195)
			stand.add_child(label)
		var light:=OmniLight3D.new()
		stand.add_child(light)
		light.position=Vector3(0,y+.37,.33)
		light.light_color=Color("#ffefdb")
		light.light_energy=.68
		light.omni_range=1.62
	Form.rounded(stand,Vector3(0,1.972,0),Vector3(2.22,.065,.63),.014,oak)

func locker(world: Node3D,pos: Vector3) -> void:
	var cabinet:=Node3D.new()
	world.add_child(cabinet)
	cabinet.position=pos
	cabinet.rotation.y=-PI*.5
	var enamel:=Form.material(Color("#43595a"),.43,.36)
	var lip:=Form.material(Color("#829493"),.68,.28)
	Form.rounded(cabinet,Vector3(0,.98,0),Vector3(1.32,1.9,.55),.045,enamel)
	for side in [-1,1]:
		var x: float=side*.32
		Form.rounded(cabinet,Vector3(x,1,.28),Vector3(.616,1.79,.035),.019,iron)
		Form.rounded(cabinet,Vector3(x,1,.301),Vector3(.593,1.767,.035),.011,enamel)
		for row in [0,1]:
			for i in 5:
				var p:=Vector3(x,.28+row*1.26+i*.042,.32)
				Form.rounded(cabinet,p,Vector3(.37,.023,.011),.005,iron)
				Form.rounded(cabinet,p+Vector3.UP*.013,Vector3(.38,.014,.026),.006,lip)
		var grip:=Vector3(.13*side,.94,.386)
		for sign_ in [-1,1]:
			var tip: Vector3=grip+Vector3.UP*.101*sign_
			Form.rail(cabinet,tip,tip-Vector3.BACK*.075,.016,brass)
		Form.rail(cabinet,grip-Vector3.UP*.11,grip+Vector3.UP*.11,.018,brass)
		Form.rounded(cabinet,Vector3(x,1.38,.326),Vector3(.24,.099,.016),.007,lip)
		Form.rounded(cabinet,Vector3(x,1.38,.336),Vector3(.203,.072,.009),.003,linen)
