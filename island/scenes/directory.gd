extends CanvasLayer
# In-game arrival index. Records use the actual front normal and street-level
# entrance rather than the centre of the footprint or basement datum.
var catalog=[]
var matches=[]
var player
var places=ItemList.new()
var query=LineEdit.new()
var label=Label.new()
func build(game):
    player=game.hero
    catalog=[
        ["Pine House  /  Mountain lodge",Vector3(-58.59,36.08,394.94),.157],
        ["Porto  /  Harbour promenade",Vector3(0,6,70),0.],
        ["Cape Airfield  /  Apron",Vector3(-791,6.35,2382),1.57],
        ["Basin Airfield  /  Apron",Vector3(935,5.35,2094),-1.57],
        ["Ronghe  /  River Square",Vector3(63,10.24,1910),0.],
        ["Faro  /  Lighthouse",Vector3(144,0,-274),0.],
        ["East docks  /  Freight",Vector3(496,0,84),0.],
        ["Jade  /  Exchange crossing",Vector3(2066,8.38,171),.35],
        ["Jade  /  Granite House parking",Vector3(2082,8.32,164),PI],
        ["Summit  /  Observatory",Vector3(304,125.2,493),0.]
    ]
    for pass_id in 2:
        for h in game.db.sites:
            if bool(h[9])!=(pass_id==0):continue
            var point=Vector3(h[0],h[1],h[2])+Vector3(sin(h[5]),0,cos(h[5]))*(h[4]*.5+1.7)
            if h[13]!=null:point=Vector3(h[13][0],h[13][1],h[13][2])
            var kind=str(h[12] if h[12] else h[8])
            var name_=str(h[11] if h[11] else h[8]).capitalize()
            catalog.append(["%s   /   %s   ·   #%04d"%( [name_,kind.capitalize(),int(h[10])] ),point,h[5]])
    hide()
    var panel=PanelContainer.new()
    add_child(panel)
    panel.set_anchors_preset(Control.PRESET_CENTER)
    panel.size=Vector2(620,462)
    panel.offset_left=-310
    panel.offset_right=310
    panel.offset_top=-231
    panel.offset_bottom=231
    var style=StyleBoxFlat.new()
    style.bg_color=Color(.043,.082,.103,.97)
    style.set_corner_radius_all(10)
    style.set_content_margin_all(18)
    panel.add_theme_stylebox_override("panel",style)
    var stack=VBoxContainer.new()
    panel.add_child(stack)
    stack.add_theme_constant_override("separation",10)
    label.add_theme_font_size_override("font_size",20)
    stack.add_child(label)
    query.placeholder_text="输入地点英文名、建筑类型或 #编号"
    stack.add_child(query)
    places.size_flags_vertical=Control.SIZE_EXPAND_FILL
    places.auto_height=false
    places.add_theme_constant_override("v_separation",7)
    stack.add_child(places)
    var help=Label.new()
    help.text="回车或双击前往    /    Tab 关闭    /    关闭后 Esc 返回大厅\nV 视角    F 开关门 / 飞行    E / Q 升降    M 全岛    Shift 加速    空格 跳跃"
    help.modulate=Color(.72,.85,.86)
    stack.add_child(help)
    places.item_activated.connect(visit)
    query.text_changed.connect(refresh)
    query.text_submitted.connect(func(_q):if not matches.is_empty():visit(0))

func refresh(text):
    places.clear()
    matches.clear()
    for target in catalog:
        if not text.is_empty() and target[0].findn(text)==-1:continue
        var distance=roundi(player.position.distance_to(target[1]))
        places.add_item(target[0]+"     "+str(distance)+" m")
        matches.append(target)
    label.text="XXXX     /     海岛地点      ·      %d"%matches.size()
    if not matches.is_empty():places.select(0)

func _input(event):
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode==KEY_TAB or (visible and event.keycode==KEY_ESCAPE):
            get_viewport().set_input_as_handled()
            toggle()

func toggle():
    visible=not visible
    player.locked=visible
    Input.mouse_mode=Input.MOUSE_MODE_VISIBLE if visible else Input.MOUSE_MODE_CAPTURED
    if visible:
        query.clear()
        refresh("")
        query.grab_focus()

func visit(index):
    var target=matches[index]
    toggle()
    var a=target[1]
    player.arrive([a.x,a.y+.09,a.z,rad_to_deg(target[2]),0])
