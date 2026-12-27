"""Service enclosures on the supported part of a flat roof.
Retain roof access, glass, special towers, historic spires and navigation markers.
"""
from dataclasses import replace
from collections import defaultdict,Counter
from fittings import *
from ergonomics import tube,Alloy,Graphite,Powder,Black,cord
from clearances import FloorGrid,owner_records

def heatpump(r,wide):
    g,b=r.fixed,r.close
    length=1.981 if wide else 1.153
    for sign in (-1,1):
        g.box(0,stone,(0,.448*sign,.11),(length+.218,.181,.226))
        for u in (-1,1):
            b.box(26,Ink,(u*(length/2-.129),.448*sign,.244),(.181,.181,.048))
        g.box(9,Alloy,((length/2-.139)*sign,0,.302),(.124,1.14,.091))
    g.box(20,Powder,(0,0,.934),(length,1.029,1.186))
    g.box(20,Graphite,(0,-.534,1.031),(length-.193,.048,.838))
    for j in range(9):
        b.box(9,Steel,(0,-.578,.673+j*.088),(length-.214,.094,.034),
              [(1,0,0),(0,.904,.428),(0,-.428,.904)],omit=(1,-1,2))
    for x in ([-.474,.474] if wide else [0]):
        lathe(g,20,Graphite,(x,0,1.513),[(.445,0),(.461,.067),(.433,.191),(.406,.198),(.393,.065),(0,.066)],14)
        lathe(b,9,Steel,(x,.0,1.581),[(.081,0),(.089,.069),(.063,.093),(0,.093)],10)
        for a in np.arange(7)*2*pi/7:
            part=r.at(x,0,a)
            part.close.beam(20,iron,(.067,.0,1.652),(.345,.137,1.617),.091,.031)
        for j in [-.285,-.143,.0,.143,.285]:
            span=np.sqrt(.43**2-j*j)
            b.box(9,Alloy,(x+j,0.,1.719),(.013,2*span,.017))
            b.box(9,Alloy,(x,j,1.733),(2*span,.013,.017))
    # Rigid return duct with a weathered boot at the penetration.
    g.box(20,Steel,(.164,.932,1.068),(.523,.872,.44))
    g.box(9,zinc,(.164,1.135,.655),(.523,.466,1.311))
    g.box(20,Graphite,(.164,1.135,.077),(.712,.643,.151))
    for y in (.61,.855):
        b.box(9,zinc,(.164,y,1.059),(.576,.057,.499))
    for sign in (-1,1):
        b.box(20,Alloy,(sign*(length*.5+.019),.0,.84),(.052,.981,.959))
        for j in (.541,.864,1.196):
            b.box(20,Graphite,(sign*(length*.5+.053),-.237,j),(.025,.299,.037))

def service(large):
    r=Room()
    if large:
        for s in (-1,1):heatpump(r.at(s*1.284,-.283),True)
        # A short, louvered windward screen aligned with the plant feet.
        g,b=r.fixed,r.close
        for x in [-2.624,-.904,.904,2.624]:
            g.box(20,iron,(x,1.531,.987),(.111,.11,1.974))
            g.box(0,stone,(x,1.531,.117),(.317,.433,.254))
        for j in range(9):
            b.box(20,Alloy,(0,1.442,.523+.164*j),(5.386,.133,.134),
                  [(1,0,0),(0,.82,-.572),(0,.572,.82)],omit=(-3,))
        g.box(9,Steel,(0.,1.512,1.997),(5.462,.235,.098))
    else:heatpump(r.at(0,-.419),False)
    return r

def laundry():
    # Insulated roof barrel on two cradles for the older low-rise homes.
    r=Room()
    g,b=r.fixed,r.close
    for x in (-.711,.711):
        g.box(0,stone,(x,0.,.088),(.249,1.377,.181))
        for sign in [-1,1]:
            g.beam(9,zinc,(x,sign*.558,.179),(x,sign*.192,.692),.09,.083,(1,0,0))
            g.box(9,zinc,(x,sign*.552,.195),(.168,.258,.065))
    tube(g,20,Powder,(-1.146,0.,1.106),(1.146,0.,1.106),.527,14)
    for x in (-1.136,-.711,.711,1.136):
        tube(g,9,Steel,(x-.042,0.,1.106),(x+.042,0.,1.106),.556,14)
    tube(g,9,zinc,(1.165,0.,.921),(1.422,0.,.921),.041)
    tube(g,9,zinc,(1.39,0.,.029),(1.39,0.,.933),.046)
    lathe(g,20,Graphite,(1.39,0.,0.),[(.16,0),(.137,.063),(.055,.121)],8)
    lathe(g,9,zinc,(-.307,0.,1.555),[(.136,0),(.136,.124),(.177,.127),(.177,.173),(0,.179)],10)
    return r

def add(pack,units,omitted):
    # Load support from the actual current floor layer. Mezzanines, non-flat
    # roofs and decorated buildings are excluded if the slab cannot be proven.
    top={f.door:f for f in units}
    roofs=[]
    for door,f in top.items():
        name=pack.names[door-1]
        if f.block not in ('tower','core') or f.level<3:continue
        if any(w in name for w in ('雷达','教堂','纪念','修院','遗址','无铭','塔台')):continue
        q=f.pose.copy()
        q[13]+=3.8
        roofs.append(replace(f,block='roof',pose=q,level=f.level+1))
    masks=owner_records(pack,roofs,omitted)
    counts=Counter()
    for j,roof in enumerate(roofs):
        f=top[roof.door]
        grid=FloorGrid(pack,roof,masks[j])
        sign=-1 if f.world((-1,0,0))[1]>f.world((0,0,0))[1] else 1
        if f.block=='tower':
            label,shape,w,d='central_plant',lambda:service(True),2.81,1.83
        elif f.programme=='flat' or f.programme=='store':
            label,shape,w,d='roof_tank',laundry,1.63,.801
        else:
            label,shape,w,d='roof_pump',lambda:service(False),1.016,1.187
        at=grid.choose(sign*(f.w-w-1.314),f.d-d-1.73,w,d,2.195)
        if at is None:continue
        if label not in pack.cache:
            item=shape()
            pack.register(label,item.fixed)
            pack.register((label,'near'),item.close)
        pose=roof.affine(*at)
        pack.put(label,label,pose,10,solid=True)
        pack.put((label,'near'),'plant_detail',pose,1)
        counts[label]+=1
    print('supported services',counts,flush=True)
