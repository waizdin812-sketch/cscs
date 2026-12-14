extends RefCounted
# The studio and the map use the same geometry. Each family works in local
# design units, then all its parts are baked into a single grounded mesh.
const Catalog=preload("res://scripts/survival_collection.gd")
const Shape=preload("res://scripts/survival_shapes.gd")
const GEM=preload("res://scripts/survival_gem.gdshader")
var body: Node3D
var enamel: Material
var gold:=Shape.material(Color("#d1a265"),.52,.25)
var steel:=Shape.material(Color("#bbcad4"),.58,.27)
var dark:=Shape.material(Color("#202631"),.24,.37)
var ivory:=Shape.material(Color("#f3e6c9"),.06,.36)
var red:=Shape.material(Color("#bb2f39"),.22,.26)
var blue:=Shape.material(Color("#206490"),.31,.17)
var wood:=Shape.material(Color("#80432c"),.05,.58)
var v: int
var baked:={}

func make(id: String) -> MeshInstance3D:
	var result:=MeshInstance3D.new()
	result.name=id
	if not baked.has(id):
		body=Node3D.new()
		var spec: Array=Catalog.ITEMS[id]
		v=spec[3]
		enamel=Shape.material(Color(spec[4]),.32,.31)
		build(spec[2])
		baked[id]=bake()
		body.free()
	result.mesh=baked[id]
	return result

func bake() -> ArrayMesh:
	var bounds:=AABB()
	var batches:={}
	for piece in body.get_children():
		var region: AABB=piece.transform*piece.get_aabb()
		bounds=bounds.merge(region) if bounds.has_volume() else region
		var mat: Material=piece.mesh.surface_get_material(0)
		if not batches.has(mat): batches[mat]=[]
		batches[mat].append(piece)
	var mesh:=ArrayMesh.new()
	var center:=bounds.get_center()
	center.y=bounds.position.y
	var factor: float=(.165+.011*v)/bounds.size[bounds.size.max_axis_index()]
	var transform:=Transform3D(Basis.IDENTITY,-center).scaled(Vector3.ONE*factor)
	for mat in batches:
		var tool:=SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for piece in batches[mat]: tool.append_from(piece.mesh,0,transform*piece.transform)
		tool.set_material(mat)
		tool.commit(mesh)
	return mesh

func box(x,y,z,w,h,d,m,r=.035):
	return Shape.rounded(body,Vector3(x,y,z),Vector3(w,h,d),r,m)

func rod(a,b,r,m,end=-1):
	return Shape.rail(body,a,b,r,m,end)

func disk(y,r,h,m,top=-1):
	return rod(Vector3(0,y,0),Vector3(0,y+h,0),r,m,top)

func front(x,y,z,r,d,m):
	return rod(Vector3(x,y,z),Vector3(x,y,z+d),r,m)

func part(mesh: PrimitiveMesh,p: Vector3,m: Material) -> MeshInstance3D:
	var node:=MeshInstance3D.new()
	mesh.material=m
	node.mesh=mesh
	body.add_child(node)
	node.position=p
	return node

func ball(x,y,z,r,m):
	var mesh:=SphereMesh.new()
	mesh.radius=r
	mesh.height=r*2
	mesh.radial_segments=32
	mesh.rings=16
	return part(mesh,Vector3(x,y,z),m)

func rim(x,y,z,r,t,m,vertical=false):
	var mesh:=TorusMesh.new()
	mesh.inner_radius=r-t
	mesh.outer_radius=r+t
	mesh.rings=40
	mesh.ring_segments=10
	var node:=part(mesh,Vector3(x,y,z),m)
	if vertical: node.rotation.x=PI*.5
	return node

func profile(points: Array,m):
	return Shape.patch(body,48,points.size()-1,func(u,t):
		var p: Array=points[roundi(t*(points.size()-1))]
		return Vector3(p[0]*cos(u*TAU),p[1],p[0]*sin(u*TAU)),m)

func studs(n,y,r,s,m):
	for i in n:
		var a: float=TAU*i/n
		ball(cos(a)*r,y,sin(a)*r,s,m)

func jewel(x,y,z,r,m):
	var gem:=ShaderMaterial.new()
	gem.shader=GEM
	gem.set_shader_parameter("tint",m.albedo_color)
	rim(x,y,z,r,.024,gold)
	return Shape.patch(body,64,20,func(u,t):
		var radius: float=r*cos(t*PI*.5)
		return Vector3(x+radius*cos(u*TAU),y+minf(.47,sin(t*PI*.5)*.69)*r,z+radius*sin(u*TAU)),gem)

func build(family: String) -> void:
	match family:
		"medal","badge":
			var badge:=family=="badge"
			var edge=steel if (v==1 or badge) else gold
			disk(0,.49,.087,edge)
			disk(.084,.44,.023,enamel)
			rim(0,.106,0,.395,.013,edge)
			if v==0:
				for sign_x in [-1,1]:
					for sign_z in [-1,1]:
						rod(Vector3(.12*sign_x,.10,.12*sign_z),Vector3(.12*sign_x,.12,.12*sign_z),.062,dark)
			elif badge and v==2:
				for i in 2: box(0,.12,0,.54,.04,.16,ivory).rotation.y=i*PI*.5
			else:
				for i in 4+v:
					var a: float=TAU*i/(4+v)
					rod(Vector3(0,.13,0),Vector3(cos(a)*.34,.13,sin(a)*.34),.074,edge,.009)
				if v>=3: jewel(0,.17,0,.14,blue if badge else red)
				else: disk(.16,.105,.06,edge)
			if badge and v==3:
				for sign_x in [-1,1]:
					for j in 4: box(.59*sign_x,.06,.105*j-.17,.7-.13*j,.07,.09,gold)
			elif v==4: studs(16,.107,.445,.03,ivory)
			elif v>0: rim(0,.114,0,.29+.014*v,.009,edge)
		"stone":
			disk(0,.35,.06,dark)
			disk(.05,.34,.09,gold,.42)
			disk(.14,.42,.05,dark)
			rim(0,.19,0,.405,.018,steel)
			var radius:=.33+.014*v
			jewel(0,.2,0,radius,enamel).scale.z=[.66,1,.76,.85,1][v]
			studs(4+v,.21,radius,.035,gold)
			if v==4: studs(24,.135,.412,.021,steel)
		"key":
			box(0,.08,.17,.102,.11,.97,enamel)
			for i in 2+v: box(.06,.08,.55-i*.093,.23 if i%2==0 else .165,.097,.064,enamel)
			for i in 1+v%3: box(0,.08,-.14+i*.056,.155,.146,.026,gold)
			if v==1: box(0,.08,-.45,.51,.105,.39,enamel,.052)
			for i in [1,1,2,3,4][v]:
				var a: float=TAU*i/maxi(v,1)
				var r:=.144 if v>=2 else .26
				rim(.156*cos(a) if v>=2 else 0,.08,-.475+(.145*sin(a) if v>=2 else 0),r,.047,enamel)
			if v==4: jewel(0,.135,-.475,.114,red)
		"bottle":
			var w: float=[.43,.24,.33,.35,.39][v]
			var h: float=[.46,.76,.64,.58,.49][v]
			if v%2==0: box(0,h*.5,0,w*2,h,w*1.32,enamel,.1+.027*v)
			else: disk(0,w,h,enamel,w*.88)
			disk(h-.02,.14,.16,steel)
			disk(h+.08,.194,.135,dark if v<2 else gold)
			rim(0,h+.17,0,.19,.012,steel)
			var z:=w*(.65 if v%2==0 else .92)
			box(0,h*.51,z,w*1.14,.245,.032,ivory)
			for i in 3: box(0,h*.42+.042*i,z+.017,.16+.05*(i%2),.017,.01,gold if i==2 else dark)
			if v>1: ball(0,h+.28,0,.114+.017*v,enamel).scale.y=.68
		"cup","vase":
			var vase:=family=="vase"
			var h: float=([.63,1.17,1.04,1.25,1.] if vase else [.75,.57,.39,.57,.92])[v]
			var neck: float=([.29,.11,.21,.16,.15] if vase else [.405,.48,.5,.29,.39])[v]
			var base: float=([.31,.2,.23,.24,.17] if vase else [.38,.27,.17,.18,.076])[v]
			var waist: float=([.46,.295,.385,.34,.465] if vase else [.405,.43,.4,.26,.335])[v]
			profile([[0,0],[base,0],[base,.06],[base*.94,h*.19],[waist*.92,h*.38],[waist,h*.54],[waist,h*.66],[neck,h*.9],[neck,h],[neck-.033,h],[neck-.038,h*.85],[.0,h*.25]],enamel)
			rim(0,h,0,neck,.018,gold if v else dark)
			rim(0,.055,0,base,.018,gold)
			if vase or v>1:
				for i in 1+v%3: rim(0,h*.55+i*.027,0,waist,.009,gold if v>1 else ivory)
			if not vase and v<2: rim(.46,h*.55,0,h*.28,.044,enamel,true)
			if not vase and v==4: disk(0,.235,.06,gold,.08)
			if vase and v==4:
				for sign_x in [-1,1]: rim(sign_x*.235,.83,0,.088,.024,gold,true)
		"reel":
			var h: float=[.84,.52,.91,.23,.135][v]
			var r: float=[.31,.39,.27,.54,.62][v]
			disk(0,r,h,enamel)
			for i in 9: rim(0,(i+1)*h*.1,0,r,.015,enamel if v<2 else dark)
			for y in [0,h]: disk(y,r*1.13,.046,wood if v==0 else steel)
			rim(0,h+.05,0,r*.23,.04,dark)
			if v>2:
				for i in v+1:
					var a: float=i*TAU/(v+1)
					var p:=Vector3(cos(a)*r*.67,h+.047,sin(a)*r*.67)
					rod(p,p+Vector3.UP*.01,r*.26,dark)
			elif v==2: box(.32,.48,0,.34,.63,.027,dark)
		"book":
			var w:=.63+.04*v
			var h:=.095+.033*v
			box(0,.04+h*.5,0,w,h,1,ivory,.012)
			for y in [.03,h+.055]: box(0,y,0,w+.07,.055,1.06,enamel,.024)
			box(-w*.5,.04+h*.5,0,.103,h+.09,1.06,enamel,.05)
			for i in 3+v: box(-w*.5,h+.085,.35-.11*i,.09,.018,.026,gold)
			for i in 3: box(.025,h+.087,-.24+.056*i,w*(.63-i*.09),.012,.025,gold if v>1 else ivory)
			if v>0: disk(h+.085,.085+.026*v,.017,gold)
			if v>=3: box(.17,.08,.54,.078,.024,.19,red)
		"dial":
			disk(0,.48,.21,enamel)
			disk(.21,.426,.024,ivory if v<4 else dark)
			rim(0,.226,0,.45,.026,gold)
			for i in 12:
				var a: float=TAU*i/12
				box(.36*sin(a),.24,.36*cos(a),.021,.016,.073 if i%3==0 else .039,gold if v==4 else dark).rotation.y=a
			for i in 2:
				var a: float=v*1.27+2.43*i
				rod(Vector3(0,.257+.01*i,0),Vector3(.28*cos(a),.257+.01*i,.28*sin(a)),.032,[red,steel][i],.008)
			ball(0,.27,0,.045,gold)
			if v==0:
				for x in [-.27,.27]: ball(x,.1,-.41,.15,enamel).scale.y=.65
			elif v>=2:
				box(0,.1,-.51,.13,.12,.115,gold)
				rim(0,.1,-.65,.134,.026,enamel)
			if v==4: rim(0,.18,0,.55,.023,gold).rotation.x=.32
		"ring":
			rim(0,.13,0,.41,.062+.012*v,enamel)
			if v:
				var p:=Vector3(0,.145,-.41)
				rod(p,p+Vector3.UP*.11,.14,gold,.186)
				if v==2: ball(0,.35,-.41,.157,ivory)
				elif v>=3: jewel(0,.257,-.41,.17,blue if v==3 else steel)
				else: rim(0,.256,-.41,.116,.018,dark)
			if v==4: studs(20,.217,.41,.053,steel)
		"pen":
			var r:=.05+.007*v
			var m=gold if v>1 else steel
			rod(Vector3(0,.1,-.77),Vector3(0,.1,.46),r,enamel)
			rod(Vector3(0,.1,.46),Vector3(0,.1,.74),r,wood if v==0 else m,.012)
			rod(Vector3(0,.1,.68),Vector3(0,.1,.8),.029,dark,.003)
			for z in [-.76,-.68,.39]: rod(Vector3(0,.1,z),Vector3(0,.1,z+.04),r+.012,m)
			if v==2: ball(0,.1,.62,.094,dark).scale.z=1.65
			elif v: box(0,.103+r,-.48,.049,.036,.49,m)
			if v>=3: rod(Vector3(0,.1,-.78),Vector3(0,.1,-.13),r+.012,dark)
		"device":
			var w: float=[.46,.85,.78,.58,.72][v]
			var d: float=[.68,.55,.94,1.09,1.18][v]
			box(0,.124,0,w,.23,d,enamel,.074)
			var z: float=-d*.16
			box(0,.236,z,w*.83,.034,d*.46,dark)
			box(0,.257,z,w*.68,.014,d*.345,blue if v==3 else steel)
			if v==0:
				box(0,.12,-.466,.315,.14,.32,steel)
				for x in [-.072,.072]: box(x,.195,-.503,.05,.01,.069,dark)
			elif v==2:
				for x in [-.12,.12]: rim(x,.27,z,.078,.025,dark)
			for i in 2+v: box(-w*.32+i*w*.64/(v+1),.248,d*.28,.066,.046,.087,red if i==v else dark)
			if v==4:
				for i in 2: box(-.16,.25,.156,.19,.04,.068,dark).rotation.y=i*PI*.5
		"camera":
			var h: float=[.44,.51,.72,.61,1.08][v]
			var w:=.73 if v==4 else 1.
			box(0,h*.5,0,w,h,.4,enamel,.073)
			box(0,h*.93,0,w,.115,.4,steel)
			rod(Vector3(.26,h,0),Vector3(.26,h+.079,0),.064,red if v==0 else dark)
			box(-.23,h*.8,.204,.18,.094,.056,dark)
			if v==3: box(0,h+.04,0,.369,.17,.3,dark)
			if v==2: box(0,.09,.2,.71,.062,.026,dark)
			for j in (2 if v==4 else 1):
				var y:=h*.52 if v!=4 else .28+j*.447
				var r: float=[.135,.166,.182,.263,.199][v]
				front(0,y,.2,r,.088+v*.035,dark)
				front(0,y,.28+v*.035,r*.91,.042,steel)
				front(0,y,.32+v*.035,r*.76,.03,dark)
				front(0,y,.35+v*.035,r*.54,.015,blue)
				ball(.042,y+.039,.367+v*.035,.024,ivory)
		"case":
			var h:=.16+.067*v
			box(0,h*.5,0,1,h,.7,enamel,.069)
			box(0,h,0,1.014,.03,.71,gold)
			box(0,h+.071,0,1,.126,.7,enamel,.061)
			box(0,h,.36,.146,.135,.06,gold)
			front(0,h,.39,.026,.017,dark)
			if v==1: box(0,h+.14,0,.81,.024,.53,ivory)
			elif v>=2:
				for x in [-.39,.39]: box(x,h+.14,0,.049,.016,.68,gold)
				rim(0,h+.14,0,.19,.019,gold)
				if v==3: rim(.532,h*.6,0,.109,.025,gold,true)
				if v==4: jewel(0,h+.14,0,.148,red)
			else: box(0,h+.14,0,.48,.018,.16,ivory)
		"chess":
			var h:=.56+.109*v
			profile([[0,0],[.33,0],[.33,.068],[.28,.132],[.27,.189],[.22,.23],[.14,h*.68],[.13,h*.84],[.217,h*.97],[.21,h],[0,h]],enamel)
			for y in [.07,.165,h]: rim(0,y,0,.32 if y<.1 else (.267 if y<.2 else .209),.018,gold)
			if v==1:
				disk(h,.22,.121,enamel)
				for j in 6:
					var a: float=j*PI/3
					box(.156*cos(a),h+.16,.156*sin(a),.109,.12,.103,enamel).rotation.y=-a
			elif v>=3:
				disk(h,.153,.267,enamel,.25)
				studs(8,h+.28,.221,.049,gold)
				if v==4:
					box(0,h+.43,0,.063,.341,.07,gold)
					box(0,h+.49,0,.26,.061,.07,gold)
				else: ball(0,h+.28,0,.153,enamel)
			else:
				ball(0,h+.189,0,.205,enamel).scale.y=1.44 if v==2 else 1.
				if v==2: ball(0,h+.5,0,.057,gold)
		"bell":
			var h: float=[.64,.39,.62,.76,.92][v]
			profile([[.41,0],[.464,.039],[.393,h*.23],[.35,h*.62],[.31,h*.8],[.24,h*.948],[.127,h],[0,h]],enamel)
			rim(0,.067,0,.43,.019,gold)
			if v==1:
				disk(-.06,.493,.09,dark)
				disk(h,.051,.132,steel)
				disk(h+.11,.129,.05,enamel)
			elif v in [0,2,4]: rim(0,h+.09,0,.14,.036,gold,true)
			else:
				disk(h,.124,.4,wood,.076)
				ball(0,h+.4,0,.12,gold)
			if v>=2: studs(8+v,.173,.38,.035,gold)
		"lamp":
			disk(0,.34,.09,enamel,.298)
			if v==4:
				ball(0,.32,0,.39,gold).scale.y=.66
				rod(Vector3(.21,.35,0),Vector3(.8,.52,0),.142,gold,.046)
				rim(-.39,.384,0,.18,.041,gold,true)
				disk(.534,.233,.103,gold,.079)
				ball(0,.67,0,.063,red)
			elif v==0:
				disk(.09,.215,.643,enamel)
				disk(.73,.019,.103,dark)
			else:
				disk(.09,.29,.149,enamel,.21)
				ball(0,.54,0,.294,ivory).scale.y=1.24
				if v==1: disk(.507,.449,.361,enamel,.274)
				else:
					disk(.826,.29,.128,enamel,.145)
					rim(0,1.07,0,.149,.024,gold,true)
					for i in v*2:
						var a: float=TAU*i/(v*2)
						var p:=Vector3(.257*cos(a),.147,.257*sin(a))
						rod(p,p+Vector3.UP*.72,.018,dark)
		"lock":
			rim(0,.601,0,.25,.064,steel if v!=4 else gold,true).scale.y=1.25
			var w:=.69+.066*v
			box(0,.29,0,w,.548,.281,enamel,.068+.016*v)
			if v==2:
				for i in 3: box((i-1)*.174,.305,.15,.134,.39,.067,dark)
				for i in 4: box(0,.19+i*.077,.183,.5,.018,.014,steel)
			else:
				front(0,.296,.14,.151,.037,gold)
				front(0,.337,.177,.053,.029,dark)
				box(0,.254,.191,.06,.131,.028,dark)
				if v>=3:
					for x in [-.26,.26]: ball(x,.45,0,.214,enamel).scale.z=.65
				if v==4:
					for x in [-.25,0,.25]: rim(x,0,0,.074,.02,gold,true)
		"relic":
			if v==0:
				disk(0,.024,.44,enamel,.467)
				disk(.44,.467,.144,enamel,.19)
				disk(.584,.072,.279,wood)
				rim(0,.442,0,.455,.022,gold)
			elif v==1:
				for y in [0,.953]: disk(y,.372,.075,wood)
				for x in [-.296,.296]: rod(Vector3(x,0,0),Vector3(x,1,0),.028,gold)
				for i in 2: disk(.07+i*.44,.038 if i else .259,.444,ivory,.259 if i else .038)
			elif v in [2,3]:
				disk(0,.29,.075,wood)
				disk(.075,.143,.177,gold,.057)
				rim(0,.643,0,.418,.026,gold,true)
				ball(0,.643,0,.347 if v==2 else .13,enamel)
				for j in 3:
					var ring=rim(0,.643,0,.35 if v==2 else .24+j*.053,.011 if v==2 else .022,gold)
					ring.rotation=Vector3(.23+j*.95,0,-.36)
			else:
				disk(0,.438,.199,gold,.471)
				for y in [.026,.196]: rim(0,y,0,.435+y*.164,.022,gold)
				for j in 10:
					var a: float=TAU*j/10
					var axis:=Vector3(cos(a),0,sin(a))
					var top:=axis*.54+Vector3.UP*(.434+.121*(j%2))
					rod(axis*.397+Vector3.UP*.148,top,.143,gold,.019)
					ball(top.x,top.y,top.z,.06,ivory)
					ball(axis.x*.453,.109,axis.z*.453,.059,red if j%2 else blue)
