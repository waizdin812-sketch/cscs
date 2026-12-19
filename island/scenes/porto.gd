extends Node
# The street elevation is parallel to world XY. Mirror the eye in its glazing
# plane, then project through the bounds of that plane, not the player's FOV.
const MASK=1<<17
const CENTER=Vector3(2540.,22.15,2468.07)
var view:SubViewport
var lens:Camera3D
var panes=[]
var game
var last=Vector3.INF
var active=false
func setup(world):
    game=world
    process_priority=50
    for key in ["porto_glazing","porto_entry"]:
        panes.append(world.library.surface(key))
    world.eye.set_cull_mask_value(18,true)

func mount():
    view=SubViewport.new()
    view.size=Vector2i(1280,512)
    view.render_target_update_mode=SubViewport.UPDATE_DISABLED
    view.world_3d=game.get_world_3d()
    add_child(view)
    lens=Camera3D.new()
    lens.rotation.y=PI
    lens.cull_mask=1
    view.add_child(lens)
    for m in panes:m.set_shader_parameter("street",view.get_texture())

func _process(_dt):
    sync()
func sync(force=false):
    var eye:Camera3D=game.eye
    var p=eye.global_position-CENTER
    var visible=p.z>.16 and p.length_squared()<95.*95. and (absf(p.x)<23. or eye.is_position_in_frustum(CENTER))
    # At the end piers the entire glass plane can be behind the camera.
    # Avoid an extremely off-axis reflection frustum when looking out along the wall.
    if absf(p.x)>17.25 and p.z<2. and eye.global_basis.z.x*p.x<0.:
        visible=false
    if not visible:
        if active:
            for m in panes:m.set_shader_parameter("weight",0.)
            active=false
        return
    if not view:mount()
    if not force and active and last.distance_squared_to(p)<.000001 and game.pending.is_empty():return
    active=true
    last=p
    var near_plane=p.z+.39
    var stretch=near_plane/p.z
    lens.position=CENTER+Vector3(p.x,p.y,-p.z)
    lens.set_frustum(16.*stretch,Vector2(p.x,-p.y)*stretch,near_plane,near_plane+240.)
    view.render_target_update_mode=SubViewport.UPDATE_ONCE
    for m in panes:m.set_shader_parameter("weight",smoothstep(.16,.58,p.z)*(1.-smoothstep(70.,95.,p.length())))
