extends SceneTree

var interiors=preload("res://island/scenes/interiors.gd").new()
var hero
var failed=false

func _initialize():
    run.call_deferred()

func check(condition,message):
    if not condition:
        push_error(message)
        failed=true

func walk_to(point):
    for i in 1000:
        var delta=point-hero.position
        delta.y=0
        if delta.length()<.105:return
        hero.travel(1./60.,delta.normalized(),false)
        await physics_frame
    check(false,"Blocked at %s walking to %s"%[hero.position,point])

func run():
    var scene=load("res://island/scenes/island.tscn").instantiate()
    hero=scene.get_node("Explorer")
    scene.remove_child(hero)
    scene.db=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/world.json"))
    scene.bytes=FileAccess.get_file_as_bytes("res://island/world/land.bin")
    scene.bytes.append_array(FileAccess.get_file_as_bytes("res://island/world/craft.bin"))
    scene.interiors.index(scene.db.sites)
    root.add_child(hero)
    hero.set_physics_process(false)
    hero.aim.rotation=Vector3.ZERO
    var sites=scene.db.sites
    var total=0
    for h in sites:
        total+=int(h[6])
        if h[6]>1:
            var r=interiors.well(h)
            check(r.size.x>1.52 and r.size.y*.7>h[7]*.4,"Stairs too narrow at "+str(h[10]))
    for id in [72,1693,38,1807,83,1806,1805,1796,730,428]:
        var h=sites[id-1].duplicate()
        if h[6]<2:continue
        var origin=Transform3D(Basis(Vector3.UP,h[5]),Vector3(h[0],h[1],h[2]))
        h[0]=0
        h[1]=0
        h[2]=0
        h[5]=0
        var block=Node3D.new()
        root.add_child(block)
        var packed=Node3D.new()
        packed.transform=origin.affine_inverse()
        block.add_child(packed)
        var cell=Vector2i(floori(origin.origin.x/32),floori(origin.origin.z/32))
        for x in range(cell.x-1,cell.x+2):
            for z_ in range(cell.y-1,cell.y+2):
                var k="%d,%d"%[x,z_]
                if scene.db.boxes.has(k):
                    packed.add_child(scene.collision(scene.db.boxes[k]))
        for level in mini(3,int(h[6])):
            var floor_unit=interiors.build(h,level)
            block.add_child(floor_unit)
            interiors.furnishing.populate(floor_unit)
        # Street apron outside the door.
        var floor_body=StaticBody3D.new()
        block.add_child(floor_body)
        interiors.solid(Vector3(0,-.1,h[4]*.5+1),Vector3(3,.2,2),Basis.IDENTITY,floor_body)
        var r=interiors.well(h)
        var x=r.position.x+r.size.x*.25
        var z=r.position.y+minf(1.12,r.size.y*.3)*.5
        var front=r.end.y+.73
        hero.position=Vector3(0,.01,h[4]*.5+.9)
        hero.velocity=Vector3.ZERO
        await physics_frame
        check(hero.test_move(hero.transform,Vector3.FORWARD*1.4),"Closed door has no collision")
        check(interiors.interact(hero),"No door found")
        await physics_frame
        check(not hero.test_move(hero.transform,Vector3.FORWARD*1.4),"Door failed to open")
        await walk_to(Vector3(0,0,front))
        await walk_to(Vector3(x,0,front))
        await walk_to(Vector3(x,0,z))
        x+=r.size.x*.5
        await walk_to(Vector3(x,0,z))
        await walk_to(Vector3(x,0,front))
        check(absf(hero.position.y-h[7])<.1,"Wrong upper level at "+str(hero.position))
        await walk_to(Vector3(x,0,z))
        x-=r.size.x*.5
        await walk_to(Vector3(x,0,z))
        await walk_to(Vector3(x,0,front))
        check(absf(hero.position.y)<.1,"Wrong ground height "+str(hero.position))
        if id==72:
            var room=block.get_node("Interior_72_1/Door_72_1_0")
            hero.position=room.position+Vector3(.75,h[7]+.01,0)
            hero.aim.rotation.y=PI*.5
            await physics_frame
            check(hero.test_move(hero.transform,Vector3.LEFT*1.4),"Upstairs room not closed")
            check(interiors.interact(hero),"Cannot open upstairs room")
            await physics_frame
            check(not hero.test_move(hero.transform,Vector3.LEFT*1.4),"Upstairs room blocked")
            hero.position.x-=.75
            interiors.interact(hero)
            check(room.get_child(0).disabled,"Door closed on player")
            hero.position.x-=.75
            hero.aim.rotation.y=-PI*.5
            check(interiors.interact(hero) and not room.get_child(0).disabled,"Cannot close from inside")
            hero.aim.rotation=Vector3.ZERO
        block.free()
        print("STAIRS ",id," ",hero.position)
        if failed:break
    var tower=sites[1692]
    var center=Vector3(tower[0],tower[1],tower[2])
    for level in [0,21,43,0]:
        interiors.update(root,center+Vector3.UP*(level*tower[7]+1.6),[tower])
        await physics_frame
        check(interiors.active.has(Vector2i(1693,level)) and interiors.active.size()<=7,"Floor streaming")
    var entry=interiors.active[Vector2i(1693,0)].get_node("Door_1693_0_entry")
    check(entry.get_child(0).disabled,"Entry state lost after streaming")
    scene.free()
    print("Checked ",total," storeys")
    quit(1 if failed else 0)
