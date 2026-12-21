extends "res://island/scenes/doors.gd"

var plans=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/interior_plans.json"))

func pool_light(at,energy,radius,tone=Color("#ffc781")):
    var light=OmniLight3D.new()
    light.position=at
    light.light_color=tone
    light.light_energy=energy
    light.omni_range=radius
    light.light_specular=.51
    light.distance_fade_enabled=true
    light.distance_fade_begin=8.
    light.distance_fade_length=6.
    body.add_child(light)

func hearth(x,z,height):
    var at=Vector3(x,0,z+.18)
    box(at+Vector3(0,height*.5,.12),Vector3(1.82,height,.41),BRICK)
    part(at+Vector3(0,.56,.337),Vector3(1.27,.91,.042),IRON)
    for side in [-1.,1.]:
        part(at+Vector3(side*.73,.615,.39),Vector3(.207,1.11,.27),STONE)
        part(at+Vector3(side*.73,1.077,.4),Vector3(.284,.086,.303),TRIM)
    part(at+Vector3(0,1.156,.396),Vector3(1.86,.135,.286),STONE)
    part(at+Vector3(0,1.273,.326),Vector3(2.06,.107,.62),TRIM)
    part(at+Vector3(0,.072,.586),Vector3(2.07,.144,.79),STONE)
    for j in 4:
        var p=at+Vector3(0,.21+j*.062,.554)
        rod(p-Vector3(.46,0,.06),p+Vector3(.46,0,.06),.084,TRIM)
        rod(p-Vector3(.37,.035,-.056),p+Vector3(.37,-.035,.056),.025,LIGHT)
    for j in 10:
        var p=at+Vector3((j-4.5)*.112,.155,.715)
        rod(p,p+Vector3.UP*.327,.021,IRON)
    pool_light(at+Vector3(0,.52,.78),2.3,2.39,Color("#ff913d"))
    # Frame and paired sconces sit on the flue breast.
    var wall=at+Vector3(0,0,.344)
    body.get_meta("rooms").append([wall,0.,0,0,"mantel",1])
    for s in [-1.,1.]:
        var p=at+Vector3(1.17*s,1.86,.09)
        part(p,Vector3(.14,.29,.17),TRIM)
        rod(p,p+Vector3.BACK*.211,.036,BRASS)
        part(p+Vector3(0,.134,.211),Vector3(.188,.228,.188),LIGHT,Basis.IDENTITY,Color.WHITE,"round")
        pool_light(p+Vector3(0,.128,.38),.78,2.03)

func drapes(w,start,finish,height):
    var rail=Vector3(-w+.48,height-.33,start)
    rod(rail,Vector3(rail.x,rail.y,finish),.039,BRASS)
    for edge in [start,finish]:
        var direction=1 if edge==start else -1
        for j in 11:
            var pos=Vector3(rail.x+.049*sin(j*2.1),height*.5-.162,edge+j*.066*direction)
            part(pos,Vector3(.145,height-.394,.115),LINEN,Basis.IDENTITY,Color("#af8155") if j%2 else Color("#80644e"),"round")
        var loop=Vector3(rail.x,.984,edge+.33*direction)
        part(loop,Vector3(.255,.04,.805),BRASS,Basis.IDENTITY,Color.WHITE,"round")

func border(mat):
    for s in [-1.,1.]:
        for j in 2:
            var offset=j*.063
            part(mat+Vector3(s*(1.625-offset),.025,0),Vector3(.027,.003,3.11),LINEN)
            part(mat+Vector3(0,.025,s*(1.548-offset)),Vector3(3.24,.003,.027),LINEN)
        for j in 13:
            var p=mat+Vector3(s*1.49,.025,(j-6)*.22)
            part(p,Vector3(.084,.003,.084),LINEN,Basis(Vector3.UP,PI*.25),Color("#c3a168"))

func coffee_bar(at,axis,height):
    part(at+axis*Vector3(.006,1.325,0),Vector3(.094,2.58,2.72),BRICK,axis)
    part(at+axis*Vector3(.166,2.37,0),Vector3(.32,.422,2.78),TRIM,axis)
    part(at+axis*Vector3(.332,2.37,0),Vector3(.021,.356,2.67),IRON,axis)
    var letters=Label3D.new()
    letters.text="T I D E   •   C O F F E E"
    letters.font_size=64
    letters.pixel_size=.0037
    letters.modulate=Color("#ffd591")
    letters.position=at+axis*Vector3(.351,2.365,0)
    letters.basis=axis*Basis(Vector3.UP,PI*.5)
    body.add_child(letters)
    for j in [-1.,0.,1.]:
        var p=at+axis*Vector3(1.88,2.07,j*.92)
        rod(p,p+Vector3.UP*(height-2.21),.019,IRON)
        rod(p,p-Vector3.UP*.086,.09,BRASS)
        for ring in 6:
            var a=p-Vector3.UP*(.086+.025*ring)
            rod(a,a-Vector3.UP*.026,.108+.05*ring,IRON)
        rod(p-Vector3.UP*.233,p-Vector3.UP*.249,.354,BRASS)
        rod(p-Vector3.UP*.249,p-Vector3.UP*.264,.31,LIGHT)
    pool_light(at+axis*Vector3(1.8,1.76,0),1.4,2.48)
    pool_light(at+axis*Vector3(.65,1.93,0),1.06,1.72)

func reception(at,axis):
    # A tall fluted backboard frames the front desk and hides the cable riser.
    var wall=at+axis*Vector3(-.012,1.39,0)
    part(wall,Vector3(.135,2.78,3.29),TRIM,axis)
    for i in 29:
        part(wall+axis*Vector3(.082,0,(i-14)*.111),Vector3(.05,2.72,.065),OAK,axis,Color("#d1a878"))
    part(wall+axis*Vector3(.148,.546,0),Vector3(.082,.644,2.66),IRON,axis)
    for s in [-1.,1.]:
        part(wall+axis*Vector3(.195,.546+s*.303,0),Vector3(.02,.017,2.64),BRASS,axis)
        part(wall+axis*Vector3(.123,0,s*1.52),Vector3(.065,2.69,.035),LIGHT,axis)
    var letters=Label3D.new()
    letters.text="R E C E P T I O N"
    letters.font_size=64
    letters.pixel_size=.0045
    letters.modulate=Color("#ffda92")
    letters.basis=axis*Basis(Vector3.UP,PI*.5)
    letters.position=wall+axis*Vector3(.208,.546,0)
    body.add_child(letters)
    pool_light(wall+axis*Vector3(1.,.59,0),1.48,2.48)

# Rows face the central aisle. Leave the full stair and landing width on the east.
# Both streaming and furniture use exactly the same rectangles, in building space.
func bays(h,divider):
    var w=h[3]*.5
    var d=h[4]*.5
    var back=divider+.43 if divider else -d+.58
    var front=d-.58
    var result=[]
    for side in [-1.,1.]:
        var aisle=2.05 if side<0 else 6.35
        var available=w-.58-aisle
        if available<4.:continue
        var cols=mini(3,maxi(1,floori(available/6.)))
        var rows=mini(5,maxi(1,floori((front-back)/5.1)))
        var dx=available/cols
        var dz=(front-back)/rows
        for col in cols:
            for row in rows:
                var x=side*(w-.58-(col+.5)*dx)
                var z=front-(row+.5)*dz
                result.append(Rect2(x-dx*.5,z-dz*.5,dx,dz))
    return result

# Display cases, retail book walls and the reception millwork are kept batched
# with the floor. Loose models and local light sources stream separately.
func millwork(at,axis,kind,variant):
    var wood=OAK if style in [TIMBER,LOFT] else TRIM
    var metal=BRASS if style==GRAND else IRON
    var counter=kind in ["desk","bar","ticket"]
    if counter:
        var length=2.76 if kind=="bar" else 2.35
        var center=at+axis*Vector3(1.78,0,0)
        box(center+Vector3.UP*.49,Vector3(.68,.98,length),wood,true,axis)
        part(center+Vector3.UP*1.018,Vector3(.85,.076,length+.15),STONE,axis)
        for i in 15:
            part(center+axis*Vector3(.357,.5,length*(i-7)/15.),Vector3(.043,.85,.039),metal,axis)
        part(center+axis*Vector3(.38,.92,0),Vector3(.025,.022,length),LIGHT,axis)
        # A register angled toward the attendant and an inset brass plinth.
        part(center+axis*Vector3(.02,1.16,.42),Vector3(.057,.25,.36),IRON,axis*Basis(Vector3.BACK,-.22))
        part(center+axis*Vector3(.35,.075,0),Vector3(.036,.09,length),BRASS,axis)
        if kind=="ticket":
            for s in [-1.,1.]:
                part(center+axis*Vector3(.2,1.53,s*.94),Vector3(.048,1.,.048),metal,axis)
            part(center+axis*Vector3(.2,1.65,0),Vector3(.017,.7,1.86),GLASS,axis)
    if kind in ["bar","shelf","archive","desk"]:
        var height=2.13 if kind!="desk" else 1.16
        var base=at+axis*Vector3(.25,0,0)
        box(base+Vector3.UP*.31,Vector3(.48,.62,2.54),wood,true,axis)
        for s in [-1.,1.]:
            part(base+axis*Vector3(0,height*.5,s*1.25),Vector3(.49,height,.049),metal,axis)
        var tiers=2 if kind=="desk" else 5
        for j in tiers:
            var y=.64+j*(height-.64)/(tiers-1)
            part(base+Vector3.UP*y,Vector3(.51,.04,2.55),wood,axis)
            if j==tiers-1:break
            for i in 9:
                if (i+variant+j)%5==0:continue
                var tint=[Color("#924934"),Color("#c6a16d"),Color("#46605c"),Color("#746559")][(i+j+variant)%4]
                var item_height=.15+.045*((i*3+j+variant)%4)
                var pos=base+axis*Vector3(.04,y+.02+item_height*.5,(i-4)*.26)
                if kind=="bar":
                    part(pos,Vector3(.1,item_height,.1),OAK,axis,tint,"round")
                    part(pos+Vector3.UP*(item_height*.5+.023),Vector3(.047,.052,.047),BRASS,axis,Color.WHITE,"round")
                else:
                    part(pos,Vector3(.25,item_height,.21),OAK,axis,tint)
    if kind in ["exhibit","shelf"]:
        var pos=at+axis*Vector3(2.04,0,0)
        box(pos+Vector3.UP*.405,Vector3(.86,.81,1.65),STONE,true,axis)
        part(pos+Vector3.UP*1.18,Vector3(.86,.74,1.65),GLASS,axis)
        for y in [.82,1.56]:
            part(pos+Vector3.UP*y,Vector3(.91,.036,1.69),metal,axis)
        for i in 3:
            var p=pos+axis*Vector3(0,.84,(i-1)*.48)
            var top=p+Vector3.UP*(.24+.115*((i+variant)%3))
            rod(p,top,.27,BRASS if i==1 else TRIM,"spindle")
    if kind=="work":
        for s in [-1.,1.]:
            var pc=at+axis*Vector3(1.83+s*.48,.76,.19)
            part(pc+Vector3.UP*.15,Vector3(.043,.29,.044),IRON,axis)
            part(pc+Vector3.UP*.34,Vector3(.51,.31,.042),IRON,axis)
            part(pc+axis*Vector3(0,.34,-.023),Vector3(.474,.27,.009),GLASS,axis)

func fit_ground(h,plan,divider):
    if plan[0]=="hearth":
        drapes(h[3]*.5,divider+.63 if divider else -h[4]*.5+.63,h[4]*.5-.68,h[7])
    if divider:
        var half=h[3]*.5
        var span=half-1.04
        var n=maxi(2,roundi(span/.82))
        for side in [-1.,1.]:
            var at=Vector3(side*(.82+span*.5),0,divider)
            part(at+Vector3(0,.56,.083),Vector3(span,1.03,.044),TRIM)
            for j in n:
                var center=at+Vector3(span*((j+.5)/n-.5),.555,.116)
                part(center,Vector3(span/n-.077,.761,.039),OAK,Basis.IDENTITY,Color("#af845e"))
                part(center+Vector3.BACK*.02,Vector3(span/n-.119,.719,.026),TRIM)
            for y in [.124,.972,1.035,h[7]-.3]:
                part(at+Vector3(0,y,.138),Vector3(span,.048,.09),TRIM)
            part(at+Vector3(0,1.007,.162),Vector3(span,.013,.027),BRASS)
    var sequence={
        "hearth":["lounge","eat","reading","archive"],
        "coffee":["bar","eat","lounge","eat"],
        "retail":["shelf","desk","exhibit","lounge"],
        "studio":["work","archive","work","lounge"],
        "concierge":["desk","lounge","exhibit","lounge"],
        "gallery":["exhibit","archive","reading","exhibit"],
        "service":["ticket","lounge","work","reading"]
    }[plan[0]]
    var rooms=body.get_meta("rooms")
    var zones=bays(h,divider)
    var variant=int(plan[2])
    for i in zones.size():
        var zone=zones[i]
        var west=zone.get_center().x<0.
        var yaw=0. if west else PI
        var axis=Basis(Vector3.UP,yaw)
        var flip=1 if (i+variant)%2 else -1
        var kind=sequence[0 if i==0 else 1+(i-1+variant)%3]
        if i==1 and plan[0]=="coffee":kind="eat"
        if i==1 and plan[0]=="concierge":kind="lounge"
        if plan[0]=="concierge" and i>=2:
            kind=["archive","reading","exhibit","lounge","reading","eat"][(i+variant)%6]
        if plan[0]=="retail" and i>0:
            kind=["shelf","exhibit","lounge","shelf","desk","exhibit"][(i+variant)%6]
        var center=Vector3(zone.get_center().x,0,zone.get_center().y)
        var at=center-axis.x*1.83
        if zone.size.y>5.:at.z+=flip*minf(.53,(zone.size.y-4.)*.3)
        if kind in ["lounge","reading","desk","exhibit"]:
            var mat=at+axis.x*1.78
            part(mat+Vector3.UP*.012,Vector3(3.48,.018,3.32),CARPET,axis,accent)
            if i==0 and plan[0] in ["hearth","concierge"]:border(mat)
            for s in [-1.,1.]:
                part(mat+Vector3(s*1.66,.023,0),Vector3(.024,.003,3.19),CARPET)
                part(mat+Vector3(0,.023,s*1.59),Vector3(3.34,.003,.024),CARPET)
        millwork(at,axis,kind,variant)
        if kind=="bar":coffee_bar(at,axis,h[7])
        if i==0 and plan[0]=="concierge":reception(at,axis)
        if plan[0]=="concierge" and kind=="lounge":
            rooms.append([at,yaw,0,0,"salon",flip])
        if plan[0] in ["concierge","retail"] and kind in ["desk","lounge","reading","shelf"]:
            var pad=at+axis*Vector3(1.82,.026,0)
            for s in [-1.,1.]:
                part(pad+axis*Vector3(1.51*s,0,0),Vector3(.024,.003,2.92),LINEN,axis)
                part(pad+axis*Vector3(0,0,1.46*s),Vector3(3.,.003,.024),LINEN,axis)
            if kind in ["reading","shelf"]:
                part(pad-Vector3.UP*.014,Vector3(3.3,.017,3.14),CARPET,axis,Color("#b18458") if variant else Color("#829b88"))
        if i==0 and plan[0]=="hearth":
            var rear=divider if divider else -h[4]*.5+.16
            if zone.position.y<rear+1.:
                hearth(center.x,rear,h[7]-.17)
                at.z=maxf(at.z,rear+3.05)
                rooms.append([at,0.,0,0,"hearth_chair",1])
                rooms.append([Vector3(-h[3]*.5+.93,0,h[4]*.5-1.55),0.,0,0,"green",1])
        if i==0 and kind=="bar":
            rooms.append([at,0.,0,0,"crockery",1])
        rooms.append([at,yaw,3.84,3.68,kind,flip,false])
    body.set_meta("program",plan[0])
