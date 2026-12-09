extends Node

# Each milestone executable can also be launched from the editor with -- --stage=…
const PROFILES := {"CSCS-Phase2":"2", "CSCS-Phase3":"3", "CSCS-Phase4":"4",
	"CSCS-Phase5A":"5a","CSCS-Phase5B":"5b","CSCS-Phase5":"5",
	"CSCS-Phase6":"6","CSCS-Phase7":"7","CSCS-Phase8":"8","CSCS-Phase9":"9","CSCS-Phase10":"10","CSCS-Phase11":"11","CSCS-Phase12":"12","CSCS-Phase13":"13","CSCS-Phase14":"14","CSCS-Phase15":"15"}

func _ready() -> void:
	var executable := OS.get_executable_path().get_file().get_basename()
	var stage := str(PROFILES.get(executable,"15"))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--stage="): stage = arg.trim_prefix("--stage=").to_lower()
		if arg == "--practice" or arg.begins_with("--role=") or arg.begins_with("--weapon="):
			stage = "2"
	if stage == "2":
		add_child(load("res://scenes/main.tscn").instantiate())
		return
	var game = load("res://scenes/match.tscn").instantiate()
	game.stage = stage
	add_child(game)
