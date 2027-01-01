"""Street sections, porches, sign supports, roof clutter and domestic balconies.
Model in each lot's local frame; the pavement edge is y=-reach.
"""
from civic import *
from neighbourhoods import QUARTERS
from wardplots import Deed,Lane

# Recessed shop sign. All price, name and category text comes from the
# cooked sign sheet which the shipping renderer uses. No camera overlays.
FINISHES=[
    ('143b4c','f5ce85'),('75332b','f5ddac'),('35523e','ffe8c0'),('323239','d8b588'),
    ('e5dec2','434833'),('413245','e5bb73'),('1e4646','eac2a1'),('be7336','ffefd6'),
    ('354863','edd796'),('623b32','f8e1a7'),('eee8db','833e32'),('2d5351','f4dfb3')]
CLERK_BLUE=srgb('31555b')
BACKSTONE=srgb('5e5952')
BAYMETAL=srgb('5d6567')

def enclose(a,m,c,x,z,h,r,n,reverse=1):
    for j in range(n):
        t=(j+1)/(n+1)
        a.block(m,c,x,-.18-r,z+t*h,1.57,.139,.042)
        a.strut(-m,tone(c,1.06),(x-.789,-.179-r,z+t*h-.017*reverse),
              (x+.789,-.179-r,z+t*h-.017*reverse),.14,.008)

def air_cond(v,wide=False):
    a=Shape();h=.784 if not wide else 1.126
    body=[WHITE,GALV,CREAM][v%3]
    a.block(91,body,0,0,.128+h*.5,1.251,.569,h)
    for side in (-1,1):
        a.block(91,DARK,side*.438,.0,.109,.149,.643,.061)
        a.block(81,BACKSTONE,side*.438,.0,.042,.192,.75,.084)
    for j in range(9):
        a.block(-91,tone(GREY,1.031),.414,-.289,.285+j*.064,.194,.023,.025)
    a.block(-91,CLERK_BLUE,.422,-.302,h+.017,.237,.025,.074)
    c=np.array((-.148,-.289,.128+h*.5))
    a.pole(-91,SLATE,c,c+[0.,-.033,0],.321,n=18)
    a.pole(-92,GALV,c,c+[0.,-.053,0],.081,n=8)
    for j in range(6):
        t=j*pi/3
        a.strut(-91,BAYMETAL,c+(0.,-.036,.0),c+(.28*cos(t),-.036,.28*sin(t)),.124,.02,up=(0.,1.,0.))
    for j in range(-5,6):
        z=j*.056
        w=sqrt(.321**2-z*z)
        a.block(-91,MIST,c[0],-.354,c[2]+z,w*2,.014,.01)
    return a

def roofline(b,plan):
    v=plan.bias;w=b.width;d=b.depth
    side=plan.lean;s=b.s;p=b.floor(b.levels)
    if s.pitch>0.:
        if plan.skin in ('palapa','shell','stilt','pier'):return
        # Set the cap on the near slope, below the ridge height limit.
        aligned=b.gable
        slope=min(10.5/(w if aligned else d),s.pitch)
        x=w*.315*side if not aligned else w*.162*side
        y=d*.313 if not aligned else d*.697
        rise=(w*.5-abs(x) if aligned else y)*slope+.4
        if plan.key in (31,32,33,41,44) and v%3!=0:return
        a=Shape()
        if s.style in ('snow','gallery','historic','lintel','shutter'):
            # Flashing extends high enough to meet the uphill roof sheathing.
            a.block(80,s.field,0,0,.593,.786,.764,2.411)
            a.block(92,DARK,0,0,.101,.902,.865,.437)
            a.block(81,GREY,0,0,1.744,.944,.931,.148)
            for i in (-1,1):
                a.drum(92,tone(s.trim,.78),.176*i,0,1.791,.124,.451,8)
                a.drum(-92,s.trim,.176*i,0,2.237,.163,.07,8)
        else:
            a.drum(91,SLATE,0,0,-.45,.197,1.816,10)
            for i in range(5):a.drum(-91,BAYMETAL,0,0,.318+.261*i,.251,.047,12)
            a.drum(92,SLATE,0,0,1.375,.32,.16,12,top=.266)
        p.put(a,x,y,rise)
        return
    if not b.roof:
        for j in range(1+int(w>14)+int(v%3==1)):
            p.model(('condenser',v%3,True),lambda:air_cond(v,True),side*(w*.5-2.7),d*.31+1.86*j,0.,side*pi*.5,k=10)
        a=Shape()
        a.block(91,BAYMETAL,-side*w*.237,d*.563,.628,1.426,d*.396,1.181)
        for i in range(8):
            a.block(-91,MIST,-side*w*.237,.369*d+i*.053*d,.619,1.476,.053,1.239)
        a.block(91,SLATE,-side*w*.237,d*.732,1.314,1.71,1.43,.248)
        if plan.floors>=4:
            a.block(81,GREY,0,d-4.57,1.463,4.842,5.76,2.926)
            a.block(91,s.trim,0,d-4.57,2.981,5.257,6.204,.236)
            enclose(a,91,SLATE,0,.411,1.412,-d+7.296,9)
            # Non-occupied lift machinery. There is no walkable floor inside.
            for sign in (-1,1):
                a.pole(91,MIST,(sign*2.03,d-3.,3.),(sign*2.03,d-3.,4.104),.053,n=7)
                a.drum(-123,AMBER,sign*2.03,d-3.,4.1,.086,.141,6)
        p.put(a)

def canopy(p,b,plan):
    # Roof over the entrance, supported independently of glass.
    s=b.s;v=plan.bias
    chalet=plan.skin in ('pine','lodge','slate','alpine','orchard')
    tropical=plan.skin in ('shell','palapa','tropic','stilt','pier')
    wide=2.413 if chalet else 2.051
    end=2.83 if plan.reach>5.04 else 2.316
    top=2.897
    a=Shape()
    for side in (-1.,1.):
        x=wide*side
        if chalet or tropical:
            foot=-b.elevation-.166
            a.block(103,s.field,x,-end,(.832+foot)*.5,.375,.444,.832-foot)
            a.block(s.rail,s.trim,x,-end,1.871,.166,.174,2.263)
            for z in (.827,2.69):a.block(-s.rail,tone(s.trim,1.28),x,-end,z,.255,.278,.127)
            a.strut(87,s.trim,(x,-end,2.232),(x-side*.767,-end,top),.124,.14)
        else:
            for t in (.0,.17):
                a.strut(91,s.trim,(x,-.153,2.115+t),(x,-end+.085,top-.049+t*.25),.064,.078)
        a.block(s.rail,s.trim,x,-end*.5,top,.169,end+.184,.167)
    a.block(s.rail,s.trim,0,-end,top,wide*2+.217,.195,.184)
    if chalet and (b.gable or b.levels>=2):
        for sign in (-1.,1.):
            # Stop at the outer leaf of the upper wall. No intrusion
            # through the transom into a first-floor landing.
            a.strut(s.roof,s.tile,(0,-end*.582,3.979),(sign*(wide+.31),-end*.582,2.876),end+.167,.137)
            a.strut(87,s.trim,(0,-end-.281,3.891),(sign*(wide+.34),-end-.281,2.809),.143,.186)
            a.strut(87,s.trim,(0,-end-.251,3.88),(sign*.54,-end-.251,2.976),.091,.104)
        a.block(87,s.trim,0,-end-.197,top,2.*wide+.426,.16,.179)
    else:
        a.strut(s.roof,s.tile,(.0,-.051,3.188),(.0,-end-.268,2.992),wide*2+.687,.134)
        if tropical:
            for j in range(10):
                a.block(-87,tone(ASH,.81),(.5-j/9.)*(2.*wide+.334),-end*.55,2.904,.047,end+.36,.066)
    a.drum(91,s.trim,0,-1.711,2.752,.184,.101,12)
    a.drum(-110,LAMP,0,-1.711,2.712,.131,.067,12)
    p.put(a,b.entry)

def family_balcony(b,plan):
    i=b.terrace
    if i<=0:return
    p=b.floor(i);s=b.s;side=plan.lean
    w=min(b.width-.903,8.742+1.257*(plan.bias%4))
    # The door is at the centreline. Even a broad arcade must retain a
    # full passage past both planters and the end guard of its balcony.
    x=side*min((b.width-w)*.293,w*.5-2.32)
    q=p.shift(x)
    reach=2.726 if plan.plan in ('terrace','lantern') else 2.248
    a=Shape()
    a.block(81,s.field,0.,-reach*.5,-.116,w,reach,.226)
    a.block(91,s.trim,0.,-reach,-.138,w+.13,.181,.149)
    a.baluster(s.rail,s.trim,(-w*.5+.09,-reach+.14,0),(w*.5-.09,-reach+.14,0),1.13,1.34,False)
    for n in (-1,1):
        t=n*(w*.5-.09)
        a.baluster(s.rail,s.trim,(t,-reach+.14,0),(t,-.07,.0),1.13,1.34,False)
        a.strut(91,s.trim,(t,-.171,-.994),(t,-reach+.341,-.17),.107,.167)
    for j in np.arange(-w*.5+.214,w*.5-.11,.372):
        a.block(-s.rail,s.trim,j,-reach+.141,.543,.04,.045,1.074)
    q.put(a)
    for n in (-1,1):
        make(q,'planter',n*(w*.5-.753),-reach+.94,0,var=(plan.bias+n)%5,k=10)
    tx=-side*(w*.5-2.441)
    if abs(x+tx-b.entry)>2.031:
        make(q,'club',tx,-1.113,side*pi*.312,var=plan.bias%5,k=10)
    p.checkpath(b.label+'balcony',[(b.entry,.921,.0),(b.entry,-1.367,.0)])

def elevations(b,plan):
    # Express the piers at the width of a real facade panel. Balconies are
    # paired with doors. Fabric shades hang in front of windows only.
    p=b.front;s=b.s;w=b.width;d=b.depth;h=b.levels*RISE
    v=plan.bias
    if plan.plan in ('pair','lantern','studio','terrace') or b.levels>=4:
        chosen='sunscreen' if plan.plan=='terrace' else 'ribs' if v%2 or plan.plan=='lantern' else 'steps'
        a=Shape()
        for side in (-1,1):
            x=(w*.5-.043)*side
            a.block(81,s.field,x,-.41,h*.5-.042,.482,.808,h+.209)
            a.block(91,s.trim,x,-.896,h*.5,.267,.176,h+.111)
            a.block(81,SLATE,x,-.549,.49,.677,1.223,1.46)
        if chosen=='ribs':
            for face in (-1,1):
                for x in np.arange(.56,d-.23,3.13):
                    a.block(91,s.trim,face*(w*.5+.266),x,h*.5,.483,.214,h+.492)
                    a.block(-91,MIST,face*(w*.5+.53),x,h*.5,.073,.236,h+.541)
        elif chosen=='sunscreen':
            for x in np.arange(-w*.5+.064,w*.5-.04,.534):
                if abs(x-b.entry)<2.:continue
                if b.terrace>0 and abs(x)<(w*.5-3.261):continue
                a.block(-87,ASH,x,-.572,h*.5+1.783,.155,.497,h-3.024,.229*plan.lean)
        else:
            for side in (-1,1):
                for x in np.arange(.513,d-.2,3.271):
                    a.block(-91,BRONZE,side*(w*.5+.27),x,h*.5+.032,.441,.116,h+.274)
        for j in range(1,b.levels+1):
            if j==b.terrace or j in b.gallery:continue
            z=j*RISE-.072
            jut=.729 if chosen=='steps' and j%2==1 else .416
            a.block(81,s.field,0,-.467,z,w+.543,.625+jut,.171)
            a.block(-91,s.trim,0,-.796-jut*.5,z-.066,w+.694,.076,.134)
            if j%3==0:
                a.block(-123,LAMP,0,-.594,z-.194,w-.713,.022,.037)
            for i in (-1,1):
                a.block(81,tone(s.field,.874),i*(w*.5+.241),d*.5,z,.617,d+.439,.26)
        p.put(a)
    if b.levels>=2 and not b.s.pitch:
        # Heat pumps sit on trays bolted to the rear head beams.
        for level in range(1,b.levels):
            if (v+level)%4==0:continue
            xx=(.21*w+.097*(level%3))*plan.lean
            t=b.floor(level).shift(xx,d+.629,.015,pi)
            a=Shape()
            for i in (-1,1):
                a.block(91,s.trim,.4*i,.041,-.035,.125,.955,.117)
                a.strut(91,s.trim,(.4*i,.481,-.433),(.4*i,-.358,-.042),.073,.058)
            a.pole(-92,MIST,(-.634,.15,.547),(-.751,.512,.611),.051,n=6)
            t.put(a)
            t.model(('condenser',v%3,False),lambda:air_cond(v),k=10)
    if b.terrace>0:family_balcony(b,plan)

def cartouche(p,b,plan,local):
    # Raised entrance plates made of seven-segment enamel bars. Always
    # the two street digits used on the map, never decorative numbers.
    t=b.s.trim
    n=local%100
    def number():
        s=Shape()
        s.block(91,t,0,0,0,.526,.097,.348)
        s.block(92,tone(DARK,.72),0,-.061,0,.487,.045,.309)
        for side in (-1,1):s.pole(-90,BRASS,(side*.227,-.076,.0),(side*.227,-.112,.0),.016,n=6)
        # Looking into the facade (+Y), the reader's right is local -X.
        for dx,u in ((.096,n//10),(-.096,n%10)):
            for j,on in enumerate(('02356789','2345689','0235689','045689','01234789','0268','013456789')):
                if str(u) not in on:continue
                x=[0.,0.,0.,.067,-.067,.067,-.067][j]
                z=[.112,0.,-.112,.056,.056,-.056,-.056][j]
                s.block(-90,CREAM,x+dx,-.093,z,.117 if j<3 else .022,.019,.02 if j<3 else .089)
        return s
    # Fixed to a jamb on the entry frame, clear of the swinging door.
    p.model(('digits',n,t),number,b.entry+1.008*plan.lean,-.224,1.983,k=10,hard=False)

def shop_sign(b,plan):
    from neighbourhoods import QUARTERS
    p=b.front;v=plan.bias
    s=b.s;w=b.width
    bg,fg=FINISHES[(v+plan.key)%len(FINISHES)]
    frame=srgb(bg)
    bright=srgb(fg)
    i=plan.person
    k=plan.key;label=plan.title
    span=w*.5-.367
    primary=plan.floors>2 and not i
    roof=plan.plan in ('fresh','design','toy','book','post','pharma','record','pearl')
    light=plan.plan in ('grill','soup','noodle','coffee','tea','record')
    width=min(8.21,span*1.094) if primary else min(6.,span*.794)
    approach=min(3.27,plan.reach-1.172) if primary else 1.864+.237*(v%3)
    if b.terrace==1:approach=1.807
    y=-approach
    a=Shape()
    wood=s.rail==87
    if roof:
        # Glass roof, one panel per structural frame with steel tie rods.
        a.strut(111,GLAZE,(0.,-.142,2.962),(0.,y,2.838),span*2.,.069)
        a.block(s.rail,s.trim,0.,y,2.819,span*2+.226,.224,.164)
        count=round(span*.653)
        for x in np.linspace(-span,span,count+1):
            a.strut(91,s.trim,(x,-.102,2.947),(x,y,2.813),.096,.129)
            if abs(x-b.entry)>1.71:
                a.strut(-91,s.trim,(x,-.236,2.277),(x,y+.066,2.778),.074,.079)
    else:
        # Satin edging and eyelets. The principal sign is carried by the
        # end posts, so the graphics remain legible below an upper balcony.
        count=2*round(span*1.82)
        unit=2*span/count
        for j in range(count):
            u=-span+unit*(j+.5)
            fill=frame if j%3!=0 else bright if light or v%3==2 else tone(frame,1.23)
            a.strut(96,fill,(u,-.168,2.951),(u,y,2.633),unit+.009,.047)
            a.block(-96,fill,u,y,2.573,unit+.009,.049,.15)
        for x in (-span,span,-span*.524,span*.524):
            a.strut(91,s.trim,(x,-.09,2.112),(x,y+.013,2.589),.07,.071)
            a.strut(91,s.trim,(x,-.136,2.928),(x,y+.023,2.598),.087,.076)
        a.block(91,s.trim,0,y+.054,2.619,span*2+.134,.092,.073)
    if approach>=2.18 or wood:
        for side in (-1,1):
            x=side*(span-.082)
            a.block(s.rail,s.trim,x,y+.161,1.279,.174,.192,2.905)
            a.block(81,BACKSTONE,x,y+.161,.032,.364,.364,.826)
            if light:
                for z in (1.819,1.922):a.block(-90,BRASS,x,y+.161,z,.212,.221,.043)
    # Hanging sign and canopy are separate. Do not stretch the glyph atlas.
    high=2.821 if not primary else 2.941
    hh=width/8.11
    a.block(91,frame,b.entry,y-.134,high,width+.326,.289,hh+.13)
    for sign in (-1,1):
        a.block(-90,BRASS,b.entry+sign*(width*.5+.117),y-.229,high,.053,.129,hh+.19)
        a.block(-91,tone(bright,.65),b.entry,y-.227,high+sign*(hh*.5+.049),width+.27,.134,.035)
    a.block(-123,LAMP,b.entry,y-.164,high-hh*.5-.082,width-.061,.186,.047)
    a.block(91,frame,0,-.322,2.897,w,.495,.553)
    p.put(a)
    p.sign(plan.sign,label,DIST[k].street,b.entry,y-.312,high,width,hh,0.,fg=fg,bg=bg,motif=v%8)
    if (v%3==0 or primary) and plan.reach>approach+2.71:
        # Projecting, two-sided sign seen from either direction of travel.
        side=-plan.lean
        q=p.shift((span-.103)*side,y+.167)
        a=Shape()
        a.block(91,s.trim,0,-.977,3.097,.105,2.661,.114)
        a.strut(91,s.trim,(0,.01,2.366),(0,-.733,3.044),.106,.085)
        a.block(91,frame,0,-1.227,2.827,.172,2.218,.332)
        q.put(a)
        for side in (-1,1):
            q.sign(plan.sign,label,DIST[k].street,.065*side,-1.227,2.827,2.084,.25,side*pi*.5,
                   fg=fg,bg=bg,motif=v%8)
    if light:
        a=Shape()
        for side in (-1,1):
            x=side*min(span-.863,width*.5+1.111)
            a.pole(91,BLACK,(x,y+.211,2.267),(x,y+.211,2.714),.011,n=5)
            a.globe(-123,tone(LAMP,.784),(x,y+.211,2.209),.143,n=11,high=1.446)
            a.drum(-91,BRONZE,x,y+.211,2.412,.064,.067,8)
        p.put(a)

