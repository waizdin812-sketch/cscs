extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	for path in ["res://assets/catalog/players/gsg9.glb","res://assets/catalog/characters/gsg9/gsg9_v3.scn","res://assets/catalog/characters/gign/gign_v3.scn",preload("res://assets/catalog/characters/character_models.gd").NINA]:
		var model = load(path).instantiate()
		root.add_child(model)
		preload("res://scripts/studio_pose.gd").male_pose(model,path.get_file().get_basename())
		var mesh = model.find_children("*","MeshInstance3D",true,false)[0]
		var original = mesh.mesh
		var parts = preload("res://scripts/detached_part.gd")
		for limb in ["head","left_arm","right_arm","left_leg","right_leg","waist"]:
			var part = parts.detach(model,model,Vector3.RIGHT,limb)
			print(path," ",limb," ",part!=null)
			assert(part!=null)
		assert(mesh.mesh != original)
		parts.restore(model)
		assert(mesh.mesh == original)
		print("PART PASS ",path)
		model.free()
	quit()
