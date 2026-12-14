extends RefCounted

const Form=preload("res://scripts/survival_shapes.gd")
const Inventory=preload("res://scripts/survival_inventory.gd")
const WEAVE=preload("res://assets/maps/winter/scans/plastered_wall_03_Diffuse.jpg")
static var models:={}

static func attach(model: Node3D,code: int,layer:=1) -> void:
	if not is_instance_valid(model): return
	var style:=Inventory.frame(code)
	if model.get_meta("pack_style",0)==style: return
	var rigs:=model.find_children("*","Skeleton3D",true,false)
	if rigs.is_empty(): return
	var rig: Skeleton3D=rigs[0]
	var old:=rig.get_node_or_null("TravelPack")
	if old:
		rig.remove_child(old)
		old.queue_free()
	model.set_meta("pack_style",style)
	if not style or rig.find_bone("Bip01 Spine1")<0: return
	var hook:=BoneAttachment3D.new()
	hook.name="TravelPack"
	rig.add_child(hook)
	hook.bone_name="Bip01 Spine1"
	if not models.has(style): models[style]=make_pack(style)
	var body:=MeshInstance3D.new()
	body.mesh=models[style]
	body.layers=layer
	body.visibility_range_end=65
	hook.add_child(body)
	# Studio spine axes point up, left and back.
	body.transform=Transform3D(Basis(Vector3.DOWN,Vector3.RIGHT,Vector3.BACK),Vector3(.12,0,.169))

static func make_pack(style: int) -> ArrayMesh:
	var root:=Node3D.new()
	var shade: Color=[Color("#af9871"),Color("#809760"),Color("#5391b4"),Color("#bc5536")][style]
	var fabric:=Form.material(shade*1.55)
	fabric.albedo_texture=WEAVE
	fabric.uv1_triplanar=true
	fabric.uv1_scale=Vector3.ONE*4
	var web:=Form.material(Color("#25292a"))
	var trim:=Form.material(shade*.65)
	var buckle:=Form.material(Color("#a99167"),.62,.4)
	var width: float=[.30,.316,.40,.355][style]
	var h: float=[.37,.41,.294,.46][style]
	Form.rounded(root,Vector3.ZERO,Vector3(width,h,.18),.071,fabric)
	Form.rounded(root,Vector3(0,-h*.18,.093),Vector3(width*.77,h*.49,.079),.035,trim)
	Form.rounded(root,Vector3(0,h*.293,.083),Vector3(width*.90,h*.315,.064),.031,fabric)
	Form.rounded(root,Vector3(0,h*.29,.117),Vector3(.047,.042,.006),.003,buckle).rotation.z=PI*.25
	for side in [-1,1]:
		var x: float=side*width*.293
		Form.rounded(root,Vector3(x,h*.264,.104),Vector3(.028,h*.46,.024),.008,web)
		Form.rounded(root,Vector3(x,h*.166,.119),Vector3(.043,.038,.015),.006,buckle)
		Form.rounded(root,Vector3(x,h*.17,.128),Vector3(.027,.017,.01),.004,web)
		Form.rounded(root,Vector3(side*width*.49,-.04,0),Vector3(.068,h*.52,.128),.03,trim)
		Form.rounded(root,Vector3(side*width*.49,.007,0),Vector3(.072,.024,.13),.011,web)
		# Straps run from the top seam over the shoulder and back under the arm.
		Form.patch(root,5,30,func(u,v):
			var a: float=TAU*v
			return Vector3(side*(.091+.017*sin(a)+.038*(u-.5)),.006+.184*cos(a),-.157-.119*sin(a)),web)
	for j in 3:
		Form.rounded(root,Vector3(0,-h*(.1+j*.105),.133),Vector3(width*.67,.019,.005),.002,web)
	if style==3:
		Form.rail(root,Vector3(-.195,.225,.01),Vector3(.195,.225,.01),.056,trim)
		for x in [-.105,.105]: Form.rail(root,Vector3(x-.014,.225,.01),Vector3(x+.014,.225,.01),.057,web)
	# Batch pieces by material and reuse the resulting mesh for all wearers.
	var mesh:=ArrayMesh.new()
	for mat in [fabric,web,trim,buckle]:
		var st:=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_material(mat)
		for part in root.get_children():
			if part.mesh.surface_get_material(0)==mat: st.append_from(part.mesh,0,part.transform)
		st.commit(mesh)
	root.free()
	return mesh

# The same woven shell as the worn pack, with an articulated top flap.
static func ground_pack(code: int) -> Node3D:
	var node:=Node3D.new()
	node.name="DroppedBackpack"
	var style:=Inventory.frame(code)
	if not models.has(style): models[style]=make_pack(style)
	var body:=MeshInstance3D.new()
	body.mesh=models[style]
	body.name="Shell"
	node.add_child(body)
	var bounds:=body.get_aabb()
	body.position.y=-bounds.position.y
	var lid:=Node3D.new()
	lid.name="Lid"
	node.add_child(lid)
	lid.position=Vector3(0,bounds.size.y-.008,-.073)
	var width: float=[.30,.316,.40,.355][style]
	var band:=Form.material(Color("#25292a"))
	var cloth:=Form.material([Color("#988563"),Color("#647d48"),Color("#437590"),Color("#a5452a")][style])
	cloth.albedo_texture=WEAVE
	cloth.uv1_triplanar=true
	cloth.uv1_scale=Vector3.ONE*4
	Form.rounded(lid,Vector3(0,.01,.082),Vector3(width,.035,.18),.017,cloth)
	Form.rounded(lid,Vector3(0,.036,.067),Vector3(.112,.013,.021),.006,band)
	for x in [-.05,.05]:
		Form.rounded(lid,Vector3(x,.024,.067),Vector3(.015,.024,.02),.005,band)
	return node
