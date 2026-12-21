extends SceneTree

var builder=preload("res://island/scenes/interiors.gd").new()
var failed=false

func verify(ok,message):
    if not ok:
        push_error(message)
        failed=true

func _initialize():
    run.call_deferred()

func run():
    var sites=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/world.json")).sites
    builder.index(sites)
    var designs={}
    var programs={}
    var modes={}
    var count=0
    var courts=0
    var layouts={}
    for id in builder.plans:
        var h=sites[int(id)-1]
        var unit=builder.build(h,0)
        root.add_child(unit)
        var program=unit.get_meta("program")
        programs[program]=programs.get(program,0)+1
        var rooms=unit.get_meta("rooms")
        verify(not rooms.is_empty(),"empty "+id)
        var zones=builder.bays(h,builder.openings[int(id)-1][1])
        for zone in zones:
            verify(zone.size.x>=4. and zone.size.y>=3.78,"undersized bay "+id)
            verify(zone.end.x<=-2.04 or zone.position.x>=6.34,"blocked aisle "+id)
            if h[6]>1:verify(not zone.intersects(builder.well(h)),"stair conflict "+id)
            var center=zone.get_center()
            verify(builder.reserved(unit.to_global(Vector3(center.x,.5,center.y))),"old furniture "+id)
        var entry=unit.get_node("Door_"+id+"_0_entry")
        var design=entry.get_meta("design")
        designs[design]=true
        var hinge=entry.get_meta("hinged")
        modes[hinge]=true
        builder.set_open(entry,true,false)
        verify(entry.get_child(0).disabled,"open "+id)
        var leaf=entry.get_child(1)
        verify(absf(leaf.rotation.y)>1.5 if hinge else leaf.position.x<-.5,"motion "+id)
        builder.set_open(entry,false,false)
        verify(not entry.get_child(0).disabled,"closed "+id)
        builder.furnishing.populate(unit)
        verify(unit.get_node("Furnishings").get_child_count()>0,"missing furniture "+id)
        var layout={"size":[h[3],h[4]],"use":program,"rooms":[],"stairs":[],"court":[],"door":design}
        for room in rooms:
            layout.rooms.append([room[4],room[0].x,room[0].z,cos(room[1])])
        if h[6]>1:
            var stair=builder.well(h)
            layout.stairs=[stair.position.x,stair.position.y,stair.size.x,stair.size.y]
        layouts[id]=layout
        unit.free()
        if h[6]>1:
            var upper=builder.build(h,1)
            root.add_child(upper)
            builder.furnishing.populate(upper)
            var court=builder.atrium(h)
            if court.has_area():
                courts+=1
                layout.court=[court.position.x,court.position.y,court.size.x,court.size.y]
                var center=court.get_center()
                for owner in upper.get_shape_owners():
                    var tr=upper.shape_owner_get_transform(owner)
                    var shape=upper.shape_owner_get_shape(owner,0)
                    var point=tr.affine_inverse()*Vector3(center.x,-.07,center.y)
                    var delta=point.abs()-shape.size*.5
                    verify(delta[delta.max_axis_index()]>0.,"covered atrium "+id)
            upper.free()
        count+=1
    if OS.has_environment("ISLAND_REPORT"):
        var report=FileAccess.open(OS.get_environment("ISLAND_REPORT"),FileAccess.WRITE)
        report.store_string(JSON.stringify(layouts))
        report.close()
    print("ATRIUMS ",courts)
    verify(courts>=2,"missing atriums")
    verify(count>=100 and designs.size()==36 and modes.size()==2 and programs.size()==7,"coverage")
    print("SITES ",count," DESIGNS ",designs.size()," MODES ",modes," USES ",programs)
    quit(1 if failed else 0)
