extends SceneTree
# Bake the architectural meshes once in Godot. All dimensions are in metres.
var surfaces := {}
var frame := Transform3D.IDENTITY
var rng := RandomNumberGenerator.new()

func face(mat: String,a: Vector3,b: Vector3,c: Vector3,d: Vector3) -> void:
	if not surfaces.has(mat):
		var builder := SurfaceTool.new()
		builder.begin(Mesh.PRIMITIVE_TRIANGLES)
		var material := StandardMaterial3D.new()
		material.resource_name=mat
		builder.set_material(material)
		surfaces[mat]=builder
	var st: SurfaceTool=surfaces[mat]
	var n := (frame.basis*((b-a).cross(c-a))).normalized()
	for v in [a,c,b,a,d,c]:
		st.set_normal(n)
		st.add_vertex(frame*v)

func panel(mat: String,l: float,b: float,r: float,t: float,z: float) -> void:
	face(mat,Vector3(l,b,z),Vector3(r,b,z),Vector3(r,t,z),Vector3(l,t,z))

func block(mat: String,x: float,y: float,z: float,w: float,h: float,depth: float) -> void:
	var l:=x-w*.5
	var r:=x+w*.5
	var f:=z+depth*.5
	var k:=z-depth*.5
	panel(mat,l,y,r,y+h,f)
	panel(mat,r,y,l,y+h,k)
	face(mat,Vector3(l,y,k),Vector3(l,y,f),Vector3(l,y+h,f),Vector3(l,y+h,k))
	face(mat,Vector3(r,y,f),Vector3(r,y,k),Vector3(r,y+h,k),Vector3(r,y+h,f))
	face(mat,Vector3(l,y+h,f),Vector3(r,y+h,f),Vector3(r,y+h,k),Vector3(l,y+h,k))
	face(mat,Vector3(l,y,k),Vector3(r,y,k),Vector3(r,y,f),Vector3(l,y,f))

func opening(x: float,y: float,w: float,h: float,door: bool) -> void:
	var l:=x-w/2
	var r:=x+w/2
	var back:=-.34
	for side in [l,r]:
		face("Masonry",Vector3(side,y,0),Vector3(side,y,back),Vector3(side,y+h,back),Vector3(side,y+h,0))
	face("Timber",Vector3(l,y+h,0),Vector3(r,y+h,0),Vector3(r,y+h,back),Vector3(l,y+h,back))
	block("Cap",x,y-.10,-.05,w+.22,.13,.76)
	panel("Door" if door else "Glass",l,y,r,y+h,back)
	for side in [l+.045,r-.045]:
		block("Timber",side,y,back+.06,.09,h,.10)
	block("Timber",x,y+h-.12,back+.06,w,.12,.12)
	if door:
		for j in range(7):
			var u:=l+w*j/7.
			block("Timber",u+.014,y+.05,back+.04,.023,h-.2,.045)
		for v in [.22,h*.73]:
			block("Iron",x-.15,y+v,back+.09,w*.62,.054,.055)
		block("Rock",x,y-.25,.32,w+.45,.20,.70)
	else:
		if rng.randf()<.46:
			var sx:=r+w*.26
			block("Door",sx,y,.036,w*.47,h,.105)
			for bar in [.19,.79]:block("Timber",sx,y+bar*h,.10,w*.46,.095,.064)
		block("Trim",x,y,back+.08,.064,h,.08)
		for v in [.39,.76]:block("Trim",x,y+h*v,back+.08,w,.06,.08)
	for j in range(7):
		var u:=l+(j+.5)*w/7.
		block("Brick",u,y+h+.04+.095*sin(PI*(j+.5)/7.),.04,w/7.-.012,.19,.20)

func wall(width: float,floors: int,bays: int,mat: String,entrance: bool, footing: float = -1.6) -> void:
	var bay:=width/bays
	for floor_id in range(floors):
		for i in range(bays):
			var l:=-width/2+i*bay
			var door:=entrance and floor_id==0 and i==0
			var base:=floor_id*2.85
			var y:=base+(.11 if door else .78)
			var top:=base+(2.32 if door else 2.18)
			var x:=l+bay*.50
			var w:=minf(bay*.57,1.52 if door else 1.26)
			panel(mat,l,base if floor_id else footing,x-w/2,base+2.85,0)
			panel(mat,x+w/2,base if floor_id else footing,l+bay,base+2.85,0)
			panel(mat,x-w/2,base if floor_id else footing,x+w/2,y,0)
			panel(mat,x-w/2,top,x+w/2,base+2.85,0)
			opening(x,y,w,top-y,door)

func roofpoint(side: float,t: float,z: float,a: float,b: float,h: float,rise: float,shift: float) -> Vector3:
	var sag:=.19*(1.-clampf(z*z/(b*b),0.,1.))
	return Vector3(lerpf(shift,side*(a+.38),t),h+rise*(1.-t)-sag-.18*sin(PI*t),z)

func pitched(a: float,b: float,h: float,rise: float,shift: float,mat: String) -> void:
	for sign_z in [-1.,1.]:
		var z:float=sign_z*b
		var peak:=Vector3(shift,h+rise-.01,z)
		face(mat,Vector3(-sign_z*a,h-.25,z),Vector3(sign_z*a,h-.25,z),peak,peak)
		block("Timber",shift,h+.29,z,.66,.87,.20)
		for slat in 5:
			block("Door",shift,h+.34+slat*.15,z+sign_z*.13,.59,.10,.09)
	for side: float in [-1.,1.]:
		var rows:=ceili(sqrt(a*a+rise*rise)/.44)
		for row in rows:
			var t:=float(row)/rows
			var bottom:=float(row+1)/rows
			var z:=-b-.31
			while z<b+.30:
				var zz:=minf(z+rng.randf_range(.37,.58),b+.31)
				var p:=roofpoint(side,t,z,a,b,h,rise,shift)
				var q:=roofpoint(side,t,zz,a,b,h,rise,shift)
				var r:=roofpoint(side,bottom,zz,a,b,h,rise,shift)
				var s:=roofpoint(side,bottom,z,a,b,h,rise,shift)
				var lip:=Vector3(0,rng.randf_range(.012,.030),0)
				if side>0:
					face("Roof",p,q,r+lip,s+lip)
				else:
					face("Roof",q,p,s+lip,r+lip)
				face("Timber",s+lip,r+lip,r,s)
				z=zz
		for j in range(ceili(b*2/.64)):
			var z:=-b+j*.64
			block("Timber",side*(a+.12),roofpoint(side,1,z,a,b,h,rise,shift).y-.19,z,.6,.18,.11)
		for j in range(10):
			var z:=lerpf(-b-.32,b+.32,j/10.)
			var zz:=lerpf(-b-.32,b+.32,(j+1)/10.)
			var p:=roofpoint(side,1,z,a,b,h,rise,shift)
			var q:=roofpoint(side,1,zz,a,b,h,rise,shift)
			face("Timber",p,q,q-Vector3.UP*.20,p-Vector3.UP*.20)
	for j in range(ceili((2*b+.62)/.49)):
		var z:=-b-.31+j*.49
		var ridge:=roofpoint(1,0,z,a,b,h,rise,shift)
		block("Brick",shift,ridge.y-.065,z+.23,.24,.16,.47)

func body(a: float,b: float,floors: int,mat: String,rise: float) -> void:
	var original:=frame
	for i in range(4):
		var basis:=Basis(Vector3.UP,i*PI/2)
		var halfwidth:=a if i%2==0 else b
		frame=original*Transform3D(basis,basis*Vector3(0,0,b if i%2==0 else a))
		wall(halfwidth*2,floors,maxi(2,roundi(halfwidth*.69)),mat,i==0)
	frame=original
	pitched(a,b,floors*2.85,rise,rng.randf_range(-.36,.36),mat)

func bake(name_: String,style: int,urban: bool,tower: bool) -> void:
	surfaces.clear()
	frame=Transform3D.IDENTITY
	rng.seed=1845+style*491+(43 if urban else 0)
	var a:=rng.randf_range(3.,3.75) if not urban else [5.5,6.6,4.8,10.,7.9,5.4][style%6] as float
	var b:=rng.randf_range(3.55,4.45) if not urban else 5.1
	var levels:=1 if not urban else int([3,4,2,2,3,5][style%6])
	var mat:=str(["Lime","Brick","Ochre","Lime","Timber"][style%5])
	body(a,b,levels,mat,a*rng.randf_range(.73,.92))
	var original:=frame
	# A lower cross-gable meets the main slope over a projecting entrance bay.
	var wing_width:=minf(a*.54,2.15)
	frame=Transform3D(Basis.IDENTITY,Vector3(a*.36,0,b-.55))
	body(wing_width,1.40,1,"Brick" if mat=="Lime" else "Lime",wing_width*.98)
	frame=original
	var h:=levels*2.85
	var ridge:=h+a*.83
	block("Brick",-a*.34,ridge-.98,-b*.48,.74,2.03,.9)
	block("Cap",-a*.34,ridge+.99,-b*.48,.9,.16,1.05)
	for j in [-.21,.21]:block("Brick",-a*.34,ridge+1.14,-b*.48+j,.31,.42,.31)
	if tower:
		block("Brick",0,h,0,3.35,10.,3.35)
		for i in 4:
			var basis:=Basis(Vector3.UP,i*PI/2)
			frame=Transform3D(basis,basis*Vector3(0,h+6.6,1.71))
			block("Cap",0,0,0,1.22,1.22,.12)
			block("Iron",0,.58,.09,.08,.46,.07)
			block("Iron",.16,.56,.09,.38,.07,.07)
		frame=original
		for i in 8:
			var p:=Vector3(cos(i*TAU/8)*2.65,h+10,sin(i*TAU/8)*2.65)
			var q:=p.rotated(Vector3.UP,TAU/8)
			face("Roof",p,q,Vector3(0,h+17,0),Vector3(0,h+17,0))
	var mesh:=ArrayMesh.new()
	for st: SurfaceTool in surfaces.values():
		st.index()
		st.commit(mesh)
	var error:=ResourceSaver.save(mesh,"res://architecture/"+name_+".res",ResourceSaver.FLAG_COMPRESS)
	if error!=OK:push_error(error_string(error))

func gateway() -> void:
	surfaces.clear()
	frame=Transform3D.IDENTITY
	var rad:=2.50
	var spring:=2.65
	var width:=4.13
	for side in [-1.,1.]:
		block("Brick",side*(width+rad)/2.,-1.,0,width-rad,spring+1.,5.45)
		block("Rock",side*3.32,-.65,0,1.61,1.14,5.54)
		block("Cap",side*3.32,spring-.18,0,1.68,.22,5.68)
	for j in 32:
		var a:=j*PI/32
		var b:=(j+1)*PI/32
		var l:=rad*cos(a)
		var r:=rad*cos(b)
		var h:=spring+rad*sin(a)
		var k:=spring+rad*sin(b)
		face("Masonry",Vector3(l,h,-2.73),Vector3(r,k,-2.73),Vector3(r,k,2.73),Vector3(l,h,2.73))
		for side in [-1.,1.]:
			var z:float=side*2.73
			face("Brick",Vector3(l,h,z),Vector3(r,k,z),Vector3(r,6.52,z),Vector3(l,6.52,z))
			var reach:=rad+.39+(.12 if j==15 or j==16 else 0.)
			var p1:=Vector3(rad*cos(a+.004),spring+rad*sin(a+.004),z+side*.07)
			var p2:=Vector3(rad*cos(b-.004),spring+rad*sin(b-.004),z+side*.07)
			var p3:=Vector3(reach*cos(b-.004),spring+reach*sin(b-.004),z+side*.23)
			var p4:=Vector3(reach*cos(a+.004),spring+reach*sin(a+.004),z+side*.23)
			face("Rock" if j%4 else "Cap",p1,p2,p3,p4)
			face("Masonry",p4,p3,p3-Vector3(0,0,side*.24),p4-Vector3(0,0,side*.24))
	for side in [-1.,1.]:
		block("Brick",side*3.32,spring,0,1.63,6.52-spring,5.45)
		frame=Transform3D(Basis(Vector3.UP,0 if side>0 else PI),Vector3(0,6.52,side*2.73))
		wall(width*2,1,3,"Brick",false,0.)
		frame=Transform3D.IDENTITY
		# Curving ogee shoulders frame the narrower attic and stone finial.
		for j in 18:
			var t:=j/18.
			var tt:=(j+1)/18.
			var start:=Vector3(side*lerpf(width,.53,t),9.37+2.4*t+.44*sin(t*TAU),0)
			var end:=Vector3(side*lerpf(width,.53,tt),9.37+2.4*tt+.44*sin(tt*TAU),0)
			for z in [-2.73,2.73]:
				face("Brick",Vector3(start.x,9.36,z),Vector3(end.x,9.36,z),end+Vector3(0,0,z),start+Vector3(0,0,z))
			face("Cap",start+Vector3(0,.02,-2.79),end+Vector3(0,.02,-2.79),end+Vector3(0,.02,2.79),start+Vector3(0,.02,2.79))
		block("Brick",side*(width-.14),6.50,0,.29,2.88,5.46)
	block("Brick",0,9.36,0,1.07,2.42,5.47)
	block("Cap",0,11.78,0,1.32,.24,5.62)
	var mesh:=ArrayMesh.new()
	for st: SurfaceTool in surfaces.values():
		st.index()
		st.commit(mesh)
	ResourceSaver.save(mesh,"res://architecture/gate.res",ResourceSaver.FLAG_COMPRESS)

func _initialize() -> void:
	gateway()
	for i in range(12):bake("cottage%d"%i,i,false,false)
	for i in range(6):bake("town%d"%i,i,true,i==4)
	quit()
