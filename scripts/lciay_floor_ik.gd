extends SkeletonModifier3D

# Adjust only the visual thigh/calf/foot chain after the Studio animation mixer.
# Collision, pelvis, spine, weapon attachment and original animation keys stay in
# their own coordinate systems. The same modifier survives an ArrayMesh LOD swap.
const CONTACT := preload("res://scripts/lciay_pump_supports.gd")
const GROUND_CLIPS := ["walk","run","crouch_idle","crouchrun"]
const CLEARANCE := 0.0016
const MAX_STEP := 0.458
const RAY_MARGIN := 0.06
const STANCE_DROP := 0.105

var actor: CharacterBody3D
var animation: AnimationPlayer
var studio_floor := false
var legs: Array[Dictionary] = []
var anchor_frames := {}
var sample_wait := 0.0
var sampled_clip := ""
var planted := {}
var planted_clip := ""
var planted_transform := Transform3D.IDENTITY
var corrections := Vector2.ZERO
var contour_meshes: Array[MeshInstance3D] = []

static func attach(character: Node3D, studio := false, barefoot := false) -> SkeletonModifier3D:
	var skeletons := character.find_children("*","Skeleton3D",true,false)
	var animations := character.find_children("*","AnimationPlayer",true,false)
	if skeletons.is_empty() or animations.is_empty(): return null
	var skeleton := skeletons[0] as Skeleton3D
	var modifier = new()
	modifier.name = "LciayFloorIK"
	modifier.studio_floor = studio
	modifier.actor = character.get_parent() as CharacterBody3D
	modifier.animation = animations[0]
	for mesh: MeshInstance3D in character.find_children("*", "MeshInstance3D", true, false):
		var array_mesh := mesh.mesh as ArrayMesh
		if (array_mesh != null and array_mesh.get_blend_shape_count() > 0) or mesh.name == "LciayDistanceMesh":
			modifier.contour_meshes.append(mesh)
	for i in skeleton.get_bone_count():
		var name_ := skeleton.get_bone_name(i)
		if not name_.begins_with("LegCage__"): continue
		var fields := name_.split("__")
		var driver := skeleton.find_bone(fields[2])
		if driver < 0:
			push_error("Missing leg anchor driver " + fields[2])
			continue
		var group := Vector2i(driver, int(fields[1] == "inverse"))
		if not modifier.anchor_frames.has(group):
			modifier.anchor_frames[group] = []
		modifier.anchor_frames[group].append(i)
	var source: Dictionary = CONTACT.DATA
	for prefix in ["R","L"]:
		var leg := {}
		leg["contour"] = StringName(prefix + "_Knee_Contour")
		for pair in [["hip","Thigh"],["knee","Calf"],["ankle","Foot"]]:
			leg[pair[0]]=skeleton.find_bone("Bip01 "+prefix+" "+pair[1])
			if leg[pair[0]]<0:
				modifier.free()
				return null
		leg["bend_frames"] = []
		var knee_rest := skeleton.get_bone_rest(leg.knee)
		leg["bend_rest"] = knee_rest.basis.get_rotation_quaternion()
		leg["bend_axis"] = (knee_rest * skeleton.get_bone_rest(leg.ankle).origin).normalized()
		for percent in [0,25,50,75,100]:
			var helper := skeleton.find_bone("%s_Knee_Bend_%d" % [prefix,percent])
			if helper < 0: continue
			var fraction: float = percent * .01
			# Inverse smoothstep locates each frame's section on the bind axis.
			var axial := -.280 * sin(asin(1 - 2 * fraction) / 3)
			leg.bend_frames.append({"bone":helper,"fraction":fraction,"axial":axial})
		leg["toe"] = skeleton.find_bone("Bip01 "+prefix+" Toe0")
		if leg.toe >= 0:
			leg["foot_to_rest_toe"] = skeleton.get_bone_global_rest(leg.toe).affine_inverse() * skeleton.get_bone_global_rest(leg.ankle)
		for key in ["heel","sole"]:
			var points := PackedVector3Array()
			var toe_weights := PackedFloat32Array()
			for p in source[prefix+key]:
				points.append(Vector3(p[0],p[1],p[2]))
				toe_weights.append(p[3])
			leg[key]=points
			leg[key+"_weights"]=toe_weights
			leg[key+"_center"]=source[prefix+key+"_probe"]
			leg[key+"_toe_probe"]=source[prefix+key+"_toe_probe"]
			if barefoot:
				var ankle_inverse := skeleton.get_bone_global_rest(leg.ankle).affine_inverse()
				var support := PackedVector3Array()
				var weights := PackedFloat32Array()
				var center := Vector3.ZERO
				var toe_center := Vector4.ZERO
				var side := 1.0 if prefix == "L" else -1.0
				var foot_skin := character.find_child("Skin", true, false) as MeshInstance3D
				var surface := 2 if prefix == "L" else 3
				var arrays := foot_skin.mesh.surface_get_arrays(surface)
				var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
				# Keep the lowest skinned vertex of each sole cell. Include toe tips
				# and heel edges so a pitched foot still has a real support point.
				var cells := {}
				for vertex in vertices:
					if vertex.y > .035 or (vertex.z < -.018) != (key == "heel"):
						continue
					var cell := Vector2i(floori(vertex.x*100), floori(vertex.z*100))
					if not cells.has(cell) or vertex.y < cells[cell].y:
						cells[cell] = vertex
				for vertex: Vector3 in cells.values():
					var point := ankle_inverse * vertex
					var weight := .68*smoothstep(.042,.100,vertex.z) if side > 0 else 0.0
					support.append(point)
					weights.append(weight)
					center += point
					toe_center += Vector4(point.x,point.y,point.z,1.0)*weight
				leg[key] = support
				leg[key+"_center"] = center / support.size()
				leg[key+"_weights"] = weights
				leg[key+"_toe_probe"] = toe_center / support.size()
			leg[key+"_axis"]=Vector3.INF
			leg[key+"_toe_axis"]=Vector3.INF
			leg[key+"_toe_offset"]=INF
			leg[key+"_support"]=0.0
		leg["planes"]=[]
		modifier.legs.append(leg)
	skeleton.add_child(modifier)
	return modifier

func _stance(clip: String) -> bool:
	return clip=="idle1" or clip=="crouch_idle" or clip.begins_with("ref_aim_") or clip.begins_with("ref_shoot_") or clip.begins_with("ref_reload_")

func _eligible() -> bool:
	if not is_visible_in_tree() or not is_instance_valid(animation) or not animation.active:return false
	var clip := animation.current_animation
	return (clip in GROUND_CLIPS or _stance(clip)) and (studio_floor or (is_instance_valid(actor) and actor.is_on_floor()))

func _toe_delta(sk: Skeleton3D, leg: Dictionary, foot: Transform3D) -> Transform3D:
	if leg.toe < 0: return Transform3D.IDENTITY
	return foot.affine_inverse() * sk.get_bone_global_pose(leg.toe) * leg.foot_to_rest_toe

func _physics_process(delta: float) -> void:
	if not is_instance_valid(actor) or not _eligible():
		if sampled_clip!="":
			for leg in legs: leg.planes=[]
			sampled_clip=""
		return
	sample_wait-=delta
	var clip := animation.current_animation
	if sample_wait>0 and sampled_clip==clip:return
	sample_wait=.065
	sampled_clip=clip
	var sk := get_skeleton()
	for leg in legs:
		var pose := sk.get_bone_global_pose(leg.ankle)
		var foot := sk.global_transform * pose
		var toe := _toe_delta(sk, leg, pose)
		var planes := []
		for region in ["heel","sole"]:
			var moment: Vector4 = leg[region+"_toe_probe"]
			var weighted := Vector3(moment.x,moment.y,moment.z)
			var local: Vector3 = leg[region+"_center"] + toe.basis*weighted - weighted + toe.origin*moment.w
			var center := foot*local
			var start := Vector3(center.x,actor.global_position.y+MAX_STEP+RAY_MARGIN,center.z)
			var end := Vector3(center.x,actor.global_position.y-MAX_STEP-RAY_MARGIN,center.z)
			var ray := PhysicsRayQueryParameters3D.create(start,end,1,[actor.get_rid()])
			var hit := actor.get_world_3d().direct_space_state.intersect_ray(ray)
			planes.append(Plane(hit.normal,hit.position) if not hit.is_empty() and hit.normal.y>.50 else null)
		leg.planes=planes

func _body_plane() -> Plane:
	if studio_floor: return Plane(Vector3.UP,0)
	var normal := actor.get_floor_normal()
	return Plane(normal if normal.y>.50 else Vector3.UP,actor.global_position)

# Pull the intermediate sleeve frames toward the two rigid arm segments.
# The wrist and attachment bones retain the authored pose.
func _elbows(sk: Skeleton3D) -> void:
	for side in ["L","R"]:
		var prefix: String = side + "_Elbow_Bend_"
		var start := sk.find_bone(prefix+"0")
		var end := sk.find_bone(prefix+"100")
		if start < 0 or end < 0: continue
		var a := sk.get_bone_global_pose(start)
		var b := sk.get_bone_global_pose(end)
		for step in [25,50,75]:
			var index := sk.find_bone(prefix+str(step))
			if index < 0: continue
			var pose := sk.get_bone_global_pose(index)
			pose.origin = a.origin
			pose.basis = a.basis if step == 25 else b.basis
			sk.set_bone_global_pose(index,pose)

func _process_modification() -> void:
	if not is_inside_tree() or not is_instance_valid(actor) or not actor.is_inside_tree(): return
	if not get_skeleton() or not get_skeleton().is_inside_tree(): return
	if animation and animation.current_animation.contains("ref_"):
		_elbows(get_skeleton())
	corrections=Vector2.ZERO
	var sk := get_skeleton()
	var stationary := not studio_floor and _eligible() and sampled_clip == animation.current_animation and (
		sampled_clip in ["idle1","crouch_idle"] or sampled_clip.begins_with("ref_aim_") or sampled_clip.begins_with("duck_ref_aim_"))
	if not stationary or planted_clip != sampled_clip or planted_transform.origin.distance_to(actor.global_position) > .005 or not planted_transform.basis.is_equal_approx(actor.global_basis):
		planted.clear()
	if planted.is_empty():
		apply_floor()
		if stationary:
			planted_transform = actor.global_transform
			planted_clip = sampled_clip
			for leg in legs:
				for bone: int in [leg.hip,leg.knee,leg.ankle,leg.toe]:
					if bone >= 0: planted[bone] = sk.get_bone_global_pose(bone)
	else:
		# Reuse the solved stance in skeleton space while the upper body animates.
		for bone: int in planted:
			sk.set_bone_global_pose(bone, planted[bone])
	# Foot planting and animation mixing can rotate the source frame after
	# playback. Make each anchor share that frame's final orientation.
	for leg in legs:
		if not leg.bend_frames.is_empty():
			_update_knee_frames(sk, leg)
	for group: Vector2i in anchor_frames:
		var rotation := sk.get_bone_pose_rotation(group.x)
		if group.y: rotation = rotation.inverse()
		for bone: int in anchor_frames[group]:
			if absf(sk.get_bone_pose_rotation(bone).dot(rotation)) < 0.9999999:
				sk.set_bone_pose_rotation(bone, rotation)

func apply_floor() -> void:
	if not _eligible():return
	var sk := get_skeleton()
	for i in legs.size():
		var leg := legs[i]
		var foot := sk.get_bone_global_pose(leg.ankle)
		var world_foot := sk.global_transform*foot
		var toe_delta := _toe_delta(sk, leg, foot)
		var lift := -INF
		for region in ["heel","sole"]:
			var plane_index:=0 if region=="heel" else 1
			if leg.planes.size()==2 and leg.planes[plane_index]==null:continue
			var floor:Plane=leg.planes[plane_index] if leg.planes.size()==2 else _body_plane()
			var support: PackedVector3Array=leg[region]
			# Transform the plane into ankle and animated toe space. Affine
			# interpolation of signed distances is exact for two-bone skinning.
			var axis := world_foot.basis.transposed()*floor.normal
			var toe_axis := toe_delta.basis.transposed()*axis
			var toe_offset := axis.dot(toe_delta.origin)
			var lowest: float = leg[region+"_support"]
			var previous: Vector3 = leg[region+"_axis"]
			var previous_toe: Vector3 = leg[region+"_toe_axis"]
			if axis.distance_squared_to(previous)>1.e-8 or toe_axis.distance_squared_to(previous_toe)>1.e-8 or absf(toe_offset-leg[region+"_toe_offset"])>1.e-6:
				lowest = INF
				var weights: PackedFloat32Array = leg[region+"_weights"]
				for j in support.size():
					var vertex := support[j]
					var depth := axis.dot(vertex)
					if weights[j] > 0:
						depth = lerpf(depth,toe_axis.dot(vertex)+toe_offset,weights[j])
					lowest = minf(lowest,depth)
				leg[region+"_axis"]=axis
				leg[region+"_toe_axis"]=toe_axis
				leg[region+"_toe_offset"]=toe_offset
				leg[region+"_support"]=lowest
			var distance := floor.distance_to(world_foot.origin)+lowest
			lift=maxf(lift,(CLEARANCE-distance)/floor.normal.y)
		if not is_finite(lift) or absf(lift)<.00005:continue
		# Only planted, grounded stances settle to a surface below the sole.
		# Walking/running swing heights and a dangling shoe beyond a ledge survive.
		if lift<0.0 and (not _stance(animation.current_animation) or lift < -STANCE_DROP):continue
		var hip := sk.get_bone_global_pose(leg.hip)
		var knee := sk.get_bone_global_pose(leg.knee)
		var target := foot.origin+sk.global_basis.inverse()*Vector3.UP*lift
		_solve(sk,leg,hip,knee,foot,target)
		corrections[i]=(sk.global_transform*sk.get_bone_global_pose(leg.ankle).origin).y-world_foot.origin.y

func _solve(sk: Skeleton3D,leg: Dictionary,hip: Transform3D,knee: Transform3D,foot: Transform3D,target: Vector3) -> void:
	var upper := knee.origin-hip.origin
	var lower := foot.origin-knee.origin
	var upper_length := upper.length()
	var lower_length := lower.length()
	var direction := (target-hip.origin).normalized()
	var reach := clampf(hip.origin.distance_to(target),absf(upper_length-lower_length)+.00001,upper_length+lower_length-.00001)
	var forward := (upper_length*upper_length+reach*reach-lower_length*lower_length)/(2*reach)
	var bend := sqrt(maxf(0,upper_length*upper_length-forward*forward))
	var pole := upper-direction*upper.dot(direction)
	if pole.length_squared()<1.e-10:
		pole=Vector3.FORWARD.slide(direction)
		if pole.length_squared()<1.e-10:pole=Vector3.RIGHT.slide(direction)
	var new_knee := hip.origin+direction*forward+pole.normalized()*bend
	var ankle := hip.origin+direction*reach
	hip.basis=Basis(Quaternion(upper.normalized(),(new_knee-hip.origin).normalized()))*hip.basis
	knee.basis=Basis(Quaternion(lower.normalized(),(ankle-new_knee).normalized()))*knee.basis
	knee.origin=new_knee
	foot.origin=ankle
	sk.set_bone_global_pose(leg.hip,hip)
	sk.set_bone_global_pose(leg.knee,knee)
	sk.set_bone_global_pose(leg.ankle,foot)

func _update_knee_frames(sk: Skeleton3D, leg: Dictionary) -> void:
	# Recompute after playback and contact adjustment. Some imported clips
	# omit constant helper channels, so a prior pose must never drive the bend.
	var rest: Quaternion = leg.bend_rest
	var axis: Vector3 = leg.bend_axis
	var posed := sk.get_bone_pose_rotation(leg.knee)
	var knee_pos := sk.get_bone_pose_position(leg.knee)
	var distal := (posed * rest.inverse()) * axis
	# Use the same short quadratic centreline as the clip baker in lciay_joints.py.
	var half := .43 * .140
	var flexion := rad_to_deg(axis.angle_to(distal))
	var contour_weight := smoothstep(68.0, 94.0, flexion)
	for instance in contour_meshes:
		var mesh := instance.mesh as ArrayMesh
		if mesh == null: continue
		for i in mesh.get_blend_shape_count():
			if mesh.get_blend_shape_name(i) == leg.contour:
				instance.set_blend_shape_value(i, contour_weight)
	var amount := .72 - .10 * smoothstep(111.0,122.0,flexion)
	var contact := .030 * smoothstep(114.0,135.0,flexion)
	var cosine := axis.dot(distal)
	for frame in leg.bend_frames:
		var middle := rest.slerp(posed,frame.fraction)
		var axial: float = frame.axial
		var u := clampf((axial + half) / (2 * half),0,1)
		var centre := half * (u*u*distal - (1-u)*(1-u)*axis)
		centre += minf(axial+half,0)*axis + maxf(axial-half,0)*distal
		var shift := amount * (centre - axial * ((middle * rest.inverse()) * axis))
		var away := (axis*cosine - distal) if frame.fraction < .5 else (axis - distal*cosine)
		if frame.fraction == 0.0 or frame.fraction == 1.0:
			shift = away.normalized() * contact
		elif frame.fraction != .5:
			shift += away.normalized() * (.45 * contact)
		sk.set_bone_pose_position(frame.bone,knee_pos+shift)
		sk.set_bone_pose_rotation(frame.bone,middle)
