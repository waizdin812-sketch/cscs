extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	var db=s.homes
	db.path="user://squad_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	db.home("ai/nina").items=[{"id":"diamond","clip":0},{"id":"ammo","clip":0}]
	db.switch_tab(g.menu,"上帝视角")
	assert(g.menu.grid.get_child_count()==0)
	db.inspect_index=g.menu.survival_roles.find("nina")
	db.open(g.menu)
	assert(g.menu.grid.get_child_count()==2)
	db.home("ai/nina").items.clear() # Keep the purchase case independent of random AI deployment.
	g.menu.lobby()
	g.menu.select_mode("survival")
	g.menu.arena="foundry"
	g.menu.survival_players=4
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	await physics_frame
	var p=g.player
	var b=g.state_by_body.keys()[1]
	var f=g.state_by_body[b]
	var origin=Vector3(0,200,0)
	p.position=origin
	p.rotation=Vector3.ZERO
	g.camera.rotation=Vector3.ZERO
	b.position=origin+Vector3.BACK*2
	assert(not s.allies.in_view(g,b))
	b.position=origin+Vector3.FORWARD*31
	assert(not s.allies.in_view(g,b))
	b.position=origin+Vector3.FORWARD*2
	assert(s.allies.in_view(g,b))
	var t=s.allies.traits[b]
	t.sociability=1
	t.obedience=1
	t.courage=5
	g.rng.seed=42
	s.story.call_radio(g,KEY_2)
	var voice=s.radio.bank(f.role_id)
	var refusal=voice.get_meta("refuse_text") if voice and voice.has_meta("refuse") else s.radio.SPOKEN.refuse
	assert(not s.story.peaceful(g,b,p) and s.radio.subtitle.ends_with("："+refusal))
	s.allies.ask(g,b,p)
	s.allies.answer(g,b,true)
	g.elapsed=30
	s.story.call_radio(g,KEY_3)
	g.elapsed=90
	var guard=s.allies.patrol(g,b,Vector3.INF)
	assert(guard.is_finite() and guard.distance_to(p.position)<=10)
	s.update_beams(g,0.0)
	assert(s.squad_lights.size()==1 and s.squad_lights[0].visible)
	s.update_beams(g,1.0)
	assert(not s.squad_lights[0].visible)
	g._update_hud()
	assert(g.hud.squad.size()==1)
	for n in 8: s.radio.post("系统提示",str(n))
	assert(s.radio.history.size()==5 and s.radio.history.front()=="系统提示：3")
	print("SQUAD PASS")
	g._accept_item(g.local,"usp",1)
	g.local.equip("usp")
	g._store_entry(g.local,{"id":"ammo","clip":0})
	var ev=InputEventKey.new()
	ev.pressed=true
	ev.keycode=KEY_COMMA
	g._unhandled_input(ev)
	assert(g.survival_bag.size()==1 and g.local.clips.usp==1)
	g._apply_ammo(g.survival_bag[0],"secondary","usp")
	assert(g.survival_bag.size()==1 and g.local.clips.usp==1)
	g._store_entry(g.local,{"id":"side_ammo","clip":0})
	g._unhandled_input(ev)
	assert(g.survival_bag.size()==1 and g.survival_bag[0].id=="ammo")
	g.survival_bag.clear()
	assert(g.survival_bag.is_empty() and g.local.clips.usp==g.catalog.weapons.usp.clip)
	g._store_entry(g.local,{"id":"side_ammo","clip":0})
	g._unhandled_input(ev)
	assert(g.survival_bag.size()==1)
	g._accept_item(f,"ak47",3)
	g._accept_item(f,"aug",0)
	f.cash=900
	f.reserve[f.ammo_type("aug")]=0
	b.set_meta("think_at",0.0)
	g._tick_bots(.016)
	assert(f.cash<900 and f.reserve[f.ammo_type("aug")]>0)
	g.bot_bags[f]=[{"id":"side_ammo","clip":0},{"id":"ammo","clip":0}]
	var cash_before=f.cash
	f.reserve[f.ammo_type("aug")]=0
	f.clips.aug=0
	g._resupply_bot(f,"aug")
	assert(f.cash==cash_before and f.reserve[f.ammo_type("aug")]>0)
	assert(g.bot_bags[f].size()==1 and g.bot_bags[f][0].id=="side_ammo")
	print("AMMO SHORTCUT PASS")
	var floor_body=StaticBody3D.new()
	var floor_shape=CollisionShape3D.new()
	floor_shape.shape=BoxShape3D.new()
	floor_shape.shape.size=Vector3(22,1,22)
	floor_body.add_child(floor_shape)
	g.add_child(floor_body)
	floor_body.position=origin-Vector3.UP*.5
	b.position=origin+Vector3.FORWARD*2
	var z=s.horde.spawn(g,b.position+Vector3.FORWARD*3,g.catalog.bio.classes.keys()[0])
	await physics_frame
	await physics_frame
	assert(b.point_visible(z.position+Vector3.UP,z,true))
	s.horde.hurt(g,z,p,1)
	assert(g.effects.back().node.material_override.get_shader_parameter("blood_color").y>.4)
	assert(s.story.incapacitate(g,p,z))
	b.rotation.y=0
	b.set_meta("think_at",0.0)
	g._tick_bots(.016)
	assert(b.has_meta("bot_target") and b.get_meta("bot_target")==z and b.retreat_direction!=Vector3.ZERO)
	print("RESCUE DEFENSE PASS")
	var event:=InputEventKey.new()
	for code in [KEY_TAB,KEY_TAB,KEY_H,KEY_V]:
		event.keycode=code
		event.pressed=true
		g._unhandled_input(event)
		if code==KEY_H: assert(g.scoreboard.visible)
		event.pressed=false
		g._unhandled_input(event)
		if code==KEY_TAB: assert(g.bag_panel.visible==event.get_meta("first",true))
		event.set_meta("first",false)
	assert(g.live_watch and g.watched_bot==b)
	assert(s.story.revive(g,p,b) and not g.live_watch)
	print("DOWN INPUT PASS")
	g.return_lobby()
	if g.menu.music: g.menu.music.stop()
	g.queue_free()
	await process_frame
	await create_timer(.3).timeout
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	quit()
