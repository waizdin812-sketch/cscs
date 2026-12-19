extends "res://island/scenes/joinery.gd"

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
    frame.set_meta("double",double)
    var saved=batches
    batches={}
    for side in ([-1.,1.] if double else [-1.]):
        var panel=Node3D.new()
        frame.add_child(panel)
        leaf(width*.5 if double else width,height,side,glazed)
        flush(panel)
    casing(width,height,glazed)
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
    for sign_ in [-1.,1.]:
        var cx=x+sign_*lane*.5
        var y=half if sign_>0 else 0.
        var slope=Basis(Vector3.RIGHT,-sign_*atan2(half,run))
        solid(Vector3(cx,y+half*.5,z)-slope.y*.06,Vector3(lane,.12,Vector2(run,half).length()),slope)
        var step=run/steps
        var rise=half/steps
        var stone=style in [GRAND,MODERN]
        var stringer=IRON if style in [MODERN,LOFT] else TRIM
        for j in steps:
            var f=(j+.5)/steps
            var nose=Vector3(cx,y+rise*(j+1),z+sign_*run*(f-.5))
            part(nose-Vector3.UP*.038,Vector3(lane,.076,step+.022),STONE if stone else OAK)
            var edge=nose-Vector3.BACK*sign_*step*.5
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
    guard(rear,Vector3.RIGHT,r.size.x)
    for side in [-1.,1.]:
        guard(rear+Vector3(side*(lane-.04),0,landing*.5),Vector3.BACK,landing-.06)

func guard(base,axis,length):
    var ends=axis*length*.5
    solid(base+Vector3.UP*.48,Vector3(.05,.96,.05)+axis.abs()*length)
    rail(base-ends,base+ends)

func slab(x0,x1,z0,z1):
    box(Vector3((x0+x1)*.5,-.07,(z0+z1)*.5),Vector3(x1-x0,.14,z1-z0),STONE if style==MODERN else FLOOR)

func upper(h,r,key):
    var w=h[3]*.5
    var d=h[4]*.5
    var height=h[7]
    var a=r.position
    var b=r.end
    slab(-w+.12,a.x,-d+.12,d-.12)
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
    wing(h,key,-w+.22,wall,1.)
    if w-b.x>5.35:
        wing(h,key+"_east",w-.22,b.x+1.78,-1.)
    elif w-b.x>2.35:
        rooms.append([Vector3(w-.3,0,0),PI,0,0,"console",1])
    if w-b.x>1.45 and w-b.x<=5.35:
        rooms.append([Vector3(w-.89,0,d-.95),0.,0,0,"plant",1])
    # A clear landing leads onto a textile runner, with a timber or brass edge.
    if a.x-wall>1.7:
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
        if depth<3.55:use="reading" if depth<3.05 else "lounge"
        rooms.append([Vector3(back,0,middle),0. if side>0 else PI,depth,span,use,flip,i>0 if side>0 else i<count-1])
        if use in ["sleep","lounge"]:
            rug(Vector3(back+side*minf(1.86,depth*.5),0,middle),minf(depth-.52,2.73),minf(span-.45,2.68),accent)
        if depth>7.5 and span>4.2:
            rooms.append([Vector3(wall-side*2.1,0,middle-flip*(span*.5-.86)),0. if side>0 else PI,1.4,1.4,"reading",flip,false])
        start=end

func build(h,level):
    var id=int(h[10])
    var w=h[3]*.5
    var d=h[4]*.5
    var height=h[7]
    var key="%d_%d"%[id,level]
    rooms=[]
    style=scheme(h)
    accent=[Color("#a7b4a1"),Color("#a46246"),Color("#c5b9a4"),Color("#974640")][style]
    body=StaticBody3D.new()
    body.name="Interior_"+key
    body.set_meta("level",level)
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
            if w>4.25:
                rooms.append([Vector3(-2.51,0,z+.11),-PI*.5,0,0,"console",1])
                rooms.append([Vector3(-2.51,0,z+.075),0.,0,0,"gallery",1])
                rooms.append([Vector3(-4.,0,z+.75),0.,0,0,"plant",1])
                rug(Vector3(-2.84,0,z+1.35),2.78,1.21,accent)
    else:upper(h,r,key)
    if level+1<h[6]:
        stairs(r,height)
        var sign_label=Label3D.new()
        sign_label.text="%d F   ↑"%(level+1)
        sign_label.pixel_size=.002
        sign_label.font_size=42
        var marker=Vector3(r.get_center().x,1.62,r.end.y)
        part(marker-Vector3.UP*.47,Vector3(.075,2.3,.075),IRON)
        part(marker,Vector3(.365,.215,.082),BRASS)
        part(marker+Vector3.BACK*.043,Vector3(.343,.193,.01),IRON)
        sign_label.position=marker+Vector3.BACK*.051
        sign_label.modulate=Color("#ffe6af")
        body.add_child(sign_label)
    else:box(Vector3(0,height-.09,0),Vector3(w*2-.3,.14,d*2-.3),PLASTER)
    if h[12]!="daygate":
        var beam=TRIM if style in [TIMBER,GRAND] else IRON
        var pitch=2*d/maxi(2,roundi(2*d/2.95))
        for j in range(1,roundi(2*d/pitch)):
            var z=-d+pitch*j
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
            if distance<5. and abs(level-current)<=1:
                if not decor:furnishing.populate(floor_node)
            elif decor and (distance>9. or abs(level-current)>2):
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
    for h in sites:
        if h[6]<2:continue
        var tr=Transform3D(Basis(Vector3.UP,h[5]),Vector3(h[0],h[1],h[2]))
        var r=well(h)
        var center=tr*Vector3(r.get_center().x,0,r.get_center().y)
        var cell=Vector2i(floori(center.x/8),floori(center.z/8))
        var item=[tr.affine_inverse(),r.grow_individual(.65,.5,.65,1.12),h[7]]
        for x in range(-1,2):
            for z in range(-1,2):
                var k=cell+Vector2i(x,z)
                if not wells.has(k):wells[k]=[]
                wells[k].append(item)

func reserved(pos):
    var cell=Vector2i(floori(pos.x/8),floori(pos.z/8))
    for item in wells.get(cell,[]):
        var p=item[0]*pos
        if p.y>=-.01 and p.y<item[2] and item[1].has_point(Vector2(p.x,p.z)):return true
    return false
