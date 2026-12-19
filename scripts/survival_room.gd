extends SubViewportContainer

const Interior=preload("res://scripts/survival_interior.gd")
var view := SubViewport.new()
var cam := Camera3D.new()
var follow := Camera3D.new()
var avatar: Node3D
var motion: AnimationPlayer
var third_person:=false
var label := Label.new()
var furniture := {}
var homes
var menu
var guest: Node3D
var waiting:=""
var check_at:=0

func doorbell() -> void:
	var now:=Time.get_ticks_msec()
	if away or visitor_id!="" or waiting!="" or now<check_at: return
	check_at=now+750
	var entry: Dictionary=house.get("appointment",{})
	if entry.is_empty() or Time.get_unix_time_from_system()<entry.at or not menu.survival_roles.has(entry.id) or not homes.community.available(homes,entry.id): return
	waiting=entry.id
	feedback="%s 正在敲门 · 到入口按 F 迎接"%menu.catalog.roles[waiting].name
	var sound:=AudioStreamWAV.new()
	sound.mix_rate=22050
	sound.format=AudioStreamWAV.FORMAT_16_BITS
	var pcm:=PackedByteArray()
	pcm.resize(22050)
	for i in 11025:
		var t:=float(i%5512)/22050
		pcm.encode_s16(i*2,int(6400*exp(-32*t)*(sin(1131*t)+.65*sin(2020*t)+.25*sin(3650*t))))
	sound.data=pcm
	var player:=AudioStreamPlayer.new()
	add_child(player)
	player.stream=sound
	player.finished.connect(player.queue_free)
	player.play()

func welcome() -> void:
	var id:=waiting
	var friend: Dictionary=homes.home("ai/"+id)
	house.erase("appointment")
	var gift: bool=friend.favor>=40 and friend.cash>=60 and not friend.get("welcome_gift",false)
	if gift:
		friend.cash-=60
		friend.welcome_gift=true
		house.food=int(house.get("food",0))+1
	if not homes.save():
		homes.read_save()
		house=homes.home("player")
		feedback="迎接未保存，请重试"
		return
	waiting=""
	visitor_id=id
	refresh_people()
	feedback="来访者带来一份新鲜蔬菜" if gift else "来访者已经进屋"
var residents:=[]
var visitor_id:=""
var world:=Node3D.new()
var feedback:=""
var clock := 0.0
var actions:=preload("res://scripts/home_motion.gd").new()
var busy := 0.0
var activity := ""

var recipe:=0
const RECIPES=["家常热餐","蔬菜汤","蔬菜炖锅"]
var away:=false
var house: Dictionary
var fixtures:={}
var moving_item:=""
var original:=Vector3.ZERO
const BOUNDS={"储物柜":Vector2(.56,.92),"展台":Vector2(.63,1.31),"床":Vector2(1.35,1.05),"灶台":Vector2(1.08,.66),"木桌":Vector2(.94,.66),"椅子":Vector2(.46,.46)}

func setup(ui,store,id: String,visiting:=false) -> void:
	away=visiting
	house=store.home("ai/"+id if away else "player")
	homes=store
	menu=ui
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stretch=true
	view.own_world_3d=true
	add_child(view)
	view.add_child(world)
	world.add_child(cam)
	world.add_child(follow)
	cam.current=true
	var role: Dictionary=menu.catalog.roles[menu.selected_role]
	avatar = preload("res://scripts/studio_pose.gd").instantiate_model(load(role.model))
	world.add_child(avatar)
	avatar.hide()
	var selected: Dictionary=homes.loadout(menu.catalog)
	preload("res://scripts/survival_pack_model.gd").attach(avatar,selected.code)
	var players:=avatar.find_children("*","AnimationPlayer",true,false)
	if players: motion=players[0]
	actions.setup(self,role)
	cam.position=Vector3(0,1.6,3.4)
	cam.rotation.x=-.18
	view.msaa_3d=Viewport.MSAA_4X
	var light := OmniLight3D.new()
	world.add_child(light)
	light.position=Vector3(0,2.6,0)
	light.omni_range=14
	light.light_energy=1.15
	light.shadow_enabled=true
	light.light_color=Color("#ffe8c5")
	var interior:=Interior.new()
	interior.shell(world)
	for item in house.furniture:
		var index:=world.get_child_count()
		match item:
			"储物柜":
				furniture[item]=Vector3(4.03,0,2.64)
				interior.locker(world,furniture[item])
			"床":
				furniture[item]=Vector3(-3.22,0,-.68)
				interior.bed(world,furniture[item])
			"灶台":
				furniture[item]=Vector3(2.92,0,-3.47)
				interior.stove(world,furniture[item])
			"木桌","椅子":
				var path := "WoodenTable_01" if item=="木桌" else "GreenChair_01"
				var prop=load("res://assets/maps/winter/library/"+path+".scn").instantiate()
				world.add_child(prop)
				prop.position=Vector3(2.78 if item=="木桌" else 1.68,0,.65)
				if item=="木桌": prop.scale.y=1.38
				else: prop.rotation.y=-PI*.5
				furniture[item]=prop.position
		if world.get_child_count()>index:
			fixtures[item]=world.get_child(index)
			var saved: Array=house.get("layout",{}).get(item,[])
			if saved.size()==2:
				furniture[item]=Vector3(saved[0],0,saved[1])
				fixtures[item].position=furniture[item]
	var exhibit: Array=house.get("exhibit",[])
	if not exhibit.is_empty():
		furniture["展台"]=Vector3(-4.03,0,2.03)
		interior.showcase(world,furniture["展台"],exhibit)
	visitor_id=id
	refresh_people()
	add_child(label)
	label.position=Vector2(28,24)
	label.add_theme_font_size_override("font_size",19)
	label.add_theme_constant_override("outline_size",6)
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func refresh_people() -> void:
	for model in residents:
		world.remove_child(model)
		model.queue_free()
	residents.clear()
	guest=null
	var store=homes
	var id:=visitor_id
	var guests: Array=[] if id=="" else [id]
	clock=float(house.get("hour",8))
	for member in ([] if away else store.community.members(store)):
		if member not in guests and member in menu.survival_roles and store.community.available(store,member):
			if store.community.schedule(store.home("ai/"+member),clock)!="休息": guests.append(member)
	var seats:=[Vector3(0,.914,-1.8),Vector3(1.4,.914,-2.52),Vector3(-1.65,.914,-2.8),Vector3(3.62,.914,-1.4)]
	for person in guests.slice(0,seats.size()):
		var role: Dictionary=menu.catalog.roles[person]
		var model: Node3D = preload("res://scripts/studio_pose.gd").instantiate_model(load(role.model))
		world.add_child(model)
		model.position=seats[residents.size()]
		if model.position.distance_to(cam.position)<.83: model.position=Vector3(-.4,.914,1.7)
		model.rotation.y=-PI*.5
		var players:=model.find_children("*","AnimationPlayer",true,false)
		if not players.is_empty(): players[0].play(role.animations.get("idle","idle1"))
		model.name=("访客_" if person==id else "住户_")+str(role.name)
		residents.append(model)
		if person==id: guest=model

func finish_activity() -> void:
	var h: Dictionary=homes.home("player")
	clock=fposmod(clock+(8 if activity=="休息" else 1),24)
	h.hour=clock
	if activity=="休息":
		h.rested=true
		feedback="精力充沛 · 下局前五分钟舒适负重 +5 kg"
	elif activity=="做饭":
		h.warm=true
		feedback="热餐 · 下局前五分钟降温减半"
		if recipe>0 and h.get("food",0)>=recipe:
			h.food-=recipe
			h.meal=RECIPES[recipe]
			feedback+=" · "+("额外回温" if recipe==1 else "额外体力恢复")
		recipe=0
	else:
		feedback="休息片刻，时间推进一小时"
	if not homes.save():
		homes.read_save()
		feedback="保存失败，未获得增益"
	refresh_people()

func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and busy<=0:
		cam.rotation.y-=event.relative.x*.003
		cam.rotation.x=clampf(cam.rotation.x-event.relative.y*.003,-1.35,1.35)
	if event is InputEventKey and event.pressed and not event.echo:
		if not away and event.keycode==KEY_R and busy<=0 and nearby()=="做饭":
			recipe=(recipe+1)%RECIPES.size()
			get_viewport().set_input_as_handled()
			return
		if not away and event.keycode==KEY_G and busy<=0:
			get_viewport().set_input_as_handled()
			reposition()
			return
		if moving_item!="":
			if event.keycode==KEY_ESCAPE:
				fixtures[moving_item].position=original
				moving_item=""
				feedback="已取消移动"
			return
		if event.keycode==KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			menu.panel.show()
			homes.open(menu)
			queue_free()
		elif event.keycode==KEY_V and busy<=0:
			third_person=not third_person
			update_avatar(false)
			get_viewport().set_input_as_handled()
		elif event.keycode==KEY_F and busy<=0 and away and nearby()!="":
			feedback=homes.community.visit_request(homes,visitor_id)
			house=homes.home("ai/"+visitor_id)
			get_viewport().set_input_as_handled()
		elif event.keycode==KEY_F and busy<=0 and not away:
			if nearby()=="开门迎接":
				welcome()
				get_viewport().set_input_as_handled()
				return
			if nearby()=="打开仓库":
				menu.panel.show()
				homes.switch_tab(menu,"仓库")
				queue_free()
				get_viewport().set_input_as_handled()
				return
			activity=nearby()
			if activity=="做饭" and house.get("food",0)<recipe:
				feedback="蔬菜不足，可到菜圃种植"
				return
			if activity!="": actions.begin(self)

func nearby() -> String:
	if away:
		if not guest or cam.position.distance_to(guest.position)>2.8: return ""
		if house.get("repair_done",false): return "交谈"
		return "交付 1 份建材" if house.get("repair_requested",false) else "询问私人委托"
	if moving_item!="": return ""
	if waiting!="" and cam.position.distance_to(Vector3(0,1.6,3.7))<2: return "开门迎接"
	if furniture.has("储物柜") and cam.position.distance_to(furniture["储物柜"])<2.52: return "打开仓库"
	if furniture.has("椅子") and cam.position.distance_to(furniture["椅子"])<2.1: return "坐下"
	for id in furniture:
		if id in ["床","灶台"] and cam.position.distance_to(furniture[id])<2.52: return "休息" if id=="床" else "做饭"
	return ""

func update_avatar(moving: bool) -> void:
	avatar.visible=third_person
	actions.hands.visible=not third_person
	if not third_person:
		cam.current=true
		return
	follow.current=true
	avatar.position=cam.position-Vector3.UP*(1.6-.9144)
	avatar.rotation.y=cam.rotation.y+PI*.5
	var anims: Dictionary=menu.catalog.roles[menu.selected_role].animations
	var clip: String=anims.get("walk","walk") if moving else anims.get("idle","idle1")
	if motion and motion.has_animation(clip) and motion.current_animation!=clip: motion.play(clip)
	var focus:=avatar.position+Vector3.UP*.16
	var offset:=Vector3(0,.68+cam.rotation.x*-.65,2.55).rotated(Vector3.UP,cam.rotation.y)
	var dest:=focus+offset
	# At a wall, switch to a front view instead of looking through the wall.
	if absf(dest.x)>4.25 or absf(dest.z)>3.85: dest=focus+Vector3(-offset.x,offset.y,-offset.z)
	follow.position=dest.clamp(Vector3(-4.25,.65,-3.85),Vector3(4.25,2.55,3.85))
	follow.look_at(focus)

func _process(delta: float) -> void:
	doorbell()
	var previous:=cam.position
	if busy>0:
		busy=maxf(0,busy-delta)
		actions.pose(self)
		if busy==0:
			finish_activity()
	else:
		var axis := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
		axis+=Vector2(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
		var step := Vector3(axis.x,0,axis.y).limit_length().rotated(Vector3.UP,cam.rotation.y)
		var dest: Vector3=(cam.position+step*delta*3).clamp(Vector3(-4,1.6,-3.55),Vector3(4,1.6,3.55))
		var bounds:=BOUNDS
		for dimension in [0,2]:
			var next:=cam.position
			next[dimension]=dest[dimension]
			var blocked:=false
			for item in furniture:
				var d: Vector3=(next-furniture[item]).abs()
				if d.x<bounds[item].x and d.z<bounds[item].y: blocked=true
			for resident in residents:
				if next.distance_to(resident.position)<.85: blocked=true
			if not blocked: cam.position=next
	if moving_item!="":
		var aim: Vector3=cam.position+Vector3.FORWARD.rotated(Vector3.UP,cam.rotation.y)*2.1
		fixtures[moving_item].position=Vector3(snappedf(aim.x,.1),0,snappedf(aim.z,.1))
	if busy<=0:
		if third_person: update_avatar(previous!=cam.position)
		else: actions.walk(delta,previous!=cam.position)
	label.text="我的小屋 · %02d:00　WASD 移动　鼠标环视　V 切换视角　Esc 返回家园"%int(clock)
	if away: label.text=str(menu.catalog.roles[visitor_id].name)+" 的家 · WASD 移动 · Esc 离开"
	else: label.text+="　外观 · "+str(menu.catalog.roles[menu.selected_role].name)+"  G 移动家具"
	if residents: label.text+="\n"
	for resident in residents: label.text+=str(resident.name)+"　"
	if feedback!="": label.text+="\n"+feedback
	if busy>0: label.text+="\n%s中  %d%%"%[activity,roundi((1-busy/actions.DURATION)*100)]
	elif nearby()!="":
		label.text+="\n[F] "+nearby()
		if nearby()=="做饭": label.text+=" · [R] 换菜谱 · %s · 需要蔬菜 %d / 持有 %d"%[RECIPES[recipe],recipe,house.get("food",0)]

func reposition() -> void:
	if moving_item=="":
		var distance:=2.9
		for item in fixtures:
			var d: float=cam.position.distance_to(furniture[item])
			if d<distance:
				moving_item=item
				distance=d
		if moving_item=="": feedback="请靠近家具"; return
		original=furniture[moving_item]
		feedback="移动"+moving_item+" · 转向选择位置，G 确认，Esc 取消"
		return
	var pos: Vector3=fixtures[moving_item].position
	var extent: Vector2=BOUNDS[moving_item]
	var center:=Vector2(pos.x,pos.z)
	if absf(pos.x)<extent.x+.82 and pos.z+extent.y>2.7: return
	feedback="位置被占用或超出墙壁，请换个位置"
	if absf(pos.x)+extent.x>4.58 or absf(pos.z)+extent.y>4.18: return
	var area:=Rect2(center-extent,extent*2)
	if area.has_point(Vector2(cam.position.x,cam.position.z)) or area.has_point(Vector2(0,3.4)): return
	for other in furniture:
		if other==moving_item: continue
		var delta: Vector3=pos-furniture[other]
		var gap: Vector2=extent+BOUNDS[other]-Vector2(.3,.3)
		if absf(delta.x)<gap.x and absf(delta.z)<gap.y: return
	for visitor in residents:
		if area.has_point(Vector2(visitor.position.x,visitor.position.z)): return
	var old: Dictionary=house.get("layout",{})
	house.layout=old.duplicate()
	house.layout[moving_item]=[pos.x,pos.z]
	if homes.save():
		furniture[moving_item]=pos
		feedback="摆放已保存"
	else:
		house.layout=old
		fixtures[moving_item].position=original
		feedback="保存失败，已复位"
	moving_item=""
