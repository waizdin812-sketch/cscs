"""Soften the raised edges of rural gravel turnouts.

Use the actual surveyed parking transform, including both slope terms.
The approach and tyre contact planes still belong to the original road.
The added verge is visible only with that road's layout and checksum.
"""
from functools import lru_cache
import math
import numpy as np
from region import Mesh,inventory

EARTH=(.293,.239,.158)
SHALE=(.269,.257,.231)
GRIT=(.427,.388,.289)
LEAF=(.174,.211,.068)
LITTER=(.332,.296,.121)

def colour(base,scale):
    return tuple(v*scale for v in base)

def roadbed(x,step):
    if x<1.68:
        if x<=.208:return .033+.049*(x+.064)/.272+step*min(1.,max(.0,x/1.75))
        if x<.789:return .082+.02*(x-.208)/.581+step*x/1.75
        return .102+.003*(x-.789)/.891+step*x/1.75
    if x<=4.71:return .105+.014*(x-1.68)/3.03+step
    if x<=6.31:return .119-.023*(x-4.71)/1.6+step
    return .096-.147*(x-6.31)/.382+step

def cobble(g,x,y,z,size,rng):
    t=rng.uniform(.0,6.283)
    length=rng.uniform(1.121,1.731)
    w=rng.uniform(.637,1.072)
    center=(x+.253*size,y-.129*size,z+size*rng.uniform(.49,.94))
    c=colour((SHALE,EARTH,GRIT)[rng.integers(3)],rng.uniform(.625,1.07))
    def pt(i):
        a=i*1.25663706144
        u=length*math.cos(a)*size
        v=w*math.sin(a)*size
        return (x+u*math.cos(t)+v*math.sin(t),y+u*math.sin(t)-v*math.cos(t),z-size*.527)
    for i in range(5):g.face(36,c,[pt(i),center,pt(i+1)],normal=(0,0,1))

@lru_cache(maxsize=16)
def gravel(step,style):
    g=Mesh()
    rng=np.random.default_rng(2171+round(step*1000)+style*421)
    points=[.126,.208,.525,.789,1.124,1.499,1.68,1.797,2.16,2.63,3.06,3.49,
            3.781,4.22,4.71,5.172,5.626,6.02,6.31,6.578,6.692]
    for sign in (-1,1):
        last=None
        for i,x in enumerate(points):
            z=roadbed(x,step)
            size=min(1.,.1+(x-.126)*.781)
            c=colour(EARTH,rng.uniform(.866,1.117))
            # A soft, uneven shoulder slopes back into the bank instead
            # of exposing a straight vertical face above the native soil.
            a=1.312+rng.uniform(-.159,.184)
            b=1.746+rng.uniform(.008,.072)*size
            d=b+rng.uniform(.091,.359)*size
            e=d+rng.uniform(.142,.487)*size
            z1=z+rng.uniform(.011,.057)*size
            z2=z1-rng.uniform(.03,.156)*size
            line=[(x,a*sign,z+.006),(x,b*sign,z1),(x,d*sign,z2),
                  (x+size*rng.uniform(-.151,.15),e*sign,z-.186-size*.363)]
            if last:
                for k in range(3):
                    g.face(36,c,[last[k],line[k],line[k+1],last[k+1]],normal=(.0,0.,1.))
            last=line
            if i<4 or i>18:continue
            if rng.random()>.36:
                cobble(g,x,b*sign,z1-.024,rng.uniform(.063,.117),rng)
            if rng.random()<.36:
                for q in range(rng.integers(4,9)):
                    u=x+rng.uniform(-.16,.16)
                    v=sign*(b+rng.uniform(-.046,.124))
                    w=rng.uniform(.014,.044)
                    du=rng.uniform(-.118,.118)
                    dv=rng.uniform(-.083,.174)*sign
                    h=rng.uniform(.101,.292)
                    g.face(36,colour(LEAF if q%3 else LITTER,rng.uniform(.517,1.31)),
                           [(u-w,v,z2-.066),(u+w,v+.043,z2-.066),(u+du,v+dv,z1+h)],normal=(0.,0.,1.))
        for i in range(26):
            x=rng.uniform(1.16,6.243);y=rng.uniform(.74,1.714)*sign
            cobble(g,x,y,roadbed(x,step)-.003,rng.uniform(.013,.049),rng)
        # A second, narrower tyre track winds slightly along the grit.
        last=None
        for x in points[2:-2]:
            y=(.814+.053*math.sin(x*2.+style)+rng.uniform(-.027,.027))*sign
            z=roadbed(x,step)+.005
            w=rng.uniform(.042,.129)
            line=[(x,y-w,z),(x,y+w,z)]
            if last and rng.random()>.211:
                g.face(36,colour(EARTH,rng.uniform(.749,1.129)),[last[0],line[0],line[1],last[1]],normal=(0.,0.,1.))
            last=line
    # Soil sloughing down the back of the bay hides the return at the end.
    last=None
    for t in range(15):
        y=(t-7)*.248
        line=[(6.253+rng.uniform(-.091,.047),y,.116+step),
              (6.542+rng.uniform(-.051,.108),y,.069+step),
              (6.897+rng.uniform(.043,.376),y,-.487+step)]
        if last:
            for j in range(2):g.face(36,EARTH,[last[j],line[j],line[j+1],last[j+1]],normal=(0,0,1))
        last=line
    return tuple(g.arrays())

def collect(p,layout,mask,bays):
    data=inventory.unpack(p.data/layout/'Fabric.rdg')
    version,base,offset,n,c,r,t=data.ints(7)
    assert version in (8132,8133)
    steps={}
    for j in range(n):
        vertices,indices=data.model()
        if len(vertices) not in (108,110) or indices.size!=186:continue
        a=vertices[:,[0,2,1]]
        if np.max(abs(a.min(0)-(-.064,-1.743,-.174)))>.0001:continue
        if np.max(abs(a.max(0)[:2]-(6.692,1.743)))>.0001:continue
        steps[base+j]=round(float(a[:,2].max())-.119,3)
    data.array(c,4,'<i4');data.array(r,3,'<i4')
    removed={(page,j)for page,j,*rest in p.revisions[mask]}
    for i in range(t):
        kind,x,y,rows=data.page()
        if kind!=10:continue
        for j in np.flatnonzero(rows[:,1].view('<i4')==36):
            if (i+offset,j) in removed:continue
            row=rows[j]
            key=int(row[:2].view('<i4')[0])
            if key<base:continue
            assert key in steps,(layout,i,j,key)
            packed=row[6:22].tobytes()
            ident=steps[key],packed
            bays[ident]=bays.get(ident,0)|mask
            p.stats['gravel_'+layout]+=1

def restore(p):
    bays={}
    for layout,mask in (('Union',1),('Survey',2),('Classic',4)):
        collect(p,layout,mask,bays)
    models={}
    for (step,packed),mask in bays.items():
        tr=np.frombuffer(packed,'<f4')
        key=round(tr[3]*7.13+tr[11]*11.17+tr[7]*5.71)
        model=step,key%4
        if model not in models:
            models[model]=[(m,p.intern(v,f))for m,v,f in gravel(*model)]
        shade=.874+.027*(key%9)
        for m,idx in models[model]:
            p.record(idx,m,tr,1,False,(shade,shade,shade),mask)
    assert len(bays)>1000
    p.stats['gravel_banks']=len(bays)
    p.stats['gravel_types']=len(models)

