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
var residents:=[]
var visitor_id:=""
var world:=Node3D.new()
var feedback:=""
var clock := 0.0
var busy := 0.0
var activity := ""

func setup(ui,store,id: String) -> void:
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
	avatar=load(role.model).instantiate()
	world.add_child(avatar)
	avatar.hide()
	var selected: Dictionary=homes.loadout(menu.catalog)
	preload("res://scripts/survival_pack_model.gd").attach(avatar,selected.code)
	var players:=avatar.find_children("*","AnimationPlayer",true,false)
	if players: motion=players[0]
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
	for item in store.home("player").furniture:
		match item:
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
	var exhibit: Array=store.home("player").get("exhibit",[])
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
	clock=float(store.home("player").get("hour",8))
	for member in store.community.members(store):
		if member not in guests and member in menu.survival_roles and store.community.available(store,member):
			if store.community.schedule(store.home("ai/"+member),clock)!="休息": guests.append(member)
	var seats:=[Vector3(0,.914,-1.8),Vector3(1.4,.914,-2.52),Vector3(-1.65,.914,-2.8),Vector3(3.62,.914,-1.4)]
	for person in guests.slice(0,seats.size()):
		var role: Dictionary=menu.catalog.roles[person]
		var model: Node3D=load(role.model).instantiate()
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
	else:
		h.warm=true
		feedback="热餐 · 下局前五分钟降温减半"
	if not homes.save():
		homes.read_save()
		feedback="保存失败，未获得增益"
	refresh_people()

func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and busy<=0:
		cam.rotation.y-=event.relative.x*.003
		cam.rotation.x=clampf(cam.rotation.x-event.relative.y*.003,-1.35,1.35)
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			menu.panel.show()
			homes.open(menu)
			queue_free()
		elif event.keycode==KEY_V:
			third_person=not third_person
			update_avatar(false)
			get_viewport().set_input_as_handled()
		elif event.keycode==KEY_F and busy<=0:
			activity=nearby()
			if activity!="": busy=2.0

func nearby() -> String:
	for id in furniture:
		if id in ["床","灶台"] and cam.position.distance_to(furniture[id])<2.52: return "休息" if id=="床" else "做饭"
	return ""

func update_avatar(moving: bool) -> void:
	avatar.visible=third_person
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
	var previous:=cam.position
	if busy>0:
		busy=maxf(0,busy-delta)
		if busy==0:
			finish_activity()
	else:
		var axis := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
		axis+=Vector2(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
		var step := Vector3(axis.x,0,axis.y).limit_length().rotated(Vector3.UP,cam.rotation.y)
		var dest: Vector3=(cam.position+step*delta*3).clamp(Vector3(-4,1.6,-3.55),Vector3(4,1.6,3.55))
		var bounds:={"展台":Vector2(.63,1.31),"床":Vector2(1.35,1.05),"灶台":Vector2(1.08,.66),"木桌":Vector2(.94,.66),"椅子":Vector2(.46,.46)}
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
	if third_person: update_avatar(previous!=cam.position)
	label.text="我的小屋 · %02d:00　WASD 移动　鼠标环视　V 切换视角　Esc 返回家园"%int(clock)
	label.text+="　外观 · "+str(menu.catalog.roles[menu.selected_role].name)
	if residents: label.text+="\n"
	for resident in residents: label.text+=str(resident.name)+"　"
	if feedback!="": label.text+="\n"+feedback
	if busy>0: label.text+="\n%s中  %d%%"%[activity,roundi((2-busy)*50)]
	elif nearby()!="": label.text+="\n[F] "+nearby()
