extends "res://island/scenes/lifts.gd"

# Indexed by site number - 1: clear facade width and local Z of the existing
# bedroom divider, measured from the packed facade and partition meshes.
var openings=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/openings.json"))
var active={}
var opened={}
var rooms=[]
var furnishing=preload("res://island/scenes/furnishing.gd").new()

func door(key,at,width,height=2.1,yaw=0.):
    var frame=StaticBody3D.new()
    frame.name="Door_"+key
    frame.position=at
    frame.rotation.y=yaw
    body.add_child(frame)
    frame.set_meta("key",key)
    frame.set_meta("width",width)
    frame.add_to_group("island_doors")
    var hit=CollisionShape3D.new()
    hit.shape=BoxShape3D.new()
    hit.shape.size=Vector3(width,height,.09)
    hit.position.y=height*.5
    frame.add_child(hit)
    var glazed=key.ends_with("entry") or style==MODERN
    var double=width>=1.42
    var plan=plans.get(key.get_slice("_",0))
    var design=-1
    if plan:
        design=int(plan[1]) if key.ends_with("entry") else (int(plan[1])+int(key.get_slice("_",1))+key.hash()%6)%6
    var hinged=design>=0 and (design<18 or design>=24) and width<=2.85
    frame.set_meta("design",design)
    frame.set_meta("hinged",hinged)
    frame.set_meta("double",double)
    var saved=batches
    batches={}
    for side in ([-1.,1.] if double else [-1.]):
        var panel=Node3D.new()
        frame.add_child(panel)
        var span=width*.5 if double else width
        if design<0:leaf(span,height,side,glazed)
        else:crafted_leaf(span,height,side,design)
        if hinged:
            panel.position.x=side*width*.5
            var pivot_leaf=Node3D.new()
            pivot_leaf.position.x=-side*span*.5
            panel.add_child(pivot_leaf)
            for y in [.23,height*.5,height-.23]:
                rod(Vector3(side*span*.5,y-.058,-.036),Vector3(side*span*.5,y+.058,-.036),.031,BRASS)
            flush(pivot_leaf)
        else:flush(panel)
    casing(width,height,glazed)
    if design>=0 and key.ends_with("_entry"):
        portal(frame,width,height,design)
    flush(frame)
    batches=saved
    set_open(frame,opened.has(key),false)

func set_open(frame,value,animate):
    var key=frame.get_meta("key")
    if value:opened[key]=true
    else:opened.erase(key)
    frame.get_child(0).disabled=value
    var width=frame.get_meta("width")
    var double=frame.get_meta("double")
    if frame.has_meta("slide"):frame.get_meta("slide").kill()
    var slide
    if animate:
        slide=frame.create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
        frame.set_meta("slide",slide)
    for i in (2 if double else 1):
        var panel=frame.get_child(i+1)
        if frame.get_meta("hinged"):
            var angle=(1. if i==0 else -1.)*PI*.5 if value else 0.
            if animate:slide.tween_property(panel,"rotation:y",angle,.36)
            else:panel.rotation.y=angle
            continue
        var x=(1 if i else -1)*width*(.75 if value else .25) if double else (-width if value else 0.)
        if animate:
            slide.tween_property(panel,"position:x",x,.28)
        else:panel.position.x=x

func nearest(hero):
    var best=null
    var distance=2.25
    for door_node in hero.get_tree().get_nodes_in_group("island_doors"):
        var p=door_node.to_local(hero.global_position)
        if absf(p.y)>.85:continue
        var d=Vector2(maxf(0.,absf(p.x)-door_node.get_meta("width")*.5),p.z).length()
        if d>=distance:continue
        var to_door=door_node.global_position-hero.global_position
        to_door.y=0
        if d>.48 and -hero.aim.global_basis.z.dot(to_door.normalized())<.24:continue
        var ray=PhysicsRayQueryParameters3D.create(hero.aim.global_position,door_node.global_position+Vector3.UP*1.2,1,[hero.get_rid()])
        var hit=hero.get_world_3d().direct_space_state.intersect_ray(ray)
        if not hit.is_empty() and hit.collider!=door_node:continue
        best=door_node
        distance=d
    return best

func interact(hero):
    var frame=nearest(hero)
    if not frame:return false
    var p=frame.to_local(hero.global_position)
    var closing=opened.has(frame.get_meta("key"))
    if closing and absf(p.z)<.4 and absf(p.x)<frame.get_meta("width")*.5+.3:return true
    set_open(frame,not closing,true)
    return true

# Stairwell bounds in building space. Leave the front landing clear and
# keep the half landing on the street side of any bedroom partition.
func well(h):
    var w=h[3]*.5
    var d=h[4]*.5
    var divider=openings[int(h[10])-1][1]
    var left=clampf(w-3.6,.42,2.5)
    var width=minf(2.38,w-.31-left)
    var back=divider+.15 if divider else -d+.35
    var depth=minf(1.12+h[7]*.76,d-1.48-back)
    return Rect2(left,minf(d-1.48-depth,maxf(back,-depth*.5)),width,depth)

func stairs(r,height):
    var x=r.get_center().x
    var lane=r.size.x*.5
    var half=height*.5
    var landing=minf(1.12,r.size.y*.3)
    var run=r.size.y-landing
    var z=r.end.y-run*.5
    box(Vector3(x,half-.07,r.position.y+landing*.5),Vector3(r.size.x,.14,landing),FLOOR)
    var steps=ceili(half/.175)
    if body.get_meta("fitted",false) and body.get_meta("level")==0:
        pool_light(Vector3(x-.62,2.3,r.end.y+.45),1.82,3.85)
        pool_light(Vector3(x,half+1.39,r.position.y+.68),1.1,2.85)
    for sign_ in [-1.,1.]:
        var cx=x+sign_*lane*.5
        var y=half if sign_>0 else 0.
        var slope=Basis(Vector3.RIGHT,-sign_*atan2(half,run))
        solid(Vector3(cx,y+half*.5,z)-slope.y*.06,Vector3(lane,.12,Vector2(run,half).length()),slope)
        var step=run/steps
        var rise=half/steps
        var stone=style in [GRAND,MODERN]
        var stringer=IRON if style in [MODERN,LOFT] else TRIM
        if body.get_meta("fitted",false):
            var length=Vector2(run,half).length()
            if style in [TIMBER,GRAND]:
                part(Vector3(cx,y+half*.5-.132,z),Vector3(lane-.071,.134,length),PLASTER,slope)
            else:
                part(Vector3(cx,y+half*.5-.142,z),Vector3(.106,.218,length),IRON,slope)
            for s in [-1.,1.]:
                var anchor=Vector3(cx+s*(lane*.5-.036),y+half*.5,z)
                part(anchor-Vector3.UP*.118,Vector3(.098,.258,length),stringer,slope)
                part(anchor-Vector3.UP*.21,Vector3(.106,.022,length),BRASS if style!=MODERN else IRON,slope)
                # Newel posts at the foot and head, with a cap and a stepped shoe.
                for end in [-1.,1.]:
                    var post=anchor+Vector3(0,end*half*.5,end*sign_*run*.5)
                    if style in [TIMBER,GRAND]:
                        part(post+Vector3.UP*.46,Vector3(.108,1.08,.108),TRIM)
                        for offset in [.105,.82,1.008]:
                            part(post+Vector3.UP*offset,Vector3(.151,.055,.151),TRIM)
                            part(post+Vector3.UP*(offset+.034),Vector3(.134,.014,.134),BRASS)
                        rod(post+Vector3.UP*1.04,post+Vector3.UP*1.144,.103,BRASS,"spindle")
        for j in steps:
            var f=(j+.5)/steps
            var nose=Vector3(cx,y+rise*(j+1),z+sign_*run*(f-.5))
            part(nose-Vector3.UP*.038,Vector3(lane,.076,step+.022),STONE if stone else OAK)
            var edge=nose-Vector3.BACK*sign_*step*.5
            if body.get_meta("fitted",false):
                part(edge-Vector3.UP*.053,Vector3(lane+.009,.023,.048),stringer)
                for s in [-1.,1.]:
                    var stud=edge+Vector3(s*lane*.435,-.055,sign_*.096)
                    rod(stud,stud+Vector3.UP*.061,.029,BRASS)
                if style==TIMBER:
                    part(nose+Vector3.UP*.005,Vector3(lane*.65,.009,step+.006),CARPET,Basis.IDENTITY,Color("#a75639"))
                    part(edge+Vector3(0,-rise*.5,-sign_*.029),Vector3(lane*.65,rise,.012),CARPET,Basis.IDENTITY,Color("#a75639"))
                    for s in [-1.,1.]:
                        part(nose+Vector3(s*lane*.279,.011,0),Vector3(.019,.003,step+.003),LINEN)
                if style==GRAND:
                    for s in [-1.,1.]:
                        part(nose+Vector3(s*lane*.274,.012,0),Vector3(.017,.004,step),BRASS)
            rod(edge-Vector3.RIGHT*lane*.5-Vector3.UP*.022,edge+Vector3.RIGHT*lane*.5-Vector3.UP*.022,.042,BRASS if style==GRAND else stringer)
            if style!=MODERN:
                part(edge+Vector3(0,-rise*.5-.037,sign_*.024),Vector3(lane,rise-.04,.035),PLASTER if style==GRAND else TRIM)
            if style==GRAND:
                part(nose+Vector3.UP*.005,Vector3(lane*.61,.01,step+.006),CARPET,Basis.IDENTITY,accent)
        for edge in [-1.,1.]:
            var sx=cx+edge*(lane*.5-.045)
            part(Vector3(sx,y+half*.5-.11,z),Vector3(.085,.17,Vector2(run,half).length()),stringer,slope)
            rail(Vector3(sx,y,z-sign_*run*.5),Vector3(sx,y+half,z+sign_*run*.5))
        solid(Vector3(cx+sign_*(lane*.5-.025),y+half*.5+.45,z),Vector3(.05,.9,Vector2(run,half).length()),slope)
    solid(Vector3(x,half,z),Vector3(.055,height,run))
    var rear=Vector3(x,half,r.position.y+.03)
    if body.get_meta("fitted",false):
        # Transfer the landing load to the slab outside the turning path.
        for s in [-1.,1.]:
            var foot=Vector3(x+s*(lane-.085),0,rear.z+.065)
            var finish=IRON if style in [LOFT,MODERN] else TRIM
            part(foot+Vector3.UP*(half-.14)*.5,Vector3(.135,half-.14,.135),finish)
            part(foot+Vector3.UP*.072,Vector3(.204,.144,.204),STONE)
            part(foot+Vector3.UP*(half-.21),Vector3(.2,.14,.2),BRASS)
            rod(foot+Vector3.UP*(half-.69),foot+Vector3(0,half-.15,landing*.66),.084,finish)
        part(rear+Vector3(0,-.21,.065),Vector3(r.size.x,.14,.15),TRIM)
    guard(rear,Vector3.RIGHT,r.size.x)
    for side in [-1.,1.]:
        guard(rear+Vector3(side*(lane-.04),0,landing*.5),Vector3.BACK,landing-.06)

func guard(base,axis,length):
    var ends=axis*length*.5
    solid(base+Vector3.UP*.48,Vector3(.05,.96,.05)+axis.abs()*length)
    rail(base-ends,base+ends)

func slab(x0,x1,z0,z1):
    box(Vector3((x0+x1)*.5,-.07,(z0+z1)*.5),Vector3(x1-x0,.14,z1-z0),STONE if style==MODERN else FLOOR)
    if body.get_meta("fitted",false):
        part(Vector3((x0+x1)*.5,-.149,(z0+z1)*.5),Vector3(x1-x0,.018,z1-z0),PLASTER,Basis.IDENTITY,Color("#fff1db"))

func atrium(h):
    if h[12] not in ["mall","galleria","grandHotel"] or h[6]<3 or h[3]<24 or h[4]<18:
        return Rect2()
    return Rect2(-h[3]*.36,-h[4]*.215,h[3]*.36-3.2,h[4]*.43)

func balcony(h,well_left,court):
    var w=h[3]*.5-.12
    var d=h[4]*.5-.12
    var a=court.position
    var b=court.end
    var c=court.get_center()
    slab(-w,a.x,-d,d)
    slab(b.x,well_left,-d,d)
    slab(a.x,b.x,-d,a.y)
    slab(a.x,b.x,b.y,d)
    for edge in [a.x,b.x]:
        guard(Vector3(edge,0,c.y),Vector3.BACK,court.size.y)
        part(Vector3(edge,-.204,c.y),Vector3(.127,.391,court.size.y),TRIM if style==GRAND else IRON)
        part(Vector3(edge,-.411,c.y),Vector3(.185,.048,court.size.y),BRASS)
        for z in [a.y,b.y]:
            var foot=Vector3(edge,-h[7],z)
            var stone=STONE if style==MODERN else PLASTER
            var tall=h[7]
            box(foot+Vector3.UP*tall*.5,Vector3(.388,tall,.388),stone)
            if style==GRAND:
                for s in [-1.,1.]:
                    part(foot+Vector3(0,2.02,s*.264),Vector3(.191,.72,.144),BRASS)
                    part(foot+Vector3(0,2.02,s*.341),Vector3(.148,.61,.05),LIGHT)
                pool_light(foot+Vector3(0,2.07,.66),.64,3.15)
            for y in [.16,tall-.39]:
                part(foot+Vector3.UP*y,Vector3(.52,.304,.52),TRIM)
                part(foot+Vector3.UP*(y+.16),Vector3(.545,.038,.545),BRASS)
            for s in [-1.,1.]:
                part(foot+Vector3(.174*s,tall*.5,.196),Vector3(.026,tall-.74,.026),BRASS)
        part(Vector3(edge,-.16,c.y),Vector3(.12,.07,court.size.y),LIGHT)
    for edge in [a.y,b.y]:
        guard(Vector3(c.x,0,edge),Vector3.RIGHT,court.size.x)
        part(Vector3(c.x,-.204,edge),Vector3(court.size.x,.391,.127),TRIM if style==GRAND else IRON)
        part(Vector3(c.x,-.411,edge),Vector3(court.size.x,.048,.185),BRASS)
        part(Vector3(c.x,-.16,edge),Vector3(court.size.x,.07,.12),LIGHT)
    for side in [-1.,1.]:
        var z=side*(d-2.28)
        rooms.append([Vector3(c.x-1.92,0,z),0.,3.84,3.68,"lounge",side,false])
        rug(Vector3(c.x,0,z),3.85,3.58,accent)
        rooms.append([Vector3(-w+.8,0,side*d*.34),0.,0,0,"plant",1])
    # Suspended rings and three tension cables leave the gallery sight lines open.
    var radius=minf(1.85,court.size.x*.28)
    for j in 24:
        var p=Vector3(c.x,h[7]*.37,0)+Vector3.RIGHT.rotated(Vector3.UP,j*TAU/24.)*radius
        var q=Vector3(c.x,h[7]*.37,0)+Vector3.RIGHT.rotated(Vector3.UP,(j+1)*TAU/24.)*radius
        rod(p,q,.086,BRASS)
        rod(p-Vector3.UP*.06,q-Vector3.UP*.06,.049,LIGHT)
        var low=Vector3(c.x,-.42,0)+Vector3.RIGHT.rotated(Vector3.UP,j*TAU/24.)*radius*.61
        var end=Vector3(c.x,-.42,0)+Vector3.RIGHT.rotated(Vector3.UP,(j+1)*TAU/24.)*radius*.61
        rod(low,end,.055,BRASS)
        rod(low-Vector3.UP*.051,end-Vector3.UP*.051,.052,LIGHT)
        if j%3==0:rod(p,low,.014,BRASS)
        if style==GRAND:
            var drop=low-Vector3.UP*(.26+.34*absf(sin(j*PI*.25)))
            rod(low,drop,.043,GLASS)
            rod(drop,drop-Vector3.UP*.142,.069,LIGHT,"spindle")
        if j%8==0:rod(p,Vector3(c.x,h[7]-.13,0),.018,IRON)
    pool_light(Vector3(c.x,-.87,0),2.38,7.6)

func upper(h,r,key):
    var w=h[3]*.5
    var d=h[4]*.5
    var height=h[7]
    var a=r.position
    var b=r.end
    var court=atrium(h)
    var has_balcony=body.get_meta("level")==1 and court.has_area()
    if has_balcony:balcony(h,a.x,court)
    else:slab(-w+.12,a.x,-d+.12,d-.12)
    slab(b.x,w-.12,-d+.12,d-.12)
    slab(a.x,b.x,-d+.12,a.y)
    slab(a.x,b.x,b.y,d-.12)
    for side in [-1.,1.]:
        solid(Vector3(side*(w-.11),height*.5,0),Vector3(.22,height,d*2))
        solid(Vector3(0,height*.5,side*(d-.11)),Vector3(w*2,height,.22))
    for edge in [a.x,b.x]:
        guard(Vector3(edge,0,r.get_center().y),Vector3.BACK,r.size.y)
    guard(Vector3(r.get_center().x,0,a.y),Vector3.RIGHT,r.size.x)
    if int(h[6])-1==int(body.get_meta("level")):
        guard(Vector3(a.x+r.size.x*.25,0,b.y),Vector3.RIGHT,r.size.x*.5)
    # Divide the wing opposite the stairs into rooms off a common corridor.
    var wall=minf(-.68,a.x-1.3)
    if not has_balcony:wing(h,key,-w+.22,wall,1.)
    if w-b.x>5.35:
        wing(h,key+"_east",w-.22,b.x+1.78,-1.)
    elif w-b.x>2.35:
        rooms.append([Vector3(w-.3,0,0),PI,0,0,"console",1])
    if w-b.x>1.45 and w-b.x<=5.35:
        rooms.append([Vector3(w-.89,0,d-.95),0.,0,0,"plant",1])
    # A clear landing leads onto a textile runner, with a timber or brass edge.
    if not has_balcony and a.x-wall>1.7:
        rug(Vector3((wall+a.x)*.5,0,0),minf(1.6,a.x-wall-.45),2*d-1.45,accent)

func rug(at,width,length,color):
    part(at+Vector3.UP*.009,Vector3(width,.013,length),CARPET,Basis.IDENTITY,color)
    for inset in [.045,.083]:
        for s in [-1.,1.]:
            part(at+Vector3(s*(width*.5-inset),.017,0),Vector3(.012,.002,length-inset*2),CARPET)
            part(at+Vector3(0,.017,s*(length*.5-inset)),Vector3(width-inset*2,.002,.012),CARPET)

func wing(h,key,back,wall,side):
    var height=h[7]
    var depth=absf(wall-back)
    var available=h[4]-.44
    var level=int(body.get_meta("level"))
    var seed_id=int(h[10])*17+level*7
    var count=maxi(1,floori(available/[3.46,4.6,5.4,4.12][style]))
    var fitted=body.get_meta("fitted")
    if fitted:
        var pitch=[3.85,4.68,5.44,4.21,5.92][(level+int(h[10])+(2 if side<0 else 0))%5]
        count=maxi(2,floori(available/pitch))
    var split=available/count
    var start=-available*.5
    var finish=[PLASTER,BRICK,PLASTER,STONE][style]
    var trim=IRON if style in [MODERN,LOFT] else TRIM
    for i in count:
        # Offset alternate party walls to mix larger suites and compact rooms.
        var end=-available*.5+(i+1)*split
        if i<count-1:end+=minf(.46,(split-3.16)*.45)*sin(seed_id+i*2.)
        var span=end-start
        var middle=(start+end)*.5
        var flip=1 if (seed_id+i)%2 else -1
        var z=middle+flip*minf(.48,(span-3.2)*.4)
        # Keep the first door and its full opening beyond the lift front.
        if fitted and side>0 and i==0:z=maxf(z,start+2.63)
        var jamb=Vector3(wall,0,z)
        for s in [-1.,1.]:
            var len_=(end-z if s>0 else z-start)-.58
            var center=z+s*(.58+len_*.5)
            box(Vector3(wall,height*.5,center),Vector3(.12,height,len_),finish)
            part(Vector3(wall,.077,center),Vector3(.166,.154,len_),trim)
            if style in [GRAND,TIMBER]:
                part(Vector3(wall,.51,center),Vector3(.139,.83,len_),OAK,Basis.IDENTITY,accent)
                part(Vector3(wall,.95,center),Vector3(.176,.052,len_),TRIM)
                for j in ceili(len_/.52):
                    part(Vector3(wall,.53,z+s*(.59+j*.52)),Vector3(.157,.78,.024),trim)
        box(Vector3(wall,(height+2.14)*.5,z),Vector3(.12,height-2.14,1.16),finish)
        part(Vector3(wall,height-.22,middle),Vector3(.18,.126,span),trim)
        door(key+"_"+str(i),jamb,1.16,2.14,side*PI*.5)
        var plaque=Vector3(wall+side*.092,1.5,z+.84)
        part(plaque,Vector3(.046,.157,.30),trim)
        var number=Label3D.new()
        number.text="%d%02d"%[level+1,i+1+(50 if side<0 else 0)]
        number.pixel_size=.002
        number.font_size=46
        number.modulate=Color("#ffe0a4")
        number.position=plaque+Vector3.RIGHT*.027*side
        number.rotation.y=side*PI*.5
        body.add_child(number)
        if i:
            box(Vector3((wall+back)*.5,height*.5,start),Vector3(depth,height,.12),PLASTER)
            part(Vector3((wall+back)*.5,.074,start),Vector3(depth,.148,.17),trim)
        var program=[["sleep","lounge","eat"],["eat","lounge","work"],["work","lounge","work"],["sleep","lounge","sleep"]][style]
        var use=program[(seed_id+i+(1 if side<0 else 0))%3]
        if fitted:
            use=room_use(h,level,i,side)
        if depth<3.55:use="reading" if depth<3.05 else "lounge"
        if use in ["shelf","archive","exhibit","work","desk"]:
            millwork(Vector3(back,0,middle),Basis(Vector3.UP,0. if side>0 else PI),use,i%3)
        var first_depth=3.95 if fitted and depth>8.35 else depth
        rooms.append([Vector3(back,0,middle),0. if side>0 else PI,first_depth,span,use,flip,i>0 if side>0 else i<count-1])
        if use in ["sleep","lounge"]:
            rug(Vector3(back+side*minf(1.86,depth*.5),0,middle),minf(depth-.52,2.73),minf(span-.45,2.68),accent)
        if fitted and depth>8.35:
            # Additional functional groups fill deep suites, leaving a door aisle.
            var groups=floori((depth-4.15)/4.2)
            for j in groups:
                var shift=sin(seed_id*3.1+i*4.2+j*1.7)*minf(.72,(span-3.12)*.46)
                var pos=Vector3(back+side*(4.05+j*4.2),0,middle+shift)
                var extra=room_use(h,level,i*5+j+3,-side)
                if extra=="sleep":extra="lounge"
                if extra in ["archive","shelf","exhibit","work","desk"]:millwork(pos,Basis(Vector3.UP,0. if side>0 else PI),extra,level%3)
                rooms.append([pos,0. if side>0 else PI,3.8,span,extra,-flip,false])
        elif depth>7.5 and span>4.2:
            rooms.append([Vector3(wall-side*2.1,0,middle-flip*(span*.5-.86)),0. if side>0 else PI,1.4,1.4,"reading",flip,false])
        start=end

func room_use(h,level,i,side):
    var palette={
        "studio":["work","archive","desk","reading","lounge","eat"],
        "retail":["shelf","exhibit","desk","lounge","eat","archive"],
        "hearth":["sleep","eat","reading","lounge","work","archive"],
        "concierge":["sleep","lounge","sleep","reading","eat","work"],
        "gallery":["exhibit","archive","reading","desk","lounge","shelf"],
        "coffee":["eat","lounge","reading","shelf","desk","work"],
        "service":["desk","work","archive","reading","lounge","exhibit"]
    }[plans[str(int(h[10]))][0]]
    var n=level-1
    var offset=int(h[10])+(3 if side<0 else 0)
    # The first three rooms encode independent programme choices on each wing.
    var digit=n%6 if i==0 else (floori(n/6.)%6 if i==1 else (str([int(h[10]),level,i,side]).hash()%6))
    return palette[(digit+offset+i*2)%6]

func build(h,level):
    var id=int(h[10])
    var w=h[3]*.5
    var d=h[4]*.5
    var height=h[7]
    var key="%d_%d"%[id,level]
    var plan=plans.get(str(id))
    rooms=[]
    style=scheme(h)
    accent=[Color("#a7b4a1"),Color("#a46246"),Color("#c5b9a4"),Color("#974640")][style]
    if plan and level>0:
        accent=[Color("#638780"),Color("#a4644f"),Color("#647890"),Color("#9a855b"),Color("#745d76")][(id+level)%5]
    body=StaticBody3D.new()
    body.name="Interior_"+key
    body.set_meta("level",level)
    body.set_meta("fitted",plan!=null)
    body.set_meta("height",height)
    body.set_meta("rooms",rooms)
    body.position=Vector3(h[0],h[1]+level*height,h[2])
    body.rotation.y=h[5]
    var r=well(h)
    if level==0:
        var opening=openings[id-1]
        if h[12]!="daygate":
            var width=opening[0]
            door(key+"_entry",Vector3(0,0,d-.12),width)
            # Close the rest of the non-colliding entrance bay beside the jambs.
            for side in [-1.,1.]:
                solid(Vector3(side*(w+width*.5)*.5,height*.5,d-.11),Vector3(w-width*.5,height,.18))
            solid(Vector3(0,(height+2.1)*.5,d-.11),Vector3(width,height-2.1,.18))
        if opening[1]:
            var z=opening[1]
            for side in [-1.,1.]:
                box(Vector3(side*(w+.76)*.5,height*.5,z),Vector3(w-.76,height,.14),PLASTER)
            box(Vector3(0,(height+2.1)*.5,z),Vector3(1.52,height-2.1,.14),PLASTER)
            door(key+"_bedroom",Vector3(0,0,z),1.52)
            for side in [-1.,1.]:
                var center=Vector3(side*(w+.76)*.5,0,z)
                part(center+Vector3.UP*.087,Vector3(w-.76,.174,.19),TRIM)
                part(center+Vector3.UP*(height-.22),Vector3(w-.76,.15,.23),TRIM)
            if w>4.25 and not plan:
                rooms.append([Vector3(-2.51,0,z+.11),-PI*.5,0,0,"console",1])
                rooms.append([Vector3(-2.51,0,z+.075),0.,0,0,"gallery",1])
                rooms.append([Vector3(-4.,0,z+.75),0.,0,0,"plant",1])
                rug(Vector3(-2.84,0,z+1.35),2.78,1.21,accent)
        if plan:
            body.set_meta("court",atrium(h))
            fit_ground(h,plan,opening[1])
    else:upper(h,r,key)
    if plan:install_lift(h,level)
    if level+1<h[6]:
        stairs(r,height)
        var sign_label=Label3D.new()
        sign_label.text="%02d"%(level+1)
        sign_label.pixel_size=.002
        sign_label.font_size=42
        var fitted=body.get_meta("fitted")
        var marker=Vector3(r.get_center().x,1.07 if fitted else 1.62,r.end.y)
        if not fitted:part(marker-Vector3.UP*.47,Vector3(.075,2.3,.075),IRON)
        else:part(marker-Vector3.UP*.53,Vector3(.097,1.13,.098),TRIM)
        part(marker,Vector3(.195,.169,.082),BRASS)
        part(marker+Vector3.BACK*.043,Vector3(.176,.153,.01),IRON)
        sign_label.position=marker+Vector3.BACK*.051
        sign_label.modulate=Color("#ffe6af")
        body.add_child(sign_label)
    else:box(Vector3(0,height-.09,0),Vector3(w*2-.3,.14,d*2-.3),PLASTER)
    if h[12]!="daygate":
        var beam=TRIM if style in [TIMBER,GRAND] else IRON
        var pitch=2*d/maxi(2,roundi(2*d/2.95))
        for j in range(1,roundi(2*d/pitch)):
            var z=-d+pitch*j
            var court=atrium(h)
            if level==0 and court.has_area() and absf(z)<court.end.y+.12:continue
            var stop=r.position.x if z>=r.position.y-.12 and z<=r.end.y+.12 and level+1<h[6] else w-.18
            part(Vector3((stop-w+.18)*.5,height-.214,z),Vector3(stop+w-.18,.148,.14),beam)
            if style in [MODERN,GRAND]:
                part(Vector3((stop-w+.18)*.5,height-.291,z),Vector3(stop+w-.24,.012,.043),LIGHT)
    flush(body)
    return body

func update(world,p,nearby):
    var keep={}
    for h in nearby:
        var local=Basis(Vector3.UP,-h[5])*(p-Vector3(h[0],h[1],h[2]))
        var distance=maxf(absf(local.x)-h[3]*.5,absf(local.z)-h[4]*.5)
        if distance>24.:continue
        var current=floori(local.y/h[7])
        var reach=3 if distance<6. else 1
        for level in range(maxi(0,current-reach),mini(int(h[6]),current+reach+1)):
            var key=Vector2i(int(h[10]),level)
            keep[key]=true
            if not active.has(key):
                var unit=build(h,level)
                world.add_child(unit)
                active[key]=unit
            var floor_node=active[key]
            var decor=floor_node.get_node_or_null("Furnishings")
            var fitted=floor_node.get_meta("fitted") and level==0
            if distance<(12. if fitted else 5.) and abs(level-current)<=1:
                if not decor:furnishing.populate(floor_node)
            elif decor and (distance>(16. if fitted else 9.) or abs(level-current)>2):
                decor.queue_free()
    for key in active.keys():
        if not keep.has(key):
            active[key].queue_free()
            active.erase(key)

func lodge(cabin):
    body=StaticBody3D.new()
    style=TIMBER
    accent=Color.WHITE
    cabin.add_child(body)
    door("pine_entry",Vector3(.215,0,3.33),1.29,2.39)
    door("pine_room",Vector3(1.08,0,.16),1.24,2.35,PI*.5)

# Reserve the same space for the stairs in both furniture and collision pages.
var wells={}
func index(sites):
    wells.clear()
    for h in sites:
        var tr=Transform3D(Basis(Vector3.UP,h[5]),Vector3(h[0],h[1],h[2]))
        if plans.has(str(int(h[10]))):
            var origin=lift_origin(h)
            reserve(tr,Rect2(origin.x-1.25,origin.z-1.,2.5,2.8) if h[6]>1 else Rect2(1.3,origin.z-3.,5.,4.5),h[7])
            # Packed furniture is indexed by its pivot. Include the overhang
            # of tables and chairs beyond the edge of the walking route.
            if int(h[10]) in [72,1805]:
                reserve(tr,Rect2(-1.65,-h[4]*.5,3.3,h[4]),h[7])
                reserve(tr,Rect2(-.6,well(h).end.y-.6,6.65,2.9),h[7])
            if int(h[10]) in [1847,1732]:
                reserve(tr,Rect2(.66,origin.z-3.3,6.86,6.7),h[7])
            for zone in bays(h,openings[int(h[10])-1][1]):
                reserve(tr,zone.grow(.16),h[7])
        if h[6]<2:continue
        var r=well(h)
        reserve(tr,r.grow_individual(.65,.5,.65,1.12),h[7])

func reserve(tr,r,height):
    var center=tr*Vector3(r.get_center().x,0,r.get_center().y)
    var cell=Vector2i(floori(center.x/8),floori(center.z/8))
    var item=[tr.affine_inverse(),r,height]
    var reach=ceili(r.size.length()/16.)
    for x in range(-reach,reach+1):
        for z in range(-reach,reach+1):
            var k=cell+Vector2i(x,z)
            if not wells.has(k):wells[k]=[]
            wells[k].append(item)

func reserved(pos):
    var cell=Vector2i(floori(pos.x/8),floori(pos.z/8))
    for item in wells.get(cell,[]):
        var p=item[0]*pos
        if p.y>=-.01 and p.y<item[2] and item[1].has_point(Vector2(p.x,p.z)):return true
    return false
