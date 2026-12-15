extends SceneTree

func _initialize():
	call_deferred("run")

func press(row,caption: String):
	for b in row.get_children():
		if b is Button and b.text==caption:
			assert(not b.disabled)
			b.pressed.emit()
			return
	assert(false,"missing button "+caption)

func run():
	var g=load("res://scenes/match.tscn").instantiate()
	g.stage="36"
	root.add_child(g)
	var s=g.survival
	var db=s.homes
	db.path="user://management_%d.json"%Time.get_ticks_usec()
	db.read_save()
	var m=db.manager
	var menu=g.menu
	menu.select_mode("survival")
	var owner=db.home("player")
	owner.cash=455
	owner.items=[{"id":"diamond","clip":0,"locked":true}]
	owner.safe=[{"id":"side_ammo","clip":0}]
	owner.furniture=["床"]
	owner.relations={"ai/nina":{"favor":20}}
	owner.appointment={"id":"nina","at":5000}
	var h=db.home("ai/nina")
	h.cash=659
	h.items=[{"id":"usp","clip":2}]
	h.favor=45
	db.home("ai/offline").items=[{"id":"ammo","clip":0}]
	assert(db.save())
	db.inspect_index=menu.survival_roles.find("nina")
	db.switch_tab(menu,"上帝视角")
	assert(menu.grid.get_child_count()==1 and menu.description.text.contains("659"))
	press(menu.footer,"存档管理")
	press(menu.grid,"清空双方仓库")
	press(menu.footer,"取消")
	assert(m.snapshots(db).is_empty() and db.home("player").items.size()==1)
	press(menu.grid,"手动备份")
	press(menu.footer,"确认手动备份")
	assert(m.snapshots(db).size()==1)
	var original=m.snapshots(db)[0]
	press(menu.grid,"清空玩家仓库")
	press(menu.footer,"确认清空玩家仓库")
	assert(m.snapshots(db).size()==2)
	assert(db.home("player").items.is_empty() and db.home("player").safe.size()==1 and db.home("player").cash==455 and db.home("ai/nina").items.size()==1)
	press(menu.grid,"恢复备份")
	press(menu.grid,m.caption(original))
	press(menu.footer,"确认恢复备份")
	assert(db.home("player").items.front().locked)
	db.prep.gear.melee=db.home("player").items.front()
	m.apply(db,"清空全部 AI 仓库")
	assert(db.home("ai/nina").items.is_empty() and db.home("ai/offline").items.is_empty() and db.home("ai/nina").cash==659)
	assert(is_same(db.home("player").items.front(),db.prep.gear.melee))
	db.community.roster=["nina"]
	m.apply(db,"重置指定 AI 家园","ai/nina")
	assert(not db.records.has("ai/nina") and db.records.has("ai/offline") and db.community.roster.is_empty())
	assert(not db.home("player").has("appointment") and db.home("player").relations.is_empty())
	m.apply(db,"清空双方仓库")
	assert(db.home("player").items.is_empty() and db.prep.gear.is_empty() and db.home("player").furniture==["床"])
	m.apply(db,"重置全部家园")
	db.read_save()
	assert(db.records.is_empty() and db.home("player").cash==0)
	assert(m.apply(db,"恢复备份",original).contains("成功"))
	db.read_save()
	assert(db.home("ai/nina").cash==659 and db.home("player").cash==455)
	print("MANAGEMENT AND RESTORE PASS")
	var before=FileAccess.get_sha256(db.path)
	var broken=FileAccess.open(m.folder(db).path_join(original),FileAccess.WRITE)
	broken.store_string("{}")
	broken.close()
	assert(m.apply(db,"恢复备份",original).contains("校验失败"))
	var block=db.path+".tmp"
	assert(DirAccess.make_dir_absolute(block)==OK)
	assert(m.apply(db,"重置全部家园").contains("写入失败"))
	DirAccess.remove_absolute(block)
	assert(FileAccess.get_sha256(db.path)==before and db.home("player").cash==455)
	for file in m.snapshots(db): DirAccess.remove_absolute(m.folder(db).path_join(file))
	DirAccess.remove_absolute(m.folder(db))
	var obstacle=FileAccess.open(m.folder(db),FileAccess.WRITE)
	obstacle.close()
	assert(m.apply(db,"清空双方仓库").contains("备份失败"))
	assert(FileAccess.get_sha256(db.path)==before and db.home("player").items.size()==1)
	DirAccess.remove_absolute(m.folder(db))
	DirAccess.remove_absolute(db.path)
	print("FAILURE PROTECTION PASS")
	s.build_supply_pools(g.catalog)
	var random:=RandomNumberGenerator.new()
	random.seed=837
	for kind in ["primary","secondary"]:
		var n:=0
		for i in 100000:
			var id=s.supply_id(kind,random)
			var w=g.catalog.weapons[id]
			assert(w.slot==kind and id not in s.Cargo.PREMIUM)
			if w.base==id: n+=1
		print(kind," classic ",n," / 100000, pools ",s.equipment[kind].size(),"/",s.variants[kind].size())
		assert(n>79000 and n<81000)
		s.equipment[kind].clear()
		assert(s.supply_id(kind,random) in s.variants[kind])
		s.variants[kind].clear()
		assert(s.supply_id(kind,random)=="")
	assert(s.supply_id("ammo",random)=="ammo" and s.supply_id("grenade",random) in s.equipment.grenade)
	print("SUPPLY WEIGHTS PASS")
	if menu.music: menu.music.stop()
	g.queue_free()
	await process_frame
	await process_frame
	quit()
