extends RefCounted

const BEDS := [1,2,4,6,10,20,40,80]
const TASKS := {
	"附近超市":[5,95,120,"medkit"],
	"城市废墟":[10,82,450,"ammo"],
	"医院搜集":[15,78,300,"medkit"],
	"港口货运":[20,70,850,"armor"],
	"特殊调查":[30,60,1250,"helmet"]
}
var focus := ""
var notice := ""
var roster := []
var filter_name := "全部"
var descending := false

func available(db,id: String) -> bool:
	return not db.home("ai/"+id).has("trip") and not db.home("ai/"+id).get("distress",false)

func members(db) -> Array:
	var result:=[]
	for key in db.records:
		if key.begins_with("ai/") and db.records[key].get("resident",false): result.append(key.substr(3))
	return result

func relation(value: int) -> String:
	for threshold in [100,90,75,60,40,20,-20,-60,-100]:
		if value>=threshold:
			return {100:"生死之交",90:"挚友",75:"亲密伙伴",60:"信任",40:"好友",20:"熟人",-20:"陌生人",-60:"敌视",-100:"仇敌"}[threshold]
	return "仇敌"

func write(db,message: String) -> bool:
	if db.save():
		notice=message
		return true
	db.read_save()
	notice="保存失败，已还原上次记录"
	return false

func enlist(db,id: String) -> bool:
	var h: Dictionary=db.home("ai/"+id)
	if not available(db,id): return false
	if not h.get("resident",false):
		if h.favor<75 or members(db).size()>=BEDS[int(db.home("player").get("level",1))-1]: return false
		h.resident=true
	else:
		h.resident=false
		roster.erase(id)
	return write(db,"入住安排已更新")

func upgrade(db) -> bool:
	var h: Dictionary=db.home("player")
	var level:=int(h.get("level",1))
	if level>=BEDS.size() or h.cash<level*600: return false
	h.cash-=level*600
	h.level=level+1
	db.wallet=mini(db.wallet,h.cash)
	return write(db,"已扩建，可入住 %d 人"%BEDS[level])

func dispatch(db,id: String,task: String,now: int) -> bool:
	var h: Dictionary=db.home("ai/"+id)
	if not TASKS.has(task) or not h.get("resident",false) or h.favor<40 or not available(db,id) or id in roster: return false
	var config: Array=TASKS[task]
	var chance:=mini(99,config[1]+int(h.get("traits",{}).get("exploration",1))*2)
	h.trip={"task":task,"end":now+config[0]*60,"success":randi_range(1,100)<=chance}
	return write(db,"已派往%s，%d 分钟后返回"%[task,config[0]])

# Resolve once, including time spent offline. Never use an expedition to refund raid losses.
func settle(db,now: int) -> bool:
	var count:=0
	for id in members(db):
		var h: Dictionary=db.home("ai/"+id)
		if not h.has("trip") or now<int(h.trip.end): continue
		var task: String=h.trip.task
		var config: Array=TASKS[task]
		var detail: String=task+" · 空手返回"
		if h.trip.success:
			var owner: Dictionary=db.home("player")
			owner.cash+=int(config[2])
			owner.materials=int(owner.get("materials",0))+1
			if task=="附近超市": owner.food=int(owner.get("food",0))+2
			if task=="特殊调查":
				var treasure: String=expedition_treasure()
				owner.items.append({"id":treasure,"clip":0})
			var item: String=config[3]
			var amount:=3 if task=="医院搜集" else 1
			for i in amount:
				owner.items.append({"id":item,"clip":300 if item in ["armor","helmet"] else 0,"value":0})
			h.cash+=int(config[2]) / 4
			detail="%s · $%d 和 %s ×%d"%[task,config[2],{"armor":"护甲","helmet":"头盔","ammo":"主武器弹药包","medkit":"医疗包"}[item],amount]
		elif task=="特殊调查":
			h.distress=true
			detail="收到求救信号 · 下局按 T 接取护送委托"
		h.report=detail
		var mail: Array=h.get_or_add("mail",[])
		mail.push_front(detail)
		h.mail=mail.slice(0,8)
		h.erase("trip")
		count+=1
	return count>0 and write(db,"%d 名成员已返回，详情见伙伴档案"%count)

func expedition_treasure() -> String:
	return preload("res://scripts/survival_collection.gd").draw(randi_range(7000,9999))

func schedule(h: Dictionary,hour: int) -> String:
	if h.has("trip"): return h.trip.task
	var t:=posmod(hour+int(h.get("traits",{}).get("exploration",3))-3,24)
	if t<7 or t>=23: return "休息"
	if t in [7,8,12,18]: return "用餐"
	if t<12: return "整理仓库"
	return "自由活动" if t<18 else "客厅休闲"

func toggle(db,id: String) -> void:
	if id in roster: roster.erase(id)
	elif roster.size()<2 and available(db,id) and db.home("ai/"+id).favor>=90: roster.append(id)

func show(db,menu,id: String) -> void:
	focus=id
	notice=""
	db.open(menu)

func action(db,menu,callback: Callable) -> void:
	notice=""
	callback.call()
	db.open(menu)

func social(db,menu) -> void:
	var owner: Dictionary=db.home("player")
	var now:=int(Time.get_unix_time_from_system())
	menu.button(menu.top,"刷新",db.open.bind(menu))
	if focus=="":
		menu.info.text="好感 10 可做客，75 可入住，90 可共同出发。外出期间不参加对局。"
		for id in menu.survival_roles:
			var h: Dictionary=db.home("ai/"+id)
			if h.favor==0 and not h.has("history") and not h.get("resident",false): continue
			var state: String="同行" if id in roster else ("外出" if h.has("trip") else ("常住" if h.get("resident",false) else relation(h.favor)))
			menu.button(menu.grid,"%s · %s %d"%[menu.catalog.roles[id].name,state,h.favor],show.bind(db,menu,id))
		return
	var h: Dictionary=db.home("ai/"+focus)
	menu.model_frame.show()
	menu.load_role_model(menu.catalog.roles[focus])
	var resident: bool=h.get("resident",false)
	menu.button(menu.top,"伙伴列表",show.bind(db,menu,""))
	menu.description.text="%s · %s %d　%s　出发 %d 次 / 撤离 %d 次"%[menu.catalog.roles[focus].name,relation(h.favor),h.favor,schedule(h,owner.get("hour",8)),h.trips,h.returns]
	menu.info.text=str(h.get("report",""))+"\n"+ "\n".join(h.get("history",[]).slice(-4))
	menu.button(menu.grid,"往来邮件",mailbox.bind(db,menu,focus))
	if h.get("distress",false):
		menu.description.text+=" · 等待救援"
		return
	if h.has("trip"):
		menu.description.text+="　还需 %d 秒"%maxi(0,int(h.trip.end)-now)
		return
	menu.button(menu.grid,"伙伴关系",relationships.bind(db,menu,focus))
	menu.button(menu.grid,"拜访对方家园",db.visit.bind(menu,focus,true)).disabled=h.favor<10
	menu.button(menu.grid,"邀请做客",db.visit.bind(menu,focus)).disabled=h.favor<10
	var appointment: Dictionary=owner.get("appointment",{})
	var booked: bool=appointment.get("id","")==focus
	if booked: menu.info.text+="\n来访倒计时 %ds · 在小屋门口按 F 迎接"%maxi(0,int(appointment.at)-now)
	if appointment.is_empty() or booked:
		menu.button(menu.grid,"改约到 1 分钟后" if booked else "预约 1 分钟后来访",action.bind(db,menu,book.bind(db,focus))).disabled=h.favor<10
		if booked: menu.button(menu.grid,"取消预约",action.bind(db,menu,book.bind(db,"")))
	menu.button(menu.grid,"迁出" if resident else "邀请入住",action.bind(db,menu,enlist.bind(db,focus))).disabled=not resident and (h.favor<75 or members(db).size()>=BEDS[int(owner.get("level",1))-1])
	menu.button(menu.grid,"取消同行" if focus in roster else "下局同行",action.bind(db,menu,toggle.bind(db,focus))).disabled=focus not in roster and (roster.size()>=2 or h.favor<90)
	if resident and focus not in roster and h.favor>=40:
		for task in TASKS:
			menu.button(menu.grid,"%s · %d 分钟"%[task,TASKS[task][0]],action.bind(db,menu,send_now.bind(db,focus,task)))

func book(db,id: String) -> void:
	var owner: Dictionary=db.home("player")
	if id=="":
		owner.erase("appointment")
		write(db,"已取消预约")
	elif available(db,id) and db.home("ai/"+id).favor>=10:
		owner.appointment={"id":id,"at":int(Time.get_unix_time_from_system())+60}
		write(db,"已预约，在小屋等待敲门")

func visit_request(db,id: String) -> String:
	var owner: Dictionary=db.home("player")
	var host: Dictionary=db.home("ai/"+id)
	if host.get("repair_done",false): return "谢谢你帮忙修好了柜子，随时欢迎再来。"
	if not host.get("repair_requested",false):
		host.repair_requested=true
		var line:="储物柜缺少配件。能带 1 份建材过来吗？交付后好感 +8。"
		var mail: Array=host.get_or_add("mail",[])
		mail.push_front(line)
		host.mail=mail.slice(0,8)
		return line if write(db,line) else notice
	if owner.get("materials",0)<1: return "缺少建材，派遣成员探索可获得建材。"
	owner.materials-=1
	host.repair_done=true
	if "储物柜" not in host.furniture: host.furniture.append("储物柜")
	host.favor=mini(100,host.favor+8)
	var line:="修好了！下次来看看我的储物柜。好感 +8"
	if host.favor>=90:
		line+=" · 柜子背后有张我们初遇时的照片。下次出发，也带上我吧。"
	var mail: Array=host.get_or_add("mail",[])
	mail.push_front(line)
	host.mail=mail.slice(0,8)
	return line if write(db,line) else notice

func send_now(db,id: String,task: String) -> void:
	dispatch(db,id,task,int(Time.get_unix_time_from_system()))

func category(menu,e: Dictionary) -> String:
	if menu.supplies.Inventory.TREASURE.has(e.id): return "藏品"
	if e.id in ["armor","helmet"]: return "防具"
	return "补给" if menu.supplies.LABEL.has(e.id) else "装备"

func value(menu,e: Dictionary) -> int:
	if e.id=="fieldpack" and not e.clip: return 0
	if menu.supplies.Inventory.TREASURE.has(e.id): return menu.supplies.Inventory.value(menu.catalog,e)
	return maxi(20,int(menu.catalog.weapons.get(e.id,{}).get("price",200)) / 4)

func indices(db,menu,items: Array) -> Array:
	var list:=range(items.size())
	if filter_name in ["主武器","副武器"]:
		var slot: String="primary" if filter_name=="主武器" else "secondary"
		list=list.filter(func(i):return menu.catalog.weapons.get(items[i].id,{}).get("slot","")==slot)
	elif filter_name!="全部": list=list.filter(func(i):return category(menu,items[i])==filter_name)
	if descending: list.sort_custom(func(a,b):return value(menu,items[a])>value(menu,items[b]))
	return list

func sort_by(db,menu,name: String) -> void:
	if name=="估价": descending=not descending
	else: filter_name=name
	db.page=0
	db.open(menu)

func sell(db,menu,selection: Array=db.selected) -> void:
	var h: Dictionary=db.home("player")
	if selection.is_empty() or selection.any(func(i):return i<0 or i>=h.items.size() or h.items[i].get("locked",false) or db.prep.reserved(h.items[i])): return
	var indices_to_sell: Array=selection.duplicate()
	indices_to_sell.sort()
	indices_to_sell.reverse()
	var income:=0
	for i in indices_to_sell:
		income+=value(menu,h.items[i])
		h.items.remove_at(i)
	h.cash+=income
	if write(db,"出售成功，收入 $%d"%income): db.selected.clear()
	db.open(menu)

func confirm_sale(db,menu,selection: Array=db.selected) -> void:
	menu.reset()
	menu.title.text="确认出售 · 共 %d 件"%selection.size()
	var h: Dictionary=db.home("player")
	var price:=0
	for i in selection:
		var e: Dictionary=h.items[i]
		var label: String=menu.supplies.pack_name(e.id,e.clip) if menu.supplies.LABEL.has(e.id) else menu.catalog.weapons.get(e.id,{}).get("name",e.id)
		price+=value(menu,e)
		menu.button(menu.grid,"%s  $%d"%[label,value(menu,e)],func():pass).disabled=true
	menu.description.text="出售后将从家园移除，包括其它分类里勾选的物品。"
	menu.button(menu.footer,"取消",db.open.bind(menu))
	menu.button(menu.footer,"确认出售  $%d"%price,sell.bind(db,menu,selection))

func relationships(db,menu,id: String) -> void:
	menu.reset()
	menu.title.text="人物关系  /  "+str(menu.catalog.roles[id].name)
	menu.description.text="记录共同作战、救援、遭遇和撤离经历"
	var edges: Dictionary=db.home("ai/"+id).get("relations",{})
	for key in edges:
		var r: Dictionary=edges[key]
		var name: String="你" if key=="player" else menu.catalog.roles.get(key.trim_prefix("ai/"),{}).get("name",key)
		var l:=Label.new()
		l.text="%s · 关系 %d\n共同作战 %d  共同撤离 %d  获救 %d  受伤 %d\n%s"%[name,r.favor,r.get("共同作战",0),r.get("共同撤离",0),r.get("获救",0),r.get("受伤",0)," / ".join(r.get("causes",[]))]
		menu.grid.add_child(l)
	menu.info.text="暂无共同经历" if edges.is_empty() else "每名角色独立记录自己的经历"
	menu.button(menu.footer,"返回",db.open.bind(menu))

func mailbox(db,menu,id: String) -> void:
	menu.reset()
	menu.title.text="往来邮件 / "+str(menu.catalog.roles[id].name)
	var mail: Array=db.home("ai/"+id).get("mail",[])
	for line in mail:
		var l:=Label.new()
		l.text=str(line)
		menu.grid.add_child(l)
		menu.grid.add_child(Control.new())
	menu.info.text="最近八封来信" if not mail.is_empty() else "暂无来信"
	menu.button(menu.footer,"返回",db.open.bind(menu))

func garden(db,menu) -> void:
	var h: Dictionary=db.home("player")
	var now:=int(Time.get_unix_time_from_system())
	var remaining:=maxi(0,int(h.get("harvest",0))-now)
	menu.reset()
	menu.title.text="家园 / 菜圃与工坊"
	menu.description.text="建材 %d · 蔬菜 %d · 存款 $%d"%[h.get("materials",0),h.get("food",0),h.cash]
	menu.info.text="派遣成功可以得到建材。种下蔬菜 10 分钟后收获，离线也生长。靠近灶台选择菜谱。"
	if h.has("harvest"):
		menu.button(menu.grid,"收获 3 份蔬菜" if not remaining else "生长中 · 剩余 %ds"%remaining,work.bind(db,menu,"收获")).disabled=remaining>0
	else:
		menu.button(menu.grid,"播种 · $60",work.bind(db,menu,"播种")).disabled=h.cash<60
	menu.button(menu.grid,"刷新",garden.bind(db,menu))
	for item in db.FURNITURE:
		var cost:=ceili(db.FURNITURE[item]/100.0)
		menu.button(menu.grid,"制作%s · %d 建材"%[item,cost],work.bind(db,menu,item)).disabled=item in h.furniture or h.get("materials",0)<cost
	menu.button(menu.footer,"返回布置",db.open.bind(menu))

func work(db,menu,action: String) -> void:
	var h: Dictionary=db.home("player")
	var now:=int(Time.get_unix_time_from_system())
	if action=="播种":
		if h.cash<60 or h.has("harvest"): return
		h.cash-=60
		h.harvest=now+600
	elif action=="收获":
		if not h.has("harvest") or now<h.harvest: return
		h.food=int(h.get("food",0))+3
		h.erase("harvest")
	elif db.FURNITURE.has(action):
		var cost:=ceili(db.FURNITURE[action]/100.0)
		if action in h.furniture or h.get("materials",0)<cost: return
		h.materials-=cost
		h.furniture.append(action)
	else: return
	if not write(db,action+" 已完成"):
		db.open(menu)
		return
	db.wallet=mini(h.cash,db.wallet)
	garden(db,menu)
	menu.info.text=notice
	notice=""
