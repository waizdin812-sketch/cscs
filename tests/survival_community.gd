extends SceneTree
func _initialize(): call_deferred("run")

func run():
	var game=load("res://scenes/match.tscn").instantiate()
	game.stage="36"
	root.add_child(game)
	var s=game.survival
	var db=s.homes
	db.path="user://community_%d.json"%Time.get_ticks_usec()
	db.read_save()
	var c=db.community
	var owner=db.home("player")
	owner.furniture=["床","灶台"]
	owner.cash=1000
	db.home("ai/nina").favor=95
	db.home("ai/runan").favor=76
	assert(c.enlist(db,"nina"))
	assert(not c.enlist(db,"runan"))
	assert(c.upgrade(db) and owner.cash==400)
	assert(c.enlist(db,"runan"))
	assert(c.dispatch(db,"runan","医院搜集",100))
	db.home("ai/runan").trip.success=true
	assert(db.save())
	db.read_save()
	assert(not c.settle(db,999) and c.settle(db,1000) and not c.settle(db,1001))
	owner=db.home("player")
	assert(owner.items.size()==3 and owner.cash==700)
	assert(c.dispatch(db,"runan","城市废墟",int(Time.get_unix_time_from_system())))
	game.menu.select_mode("survival")
	db.switch_tab(game.menu,"好友")
	c.show(db,game.menu,"runan")
	db.switch_tab(game.menu,"仓库")
	db.selected=[1]
	c.confirm_sale(db,game.menu)
	c.sell(db,game.menu)
	assert(owner.items.size()==2 and owner.cash==750 and db.selected.is_empty())
	db.visit(game.menu,"nina")
	await process_frame
	var room=game.menu.get_child(-1)
	assert(room.guest and room.residents.size()==1)
	room.activity="休息"
	room.finish_activity()
	room.activity="做饭"
	room.finish_activity()
	assert(owner.get("warm",false) and owner.get("rested",false))
	var esc=InputEventKey.new()
	esc.keycode=KEY_ESCAPE
	esc.pressed=true
	room._input(esc)
	await process_frame
	c.toggle(db,"nina")
	print("HOME ECONOMY PASS")
	game.menu.lobby()
	game.menu.survival_players=5
	game.menu.arena="winter"
	await game._load_match("survival","nina")
	game.set_physics_process(false)
	await physics_frame
	var radio=s.radio
	assert(radio.receiver.stream and radio.history[0].begins_with("系统提示："))
	for clip in radio.CLIPS:
		radio.receiver.stop()
		radio.queue.clear()
		radio.play_clip(game,"测试",clip)
		assert(radio.history.size()<=5 and radio.history.back()==radio.subtitle)
		assert(radio.receiver.stream.get_length()>1 and radio.receiver.playing)
		assert(radio.subtitle.begins_with("系统提示："))
	radio.enabled=false
	radio.receiver.stop()
	radio.play_clip(game,"测试","rally"," · 3 人")
	assert(not radio.receiver.playing and radio.subtitle.contains("3 人"))
	radio.enabled=true
	print("RADIO PASS ",radio.CLIPS.size())
	var p=game.player
	assert(s.events.limit(p)==25 and s.events.warm and not owner.has("rested"))
	var actors=game.state_by_body.keys()
	var b=actors[1]
	var other=actors[2]
	assert(game.local.role_id=="nina" and db.key_for(game,p)=="player" and db.key_for(game,b)=="ai/nina" and game.state_by_body[b].role_id=="nina" and s.allies.leaders[b]==p)
	for a in actors: assert(game.state_by_body[a].role_id!="runan")
	var origin=Vector3(0,200,0)
	p.position=origin
	p.rotation=Vector3.ZERO
	game.camera.rotation=Vector3.ZERO
	b.position=origin+Vector3.FORWARD*1.7
	other.position=origin+Vector3.LEFT*2
	s.allies.traits[other].sociability=5
	s.allies.traits[other].obedience=5
	s.allies.traits[other].courage=1
	game.rng.seed=42
	s.story.call_radio(game,KEY_2)
	assert(s.story.peaceful(game,other,p))
	game._damage(p,other,20,false)
	assert(not s.story.peaceful(game,other,p) and owner.reputation==-15)
	var f=game.state_by_body[b]
	f.cash=500
	f.hp=800
	game.survival_bag.append({"id":"medkit","clip":0,"value":0})
	assert(s.story.propose(game,b))
	assert(s.story.offers.price==20)
	s.story.trade(game,KEY_Y)
	assert(game.survival_bag.is_empty() and f.hp==900 and game.local.cash+f.cash==500)
	print("DIPLOMACY PASS")
	var initial=game.crates.size()
	game._damage(other,b,3000,false)
	assert(s.story.down.has(b) and game.crates.size()==initial)
	assert(s.story.input(game,KEY_F) and f.hp==350)
	game._damage(other,p,3000,false)
	assert(s.story.down.has(p))
	for key in [KEY_TAB,KEY_H,KEY_V]:
		var input=InputEventKey.new()
		input.keycode=key
		input.pressed=true
		game._unhandled_input(input)
		assert(game.bag_panel.visible if key==KEY_TAB else (game.scoreboard.visible if key==KEY_H else game.live_watch))
	s.story.tick(game)
	game.elapsed+=3.2
	s.story.tick(game)
	assert(game.local.hp==350)
	var peer=actors[3]
	var peer_key=db.key_for(game,peer)
	s.allies.ask(game,peer,p)
	s.allies.answer(game,peer,true)
	db.home("ai/nina").relations={peer_key:{"favor":47}}
	s.story.truce[other]=game.elapsed+60
	other.set_meta("agreed_truce",true)
	game.bot_bags[f]=[{"id":"medkit","clip":0,"value":0}]
	game._damage(other,p,3000,false)
	assert(game.phase=="succession" and game.crates.size()==initial+1)
	db.home("player").safe=[{"id":"diamond","clip":0}]
	s.story.take_over(game,b)
	assert(db.safe_for(game).is_empty() and db.home("player").safe.size()==1)
	assert(game.phase=="active" and game.local==f and not b.visible)
	assert(db.key_for(game,p)=="ai/nina" and db.key_for(game,b)=="player")
	assert(s.allies.leaders[peer]==p and s.allies.traits[peer].favor==47)
	assert(not s.story.truce.has(other) and not other.has_meta("agreed_truce"))
	assert(game.survival_bag.size()==1 and not game.bot_bags.has(f))
	s.story.memory(game,peer,"接管后的互动",10,2)
	assert(db.home("ai/nina").relations[peer_key].favor==57)
	assert(db.home(peer_key).favor==0 and db.home("ai/nina").reputation==2)
	var old_rep=owner.reputation
	db.writable=false
	game.elapsed=300
	p.position=s.raid.exits[0]
	f.scavenged=3
	s.raid.extract(game,p)
	assert(not f.extracted and db.home("ai/nina").items.is_empty())
	db.writable=true
	p.position=s.raid.exits[0]
	f.scavenged=3
	s.raid.extract(game,p)
	db.read_save()
	assert(not db.deposit(game,p))
	assert(db.home("player").reputation==old_rep and db.home("player").items.size()==2)
	assert(db.home("ai/nina").returns==1 and db.home("ai/nina").items.size()==1)
	assert(db.home("ai/nina").relations[peer_key].favor==57)
	assert(db.home("player").cash==750 and db.home("ai/nina").cash==f.cash)
	assert(db.home("player").stories.size()==1 and db.home("ai/nina").history.size()>=3)
	print("RESCUE SUCCESSION PASS")
	game.return_lobby()
	game.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	print("COMMUNITY PASS")
	quit()
