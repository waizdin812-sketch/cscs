"""Refit the large legacy blocks without replacing doors or glazing.

The twin old facades beside a party wall are less than a metre apart.
Leave these and the passage between taller wings alone. Side and front
modules share the same five jambs but can be mirrored in the base file.
"""
from collections import defaultdict
from functools import lru_cache
from math import pi,atan2
import numpy as np
from scipy.spatial import cKDTree
from citywork import *
from region import crc

# Facing stone, deep spandrels and bright trim. Concrete, cream limestone,
# buff brick, blue rain screen, oxidised copper, terracotta and pale render.
SYSTEMS=(
    (51,(.682,.658,.583),(.177,.224,.233),(.751,.597,.364)),
    (0,(.582,.552,.457),(.103,.165,.197),(.521,.347,.142)),
    (1,(.633,.448,.322),(.247,.171,.117),(.733,.699,.585)),
    (59,(.122,.197,.214),(.042,.084,.118),(.628,.659,.634)),
    (59,(.085,.255,.233),(.045,.115,.122),(.617,.528,.378)),
    (1,(.472,.209,.098),(.135,.086,.057),(.655,.604,.499)),
    (51,(.806,.791,.683),(.259,.357,.389),(.278,.207,.126)),
    (51,(.721,.719,.639),(.018,.199,.199),(.224,.467,.437)), # medical
    (0,(.452,.463,.433),(.027,.064,.173),(.75,.526,.157)),   # prefecture
)

def survey(solids,pages):
    rows=[]
    for kind,x,y,records in pages:
        if kind!=10:continue
        ids,slots=records[:,:2].view('<i4').T
        for j in np.flatnonzero((ids>=0)&((slots==1)|(slots==3))):
            i=ids[j]
            if i>=len(solids):continue
            v=solids[i][0]
            if len(v) not in (456,480):continue
            if not np.allclose(np.ptp(v[:,:2],axis=0),(14.,3.8),atol=.003):continue
            row=records[j]
            # opening locations come from the old modules (five bays of 2.8m)
            glass=v[48:72,1].max()<.46
            rows.append((row,len(v)==456,bool(glass)))
    if not rows:return {}
    centres=np.stack([r[[9,17,13]] for r,*_ in rows]).astype(float)
    tree=cKDTree(centres)
    result={}
    close=tree.query(centres,k=2)[0][:,1]
    above=tree.query(centres+[0.,0.,3.8])[0]
    below=tree.query(centres-[0.,0.,3.8])[0]
    for j,(r,entry,glass) in enumerate(rows):
        if close[j]<2.47:continue
        x,y,z=centres[j]
        normal=-r[[8,16]]
        side=r[[6,14]]
        assert np.dot(side,side)>.99 and np.dot(normal,normal)>.99
        # Choose the same palette on every storey and return of each tower.
        u,v=centres[j,:2]-normal*7.
        tag=crc(np.rint([u*2,v*2]).astype('<i4'))
        pattern=tag%7
        if np.hypot(u-1880,v-551)<44.:pattern=7
        elif np.hypot(u-2050,v-235)<31.:pattern=8
        level=round(z/3.8)
        crown=above[j]>.15
        lower=below[j]>.15
        # Projecting pieces only on exposed upper floors and solid jambs.
        face=crc(np.rint([x,y]).astype('<i4'))
        style=(face+tag//37+level//3)%4
        season=(face+level*5)%7
        tr=r[6:].tobytes()
        result[tr]=(pattern,entry,glass,bool(crown),bool(lower),style,season)
    return result

@lru_cache(maxsize=None)
def pier(pattern,entry,glass,crown,lower):
    m,tone,ink,trim=SYSTEMS[pattern]
    g=Mesh()
    width=.355 if glass else .688
    outer=.493 if glass or entry else .409
    head=3.17 if glass else 2.98
    for a in (-1,1):
        # A fluted pair of corner pilasters with recessed joints.
        x=a*(6.967-width*.5)
        cap(g,m,tone,x,-outer+.036,.035,width,.259,3.737)
        if pattern in (0,1,5,6,8):
            cap(g,59,trim,x-a*width*.253,-outer-.102,0,.063,.052,3.8)
        if not glass:
            for dx in (4.2,1.4):
                if entry and dx==1.4:continue
                cap(g,m,tone,a*dx,-.316,.06,.524,.179,3.664)
        elif pattern in (1,3,7,8):
            cap(g,59,ink,a*4.2,-.465,.012,.329,.225,3.779)
        if lower:
            left=1.42 if entry else .014
            h=.165 if glass else .69
            cap(g,0,STONE,a*(left+6.986)*.5,-.294,0.,6.986-left,.328,h)
            cap(g,20,trim,a*(left+6.986)*.5,-.329,h-.048,6.986-left,.324,.059)
    # The entrance canopy belongs to the door asset and is deliberately left clear.
    if entry:
        for a in (-1,1):
            cap(g,m,tone,a*4.332,-.316,head+.102,4.898,.247,3.681-head)
    else:
        height=3.678-head
        cap(g,m if pattern in (2,5,6) else 59,ink,0,-.318,head+.054,13.858,.226,height)
    if pattern in (1,2,4,6,7) or crown:
        cap(g,0 if pattern in (1,2,6) else 59,tone,0,-.369,3.608,13.934,.562,.163)
        cap(g,20,ink,0,-.487,3.578,13.902,.409,.041)
    if crown:
        cap(g,0,STONE,0,-.238,3.779,14.036,.465,.355)
        cap(g,20,ink,0,-.209,4.134,14.096,.662,.074)
        if pattern in (1,5,8):
            for x in np.linspace(-6.74,6.74,14):cap(g,m,tone,x,-.602,3.366,.236,.288,.31)
    return list(g.arrays())

@lru_cache(maxsize=None)
def facade(pattern,style,glass):
    m,tone,ink,trim=SYSTEMS[pattern]
    g=Mesh()
    head=3.17 if glass else 2.98
    low=.144 if glass else .749
    if style==0:
        # Folded aluminium eyebrows and a tapered side cheek.
        for a in (-1,1):
            cap(g,20,ink,a*3.578,-.716,head+.007,6.585,1.147,.079)
            for j in (1.46,4.19,6.63):
                g.beam(20,trim,(a*j,-1.166,head+.067),(a*j,-.386,head+.462),.049,.062,(1,0,0))
    if style==1:
        for a in (-1,1):
            for d in (1.406,4.207):
                cap(g,59,tone,a*d,-.663,low+.044,.132,.955,head-low+.091)
                cap(g,20,trim,a*d,-1.147,low,.141,.051,head-low+.143)
    if style==2 or not glass:
        for x in range(-2,3):
            cap(g,0,tone,2.8*x,-.318,low-.08,2.632 if glass else 1.986,.479,.121)
    if style==3:
        for x in (-2.8,2.8):
            for j in range(4):
                cap(g,59,trim,x,-.275,head-.287*j-.171,2.39 if glass else 1.724,.118,.095)
    return list(g.arrays())

@lru_cache(maxsize=None)
def detail(glass,season):
    g=Mesh()
    low=.177 if glass else .812
    h=3.102 if glass else 2.89
    if season in (0,1,2):
        a=1 if season else -1
        if season!=2:
            fan(g,a*5.667,-.68,h-.516)
            cap(g,9,ZINC,a*6.581,-.61,0.,.081,.133,3.8)
            for z in (.336,2.351):
                box(g,9,IRON,a*6.581,-.621,z,.15,.183,.068)
            tube(g,9,ASH,(a*6.014,-.648,h-.82),(a*6.587,-.602,h-1.018),.042,6)
        else:
            for x in (-2.8,2.8):
                box(g,9,IRON,x,-.45,3.45,1.262,.036,.351)
                for i in range(5):box(g,20,ZINC,x,-.491,3.291+i*.072,1.148,.104,.033)
    # Part-lowered blinds and their side cords lie just behind the pane.
    for j in range(-2,3):
        n=(season*7+j*3)%9
        if n<5:continue
        shade=(LINEN,CREAM,ASH,ZINC)[(season+j)%4]
        length=min(h-low-.193,.473*(n-4))
        w=2.368 if glass else 1.701
        box(g,41,shade,j*2.8,.131,h-length*.5,w,.022,length)
        box(g,20,IRON,j*2.8,.145,h-length,w+.018,.054,.047)
    return list(g.arrays())

def add_to(plan,catalog):
    # A transform can be shared between the three fabric datasets. Encode
    # their membership once so no duplicate meshes are streamed in game.
    common=defaultdict(int)
    for mask,records in catalog.items():
        for tr,recipe in records.items():
            common[tr,recipe]|=mask
        plan.stats['frontages.'+str(mask)]=len(records)
    for (placement,recipe),mask in common.items():
        pattern,door,glass,crown,ground,style,season=recipe
        tr=np.frombuffer(placement,dtype='<f4')
        membership=mask if mask!=7 else 0
        for material,v,f in pier(*recipe[:5]):
            plan.add(v,f,material,tr,11,False,detail=membership)
        if door or ground:continue
        for material,v,f in facade(pattern,style,glass):
            plan.add(v,f,material,tr,1,False,detail=membership)
        for material,v,f in detail(glass,season):
            plan.add(v,f,material,tr,3,False,detail=membership)
    plan.stats['envelope_variations']=pier.cache_info().currsize+facade.cache_info().currsize
