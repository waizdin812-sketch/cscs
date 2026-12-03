extends "res://tmp/phase11/rework/renders/match_view.gd"

# Reuses the released character, its real shoe support vertices and the map collision.
# Only this comparison scene instantiates the translucent contact patches.
const FOLDER := "res://tmp/phase11/rework/lighting/"
var rows := []
var contact_shader := Shader.new()
var sampled_gaps := []

func place_actor():
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var graph: AStar3D = game.routes.graph
	for point in graph.get_point_ids():
		var p := graph.get_point_position(point)
		var floor_hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP,p-Vector3.UP*1.8,1))
		if floor_hit.is_empty() or floor_hit.normal.y < .99: continue
		var ground: Vector3 = floor_hit.position
		var clear := true
		for i in 8:
			var axis := Vector3.FORWARD.rotated(Vector3.UP,TAU*i/8.)
			var q := ground+axis*.75
			var edge := space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP,q-Vector3.UP,1))
			var eye := ground+Vector3.UP*.65
			if edge.is_empty() or absf(edge.position.y-ground.y)>.02 or not space.intersect_ray(PhysicsRayQueryParameters3D.create(eye,eye+axis*2.3,1)).is_empty():
				clear=false
				break
		if clear:
			stage_point=ground+Vector3.UP*.015
			toward=Vector3.FORWARD
			return
	check(false,"Find level open pavement for both shoes")

func support(ik, leg: Dictionary, region: String) -> Dictionary:
	var sk: Skeleton3D = ik.get_skeleton()
	var foot := sk.get_bone_global_pose(leg.ankle)
	var toe: Transform3D = ik._toe_delta(sk,leg,foot)
	var world_foot := sk.global_transform * foot
	var vertices: PackedVector3Array = leg[region]
	var weights: PackedFloat32Array = leg[region+"_weights"]
	var points := PackedVector3Array()
	var center := Vector3.ZERO
	for i in vertices.size():
		var point := world_foot * vertices[i].lerp(toe * vertices[i], weights[i])
		points.append(point)
		center += point
	center /= points.size()
	var cast := PhysicsRayQueryParameters3D.create(center + Vector3.UP*.25, center - Vector3.UP*.8, 1)
	var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(cast)
	check(not hit.is_empty(), "No floor under "+region)
	if hit.is_empty(): return {}
	var plane := Plane(hit.normal,hit.position)
	var gap := INF
	for point in points:
		gap = minf(gap, plane.distance_to(point))
	return {"position":hit.position, "normal":hit.normal, "gap":maxf(0,gap)}

func add_patches(patches: Node3D, ik) -> Array:
	var gaps := []
	for leg: Dictionary in ik.legs:
		var heel := support(ik,leg,"heel")
		var sole := support(ik,leg,"sole")
		if heel.is_empty() or sole.is_empty(): continue
		var axis: Vector3 = sole.position - heel.position
		for datum: Dictionary in [heel,sole]:
			var is_heel: bool = datum == heel
			var gap: float = datum.gap
			gaps.append(snappedf(gap*1000,0.1))
			var fade := 1.0-smoothstep(.005,.21,gap)
			if fade < .01: continue
			var surface := PlaneMesh.new()
			var base_size := Vector2(.12,.15) if is_heel else Vector2(.165,.24)
			surface.size = base_size + Vector2.ONE*gap*.62
			var material := ShaderMaterial.new()
			material.shader = contact_shader
			material.set_shader_parameter("strength", .48*fade)
			surface.material = material
			var patch := MeshInstance3D.new()
			patch.mesh = surface
			patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			patches.add_child(patch)
			var y: Vector3 = datum.normal
			var z := axis.slide(y).normalized()
			patch.global_transform = Transform3D(Basis(y.cross(z),y,z), datum.position+y*.001)
	return gaps

func take(view_id: String, _distance: float, _y: float, _fov: float, variant: String):
	if variant != "current" or view_id != "body": return
	contact_shader.code = """shader_type spatial;
	render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
	uniform float strength;
	void fragment(){
		float r = length((UV-.5)*2.0);
		ALBEDO = vec3(.032,.024,.018);
		ALPHA = strength*(1.0-smoothstep(.04,1.,r));
	}"""
	var anim: AnimationPlayer = game.role_animation
	var ik = game.role_character.find_children("LciayFloorIK","SkeletonModifier3D",true,false)[0]
	for i in 4:
		await physics_frame
		game.player.velocity = Vector3.DOWN
		game.player.move_and_slide()
	check(game.player.is_on_floor(),"Ground the actor on the map")
	var focus := stage_point + Vector3.UP*.15
	var view := (toward+toward.cross(Vector3.UP)*.85+Vector3.UP*.55).normalized()
	cam.fov=36
	cam.look_at_from_position(focus+view*1.75,focus)
	cam.current=true
	game.crosshair.hide()
	for clip: String in ["ref_aim_carbine","walk"]:
		anim.play(clip,0)
		anim.seek(anim.current_animation_length*(.34 if clip=="walk" else 0.),true)
		anim.advance(0)
		for i in 3: await process_frame
		var patches := Node3D.new()
		game.add_child(patches)
		ik.sample_wait=0
		ik._physics_process(.1)
		sampled_gaps=[]
		ik.modification_processed.connect(func(): sampled_gaps=add_patches(patches,ik),CONNECT_ONE_SHOT)
		anim.advance(0)
		await process_frame
		await RenderingServer.frame_post_draw
		check(sampled_gaps.size()==4,"Sample both pairs of shoe supports after floor IK")
		for on: bool in [false,true]:
			patches.visible=on
			await process_frame
			await RenderingServer.frame_post_draw
			var name_ := clip + ("_on" if on else "_off") + ".png"
			check(root.get_texture().get_image().save_png(FOLDER+name_)==OK,"Screenshot "+name_)
		rows.append({"clip":clip, "right_heel_sole_left_heel_sole_mm":sampled_gaps})
		patches.free()
	var out := FileAccess.open(FOLDER+"鞋底取样.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"map":"cf_dust","poses":rows,"failures":failures}, "  "))
