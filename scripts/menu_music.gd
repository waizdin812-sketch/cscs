extends AudioStreamPlayer

const SETTINGS_PATH := "user://audio.cfg"
const DEFAULT_VOLUME := 0.42

var level := DEFAULT_VOLUME
var settings := ConfigFile.new()

func configure(path: String) -> void:
	if settings.load(SETTINGS_PATH) == OK:
		level = clampf(float(settings.get_value("music", "volume", DEFAULT_VOLUME)), 0.0, 1.0)
	apply_level()
	var track := load(path) as AudioStreamMP3
	if track:
		track = track.duplicate()
		track.loop = true
		stream = track

func set_level(value: float) -> void:
	level = clampf(value, 0.0, 1.0)
	apply_level()
	settings.set_value("music", "volume", level)
	var error := settings.save(SETTINGS_PATH)
	if error != OK:
		push_warning("无法保存音乐音量 (%s)" % error_string(error))

func apply_level() -> void:
	volume_db = linear_to_db(level)
