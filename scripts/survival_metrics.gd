extends Node

# Opt-in diagnostics. Keep the sampling path free of disk writes during play.
var game
var frames:=PackedStringArray()
var intervals:=PackedInt64Array()
var last:=0
var look:=0
var key:=0
var applied:=0
var live:=0
var visible_ai:=0
var visible_zombies:=0
var poll:=0
var window: Window

func setup(owner_game) -> void:
	game=owner_game
	window=game.get_window()
	RenderingServer.viewport_set_measure_render_time(window.get_viewport_rid(),true)
	RenderingServer.frame_post_draw.connect(capture)
	frames.append("seconds,frame_us,main_view_cpu_ms,main_view_gpu_ms,draw_calls,alive,in_frustum_ai,zombies,in_frustum_zombies,roofs,weather,particles,flash,yaw,look_to_post_us,move_to_apply_us,move_to_post_us")

func _input(event: InputEvent) -> void:
	if game.mode!="survival" or game.phase!="active" or game.bag_panel.visible or game.menu.visible or game.map_open or game.live_watch: return
	if event is InputEventMouseMotion and look==0 and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED: look=Time.get_ticks_usec()
	if event is InputEventKey and key==0 and event.pressed and not event.echo and event.physical_keycode in [KEY_A,KEY_D,KEY_W,KEY_S]:
		key=Time.get_ticks_usec()

func moved() -> void:
	if key>0 and applied==0: applied=Time.get_ticks_usec()

func capture() -> void:
	if game.mode!="survival" or game.phase!="active" or game.menu.visible:
		last=0
		key=0
		applied=0
		look=0
		return
	var now:=Time.get_ticks_usec()
	var gap:=now-last
	if last==0:
		last=now
		return
	last=now
	var s=game.survival
	var w=s.weather
	if not is_instance_valid(w): return
	if now>=poll:
		poll=now+200000
		var cam:=window.get_camera_3d()
		live=0
		visible_ai=0
		visible_zombies=0
		for b in game.state_by_body:
			if game.state_by_body[b].hp<=0: continue
			live+=1
			if cam and b!=game.player and cam.is_position_in_frustum(b.position+Vector3.UP): visible_ai+=1
		for zombie in s.horde.living:
			if cam and cam.is_position_in_frustum(zombie.position+Vector3.UP): visible_zombies+=1
	var rid:=window.get_viewport_rid()
	intervals.append(gap)
	frames.append("%.3f,%d,%.3f,%.3f,%d,%d,%d,%d,%d,%d,%s,%d,%.3f,%.2f,%d,%d,%d"%[game.elapsed,gap,RenderingServer.viewport_get_measured_render_time_cpu(rid),RenderingServer.viewport_get_measured_render_time_gpu(rid),Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),live,visible_ai,s.horde.living.size(),visible_zombies,w.nearby_roofs.size(),w.current,int(w._precipitation.visible),w.flash_level,game.player.rotation.y,now-look if look else -1,applied-key if applied else -1,now-key if applied else -1])
	look=0
	if applied:
		key=0
		applied=0

func flush() -> void:
	if intervals.is_empty(): return
	var path:="user://survival_%d_%d.csv"%[int(Time.get_unix_time_from_system()),Time.get_ticks_msec()]
	var file:=FileAccess.open(path,FileAccess.WRITE)
	if not file:
		push_warning("帧时间记录保存失败")
		return
	file.store_string("\n".join(frames)+"\n")
	file.close()
	intervals.sort()
	var n:=intervals.size()
	print("Survival metrics ",ProjectSettings.globalize_path(path)," frames=",n," p50/p95/p99 (us)=",intervals[int(n*.5)],"/",intervals[int(n*.95)],"/",intervals[int(n*.99)]," over 16.67/33.33/50 ms=",n-intervals.bsearch(16671),"/",n-intervals.bsearch(33331),"/",n-intervals.bsearch(50001))
	frames.resize(1)
	intervals.clear()
	last=0
