extends SceneTree

# Keep the same rain profile and camera. Alternate the order of the two weather
# calls and measure them separately from the match's main physics callback.
func _initialize():
	call_deferred("run")

func run():
	for count in [50,10]:
		await sample(count)
	quit()

func sample(count: int):
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	var db=game.survival.homes
	db.path="user://rain_test_%d.json"%Time.get_ticks_usec()
	db.read_save()
	game.menu.select_mode("survival")
	game.menu.survival_players=count
	game.menu.arena="winter"
	seed(124)
	game.rng.seed=124
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	game.phase="active"
	game.elapsed=55
	game.local.hp=99999
	var weather=game.survival.weather
	weather.set_physics_process(false)
	weather.current="rain"
	weather.previous="rain"
	weather.change_at=INF
	weather._next_lightning=INF
	weather.forecast(game.elapsed)
	const DT:=1.0/60
	var rows:={}
	var horde=game.survival.horde
	var first=-1
	for i in 600:
		await physics_frame
		var start:=Time.get_ticks_usec()
		game._physics_process(DT)
		var main:=Time.get_ticks_usec()-start
		if first<0 and not horde.living.is_empty(): first=i
		var phase:="before" if first<0 else ("spawn" if i-first<60 else "after")
		var row:={"match":main,"zombies":horde.living.size(),"roofs":weather.nearby_roofs.size()}
		for j in 2:
			var rain:=(i+j)%2==0
			weather._precipitation.visible=rain
			var begin:=Time.get_ticks_usec()
			weather._physics_process(DT if rain else 0.0)
			row["on" if rain else "off"]=Time.get_ticks_usec()-begin
		row.combined=main+row.on
		if i>=60:
			rows.get_or_add(phase,[]).append(row)
	assert(first>=0 and game.phase=="active" and game.state_by_body.size()==count)
	for phase in rows:
		var data:Array=rows[phase]
		print("Group ",count," ",phase," ticks ",data.size()," first ",first)
		for key in data[0]:
			var a:=data.map(func(r):return r[key])
			a.sort()
			var avg:float=a.reduce(func(x,y):return x+y)/float(a.size())
			print(key," mean/p95/max ",snappedf(avg,.01)," ",a[int(a.size()*.95)]," ",a.back())
		print("over 16.67 ms ",data.filter(func(r):return r.combined>16667).size())
	game.return_lobby()
	if game.menu.music: game.menu.music.stop()
	game.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
