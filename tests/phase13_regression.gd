extends SceneTree

const OUTPUT := "res://tmp/phase13/"

var failures: Array[String] = []


func _initialize() -> void:
	run.call_deferred()


func check(condition: bool, label: String) -> void:
	if condition:
		print("PASS ", label)
	else:
		failures.append(label)
		push_error("FAIL " + label)


func run_script(path: String) -> int:
	var output: Array[String] = []
	var exit_code := OS.execute(OS.get_executable_path(), [
		"--headless", "--fixed-fps", "60", "--path", ProjectSettings.globalize_path("res://"),
		"--script", "res://" + path, "--", "--stage=13"
	], output, true)
	var output_text := "\n".join(output)
	var log_path := OUTPUT + path.get_file().get_basename() + "-current.log"
	var log := FileAccess.open(log_path, FileAccess.WRITE)
	if log:
		log.store_string(output_text)
		log.close()
	print(output_text)
	return exit_code


func run() -> void:
	var footsteps := run_script("tmp/phase13/脚步材质验收.gd")
	check(footsteps == 0, "all mapped floor groups resolve underfoot")
	var bots := run_script("tmp/phase13/爆破开局决策核对.gd")
	check(bots == 0, "bomb opening assignment and purchase regression")
	var hearing := run_script("tmp/phase13/听声验收.gd")
	check(hearing == 0, "occluded gunfire hearing and memory regression")
	var teamwork := run_script("tmp/phase13/自动跟随验收.gd")
	check(teamwork == 0, "teamwork following and release regression")
	var dropped_device := run_script("tmp/phase13/掉包视野验收.gd")
	check(dropped_device == 0, "dropped objective visibility and guard regression")
	var jumping := run_script("tmp/phase13/蹲跳验收.gd")
	check(jumping == 0, "jumpable and unreachable ledges preserve boundaries")
	var stairs := run_script("tmp/phase13/楼梯输入重放.gd")
	check(stairs == 0, "stair route replay executes")
	var stair_rows := _read_csv(OUTPUT + "Dust2重建楼梯.csv")
	var original_rows := _read_csv(OUTPUT + "Dust2原版楼梯.csv")
	check(not stair_rows.is_empty() and not original_rows.is_empty(), "stair traces exist")
	if not stair_rows.is_empty() and not original_rows.is_empty():
		var rebuild_start := float(stair_rows[0][4])
		var rebuild_end: Array = stair_rows[-1]
		var original_end: Array = original_rows[-1]
		var highest := rebuild_start
		for row in stair_rows:
			highest = maxf(highest, float(row[4]))
		check(highest - rebuild_start > 18.0, "stair replay reaches the upper landing")
		check(absf(float(rebuild_end[4]) - float(original_end[6])) < 24.0, "stair route endpoint height within 24 source units")
		check(str(rebuild_end[5]).to_lower() in ["true", "1"], "stair replay ends grounded")
	var result_path := OUTPUT + "第十三阶段当前自动回归.log"
	var result := FileAccess.open(result_path, FileAccess.WRITE)
	if result:
		result.store_line("failures=" + str(failures.size()))
		for failure in failures:
			result.store_line("FAIL " + failure)
		result.close()
	quit(0 if failures.is_empty() else 1)


func _read_csv(path: String) -> Array:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return []
	file.get_csv_line()
	var rows: Array = []
	while not file.eof_reached():
		var row := file.get_csv_line()
		if row.size() >= 6:
			rows.append(row)
	return rows
