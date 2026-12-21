extends "res://island/scenes/joinery.gd"

# Six construction families. Each has six different cuts, independent of finish.
func crafted_leaf(w,h,side,code):
    var family=floori(code/6.)
    var count=1+code%6
    var trim=[TRIM,OAK,IRON,IRON,IRON,TRIM][family]
    var fitting=IRON if family==1 else BRASS
    var edge=minf(.082,w*.115)
    var clear=w-2*edge
    var sill=[.15,.21,.53,.105,.19,.34][family]
    var high=h-.105
    var span=high-sill
    var mid=(high+sill)*.5
    for s in [-1.,1.]:
        part(Vector3(s*(w-edge)*.5,h*.5,0),Vector3(edge-.002,h,.068),trim)
    part(Vector3(0,sill*.5,0),Vector3(clear,sill,.064),trim)
    part(Vector3(0,h-.0525,0),Vector3(clear,.105,.064),trim)
    var glass=family in [2,3,5]
    if family!=4:
        part(Vector3(0,mid,0),Vector3(clear,span,.014 if glass else .036),GLASS if glass else OAK,Basis.IDENTITY,Color.WHITE if glass else accent)
    match family:
        0: # Mortised raised panels, moulding on both faces.
            var rows=[[1],[2],[1,1,1],[2,2],[2,1,2],[2,2,2]][count-1]
            var pitch=span/rows.size()
            for i in rows.size():
                var y=sill+pitch*(i+.5)
                var width=clear/rows[i]
                for j in rows[i]:
                    var x=(j+.5)*width-clear*.5
                    # Stepped raised fields with inset fillets on both faces.
                    part(Vector3(x,y,0),Vector3(width-.059,pitch-.067,.043),TRIM)
                    part(Vector3(x,y,0),Vector3(width-.108,pitch-.112,.052),OAK,Basis.IDENTITY,Color("#9a6851"))
                    part(Vector3(x,y,0),Vector3(width-.143,pitch-.147,.058),TRIM,Basis.IDENTITY,Color("#eed0a9"))
                    if width>.48:
                        for s in [-1.,1.]:
                            part(Vector3(x+s*(width*.5-.103),y,0),Vector3(.011,pitch-.2,.064),BRASS)
                            part(Vector3(x,y+s*(pitch*.5-.103),0),Vector3(width-.2,.011,.064),BRASS)
                            for t in [-1.,1.]:
                                var corner=Vector3(x+s*(width*.5-.127),y+t*(pitch*.5-.127),0)
                                part(corner,Vector3(.052,.052,.065),BRASS,Basis(Vector3.BACK,PI*.25))
                                part(corner,Vector3(.029,.029,.067),TRIM,Basis(Vector3.BACK,PI*.25))
                    for sign_ in [-1.,1.]:
                        part(Vector3(x,y+sign_*(pitch-.038)*.5,0),Vector3(width,.031,.059),trim)
                        part(Vector3(x+sign_*(width-.036)*.5,y,0),Vector3(.023,pitch-.058,.055),trim)
        1: # Board and batten, alternating diagonal braces.
            for i in 5:
                part(Vector3(clear*((i+1)/6.-.5),mid,0),Vector3(.009,span,.041),TRIM)
            var sections=[1,1,2,2,3,3][count-1]
            for i in sections:
                var sign_=side if i%2 else -side
                var pitch=span/sections
                for brace in ([sign_,-sign_] if count%2==0 else [sign_]):
                    part(Vector3(0,sill+(i+.5)*pitch,0),Vector3(.054,Vector2(clear-.04,pitch-.04).length(),.056),TRIM,Basis(Vector3.BACK,brace*atan2(clear-.04,pitch-.04)))
            for y in [.27,h-.27]:
                part(Vector3(side*w*.23,y,0),Vector3(w*.54,.044,.072),IRON)
        2: # Cafe half-light, transom and glazing bars.
            var transom=high-.36
            part(Vector3(0,transom,0),Vector3(clear,.056,.057),trim)
            var bars=[1,2,3,1,2,3][count-1]
            for i in bars:
                var x=clear*((i+1.)/(bars+1)-.5)
                var start=sill if count<=3 else transom
                part(Vector3(x,(start+high)*.5,0),Vector3(.022,high-start,.035),trim)
            if count in [2,3,5,6]:
                part(Vector3(0,1.09,0),Vector3(clear,.035,.042),trim)
            if count==6:
                for s in [-1.,1.]:
                    part(Vector3(s*clear*.39,1.08,0),Vector3(.018,1.1,.04),BRASS)
            part(Vector3(0,.27,0),Vector3(clear-.065,.407,.071),OAK)
        3: # Full-height shopfront with staggered safety rails.
            var rails=[[.5],[.44,.56],[.18,.5,.82],[.12,.17,.83,.88],[.35,.42,.5,.58,.65],[.1,.15,.48,.52,.85,.9]][count-1]
            for f in rails:
                var y=sill+span*f
                part(Vector3(0,y,0),Vector3(clear,.022,.034),trim)
            if count%2==0:part(Vector3(side*clear*.28,mid,0),Vector3(.027,span,.038),BRASS)
        4: # Flush office door with inset horizontal vision panels.
            # Replace the opaque core with separate spandrels and actual glass.
            var pitch=1.12/count
            var inset=[.56,.34,.2,0.,.12,0.][count-1]*clear
            var offset=side*inset*.5
            var bottom=high-1.28
            if inset>0:
                part(Vector3(-side*(clear-inset)*.5,bottom+.56,0),Vector3(inset,1.12,.046),OAK)
            part(Vector3(0,(bottom+sill)*.5,0),Vector3(clear,bottom-sill,.046),OAK)
            part(Vector3(0,high-.08,0),Vector3(clear,.16,.046),OAK)
            for i in count:
                var y=bottom+pitch*i
                part(Vector3(offset,y+pitch*.16,0),Vector3(clear-inset,pitch*.32,.046),trim)
                part(Vector3(offset,y+pitch*.66,0),Vector3(clear-inset,pitch*.68,.012),GLASS)
        5: # Brass fanlight with radial spokes above the spring line.
            var y=high-.42
            part(Vector3(0,y,0),Vector3(clear,.042,.047),BRASS)
            for i in 16:
                var a=PI*i/16.
                var b=PI*(i+1)/16.
                rod(Vector3(clear*.48*cos(a),y+.395*sin(a),0),Vector3(clear*.48*cos(b),y+.395*sin(b),0),.021,BRASS)
            for i in count:
                var a=PI*(i+1.)/(count+1)
                rod(Vector3(0,y,0),Vector3(clear*.48*cos(a),y+.395*sin(a),0),.016,BRASS)
            if count in [2,4,6]:
                for s in [-1.,1.]:
                    part(Vector3(s*clear*.35,(sill+y)*.5,0),Vector3(.021,y-sill,.028),BRASS)
            if count in [3,4]:
                for s in [-1.,1.]:
                    rod(Vector3(0,sill+.04,0),Vector3(s*clear*.36,1.,0),.023,BRASS)
                    rod(Vector3(0,y,0),Vector3(s*clear*.36,1.,0),.023,BRASS)
            if count>=5:
                for j in 3:
                    part(Vector3(0,.54+j*.36,0),Vector3(clear,.024,.04),BRASS)
    for face in [-1.,1.]:
        var at=Vector3(-side*(w*.5-edge*.6),1.04,0)
        var plate=Vector3(at.x,1.015,face*.037)
        part(plate,Vector3(.059,.253,.012),fitting)
        rod(plate+Vector3(0,-.063,0),plate+Vector3(0,-.063,face*.014),.032,IRON)
        for s in [-1.,1.]:
            var screw=plate+Vector3.UP*s*.106
            rod(screw,screw+Vector3.BACK*face*.011,.009,TRIM)
        if family in [0,1,4]:
            rod(at,at+Vector3.BACK*.056*face,.066,fitting)
            rod(at,at+Vector3.BACK*.09*face,.046,fitting)
            at.z=.09*face
            rod(at,at+Vector3.RIGHT*side*.155,.029,fitting)
        else:
            for s in [-1.,1.]:
                var p=at+Vector3.UP*s*.29
                rod(p,p+Vector3.BACK*.082*face,.028,fitting)
            at.z=.082*face
            rod(at-Vector3.UP*.34,at+Vector3.UP*.34,.03,fitting)
        part(Vector3(0,.064,face*.034),Vector3(clear,.074,.009),fitting)

func portal(frame,width,height,code):
    var classic=code<12 or code>=30
    var post=TRIM if classic else IRON
    var radius=width*.5
    for side in [-1.,1.]:
        var x=side*(radius+.135)
        if classic:
            var jamb=Vector3(side*(radius+.19),height*.5,.248)
            part(jamb,Vector3(.291,height,.282),TRIM)
            for s in [-1.,1.]:
                part(jamb+Vector3(s*.109,0,.153),Vector3(.037,height,.047),OAK)
            for y in [.142,height-.104]:
                part(Vector3(jamb.x,y,.257),Vector3(.341,.21,.316),STONE if y<.2 else TRIM)
                part(Vector3(jamb.x,y+.105,.257),Vector3(.357,.03,.331),BRASS)
        part(Vector3(x,height*.5,.123),Vector3(.185,height,.161),post)
        for j in [-1.,1.]:
            part(Vector3(x+j*.065,height*.5,.213),Vector3(.024,height,.028),post)
        part(Vector3(x,.145,.126),Vector3(.247,.29,.221),STONE)
        for y in [.30,height-.13,height+.008]:
            part(Vector3(x,y,.137),Vector3(.234,.041,.226),post)
            part(Vector3(x,y+.026,.139),Vector3(.215,.01,.214),BRASS)
    part(Vector3(0,height+.14,.14),Vector3(width+.47,.22,.228),post)
    for j in 3:
        part(Vector3(0,height+.251+j*.037,.14),Vector3(width+.49+j*.052,.038,.267+j*.052),post)
    part(Vector3(0,height+.209,.257),Vector3(width+.42,.012,.014),BRASS)
    var plaque=Vector3(0,height+.133,.262)
    part(plaque,Vector3(.44,.134,.025),BRASS)
    part(plaque+Vector3.BACK*.015,Vector3(.423,.116,.009),IRON)
    var number=Label3D.new()
    number.text=frame.get_meta("key").get_slice("_",0)
    number.font_size=56
    number.pixel_size=.00185
    number.position=plaque+Vector3.BACK*.023
    number.modulate=Color("#f9dd94")
    number.outline_size=2
    frame.add_child(number)
    # Hood with a drip edge, cantilevered from the two jambs.
    var cap=Vector3(0,height+.38,.437)
    part(cap,Vector3(width+.89,.095,.88),post)
    part(cap+Vector3.UP*.061,Vector3(width+.955,.043,.923),IRON)
    part(cap+Vector3.BACK*.446,Vector3(width+.888,.022,.014),BRASS)
    for s in [-1.,1.]:
        var x=s*(radius+.136)
        rod(Vector3(x,height-.087,.21),Vector3(x,height+.34,.774),.043,post)
        var base=Vector3(s*(radius+.463),1.72,.205)
        part(base,Vector3(.155,.36,.21),post)
        base.z+=.192
        part(base,Vector3(.153,.285,.154),LIGHT)
        for i in [-1.,1.]:
            part(base+Vector3.UP*.163*i,Vector3(.221,.045,.216),post)
            for j in [-1.,1.]:
                part(base+Vector3(.08*i,0,.08*j),Vector3(.018,.303,.018),post)
        part(base+Vector3.UP*.197,Vector3(.166,.024,.17),BRASS)
        var glow=OmniLight3D.new()
        glow.position=base+Vector3.BACK*.13
        glow.light_color=Color("#ffd28b")
        glow.light_energy=.91
        glow.omni_range=1.84
        glow.distance_fade_enabled=true
        glow.distance_fade_begin=12.
        glow.distance_fade_length=6.
        frame.add_child(glow)
