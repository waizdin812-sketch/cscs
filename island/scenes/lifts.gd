extends "res://island/scenes/fitout.gd"

# Lift dimensions and stops are local to the rotated building.
func lift_origin(h):
    # Both pubs have a full-width wall at -3.79 and a long bar at -1.
    if int(h[10])==1805:return Vector3(.52,0,1.48)
    if int(h[10])==1847:return Vector3(2.25,0,2.91)
    return Vector3(.52,0,-h[4]*.5+1.15) if h[6]>1 else Vector3(2.25,0,-h[4]*.5+3.35)

func legend(at,text,size):
    var label=Label3D.new()
    label.text=text
    label.font_size=52
    label.pixel_size=size
    label.modulate=Color("#ffe2a0")
    label.position=at
    body.add_child(label)

func install_lift(h,level):
    var p=lift_origin(h)
    var stop=Node3D.new()
    stop.name="Lift"
    stop.position=p
    stop.set_meta("site",int(h[10]))
    stop.set_meta("level",level)
    stop.set_meta("count",int(h[6]))
    stop.set_meta("rise",h[7])
    body.add_child(stop)
    stop.add_to_group("island_lifts")
    if h[6]==1:
        gallery_platform(p,stop)
        return
    var metal=BRASS if style in [GRAND,TIMBER] else IRON
    var height=h[7]
    box(p+Vector3(0,height*.5,-.79),Vector3(2.12,height,.12),TRIM)
    box(p+Vector3(0,2.37,0),Vector3(2.12,.1,1.66),IRON)
    part(p+Vector3(0,2.31,0),Vector3(1.47,.026,.93),LIGHT)
    box(p+Vector3(0,(height+2.19)*.5,.81),Vector3(2.12,height-2.19,.14),STONE)
    part(p+Vector3(0,2.39,.9),Vector3(.98,.28,.05),IRON)
    legend(p+Vector3(0,2.39,.936),"LIFT  %02d"%(level+1),.0036)
    part(p+Vector3(0,.012,0),Vector3(2.,.024,1.68),CARPET,Basis.IDENTITY,accent)
    for s in [-1,1]:
        box(p+Vector3(s, height*.5,0),Vector3(.12,height,1.68),STONE)
        box(p+Vector3(s*.831,1.095,.81),Vector3(.458,2.19,.15),metal)
        part(p+Vector3(s*.605,1.095,.9),Vector3(.04,2.19,.04),LIGHT)
        part(p+Vector3(s*.921,1.14,0),Vector3(.035,2.28,1.48),TRIM)
        rod(p+Vector3(s*.825,.89,-.6),p+Vector3(s*.825,.89,.56),.045,BRASS)
        var panel=MeshInstance3D.new()
        panel.name="Left" if s<0 else "Right"
        panel.mesh=shapes.block
        panel.material_override=material(metal)
        panel.scale=Vector3(.602,2.18,.05)
        panel.position=Vector3(s*.903,1.09,.703)
        stop.add_child(panel)
    # Outer curtain walls can project inwards past the cabin lining.
    var lining=p+Vector3(0,0,-.41)
    part(lining+Vector3.UP*1.16,Vector3(1.88,2.32,.056),TRIM)
    solid(lining+Vector3.UP*1.16,Vector3(1.88,2.32,.056))
    part(lining+Vector3(0,1.36,.059),Vector3(.49,1.12,.058),IRON)
    legend(lining+Vector3(0,1.72,.1),"%02d"%(level+1),.005)
    for j in 4:
        for s in [-1,1]:
            var v=lining+Vector3(s*.105,1.43-j*.147,.095)
            rod(v,v+Vector3.BACK*.034,.078,BRASS)
    pool_light(p+Vector3(0,2.09,.22),1.05,2.65)
    if int(h[10])==1693 and level>0:
        var pane=p+Vector3(2.69,0,-.82)
        part(pane+Vector3.UP*.44,Vector3(3.28,.88,.14),STONE)
        part(pane+Vector3.UP*.91,Vector3(3.28,.065,.23),TRIM)
        part(pane+Vector3.UP*((height+.94)*.5),Vector3(3.28,height-.94,.04),GLASS)
        for i in 4:
            part(pane+Vector3((i-1.5)*1.08,height*.5,0),Vector3(.065,height,.12),IRON)

func gallery_platform(p,stop):
    # A short lift and a five-step stair serve the same raised reading deck.
    box(p+Vector3(1.65,.4,-1.77),Vector3(4.72,.8,2.08),TRIM)
    part(p+Vector3(1.65,.8,-1.77),Vector3(4.72,.018,2.08),FLOOR)
    for j in 5:
        var rise=.16*(5-j)
        var tread=p+Vector3(3.22,rise*.5,-.57+j*.32)
        box(tread,Vector3(1.58,rise,.32),STONE)
        part(tread+Vector3(0,rise*.5,.14),Vector3(1.58,.012,.034),BRASS)
    for x in [2.46,3.97]:
        var top=p+Vector3(x,1.7,-.71)
        var low=p+Vector3(x,.94,.85)
        rod(top,low,.055,BRASS)
        for v in [top,low]:rod(v,v-Vector3.UP*.92,.06,IRON)
    box(p+Vector3(1.58,1.24,-.78),Vector3(1.65,.88,.085),TRIM)
    body.get_meta("rooms").append([p+Vector3(1.04,.81,-1.89),0.,1.8,1.8,"reading",1,false])
    var deck=AnimatableBody3D.new()
    deck.name="Deck"
    deck.sync_to_physics=false
    stop.add_child(deck)
    solid(Vector3(0,-.035,0),Vector3(1.42,.1,1.44),Basis.IDENTITY,deck)
    var saved=batches
    batches={}
    part(Vector3(0,-.035,0),Vector3(1.42,.1,1.44),IRON)
    for s in [-1,1]:
        part(Vector3(s*.68,.5,0),Vector3(.05,1.,1.42),GLASS)
        solid(Vector3(s*.68,.5,0),Vector3(.05,1.,1.42),Basis.IDENTITY,deck)
        part(Vector3(s*.68,1.,0),Vector3(.059,.055,1.42),BRASS)
    flush(deck)
    batches=saved
    legend(p+Vector3(0,1.98,-.8),"LIFT",.003)

func at_lift(hero):
    for stop in hero.get_tree().get_nodes_in_group("island_lifts"):
        if stop.get_parent().is_queued_for_deletion():continue
        var p=stop.to_local(hero.global_position)
        if stop.has_node("Deck"):
            if absf(p.x)<.52 and absf(p.z)<1.24 and p.y>-.1 and p.y<1.08:return stop
        elif absf(p.x)<.79 and absf(p.z)<.56 and absf(p.y)<.31:return stop
    return null

func destination(stop,level):
    if level<0 or level>=stop.get_meta("count"):return null
    return stop.global_position+Vector3.UP*((level-stop.get_meta("level"))*stop.get_meta("rise")+.035)

