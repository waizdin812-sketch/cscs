extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	var db=s.homes
	db.path="user://review_%d.json"%Time.get_ticks_usec()
	db.read_save()
	g.menu.select_mode("survival")
	g.menu.survival_players=5
	g.menu.arena="foundry"
	await g._load_match("survival","nina")
	g.set_physics_process(false)
	await physics_frame
	var actors=g.state_by_body.keys()
	var a=actors[1]
	var b=actors[2]
	var c=actors[3]
	var p=g.player
	var j=s.story.judgment
	var r=s.story.review
	var ak=r.key(g,a)
	var bk=r.key(g,b)
	assert(r.people.size()==5 and r.people.has("player"))
	assert(j.ranks.ak47gold.special and j.worth("ak47gold")>j.worth("ak47"))
	g.elapsed=20
	var pos=Vector3(0,200,0)
	p.position=pos+Vector3.BACK*18
	a.position=pos
	b.position=pos+Vector3.RIGHT
	c.position=pos+Vector3.BACK*6
	var f=g.state_by_body[a]
	f.give("ak47gold")
	var t=s.allies.traits[a]
	t.courage=1
	t.sociability=5
	t.patience=5
	t.exploration=1
	g.rng.seed=42
	j.acquired(g,a,"ak47gold","空投")
	assert(j.plans.has(a))
	var n=r.events.size()
	j.acquired(g,a,"ak47gold","拾回")
	assert(r.events.size()==n+1)
	var decision=s.allies.hostile(g,a,b)
	n=r.events.size()
	for i in 50: assert(s.allies.hostile(g,a,b)==decision)
	assert(r.events.size()==n)
	j.plans[a].protect=true
	j.tick(g)
	assert(s.allies.requests.has(a) and s.allies.requests[a].protect)
	s.allies.answer(g,a,false)
	j.plans[a].leave=true
	f.scavenged=3
	assert(not s.raid.wants_out(g,a))
	g.elapsed=305
	g.rng.seed=42
	assert(s.raid.wants_out(g,a))
	print("PERSONALITY AND PROTECTION PASS")
	g.elapsed=310
	g._damage(b,a,25,false)
	g._damage(b,a,25,false)
	assert(r.people[bk].damage==50 and r.people[ak].hurt==50)
	var duels=r.events.filter(func(e):return r.match_event(e,ak,bk,"交战"))
	assert(duels.size()==1 and duels[0][7]==50)
	g._damage(b,a,1600,false)
	assert(r.people[ak].status=="阵亡")
	var old=s.story.network.affinity(g,a,b)
	b.set_meta("loot_check",-1.0)
	s.destination(g,b,g.state_by_body[b])
	assert("ak47gold" in g.state_by_body[b].slots.values())
	assert(s.story.network.affinity(g,a,b)<old-15)
	assert(j.plans.has(b))
	print("DEATH LOOT AND RIVALRY PASS")
	for i in 96:
		g.elapsed+=1
		r.add(g,"事件",p,c,"事件 %d"%i)
		r.sample(g)
	g.finish_round("ffa","复盘测试")
	assert(g.phase=="results")
	db.read_save()
	var data=db.home("player").routes[0].review
	var report=r.decode(data)
	assert(report.summary.contains("交战最激烈") and report.summary.contains("阵亡"))
	assert(report.events.size()>100 and report.people[ak].status=="阵亡" and report.people[bk].kills==1)
	assert(report.events.any(func(e):return r.match_event(e,ak,bk,"关系") and "夺取" in e[4]))
	assert(report.events.any(func(e):return r.match_event(e,"player",r.key(g,c),"事件")))
	assert(not report.events.any(func(e):return r.match_event(e,"player",ak,"交战")))
	g.menu.footer.get_child(-1).pressed.emit()
	assert(g.menu.title.text.contains("整局复盘"))
	var picker=g.menu.top.get_child(0)
	for i in picker.item_count:
		if picker.get_item_metadata(i)==ak:
			picker.item_selected.emit(i)
			break
	assert(g.menu.info.text.contains("阵亡"))
	var second=g.menu.top.get_child(1)
	for i in second.item_count:
		if second.get_item_metadata(i)==bk:
			second.item_selected.emit(i)
			break
	assert(g.menu.grid.get_child_count()>0)
	g.menu.footer.get_child(1).pressed.emit()
	assert(g.menu.title.text.contains("行动轨迹"))
	await process_frame
	# Same draw sequence, opposite personalities. Do not mutate the persisted report.
	var distribution:=[]
	for bold in [false,true]:
		g.rng.seed=681
		t.courage=5 if bold else 1
		t.sociability=1 if bold else 5
		t.patience=1 if bold else 5
		t.exploration=5 if bold else 1
		t.accuracy=3
		var leaves:=0
		var requests:=0
		var fights:=0
		f.hp=1000
		for i in 500:
			j.plans.clear()
			j.acquired(g,a,"ak47gold","空投")
			if j.cautious(a): leaves+=1
			if j.plans[a].protect: requests+=1
			if s.allies.hostile(g,a,c): fights+=1
		distribution.append([leaves,requests,fights])
	assert(distribution[0][0]>distribution[1][0]+150 and distribution[0][1]>distribution[1][1]+150 and distribution[1][2]>distribution[0][2]+150)
	print("PERSONALITY DISTRIBUTION PASS ",distribution)
	f.hp=0
	g.return_lobby()
	db.switch_tab(g.menu,"记录")
	db.open_review(g.menu,data)
	assert(g.menu.title.text.contains("整局复盘"))
	g.menu.footer.get_child(-1).pressed.emit()
	assert(g.menu.title.text.contains("全部战报") and g.menu.grid.get_child_count()==10)
	print("REVIEW PASS ",report.events.size()," events ",data.length()," encoded bytes")
	if g.menu.music: g.menu.music.stop()
	g.queue_free()
	await process_frame
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	quit()
