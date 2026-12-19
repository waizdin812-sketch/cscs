extends RefCounted

const Form=preload("res://scripts/survival_shapes.gd")
const DURATION:=5.0
var hands: Node3D
var rig: Skeleton3D
var spoon: Node3D
var start:=Vector3.ZERO
var idle:=[]
var initial_yaw:=0.0
var phase:=0.0

func setup(room,role) -> void:
	rig=room.avatar.find_child("*Skeleton*",true,false) as Skeleton3D
	if not rig:
		var rigs=room.avatar.find_children("*","Skeleton3D",true,false)
		if rigs: rig=rigs[0]
	var path: String=room.menu.catalog.weapons.knife.view[str(int(role.hand))]
	hands = preload("res://scripts/studio_pose.gd").instantiate_model(load(path))
	room.cam.add_child(hands)
	hands.basis=Basis(Vector3.FORWARD,Vector3.UP,Vector3.RIGHT)
	var mask:=ShaderMaterial.new()
	mask.shader=Shader.new()
	mask.shader.code="shader_type spatial; void fragment(){discard;}"
	for mesh in hands.find_children("*","MeshInstance3D",true,false):
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mesh.mesh.get_surface_count():
			var m=mesh.mesh.surface_get_material(i)
			if not m or not m.resource_name.to_lower().contains("hand"): mesh.set_surface_override_material(i,mask)
	var anims=hands.find_children("*","AnimationPlayer",true,false)
	if anims and anims[0].has_animation("idle"): anims[0].play("idle")
	spoon=Node3D.new()
	room.world.add_child(spoon)
	var wood=Form.material(Color("#ad7545"))
	Form.rail(spoon,Vector3.ZERO,Vector3.UP*.35,.009,wood,.014)
	Form.rounded(spoon,Vector3.ZERO,Vector3(.064,.085,.019),.009,wood)
	spoon.hide()

func walk(delta: float,moving: bool) -> void:
	phase+=delta*(9 if moving else 2)
	hands.position=Vector3(.012*sin(phase),-.046+.006*cos(phase*2),-.01)

func begin(room) -> void:
	start=room.cam.position-Vector3.UP*.686
	initial_yaw=room.cam.rotation.y+PI*.5
	room.avatar.show()
	room.follow.current=true
	hands.hide()
	var role=room.menu.catalog.roles[room.menu.selected_role]
	if room.motion:
		room.motion.play(role.animations.get("idle","idle1"))
		room.motion.advance(0)
		room.motion.pause()
	idle.clear()
	if rig:
		for i in rig.get_bone_count(): idle.append(rig.get_bone_pose_rotation(i))
	room.busy=DURATION
	pose(room)

func point(joint: String,tip: String,direction: Vector3,weight: float) -> void:
	var a:=rig.find_bone("Bip01 "+joint)
	var b:=rig.find_bone("Bip01 "+tip)
	if a<0 or b<0: return
	var pose:=rig.get_bone_global_pose(a)
	var from:=(rig.get_bone_global_pose(b).origin-pose.origin).normalized()
	var to:=(rig.global_basis.inverse()*direction).normalized()
	pose.basis=Basis(Quaternion.IDENTITY.slerp(Quaternion(from,to),weight))*pose.basis
	rig.set_bone_global_pose(a,pose)

func stir_arm(handle: Vector3,blend: float) -> void:
	var a:=rig.find_bone("Bip01 R UpperArm")
	var b:=rig.find_bone("Bip01 R Forearm")
	var c:=rig.find_bone("Bip01 R Hand")
	if mini(a,mini(b,c))<0: return
	var start_pos:=rig.global_transform*rig.get_bone_global_pose(a).origin
	var elbow:=rig.global_transform*rig.get_bone_global_pose(b).origin
	var wrist:=rig.global_transform*rig.get_bone_global_pose(c).origin
	var upper:=elbow.distance_to(start_pos)
	var lower:=elbow.distance_to(wrist)
	var axis:=start_pos.direction_to(handle)
	var d:=clampf(start_pos.distance_to(handle),absf(upper-lower)+.001,upper+lower-.001)
	var along:=(d*d+upper*upper-lower*lower)/(2*d)
	var pole:=Vector3(.6,-1,0).slide(axis).normalized()
	var offset:=axis*along+pole*sqrt(maxf(0,upper*upper-along*along))
	point("R UpperArm","R Forearm",offset,blend)
	point("R Forearm","R Hand",axis*d-offset,blend)

func pose(room) -> void:
	var t: float=DURATION-room.busy
	var reach:=smoothstep(0,.95,t)*smoothstep(0,.95,room.busy)
	var amount:=smoothstep(.85,1.9,t)*smoothstep(.85,1.9,room.busy)
	var body: Node3D=room.avatar
	if rig:
		for i in idle.size(): rig.set_bone_pose_rotation(i,idle[i])
	if room.activity=="坐下":
		var chair: Vector3=room.furniture["椅子"]
		body.position=start.lerp(chair+Vector3(0,.93,0),reach)-Vector3.UP*.37*amount
		body.rotation=Vector3(0,lerp_angle(initial_yaw,0,reach),0)
		if rig:
			for side in ["L","R"]:
				point(side+" Thigh",side+" Calf",Vector3.LEFT,amount)
				point(side+" Calf",side+" Foot",Vector3.DOWN,amount)
				point(side+" UpperArm",side+" Forearm",Vector3.DOWN,amount)
				point(side+" Forearm",side+" Hand",Vector3.LEFT,amount)
		room.follow.position=(chair+Vector3(-1.73,1.46,1.58)).clamp(Vector3(-4,1,-3.6),Vector3(4,2.6,3.6))
		room.follow.look_at(chair+Vector3.UP*.84)
	elif room.activity=="休息":
		var bed: Vector3=room.furniture["床"]
		var sit:=smoothstep(.45,1.1,t)*smoothstep(.45,1.1,room.busy)
		body.position=start.lerp(bed+Vector3(.08,.91,.77),reach).lerp(bed+Vector3(.02,.89,.34),amount)
		body.position.y+=.11*sin(amount*PI)+.006*sin(t*4)*amount
		body.rotation=Vector3(0,lerp_angle(initial_yaw,-PI*.5,reach)*(1-amount),amount*PI*.5)
		if rig:
			for side in ["L","R"]:
				var sign_: float=1 if side=="R" else -1
				point(side+" Thigh",side+" Calf",Vector3(0,-.15,1).lerp(Vector3(1,.09,sign_*.09),amount),sit)
				point(side+" Calf",side+" Foot",Vector3.DOWN.lerp(Vector3(1,-.09,0),amount),sit)
				point(side+" UpperArm",side+" Forearm",Vector3(1,.02,sign_*.16),amount)
				point(side+" Forearm",side+" Hand",Vector3(.55,.55,-sign_),amount)
		room.follow.position=bed+Vector3(1.81,2.38,2.14)
		room.follow.look_at(bed+Vector3(0,.98,.3))
	else:
		var hob: Vector3=room.furniture["灶台"]+Vector3(.21,1.24,.19)
		body.position=start.lerp(hob+Vector3(-.18,-.326,.48),reach)
		body.rotation=Vector3(0,lerp_angle(initial_yaw,PI*.5,reach),0)
		var stir:=Vector3(.085*sin(t*5),0,.085*cos(t*5))
		var lid:=room.world.find_child("PotLid",true,false) as Node3D
		if lid:
			lid.position=Vector3(-.42*amount,.17*sin(amount*PI)-.22*amount,0)
		spoon.visible=amount>.25
		spoon.position=hob+stir-Vector3.UP*.025
		spoon.rotation=Vector3(.44,-.06*sin(t*4),.16*sin(t*5))
		if rig:
			stir_arm(spoon.to_global(Vector3.UP*.21)+Vector3.BACK*.05,amount)
			for side in ["L","R"]:
				point(side+" Thigh",side+" Calf",Vector3(0,-1,-.09),amount)
				point(side+" Calf",side+" Foot",Vector3(0,-1,.1),amount)
			point("L UpperArm","L Forearm",Vector3(-.2,-.5,-.2),amount)
			point("L Forearm","L Hand",Vector3(.16,.15,-.38),amount)
		room.follow.position=hob+Vector3(1.02,1.06,.92)
		room.follow.look_at(hob+Vector3(-.13,.03,.32))
	if room.busy<=0:
		spoon.hide()
		if room.motion: room.motion.play()
		room.update_avatar(false)
