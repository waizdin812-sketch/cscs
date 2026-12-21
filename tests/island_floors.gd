extends SceneTree
var b=preload("res://island/scenes/interiors.gd").new()
var failed=false
func _initialize():
    run.call_deferred()
func run():
    var sites=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/world.json")).sites
    var ids=b.plans.keys()
    ids.sort_custom(func(a,c):return sites[int(a)-1][6]>sites[int(c)-1][6])
    var file=FileAccess.open(OS.get_environment("FLOOR_LOG"),FileAccess.WRITE)
    for id in ids:
        var h=sites[int(id)-1]
        var seen={}
        var previous=null
        for k in int(h[6]):
            var f=b.build(h,k)
            root.add_child(f)
            var lift=f.get_node("Lift")
            var layout=[]
            var uses=[]
            for room in f.get_meta("rooms"):
                layout.append([room[4],snappedf(room[0].x,.25),snappedf(room[0].z,.25),room[5]])
                uses.append(room[4])
            var errors=[]
            var key=JSON.stringify(layout)
            if seen.has(key):errors.append("repeat "+str(seen[key]))
            seen[key]=k
            if uses.is_empty():errors.append("empty")
            if lift.get_meta("level")!=k or lift.get_meta("count")!=int(h[6]):errors.append("lift")
            if h[6]==1:
                if not lift.has_node("Deck"):errors.append("platform")
            else:
                for j in int(h[6]):
                    var expected=Vector3(h[0],h[1]+j*h[7]+.035,h[2])+Basis(Vector3.UP,h[5])*b.lift_origin(h)
                    if expected.distance_to(b.destination(lift,j))>.002:errors.append("destination")
                if k>0 and previous.distance_to(lift.global_position-Vector3.UP*h[7])>.002:errors.append("alignment")
                if k+1<h[6]:
                    var ramps=0
                    for owner in f.get_shape_owners():
                        var axis=f.shape_owner_get_transform(owner).basis
                        if absf(axis.z.y)>.1 and f.shape_owner_get_shape(owner,0).size.x>.7:ramps+=1
                    if ramps!=2:errors.append("stair")
            previous=lift.global_position
            if errors:
                print("FAIL ",id," ",k+1," ",errors)
                failed=true
            file.store_line(JSON.stringify([id,k+1,int(h[6]),h[12],layout,errors]))
            f.free()
        file.flush()
        print("SITE ",id," ",seen.size())
    file.close()
    quit(1 if failed else 0)
