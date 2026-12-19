extends RefCounted

const FALLS = preload("res://assets/effects/falls.res")
const NORMAL := ["death1","death2","death3","left","right","back","forward","gutshot"]

# Older scenes omitted the then-default ".." skeleton path. On 4.8 this
# loads as an empty path, leaving the mesh in bind pose even as bones move.
static func instantiate_model(scene: PackedScene) -> Node3D:
	var model := scene.instantiate() as Node3D
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if mesh.skin != null and mesh.skeleton.is_empty() and mesh.get_parent() is Skeleton3D:
			mesh.skeleton = ^".."
	return model


# Keep the actor's own leg cycle and replace only the upper body.
static func stride(player: AnimationPlayer, gait: String, aim: String) -> String:
	if not player or not player.has_animation(gait) or not player.has_animation(aim): return gait
	if not aim.begins_with("ref_aim_"): return gait
	var key := gait + "_" + aim
	if player.has_animation(key): return key
	var motion := player.get_animation(gait).duplicate() as Animation
	var stance := player.get_animation(aim)
	for i in motion.get_track_count():
		var path := motion.track_get_path(i)
		var bone := path.get_concatenated_subnames()
		if bone == "Bip01" or bone.contains("Pelvis") or bone.contains("Thigh") or bone.contains("Calf") or bone.contains("Foot") or bone.contains("Toe") or bone.contains("Knee"): continue
		var source := stance.find_track(path,motion.track_get_type(i))
		if source < 0 or not stance.track_get_key_count(source): continue
		var pose = stance.track_get_key_value(source,0)
		for k in motion.track_get_key_count(i): motion.track_set_key_value(i,k,pose)
	motion.loop_mode = Animation.LOOP_LINEAR
	player.get_animation_library("").add_animation(key,motion)
	return key

static func fall(player: AnimationPlayer, choice: String) -> String:
	if not player or not player.has_animation("death1"): return "death1"
	if player.has_animation(choice): return choice
	var base := player.get_animation("death1")
	var clip := FALLS.get_animation(choice).duplicate() as Animation
	# Studio imports use a different skeleton path per character. Retain local
	# bone lengths for non-root joints on the remeshed characters.
	var bones := {}
	for i in base.get_track_count():
		var path := base.track_get_path(i)
		bones[path.get_concatenated_subnames()] = path
	for i in range(clip.get_track_count()-1,-1,-1):
		var bone := clip.track_get_path(i).get_concatenated_subnames()
		if not bones.has(bone):
			clip.remove_track(i)
			continue
		clip.track_set_path(i,bones[bone])
		if bone != "Bip01" and clip.track_get_type(i) == Animation.TYPE_POSITION_3D:
			var rest := base.find_track(bones[bone],Animation.TYPE_POSITION_3D)
			if rest >= 0:
				for k in clip.track_get_key_count(i): clip.track_set_key_value(i,k,base.track_get_key_value(rest,0))
	clip.loop_mode = Animation.LOOP_NONE
	player.get_animation_library("").add_animation(choice,clip)
	return choice

# Retarget only matching rotation tracks. Keep the remesh's bind offsets and helpers.
static var male_libraries := {}

static func male_pose(model: Node3D, asset: String) -> void:
	if asset not in ["gign_v3","gsg9_v3"]: return
	var target := model.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
	if male_libraries.has(asset):
		target.remove_animation_library("")
		target.add_animation_library("",male_libraries[asset])
		return
	var original := (load("res://assets/catalog/players/"+asset.trim_suffix("_v3")+".glb") as PackedScene).instantiate()
	var source := original.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
	var library := AnimationLibrary.new()
	for key in target.get_animation_list():
		var clip := target.get_animation(key)
		if source.has_animation(key):
			clip = clip.duplicate()
			var male := source.get_animation(key)
			var rotations := {}
			for i in male.get_track_count():
				if male.track_get_type(i) == Animation.TYPE_ROTATION_3D:
					rotations[male.track_get_path(i).get_concatenated_subnames()] = i
			for i in clip.get_track_count():
				if clip.track_get_type(i) != Animation.TYPE_ROTATION_3D: continue
				var bone := clip.track_get_path(i).get_concatenated_subnames()
				if not rotations.has(bone): continue
				for k in clip.track_get_key_count(i):
					var t := clip.track_get_key_time(i,k) * male.length / clip.length
					clip.track_set_key_value(i,k,male.rotation_track_interpolate(rotations[bone],t))
		library.add_animation(key,clip)
	target.remove_animation_library("")
	target.add_animation_library("",library)
	male_libraries[asset] = library
	original.free()
