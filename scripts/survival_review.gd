extends RefCounted

const Inv=preload("res://scripts/survival_inventory.gd")
const PAGE:=22
var people:={}
var events:=[]
var exchanges:={}
var next_sample:=0.0
var sealed:=false

func key(game,b) -> String:
	if b==null: return ""
	if game.state_by_body.has(b): return game.survival.homes.key_for(game,b)
	if is_instance_valid(b) and b.has_meta("survival_zombie"): return "僵尸"
	return "环境"

func begin(game) -> void:
	for b in game.state_by_body:
		var f=game.state_by_body[b]
		var t: Dictionary=game.survival.allies.traits.get(b,{})
		var disposition:="" if t.is_empty() else "勇气%d 准度%d 服从%d 社交%d 耐心%d 探索%d"%[t.courage,t.accuracy,t.obedience,t.sociability,t.patience,t.exploration]
		var id:=key(game,b)
		people[id]={"name":("你 · " if b==game.player else "AI · ")+game.catalog.roles[f.role_id].name,"role":f.role_id,"traits":disposition,
			"entry":f.entry_value,"damage":0,"hurt":0,"kills":0,"zombies":0,"rescues":0,"path":[],"status":"","result":0}
		add(game,"入场",b,null,"带入 $%d"%f.entry_value)
	sample(game)

func sample(game) -> void:
	if sealed or game.elapsed<next_sample: return
	next_sample=game.elapsed+4
	for b in game.state_by_body:
		var id:=key(game,b)
		if not people.has(id) or people[id].status!="": continue
		var path: Array=people[id].path
		var pos: Vector3=b.position
		if path.is_empty() or absf(path[-1][0]-pos.x)+absf(path[-1][1]-pos.z)>2:
			path.append([roundi(pos.x),roundi(pos.z),int(game.elapsed)])

func add(game,kind: String,a,b,text: String) -> void:
	if sealed or people.is_empty(): return
	var point: Vector3=a.position if is_instance_valid(a) else (b.position if is_instance_valid(b) else Vector3.INF)
	events.append([int(game.elapsed),kind,key(game,a),key(game,b),text,roundi(point.x) if point.is_finite() else null,roundi(point.z) if point.is_finite() else null,0])

func combat(game,a,b,lost: int,killed: bool,bleed: bool) -> void:
	if sealed or people.is_empty(): return
	var src:=key(game,a)
	var dst:=key(game,b)
	if not people.has(dst): return
	if lost>0 and not bleed:
		people[dst].hurt+=lost
		if people.has(src) and src!=dst: people[src].damage+=lost
		var pair:=src+">"+dst
		var last: Array=exchanges.get(pair,[])
		if last.is_empty() or game.elapsed-last[0]>=6:
			add(game,"交战",a,b,"造成伤害")
			last=events.back()
			exchanges[pair]=last
		last[7]+=lost
	if killed:
		if people.has(src) and src!=dst: people[src].kills+=1
		add(game,"淘汰",a,b,"倒地后未获救" if bleed else "击败")
		settle(game,b,"阵亡")
	elif game.survival.story.down.has(b):
		add(game,"救援",a,b,"击倒")

func settle(game,b,status: String) -> void:
	var id:=key(game,b)
	if not people.has(id) or people[id].status!="": return
	var row: Dictionary=people[id]
	var f=game.state_by_body[b]
	row.status=status
	row.time=int(game.elapsed)
	row.loot=f.scavenged
	row.cash=f.cash
	row.path.append([roundi(b.position.x),roundi(b.position.z),row.time])
	var bag: Array=game.survival_bag if b==game.player else game.bot_bags.get(f,[])
	var safe: Array=game.survival.homes.home(id).get("safe",[])
	row.result=Inv.carried(f,bag,safe) if status=="撤离" else 0
	if status!="撤离":
		for e in safe: row.result+=Inv.value(game.catalog,e)
	elif b==game.player:
		for e in game.survival.events.bank.contents: row.result+=Inv.value(game.catalog,e)
	var text: String="%s · 保留 $%d · 净值变化 %+d"%[status,row.result,row.result-row.entry]
	add(game,"结算",b,null,text)

func finish(game,reason: String) -> Dictionary:
	for b in game.state_by_body:
		var f=game.state_by_body[b]
		settle(game,b,"撤离" if f.extracted else ("阵亡" if f.hp<=0 else "未撤离"))
	sealed=true
	var escaped:=0
	var defeated:=0
	var top:=""
	var gain:=-INF
	var duels:={}
	for id in people:
		var r: Dictionary=people[id]
		if r.status=="阵亡": defeated+=1
		if r.status!="撤离": continue
		escaped+=1
		if r.result-r.entry>gain:
			gain=r.result-r.entry
			top=r.name
	for e in events:
		if e[1]!="交战" or e[2]==e[3] or not people.has(e[2]) or not people.has(e[3]): continue
		var pair: Array=[e[2],e[3]]
		pair.sort()
		var label: String=people[pair[0]].name+" 与 "+people[pair[1]].name
		duels[label]=duels.get(label,0)+e[7]
	var summary:="%d 人撤离，%d 人阵亡，%d 人未撤离。"%[escaped,defeated,people.size()-escaped-defeated]
	if top!="": summary+="撤离净值变化最高 · %s（%+d）。"%[top,gain]
	if not duels.is_empty():
		var most: int=duels.values().max()
		summary+="交战最激烈 · %s，双方共造成 %d 伤害。"%[duels.find_key(most),most]
	return {"map":game.map_id,"duration":int(game.elapsed),"reason":reason,"people":people,"events":events,"summary":summary}

# Keep completed reports compact: the home JSON is rewritten during later matches.
static func encode(report: Dictionary) -> String:
	return Marshalls.raw_to_base64(JSON.stringify(report,"",false).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP))

static func decode(data: String) -> Dictionary:
	var raw:=Marshalls.base64_to_raw(data).decompress_dynamic(33554432,FileAccess.COMPRESSION_GZIP)
	if raw.is_empty(): return {}
	var report=JSON.parse_string(raw.get_string_from_utf8())
	return report if report is Dictionary and report.has("people") and report.has("events") else {}

static func clock(seconds: int) -> String:
	return "%02d:%02d"%[seconds/60,seconds%60]

static func who(report: Dictionary,id: String) -> String:
	return report.people.get(id,{}).get("name",id)

static func match_event(e: Array,first: String,second: String,kind: String) -> bool:
	return (first=="" or first==e[2] or first==e[3]) and (second=="" or second==e[2] or second==e[3]) and (kind=="" or kind==e[1])

static func line(menu,content: String,color: String) -> void:
	var label:=Label.new()
	label.text=content
	label.modulate=Color(color)
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x=245
	label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	menu.grid.add_child(label)

func browse(menu,report: Dictionary,back: Callable,first:="",second:="",kind:="",page:=0) -> void:
	menu.reset()
	menu.title.text="整局复盘  /  "+str(report.get("map",""))
	menu.button(menu.footer,"返回",back)
	if report.is_empty():
		menu.description.text="回顾记录无法读取"
		return
	var keys: Array=[""]+report.people.keys()
	for index in 2:
		var picker:=OptionButton.new()
		menu.top.add_child(picker)
		for id in keys: picker.add_item(who(report,id) if id!="" else ("全部参赛者" if index==0 else "全部关联对象"))
		for i in keys.size(): picker.set_item_metadata(i,keys[i])
		picker.select(keys.find(first if index==0 else second))
		picker.item_selected.connect(func(i):
			var a: String=keys[i] if index==0 else first
			var b: String=keys[i] if index==1 else second
			browse(menu,report,back,a,"" if a==b else b,kind))
	var categories:=["","入场","决策","交战","淘汰","尸群","关系","救援","物资","交易","事件","结算"]
	var filter:=OptionButton.new()
	menu.top.add_child(filter)
	for type in categories: filter.add_item(type if type!="" else "完整时间线")
	filter.select(categories.find(kind))
	filter.item_selected.connect(func(i):browse(menu,report,back,first,second,categories[i]))
	var rows: Array=report.events.filter(func(e):return match_event(e,first,second,kind))
	var pages:=maxi(1,ceili(rows.size()/float(PAGE)))
	menu.description.text="%s · %s · %d 人 · %d 条 · 第 %d / %d 页"%[report.reason,clock(report.duration),report.people.size(),rows.size(),page+1,pages]
	menu.info.text=report.get("summary","")+"\n选择一人查看战报与轨迹，选择两人查看双方互动。坐标为 X / Z，同一方向 6 秒内的连续伤害合并。"
	if first!="":
		var r: Dictionary=report.people[first]
		menu.info.text="%s  %s · %s   击败 %d 人 / %d 僵尸   造成 / 承受 %d / %d   搜集 %d   救援 %d   带入 / 保留 $%d / $%d\n%s"%[r.name,clock(r.time),r.status,r.kills,r.zombies,r.damage,r.hurt,r.loot,r.rescues,r.entry,r.result,r.traits]
		menu.button(menu.footer,"个人轨迹",chart.bind(menu,report,first,browse.bind(menu,report,back,first,second,kind,page)))
	for e in rows.slice(page*PAGE,(page+1)*PAGE):
		var participants:=who(report,e[2])
		if e[3]!="": participants+=" → "+who(report,e[3])
		line(menu,"%s  %s  %s"%[clock(e[0]),e[1],participants],"#efc484" if e[1] in ["决策","淘汰","结算"] else "#88d7d3")
		var location: String="   (%d / %d)"%[e[5],e[6]] if e[5]!=null else ""
		line(menu,"%s%s%s"%[e[4]," %d"%e[7] if e[7] else "",location],"#e4ebf2")
	if rows.is_empty(): line(menu,"这组筛选条件下没有记录。","#e4ebf2")
	menu.button(menu.footer,"上一页",browse.bind(menu,report,back,first,second,kind,page-1)).disabled=page==0
	menu.button(menu.footer,"下一页",browse.bind(menu,report,back,first,second,kind,page+1)).disabled=page+1>=pages
	menu.button(menu.footer,"重置筛选",browse.bind(menu,report,back))
	menu.button(menu.footer,"全部战报",overview.bind(menu,report,back))

func overview(menu,report: Dictionary,back: Callable) -> void:
	menu.reset()
	menu.title.text="全部战报  /  "+report.map
	var ids: Array=report.people.keys()
	ids.sort_custom(func(a,b):return report.people[a].result-report.people[a].entry>report.people[b].result-report.people[b].entry)
	var escaped:=0
	var dead:=0
	var kills:=0
	var zombies:=0
	for id in ids:
		var r: Dictionary=report.people[id]
		if r.status=="撤离": escaped+=1
		if r.status=="阵亡": dead+=1
		kills+=r.kills
		zombies+=r.zombies
		menu.button(menu.grid,"%s · %s %s"%[r.name,clock(r.time),r.status],browse.bind(menu,report,back,id))
		line(menu,"击败 %d 人 / %d 僵尸 · 救援 %d · 净值 %+d"%[r.kills,r.zombies,r.rescues,r.result-r.entry],"#88d7d3" if r.result>=r.entry else "#efa28e")
	menu.description.text="%d 人 · 撤离 %d · 阵亡 %d · 未撤离 %d · 参赛者间击败 %d · 清除僵尸 %d"%[ids.size(),escaped,dead,ids.size()-escaped-dead,kills,zombies]
	menu.info.text=report.get("summary","")+"\n按保留价值减带入价值排序。点击角色查看个人经历、具体决策和行动轨迹。"
	menu.button(menu.footer,"返回时间线",browse.bind(menu,report,back))

func chart(menu,report: Dictionary,id: String,back: Callable) -> void:
	menu.reset()
	var row: Dictionary=report.people[id]
	menu.title.text="行动轨迹  /  "+row.name
	menu.description.text="青线按约四秒间隔采样，标记重要节点。上方为北。"
	var graph:=preload("res://scripts/survival_route.gd").new()
	var marks:=[]
	for e in report.events:
		if e[2]==id and e[1] in ["入场","救援","淘汰","交易","结算","物资"]:
			marks.append([e[5],e[6],clock(e[0])+" "+(row.status if e[1]=="结算" else e[1])])
	graph.record={"points":row.path.map(func(p):return [p[0],p[1],0]),"marks":marks.slice(-14)}
	graph.custom_minimum_size=Vector2(740,390)
	menu.grid.add_child(graph)
	menu.button(menu.footer,"返回复盘",back)
