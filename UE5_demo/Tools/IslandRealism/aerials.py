"""Roof appliances. Model the support, clamp, aerial elements and cable
separately, keeping small brackets out of distant streaming pages."""
from math import sin,cos,pi,atan2
from functools import lru_cache
from collections import defaultdict
from region import crc,Local
from citywork import *

@lru_cache(maxsize=None)
def antenna(variant):
    g,b=Mesh(),Mesh()
    h=(1.925,2.617,1.659,2.733,3.167)[variant]
    tube(g,68,IRON,(0,0,-.356),(0,0,h+.084),.043,7,.021)
    tube(g,68,BLACK,(0,0,-.107),(0,0,.156),.129,7,.074)
    for z in (.192,h-.222,h-.086):
        tube(b,68,ALLOY,(0,0,z),(0,0,z+.044),.054,7)
    if variant<3:
        # Aluminium Yagi. Small director elements at the front and two
        # angled reflector rails at the back, clamped to a shared backbone.
        size=(1.,1.232,.711)[variant]
        x0=-.494*size
        box(g,68,ALLOY,.431*size,0,h,1.873*size,.035,.035)
        for j in (-1,1):
            y=.59*size
            a=(x0+j*.01,.0,h)
            end=(x0-.186,0.,h+j*.395)
            tube(g,68,BRUSH,a,end,.018,5)
            for t in (.4,.92):
                x=x0-.186*t;z=h+j*.395*t
                box(g,68,ALLOY,x,0,z,.022,y*2,.021)
        count=(7,9,5)[variant]
        for i,x in enumerate(np.linspace(-.258*size,1.318*size,count)):
            span=(.823-.315*i/count)*size
            box(g,68,ALLOY,x,0,h+.026,.022,span,.016)
            box(b,69,BLACK,x,0,h+.021,.039,.062,.047)
        box(b,69,BLACK,-.238*size,0,h-.046,.119,.106,.107)
        if variant==1:
            # VHF cross boom
            box(g,68,ALLOY,0.,0.,h-.852,.045,1.08,.036)
            for x,y,z,w in ((0.,.49,h-.852,1.99),(0.,.077,h-.852,1.55),(0.,-.492,h-.852,1.15)):
                box(g,68,BRUSH,x,y,z,w,.024,.021)
    elif variant==3:
        # A shallow wire-backed satellite dish, facing slightly up.
        centre=np.array([.115,0,h-.324])
        axis=np.array([.866,0,.5])
        def rim(r,a):
            return centre+axis*(r*r*.414)+r*np.array([-sin(a)*.5,cos(a),.866*sin(a)])
        for a in np.arange(16)*pi/8:
            for r1,r2 in ((0.,.229),(.229,.514)):
                q=[rim(r1,a),rim(r2,a),rim(r2,a+pi/8)]
                if r1:q.append(rim(r1,a+pi/8))
                g.face(68,MILK,q,normal=axis)
                g.face(68,BRUSH,q[::-1],normal=-axis)
            tube(b,68,IRON,rim(.514,a),rim(.514,a+pi/8),.015,5)
        centre+=axis*.59
        tube(g,68,BRUSH,(0.,0,h-.821),centre,.029,6)
        tube(g,68,BLACK,centre,centre+axis*.131,.069,8)
        tube(g,68,ALLOY,(0.,0,h-.324),(.135,0,h-.324),.087,6)
    else:
        # Sector antennas and an outdoor radio box at serviced buildings.
        for j in range(3):
            x=.323*cos(j*2*pi/3);y=.323*sin(j*2*pi/3)
            for h1 in (h-.973,h-.165):tube(g,68,IRON,(0,0,h1),(x,y,h1),.036,6)
            box(g,69,MILK,x,y,h-.572,.158,.176,1.114)
            tube(b,68,BLACK,(x,y,h-1.062),(.019,.013,h-1.355),.016,5)
        box(g,69,BRUSH,.146,0,.74,.27,.419,.631)
    cable=[(-.247,0,h-.065),(-.327,.055,h-.347),(-.075,.057,h-.74),
           (-.05,.0,.28),(-.195,.034,.218),(-.254,.046,-.209)]
    if variant>2:cable=cable[3:]
    for a,bp in zip(cable,cable[1:]):tube(b,68,BLACK,a,bp,.011,5)
    return g,b

def equipment(s,variant,mask):
    g,b=antenna(variant)
    s.put(g,1,False,detail=mask)
    s.put(b,3,False,detail=mask)
    s.scene.stats['rooftop_aerials.'+str(mask)]+=1

def bearing(s):
    # Aim at a common repeater in each part of the island.
    x,y=s.origin[:2]
    u,v=(510.,1310.)if x<1270 else (2189.,948.)
    return atan2(v-y,u-x)

def cottage(p,recipe,design,tr,sections,mask):
    style,hand,trade,layout=recipe
    x,y,z=tr[3],tr[11],tr[7]
    seed=crc(np.rint([x*3,y*3]).astype('<i4'))
    if seed%8 >= {'home':5,'shop':5,'farm':1,'market':2}[style]:return
    u=hand*(1.456+((seed//23)%7)*.216)
    v=(1 if (seed//13)%2 else -1)*2.242
    # Intersect the actual pitched roof faces. Keep a short embedded collar
    # below even the steepest of the eight residential roof profiles.
    top=-1.
    for kind,mat,vertices,indices in sections:
        if kind!=10:continue
        pts=vertices[:,:3][indices.ravel()].reshape(-1,3,3)
        a,b,c=pts.transpose(1,0,2)
        r=b-a;t=c-a
        det=r[:,0]*t[:,2]-t[:,0]*r[:,2]
        safe=np.where(abs(det)>.00001,det,1.)
        m=((u-a[:,0])*t[:,2]-(v-a[:,2])*t[:,0])/safe
        n=(r[:,0]*(v-a[:,2])-r[:,2]*(u-a[:,0]))/safe
        hit=(abs(det)>.00001)&(m>=0)&(n>=0)&(m+n<=1)
        if hit.any():top=max(top,float((a[:,1]+r[:,1]*m+t[:,1]*n)[hit].max()))
    if top<3.09:return
    a=Local(p,(x,y,z),atan2(tr[8],tr[0])).sub(u,v,top+.023)
    equipment(Local(p,a.origin,bearing(a)+.085*((seed%5)-2)),(seed//7)%4,mask)

def tower(p,catalog):
    # Select one roof position per contiguous 14 m block, regardless of how
    # many balconies, exposures or floors make up the outside faces.
    layers=defaultdict(int)
    for mask,records in catalog.items():
        used=set()
        for place,recipe in records.items():
            pattern,door,glass,crown,ground,style,season=recipe
            if not crown or door or ground:continue
            tr=np.frombuffer(place,'<f4')
            centre=tr[[3,11]]+tr[[2,10]]*7.
            idx=tuple(np.rint(centre*2.).astype(int))
            key=crc(np.array(idx,'<i4'))
            if key%5>=2 or idx in used:continue
            used.add(idx)
            layers[place,key]|=mask
    for (place,key),mask in layers.items():
        tr=np.frombuffer(place,'<f4')
        s=Local(p,tr[[3,11,7]],atan2(tr[8],tr[0]))
        # Flat roof service margin immediately inside the parapet.
        a=s.sub((-4.76 if key%13<6 else 4.127),1.241,3.784)
        equipment(Local(p,a.origin,bearing(a)),4 if key%7<3 else 3,0 if mask==7 else mask)
