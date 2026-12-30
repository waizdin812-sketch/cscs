"""Ironwork and painted timber in the hillside trading quarters.

The solid structural walls and all rooms remain. Sills, bistro rails and
window awnings are facade details above the top of the door swings.
"""
from highstreet import *
from math import pi,cos,sin,atan2,hypot
from functools import lru_cache
import publicworks,shopwares

@lru_cache(maxsize=6)
def juliet(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(PITCH,BRONZE,VINE,MARINE,INK,WOOD)[k]
    # Cut timber console or rusticated masonry, top cap and drip edge.
    if k%3==0:
        for i in range(12):
            box(g,4,tint(OAK,.748+.12*cos(i*2.227)),.0,-.271-i*.098,.0,2.73,.091,.129)
    else:
        box(g,0,SHELL,.0,-.674,-.037,2.867,1.492,.187)
        box(b,0,PAPER,.0,-.751,.062,2.915,1.399,.064)
    for i in (-1,1):
        x=i*1.309
        box(g,68,c,x,-.861,.523,.057,.869,.042)
        box(g,68,c,x,-.839,1.122,.098,1.169,.066)
        box(g,68,c,x,-1.369,.584,.099,.107,1.231)
        tube(b,68,BRONZE,(x,-1.369,1.182),(x,-1.369,1.314),.091,7,.023)
        for j in range(7):
            box(d,68,c,x,-.564-j*.124,.602,.039,.039,1.063)
        # Bent strap brace and bolts around a short tie back to the wall.
        xx=x*.772
        g.beam(68,c,(xx,-.16,-.547),(xx,-1.246,-.069),.117,.112,(1.,.0,.0))
        box(b,68,c,xx,-.367,-.289,.174,.217,.649)
        for z in (-.511,-.179):
            tube(d,68,TIN,(xx,-.508,z),(xx,-.453,z),.033,6)
    for z in (.157,.971,1.136):
        box(g,68,c,.0,-1.368,z,2.667,.065,.078)
    for j in range(15):
        x=(j-7)*.164
        if k%2:
            for a in (-1,1):
                d.beam(68,c,(x,-1.369,.174),(x+a*.063,-1.369,.548),.029,.034)
                d.beam(68,c,(x+a*.063,-1.369,.548),(x,-1.369,.967),.029,.034)
        else:
            box(b,68,c,x,-1.369,.591,.037,.035,.94)
            box(d,68,BRONZE,x,-1.373,.274,.061,.061,.103)
        if j%3==1:
            for h in range(8):
                def curl(a):
                    return (x+.076*cos(a*pi/4.),-1.411,1.053+.076*sin(a*pi/4.))
                d.beam(68,BRONZE,curl(h),curl(h+1),.031,.023)
    if k in (1,2,5):
        box(b,6,WOOD,-.114,-1.477,.672,1.867,.321,.261)
        box(d,36,PITCH,-.114,-1.477,.804,1.798,.297,.029)
        for i in (-1,1):
            box(b,68,INK,-.114+i*.581,-1.647,.653,.043,.032,.319)
        box(b,68,c,-.114,-1.654,.772,1.897,.028,.034)
    return g,b,d

@lru_cache(maxsize=24)
def shadeleaf(k,hand,fold):
    g,d=Mesh(),Mesh()
    c=(VINE,WOOD,IVORY,MARINE)[k]
    turn=(.379 if fold else .069)*hand
    # Hinge at the jamb, leaf opening back out over the pier. The two
    # blades have individual spacing; closed leaves are used singly.
    xp=np.array([cos(turn),sin(turn),0.]);yp=np.array([-sin(turn),cos(turn),.0])
    if fold:xp,yp=-xp,-yp
    def board(x,y,z,w,t,h,u):
        centre=xp*x+yp*y+[.0,.0,z]
        box(d if h<.15 else g,6,u,*centre,w,t,h,axes=(xp,yp,(0.,0.,1.)))
    for j in range(17):board(-.258*hand,-.009,-.863+j*.107,.457,.084,.093,tint(c,.87+.099*cos(j*4.017)))
    for x in (-.483,-.041):board(x*hand,.0,.0,.073,.118,2.014,c)
    for z in (-.934,-.043,.958):board(-.259*hand,.0,z,.544,.121,.107,c)
    for z in (-.714,.746):
        box(g,68,INK,.0,.036,z,.054,.128,.17)
        board(-.176*hand,-.083,z,.316,.024,.061,INK)
    return g,d

def windows(s,k,levels=2):
    # The flanking window bays on the original 14 m facade are 2.704 m
    # apart. Leave the outer bay on each side clear for the downpipes.
    row=[(-2.673,2.673),(.0,),(),(-2.673,),(.0,),(2.673,)]
    balconied=row[k%6]
    for i in range(levels):
        for j in (-1,0,1):
            x=2.673*j
            if x in balconied and (i==0 or k%4==2):
                q=s.sub(x,.0,4.321+3.8*i)
                m=(k+i+j)%6
                g,b,d=juliet(m)
                q.put(g,11);q.put(b,1);q.put(d,3)
                if m in (1,2,5):
                    for a in range(5):
                        q.sub(-.831+a*.351,-1.487,.831,k+a*2.01).put(publicworks.petal((k+a//4)%5),3)
                continue
            if (k*3+j+i)%3==0 or (k+j+i*3)%5==1:continue
            for h in (-1,1):
                hinge=s.sub(x+.963*h,-.448,5.681+3.8*i)
                g,d=shadeleaf((k+i)%4,-h,(k*5+j+h*2+i)%11==2)
                hinge.put(g,1);hinge.put(d,3)

@lru_cache(maxsize=12)
def blade(k):
    # A cast bracket with ball finial, two brass hanging chains and a
    # scalloped border. The same marked name appears on both faces.
    b,d=Mesh(),Mesh()
    box(b,68,INK,.0,-.13,.232,.149,.27,1.284)
    tube(b,68,INK,(.0,-.148,.64),(.0,-2.074,.64),.044,8)
    tube(b,68,BRONZE,(.0,-2.071,.64),(.0,-2.196,.64),.089,9,.023)
    b.beam(68,INK,(.0,-.238,.196),(.0,-.839,.637),.066,.061,(1.,.0,.0))
    for i in (-1,1):
        y=-1.244+i*.479
        for j in range(3):
            z=.6-j*.109
            x=.029*(-1 if j%2 else 1)
            d.beam(68,BRONZE,(-x,y,z),(x,y,z-.119),.021,.023)
        tube(b,68,INK,(.0,y,.342),(.0,y,.22),.034,7)
    c=SHADES[k][1]
    for j in (-1,1):
        box(b,68,c,.0,-1.244,.246*j,.139,1.689,.082)
        for l in range(2):
            tube(d,68,BRONZE,(.0,-1.244+(.771-l*1.541),.276*j),
                  (.0,-1.244+(.771-l*1.541),.371*j),.051,8,.016)
    return b,d

def shopboard(s,hue,title,style,second,depth,key,blade_sign=0,w=5.736):
    # Reuse one sign cell for all the visible copies at this address.
    c=SHADES[hue][0]
    height=w*.139 if second else w*.119
    face=('frame','transit','plain','ribbon')[key%4]
    y=-depth-(.488 if style in (4,5) else .389)
    z=3.389+(.18 if style==4 else .0)
    b,d=Mesh(),Mesh()
    for sign in (-1,1):
        x=w*.349*sign
        b.beam(68,INK,(x,-.381,z+.237),(x,y,z+.012),.083,.093,(1.,.0,.0))
        b.beam(68,INK,(x,-.32,z-.166),(x,y,z+.213),.061,.071,(1.,.0,.0))
        if key%2:
            tube(d,68,BRONZE,(x,y+.069,z+.32),(x,y-.443,z+.591),.031,7)
            tube(d,68,INK,(x,y-.444,z+.599),(x,y-.383,z+.481),.066,9,.149)
            tube(d,67,BULB,(x,y-.382,z+.481),(x,y-.377,z+.451),.119,8)
    for x in (-w*.5+.06,w*.5-.06):
        box(b,68,BRONZE,x,y-.014,z,.101,.124,height+.138)
    s.put(b,1);s.put(d,3)
    named(s.sub(.0,y,z),title,w,height,c,second=second,style=face,material=68,kind=11)
    if blade_sign:
        q=s.sub(blade_sign*5.892,.0,4.614)
        b,d=blade(hue)
        q.put(b,1);q.put(d,3)
        named(q.sub(.0,-1.244,-.01,pi*.5),title,1.613,.385,c,second=second,style=face,material=68,back=True)

