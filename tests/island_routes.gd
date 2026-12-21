extends SceneTree

# The mock only supplies the player's scheduling callback. Both adjacent
# levels are already loaded, with their normal collision and furnishings.
class TestWorld extends Node3D:
    var interiors=preload("res://island/scenes/interiors.gd").new()
    func schedule(_p,_now):
        pass

var world=TestWorld.new()
var hero
var scene
var failures=0
var subject=""
var log_file
var problems=[]

func _initialize():
    run.call_deferred()

func check(ok,reason):
    if not ok:
        problems.append(reason)
        print("BLOCKED ",subject," ",reason," ",hero.position)
        failures+=1

func place(at):
    hero.position=at+Vector3.UP*.035
    hero.velocity=Vector3.ZERO

func walk(x,z):
    var goal=Vector2(x,z)
    for j in 900:
        var delta=goal-Vector2(hero.position.x,hero.position.z)
        if delta.length()<.065:
            hero.velocity=Vector3.ZERO
            return true
        var before=hero.position
        hero.travel(1./60.,Vector3(delta.x,0,delta.y).normalized(),false)
        if j>20 and hero.position.distance_squared_to(before)<.00000004:break
    for j in hero.get_slide_collision_count():
        var hit=hero.get_slide_collision(j)
        var node=hit.get_collider()
        if not node is StaticBody3D:continue
        var owner=node.shape_find_owner(hit.get_collider_shape_index())
        print("HIT ",subject," ",node.get_path()," ",node.global_transform*node.shape_owner_get_transform(owner).origin," ",node.shape_owner_get_shape(owner,0).size)
    return false

func stairs(h,k):
    var r=world.interiors.well(h)
    var left=r.position.x+r.size.x*.25
    var right=r.end.x-r.size.x*.25
    var far=r.position.y+minf(1.12,r.size.y*.3)*.5
    var front=r.end.y+.73
    var y=k*h[7]
    place(Vector3(left,y,front))
    check(walk(left,far) and walk(right,far) and walk(right,front) and absf(hero.position.y-y-h[7])<.12,"up")
    place(Vector3(right,y+h[7],front))
    check(walk(right,far) and walk(left,far) and walk(left,front) and absf(hero.position.y-y)<.12,"down")

func key(code):
    var e=InputEventKey.new()
    e.keycode=code
    e.pressed=true
    hero._unhandled_input(e)

func wait_for_ride():
    for i in 150:
        if not hero.locked:return
        await process_frame
    check(false,"timeout")

func lift_check(h,f,k):
    var b=world.interiors
    var lift=f.get_node("Lift")
    var p=lift.global_position
    var r=b.well(h)
    var front=r.end.y+.73
    place(p)
    check(b.at_lift(hero)==lift,"occupancy")
    if h[6]==1:
        key(KEY_F)
        await wait_for_ride()
        check(absf(hero.position.y-.8)<.06 and walk(p.x,p.z-1.45) and absf(hero.position.y-.8)<.1,"deck up")
        place(p+Vector3.UP*.8)
        key(KEY_F)
        await wait_for_ride()
        check(absf(hero.position.y)<.05,"deck down")
        place(p+Vector3(3.22,0,1.6))
        check(walk(p.x+3.22,p.z-1.45) and absf(hero.position.y-.8)<.1 and walk(p.x+3.22,p.z+1.6) and absf(hero.position.y)<.1,"short stairs")
        return
    var divider=f.get_node_or_null("Door_%d_0_bedroom"%int(h[10]))
    if divider:
        b.set_open(divider,true,false)
        await physics_frame
    var ok=walk(p.x,p.z+1.45) and walk(0,p.z+1.45) and walk(0,front) and walk(r.get_center().x,front)
    check(ok and absf(hero.position.y-p.y)<.12,"lift to stairs")
    place(p+Vector3.BACK*1.4)
    check(walk(p.x,p.z) and b.at_lift(hero)==lift,"board")
    if k+1<h[6]:
        place(p)
        key(KEY_UP)
        key(KEY_F)
        await wait_for_ride()
        var arrival=b.at_lift(hero)
        check(arrival!=null and arrival.get_meta("level")==k+1,"ride up")
        if arrival:
            key(KEY_DOWN)
            key(KEY_F)
            await wait_for_ride()
            check(b.at_lift(hero)==lift,"ride down")

func measure(h_original):
    var h=h_original.duplicate()
    var transform=Transform3D(Basis(Vector3.UP,h[5]),Vector3(h[0],h[1],h[2]))
    for i in [0,1,2,5]:h[i]=0.
    var b=world.interiors
    var packed=Node3D.new()
    packed.transform=transform.affine_inverse()
    world.add_child(packed)
    var cell=Vector2i(floori(transform.origin.x/32),floori(transform.origin.z/32))
    for x in range(cell.x-1,cell.x+2):
        for z in range(cell.y-1,cell.y+2):
            var lookup="%d,%d"%[x,z]
            if scene.db.boxes.has(lookup):packed.add_child(scene.collision(scene.db.boxes[lookup]))
    var floors={}
    for k in int(h[6]):
        subject="%d/%02d"%[int(h[10]),k+1]
        problems=[]
        for j in range(k,mini(k+2,int(h[6]))):
            if not floors.has(j):
                var f=b.build(h,j)
                world.add_child(f)
                b.furnishing.populate(f)
                floors[j]=f
        await physics_frame
        await lift_check(h,floors[k],k)
        if k+1<h[6]:stairs(h,k)
        log_file.store_line(JSON.stringify([int(h[10]),k+1,problems]))
        if floors.has(k-1):
            floors[k-1].free()
            floors.erase(k-1)
    for f in floors.values():f.free()
    packed.free()
    log_file.flush()
    print("ROUTE ",h[10]," ",h[6]," ",failures," ",Time.get_ticks_msec())

func run():
    root.add_child(world)
    scene=load("res://island/scenes/island.tscn").instantiate()
    hero=scene.get_node("Explorer")
    scene.remove_child(hero)
    world.add_child(hero)
    hero.set_physics_process(false)
    hero.aim.rotation=Vector3.ZERO
    scene.db=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/world.json"))
    scene.bytes=FileAccess.get_file_as_bytes("res://island/world/land.bin")
    scene.bytes.append_array(FileAccess.get_file_as_bytes("res://island/world/craft.bin"))
    scene.interiors.index(scene.db.sites)
    var ids=world.interiors.plans.keys()
    ids.sort_custom(func(a,c):return scene.db.sites[int(a)-1][6]>scene.db.sites[int(c)-1][6])
    log_file=FileAccess.open(OS.get_environment("ROUTE_LOG"),FileAccess.WRITE)
    var subset=OS.get_environment("ROUTE_IDS").split(",")
    for id in ids:
        if subset[0]=="" or subset.has(id):await measure(scene.db.sites[int(id)-1])
    log_file.close()
    scene.free()
    print("TOTAL FAILURES ",failures)
    quit(1 if failures else 0)
