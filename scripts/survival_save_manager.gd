extends RefCounted

# Backups are local to the active profile, including when a test overrides db.path.
func folder(db) -> String:
	return db.path.get_basename()+"_backups"

func snapshots(db) -> Array:
	var files: Array=[]
	if DirAccess.dir_exists_absolute(folder(db)):
		for file in DirAccess.get_files_at(folder(db)):
			if file.ends_with(".json") and file.get_slice_count("_")==4: files.append(file)
	files.sort()
	files.reverse()
	return files

func caption(file: String) -> String:
	return file.get_slice("_",0).replace("T"," ").replace("-",":").replace(".", "-")+" · "+file.get_slice("_",2)

func backup(db,tag: String) -> String:
	var root:=folder(db)
	if DirAccess.make_dir_recursive_absolute(root)!=OK: return ""
	var stamp:=Time.get_datetime_string_from_system().replace("-",".").replace(":","-")
	var base:=root.path_join("%s_%012d_%s"%[stamp,Time.get_ticks_usec(),tag])
	if not db.writable:
		# Keep unreadable originals intact for manual recovery, never offer them as valid saves.
		var raw:=base+".raw"
		if DirAccess.copy_absolute(db.path,raw)!=OK: return ""
		return raw if FileAccess.get_sha256(raw)==FileAccess.get_sha256(db.path) else ""
	var staging:=base+".pending"
	if not db.write_snapshot(staging,db.records): return ""
	var hash:=FileAccess.get_sha256(staging)
	if hash.is_empty(): return ""
	var dest:=base+"_"+hash+".json"
	if DirAccess.rename_absolute(staging,dest)!=OK: return ""
	return dest

func apply(db,operation: String,key: String="") -> String:
	if not db.writable and operation!="恢复备份": return "当前存档读取失败，只能恢复有效备份。"
	var changed: Dictionary
	if operation=="恢复备份":
		if key not in snapshots(db): return "找不到该备份，未修改存档。"
		var file:=folder(db).path_join(key)
		if FileAccess.get_sha256(file)!=key.get_basename().get_slice("_",3): return "备份校验失败，未修改存档。"
		var source=db.get_script().new()
		source.path=file
		source.read_save()
		if not source.writable or not source.records.has("player"): return "备份内容无效，未修改存档。"
		changed=source.records
	elif operation=="重置全部家园":
		changed={}
	elif operation=="重置指定 AI 家园":
		if not key.begins_with("ai/") or not db.records.has(key): return "未找到该 AI 的家园。"
		changed=db.records.duplicate(true)
		changed.erase(key)
		for h in changed.values():
			h.get("relations",{}).erase(key)
		var owner: Dictionary=changed.get("player",{})
		if owner.get("appointment",{}).get("id","")==key.trim_prefix("ai/"): owner.erase("appointment")
	elif operation in ["清空玩家仓库","清空全部 AI 仓库","清空双方仓库"]:
		changed=db.records.duplicate()
		for id in changed:
			if id=="player" and operation=="清空全部 AI 仓库": continue
			if id.begins_with("ai/") and operation=="清空玩家仓库": continue
			changed[id]=changed[id].duplicate()
			changed[id].items=[]
	elif operation!="手动备份":
		return "未知操作，未修改存档。"
	var copy:=backup(db,"手动" if operation=="手动备份" else operation+"前")
	if copy.is_empty(): return "备份失败，已取消操作。请检查磁盘空间和写入权限。"
	if operation=="手动备份": return "已备份 · "+caption(copy.get_file())
	# Commit to disk before changing live references or clearing deployment selections.
	if not db.write_snapshot(db.path,changed): return "写入失败，当前存档未变更。已保留操作前的备份。"
	db.records=changed
	db.writable=true
	db.home("player")
	db.page=0
	if operation not in ["清空全部 AI 仓库","重置指定 AI 家园"]:
		db.selected.clear()
		db.prep.clear()
		db.prep.expanded=false
		db.wallet=0
	if operation in ["重置全部家园","恢复备份"]: db.community.roster.clear()
	if operation=="重置指定 AI 家园": db.community.roster.erase(key.trim_prefix("ai/"))
	db.community.focus=""
	db.community.notice=""
	return operation+"成功，已自动备份操作前的存档。"

func show(db,menu,message: String="") -> void:
	menu.reset()
	menu.title.text="上帝视角  /  存档管理"
	var ai_count:=0
	var ai_items:=0
	for id in db.records:
		if id.begins_with("ai/"):
			ai_count+=1
			ai_items+=db.records[id].items.size()
	var total: int=db.home("player").items.size()
	menu.description.text="玩家仓库 %d 件     %d 个 AI 家园 · 共 %d 件     本地备份 %d 份"%[total,ai_count,ai_items,snapshots(db).size()]
	menu.info.text=message if message!="" else "清空仓库只移除普通库存（含锁定物品）。现金、安全箱、展台、家具、关系和已保存的预设均保留。"
	var buttons: GridContainer=menu.grid
	menu.button(buttons,"手动备份",confirm.bind(db,menu,"手动备份","","保存所有玩家的完整家园数据，不影响当前进度。")).disabled=not db.writable
	menu.button(buttons,"恢复备份",choose.bind(db,menu)).disabled=snapshots(db).is_empty()
	for op in ["清空玩家仓库","清空全部 AI 仓库","清空双方仓库"]:
		var n: int=total if op=="清空玩家仓库" else ai_items if op=="清空全部 AI 仓库" else total+ai_items
		var detail: String="移除 %d 件普通仓库物品，包含锁定物品。保留现金、安全箱、展台、家具、关系和存档预设。"%n
		menu.button(buttons,op,confirm.bind(db,menu,op,"",detail)).disabled=not db.writable or n==0
	var role: String=menu.survival_roles[db.inspect_index] if not menu.survival_roles.is_empty() else ""
	var name: String=menu.catalog.roles.get(role,{}).get("name","无")
	var warning: String="仅重置 %s（%s）的全部家园数据，包括现金、库存、家具、派遣和人际关系。"%[name,role]
	menu.button(buttons,"重置家园 · "+name,confirm.bind(db,menu,"重置指定 AI 家园","ai/"+role,warning)).disabled=not db.writable or not db.records.has("ai/"+role)
	menu.button(buttons,"重置全部家园",confirm.bind(db,menu,"重置全部家园","","玩家和所有 AI 从零开始。清除库存、现金、安全箱、家具、关系、派遣、战绩和预设。保留备份。")).disabled=not db.writable
	menu.button(menu.footer,"返回上帝视角",db.open.bind(menu))
	menu.button(menu.footer,"返回大厅",menu.lobby)
	if not db.writable: menu.info.text="当前存档损坏。可以恢复已校验的备份，原文件会另存为 .raw。"+message

func choose(db,menu) -> void:
	menu.reset()
	menu.title.text="存档管理  /  恢复备份"
	menu.description.text="按本地时间由新到旧排列 · 选择一份备份查看确认信息"
	menu.info.text="备份目录  "+ProjectSettings.globalize_path(folder(db))
	for file in snapshots(db):
		var text:=caption(file)
		menu.button(menu.grid,text,confirm.bind(db,menu,"恢复备份",file,"将玩家和所有 AI 的完整家园数据恢复到以下备份。当前进度会先另存。\n"+text))
	menu.button(menu.footer,"返回",show.bind(db,menu))

func confirm(db,menu,op: String,key: String,detail: String) -> void:
	menu.reset()
	menu.title.text="存档管理  /  "+op
	menu.description.text="请核对操作范围"+(" · 确认后先自动备份" if op!="手动备份" else "")
	menu.info.text=detail
	menu.button(menu.footer,"取消",show.bind(db,menu))
	var commit: Button=menu.button(menu.footer,"确认"+op,execute.bind(db,menu,op,key))
	if op!="手动备份": commit.modulate=Color("#ffaf87")

func execute(db,menu,op: String,key: String) -> void:
	show(db,menu,apply(db,op,key))
