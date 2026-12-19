extends SceneTree

# Run against an exported pack as an external --script to exercise the shipped entry.
const ROLES := {
	"lciay": ["LciayV2Body", "LciayV2Distance", [104996, 38000, 14000]],
	"nina": ["NinaBody", "NinaDistance", [119189, 42869, 15489]],
}
var failed := false

func check(condition: bool, message: String) -> void:
	if not condition:
		failed = true
		push_error(message)

# AnimationPlayer can advance even when the visible mesh stays in bind pose.
func check_rig(model: Node, label: String) -> void:
	var skinned := 0
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if mesh.skin == null:
			continue
		skinned += 1
		check(mesh.get_node_or_null(mesh.skeleton) is Skeleton3D, label + " unbound mesh " + str(mesh.get_path()))
	check(skinned > 0, label + " missing skinned geometry")

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var main: PackedScene = load(ProjectSettings.get_setting("application/run/main_scene"))
	for role: String in ROLES:
		var entry := main.instantiate()
		root.add_child(entry)
		await physics_frame
		var game = entry.get_child(0)
		check(game.menu.stage >= 20 and game.catalog.roles.has(role), role + " missing from release menu")
		if failed:
			quit(1)
			return
		game.menu.team_size = 5
		game.menu.select_team("CT")
		game.menu.select_role(role)
		check_rig(game.menu.model_pivot, role + " preview")
		game.menu.start_requested.emit("objective", game.menu.selected_role)
		while game.phase == "loading":
			await process_frame
		var model: String = "res://assets/catalog/characters/%s/%s_v3.scn" % [role, role]
		check(game.state_by_body.size() == 10 and game.local.role_id == role, role + " did not enter match")
		check(game.role_character.scene_file_path == model, "Unexpected player model for " + role)
		var mesh := game.role_character.find_child(ROLES[role][0], true, false) as MeshInstance3D
		if mesh == null or mesh.skin == null:
			push_error("Missing skinned body for " + role)
			quit(1)
			return
		check_rig(game.role_character, role + " player")
		check_rig(game.viewmodel, role + " first person")
		var lod = mesh.get_node(ROLES[role][1])
		for tier in 3:
			lod.update_distance([2.0, 9.0, 17.0][tier])
			var triangles := 0
			for surface in mesh.mesh.get_surface_count():
				triangles += mesh.mesh.surface_get_array_index_len(surface) / 3
			check(triangles == ROLES[role][2][tier], role + " incorrect LOD " + str(tier))
		check(game.role_animation.get_animation_list().size() == 73, role + " missing animations")
		check(game.role_character.find_child("LciayFloorIK", true, false) != null, role + " missing floor IK")
		for actor in game.state_by_body:
			if actor != game.player and game.state_by_body[actor].team == game.local.team:
				game.state_by_body[actor].role_id = role
				game._bot_visual(actor)
				check_rig(actor.model, role + " bot")
				check(actor.model.scene_file_path == model, "Unexpected Bot model for " + role)
				break
		if role == "lciay":
			game.menu.lciay_base = true
			check(game._character_path() == "res://assets/hd/lciay15_base.glb", "Base-body option")
			game.menu.detailed_hands = false
			check(game._character_path() == "res://assets/catalog/players/lciay.glb", "Standard-quality option")
		print("RELEASE_ROLE ", role, " ", model, " ", ROLES[role][2])
		entry.queue_free()
		await process_frame
		await process_frame
	print("RELEASE_RESULT ", "FAIL" if failed else "PASS")
	quit(1 if failed else 0)
