extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	game.menu.select_mode("survival")
	var radio=game.survival.radio
	var seen:={}
	var roles=game.menu.survival_roles.duplicate()
	roles.append("system")
	for role in roles:
		var pack=radio.bank(role)
		assert(pack!=null,role)
		var keys=["start","exit","wave","warning","ready","final","flight","unanswered","danger"] if role=="system" else radio.SPOKEN.keys()
		for key in keys:
			assert(pack.has_meta(key) and not pack.get_meta(key+"_text").is_empty(),role+"/"+key)
			var audio=pack.get_meta(key)
			assert(audio is AudioStreamWAV and audio.mix_rate==16000 and audio.get_length()>.3,role+"/"+key)
			var digest=audio.data.hex_encode().md5_text()
			assert(not seen.has(digest),role+"/"+key)
			seen[digest]=true
	assert(radio.banks.size()<=10)
	print("PASS ",roles.size()-1," roles + dispatch, ",seen.size()," distinct clips")
	game.queue_free()
	await process_frame
	quit()
