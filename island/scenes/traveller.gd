extends CharacterBody3D
# Ground locations use world-space entrance aprons, not building centre points.
const STOPS=[
 [-58.59,36.08,394.94,9.0,-5.2], [0,3.5,70,5,0], [1910,14.2,76,0,6],
 [1750,12.95,73,180,4], [-729,42.9,-391,0,4], [1982,14.23,64,0,10],
 [2540,14.42,2474,0,3],[2280-10,8.45,68,-31,3],[64,10.5,1912,0,2],
 [2290,10.8,2648,90,1]
]
@onready var aim=$Aim
@onready var eye=$Aim/Eye
@onready var island=get_parent()
var third=false
var flying=false
var model
var anim
var clip=""
var ray=SphereShape3D.new()
var locked=false
var atlas=false
var bookmark=[]
var hint=Label.new()
var lift_id=0
var selected_floor=0

func select_stop(stop):
    if stop.get_instance_id()!=lift_id:
        lift_id=stop.get_instance_id()
        selected_floor=stop.get_meta("level")

func ride(stop):
    var current=stop.get_meta("level")
    if stop.has_node("Deck"):
        var deck=stop.get_node("Deck")
        var p=stop.to_local(global_position)
        var aboard=absf(p.z)<.48 and absf(p.y-deck.position.y)<.26
        var target=.8 if deck.position.y<.4 else 0.
        if not aboard and (absf(p.z)<.96 or absf(p.y-target)>.25):return
        locked=true
        flying=false
        velocity=Vector3.ZERO
        var t=create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
        t.tween_property(deck,"position:y",target,1.15)
        if aboard:t.tween_property(self,"global_position",stop.global_position+Vector3.UP*(target+.025),1.15)
        await t.finished
        locked=false
        return
    var dest=island.interiors.destination(stop,selected_floor)
    if dest==null or selected_floor==current:return
    locked=true
    flying=false
    velocity=Vector3.ZERO
    eye.position=Vector3.ZERO
    if model:model.hide()
    var close=create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
    close.tween_property(self,"global_position",stop.global_position+Vector3.UP*.035,.28)
    close.tween_property(stop.get_node("Left"),"position:x",-.301,.42)
    close.tween_property(stop.get_node("Right"),"position:x",.301,.42)
    await close.finished
    var step=1 if selected_floor>current else -1
    for floor_number in range(current,selected_floor,step):
        hint.text="电梯   %02d  →  %02d"%[floor_number+1,selected_floor+1]
        hint.show()
        await get_tree().create_timer(.16).timeout
    stop.get_node("Left").position.x=-.903
    stop.get_node("Right").position.x=.903
    global_position=dest
    lift_id=0
    island.schedule(aim.global_position,true)
    var arrival=island.interiors.at_lift(self)
    if arrival:
        select_stop(arrival)
        var opening=create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
        opening.tween_property(arrival.get_node("Left"),"position:x",-.903,.42).from(-.301)
        opening.tween_property(arrival.get_node("Right"),"position:x",.903,.42).from(.301)
        await opening.finished
    locked=false
    update_view()
func toggle_map():
    atlas=not atlas
    if atlas:
        bookmark=[global_position,aim.rotation,flying,eye.fov]
        flying=true
        eye.fov=69.
        global_position=Vector3(1024.,3198.397,1038.)
        aim.rotation=Vector3(-1.56642,0.,0.)
    else:
        global_position=bookmark[0]
        aim.rotation=bookmark[1]
        flying=bookmark[2]
        eye.fov=bookmark[3]
    velocity=Vector3.ZERO
    update_view()
    island.schedule(aim.global_position,true)


func _ready():
    Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
    ray.radius=.155
    var overlay=CanvasLayer.new()
    add_child(overlay)
    overlay.add_child(hint)
    hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
    hint.grow_horizontal=Control.GROW_DIRECTION_BOTH
    hint.position.y-=90
    hint.add_theme_constant_override("outline_size",6)
    hint.mouse_filter=Control.MOUSE_FILTER_IGNORE
    var path="res://island/actor/Walker.glb"
    if ResourceLoader.exists(path):
        model=load(path).instantiate()
    else:
        var doc=GLTFDocument.new()
        var state=GLTFState.new()
        if doc.append_from_file(path,state)==OK:model=doc.generate_scene(state)
    if model:
        add_child(model)
        model.scale=Vector3.ONE*1.29
        var textile=ShaderMaterial.new()
        textile.shader=preload("res://island/shaders/runner.gdshader")
        textile.set_shader_parameter("fabric",load("res://island/house/knitted_fleece/knitted_fleece_diff_2k.jpg"))
        textile.set_shader_parameter("weave",load("res://island/house/knitted_fleece/knitted_fleece_nor_gl_2k.jpg"))
        for part in model.find_children("*","MeshInstance3D",true,false):
            part.material_override=textile
        model.rotation.y=PI
        model.visible=false
        anim=model.find_child("*AnimationPlayer*",true,false)
        if anim:
            for n in anim.get_animation_list():
                if n!="RESET":
                    clip=n
                    anim.get_animation(clip).loop_mode=Animation.LOOP_LINEAR
                    anim.play(clip)
                    anim.seek(.18,true)
                    anim.speed_scale=0
                    break

func transfer(id):
    arrive(STOPS[id])

func arrive(a):
    if atlas:
        atlas=false
        eye.fov=bookmark[3]
    position=Vector3(a[0],maxf(a[1],island.elevation(a[0],a[2])+.09),a[2])
    velocity=Vector3.ZERO
    flying=false
    aim.rotation=Vector3(deg_to_rad(a[4]),deg_to_rad(a[3]),0)
    eye.position=Vector3.ZERO
    if model:model.rotation.y=aim.rotation.y+PI
    island.schedule(aim.global_position,true)
    update_view()

func _unhandled_input(ev):
    if locked:return
    if not atlas and ev is InputEventKey and ev.pressed and ev.keycode in [KEY_UP,KEY_DOWN,KEY_HOME,KEY_END,KEY_F]:
        var stop=island.interiors.at_lift(self)
        if stop:
            select_stop(stop)
            var top=stop.get_meta("count")-1
            match ev.keycode:
                KEY_UP:selected_floor=mini(selected_floor+1,top)
                KEY_DOWN:selected_floor=maxi(selected_floor-1,0)
                KEY_HOME:selected_floor=0
                KEY_END:selected_floor=top
                KEY_F:
                    if not ev.echo:ride(stop)
            return
    if ev is InputEventKey and ev.pressed and not ev.echo:
        match ev.keycode:
            KEY_ESCAPE:
                Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
                get_tree().change_scene_to_file("res://scenes/entry.tscn")
            KEY_M:toggle_map()
            KEY_V:third=not third
            KEY_F:
                if not atlas and island.interiors.interact(self):return
                if atlas:toggle_map()
                flying=not flying
                velocity=Vector3.ZERO
                island.schedule(aim.global_position,true)
            KEY_0,KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9:transfer(ev.keycode-KEY_0)
            KEY_SPACE:
                if is_on_floor():velocity.y=4.6
    if ev is InputEventMouseButton and ev.pressed:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
    if not atlas and ev is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
        aim.rotation.y-=ev.relative.x*.0021
        aim.rotation.x=clampf(aim.rotation.x-ev.relative.y*.0021,-1.535,1.31)

func update_view():
    var back=0.
    if third and not flying:
        var query=PhysicsShapeQueryParameters3D.new()
        query.shape=ray
        query.transform=Transform3D(Basis(),aim.global_position)
        query.motion=aim.global_basis.z*4.12
        query.exclude=[get_rid()]
        var hit=get_world_3d().direct_space_state.cast_motion(query)
        back=maxf(0,4.12*hit[0]-.05)
    eye.position.z=back if back>.52 else 0.
    eye.position.x=0.
    if model:model.visible=back>.52

func _physics_process(dt):
    if locked:return
    hint.hide()
    if atlas:return
    var stop=island.interiors.at_lift(self)
    var door=island.interiors.nearest(self)
    if stop:
        select_stop(stop)
        hint.text="F  呼叫 / 升降平台" if stop.has_node("Deck") else "电梯  %02d → %02d   ↑↓ 选层   Home / End 首层 / 顶层   F 确认"%[stop.get_meta("level")+1,selected_floor+1]
        hint.show()
    else:
        lift_id=0
        if door:
            hint.text="F  关门" if island.interiors.opened.has(door.get_meta("key")) else "F  开门"
            hint.show()
    var axis=Vector3.ZERO
    if Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
        axis.x=float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A))
        axis.z=float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W))
    travel(dt,axis,Input.is_key_pressed(KEY_SHIFT))

func travel(dt,axis,fast):
    if flying:
        var lift=float(Input.is_key_pressed(KEY_E))-float(Input.is_key_pressed(KEY_Q))
        position+=(aim.basis*axis+Vector3.UP*lift).normalized()*dt*(110. if fast else 21.)
        position.y=clampf(position.y,.4,3800)
    else:
        var speed=4.9 if fast else 1.93
        var wish=axis.normalized().rotated(Vector3.UP,aim.rotation.y)*speed
        velocity.x=move_toward(velocity.x,wish.x,19.*dt)
        velocity.z=move_toward(velocity.z,wish.z,19.*dt)
        if not is_on_floor():velocity.y=maxf(velocity.y-16.*dt,-22.)
        if is_on_floor() and wish.length_squared()>.01 and test_move(global_transform,wish*dt):
            var step=Vector3.UP*.285
            if not test_move(global_transform,step) and not test_move(global_transform.translated(step),wish*dt):
                position+=step
        move_and_slide()
        if position.y<-.92:
            position.y=-.92
            velocity.y=0.
        if model and wish.length_squared()>.01:
            model.rotation.y=lerp_angle(model.rotation.y,atan2(wish.x,wish.z),minf(1.,dt*15.))
        if anim:anim.speed_scale=clampf(Vector2(velocity.x,velocity.z).length()*.64,0.,2.3)
    position.x=clampf(position.x,-1018.,3066.)
    position.z=clampf(position.z,-1018.,3066.)
    update_view()
