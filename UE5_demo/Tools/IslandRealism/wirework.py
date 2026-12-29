"""Perimeter details for the airfield, harbour, and the garrison."""
from functools import lru_cache
from math import atan2,ceil
from interchange import *
from region import transform

ZINC_GRAY=(.267,.32,.332)
OLIVE=(.124,.157,.102)
MOSS=(.21,.25,.184)
SIGNAL=(.679,.064,.022)

@lru_cache(maxsize=12)
def panel(defence,brace,harbour):
    """One four-metre run. Collision follows the rails, with a real open
    diamond weave close up. Drop the fine strands outside the near pages."""
    g,mid,wire=Mesh(),Mesh(),Mesh()
    c=OLIVE if defence else ZINC_GRAY
    h=2.743 if defence else (1.884 if harbour else 2.234)
    l=.149
    cap(g,0,STONE,0.,.0,-.651,4.,.294,l+.674)
    for x in (-2.,2.):
        cap(g,0,STONE,x,.0,-.491,.399,.404,.817)
        cap(g,68,c,x,.0,.176,.101,.108,h+.039)
        cap(mid,68,IRON,x,.0,h+.178,.127,.137,.061)
        for z in (.356,h-.032,1.04):
            box(mid,68,BRUSH,x,0.,z,.126,.131,.058)
    for z in (.278,1.036,h-.032):
        box(g,68,c,0.,0.,z,4.007,.058,.057)
    if brace:
        mid.beam(68,c,(-2.,.067,.44),(2.,.067,h-.329),.062,.061)
    if not harbour:
        for x in (-2.,2.):
            mid.beam(68,c,(x,0.,h+.172),(x,-.253,h+.507),.047,.054,(1.,0.,0.))
        for j in range(3):
            y=-.073-j*.082;z=h+.267+.114*j
            box(mid,68,ZINC_GRAY,0.,y,z,4.,.018,.019)
            if defence:
                for i in range(9):
                    x=-1.887+.453*i+.018*(j%2)
                    wire.beam(68,ZINC_GRAY,(x-.042,y-.037,z-.049),(x+.041,y+.042,z+.06),.012,.013)
    # Cut diagonal strips against the outer frame in local X/Z. Two faces
    # allow the links to remain visible from inside and outside the grounds.
    for direction in (-1,1):
        pitch=.158 if defence else .193
        for q in range(ceil((4.+h)/pitch)+1):
            intercept=-2.-h+q*pitch
            a=max(.273,-2.-intercept)
            b=min(h-.047,2.-intercept)
            if b-a<.021:continue
            t=direction*.012
            points=[(direction*(intercept+r+dx),t,r)for r,dx in ((a,-.007),(b,-.007),(b,.007),(a,.007))]
            for side in (-1,1):wire.face(68,c,points[::side],normal=(0,side,0))
    return g,mid,wire

def fence(s,x0,y0,x1,y1,defence=False,harbour=False):
    span=hypot(x1-x0,y1-y0)
    assert span>.3
    n=ceil(span/4.33)
    t=s.sub(x0,y0,0.,atan2(y1-y0,x1-x0))
    footprint(t,span*.5,0,span,.362,0,None,1)
    parts={}
    for j in range(n):
        u=t.sub(span*(j+.5)/n,0.)
        tr=transform(u.origin,u.angle,(span/n/4.,1.,1.))
        brace=j%6==0
        if brace not in parts:
            parts[brace]=[(kind,mat,v,f)for mesh,kind in zip(panel(defence,brace,harbour),(10,11,3))
                          for mat,v,f in mesh.arrays()]
        for kind,mat,v,f in parts[brace]:s.scene.add(v,f,mat,tr,kind,kind==10)
    s.scene.stats['perimeter_m']+=round(span)
    s.scene.stats['mesh_panels']+=n

def run(s,pts,defence=False,harbour=False):
    for a,b in zip(pts,pts[1:]):fence(s,*a,*b,defence,harbour)

def reader(s,right=True,up=True):
    # A striped lifting arm with its axis, pivot box, card reader and lamps.
    sign=1 if right else -1
    g,b=Mesh(),Mesh()
    cap(g,68,IRON,0.,.0,.0,.551,.483,.206)
    cap(g,69,AMBER,0.,.0,.203,.431,.374,.938)
    cap(g,69,PANEL,.0,-.256,.569,.301,.193,.393)
    cap(b,69,BLACK,.0,-.355,.766,.242,.022,.111)
    box(b,66,(.07,.824,.351) if up else SIGNAL,.0,-.367,.733,.181,.012,.036)
    tube(g,68,IRON,(.0,-.261,1.083),(.0,.276,1.083),.169,10)
    cap(b,68,BRUSH,0.,.0,1.143,.247,.267,.174)
    tube(b,66,AMBER,(0.,0.,1.312),(0.,0.,1.52),.073,9)
    a=1.328 if up else .012
    def point(d):return (sign*d*cos(a),.24,1.083+d*sin(a))
    g.beam(69,MILK,point(-.511),point(3.836),.094,.119)
    for j in range(5):
        b.beam(69,SIGNAL,point(.303+j*.726),point(.637+j*.726),.098,.124)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0.,0.,.65,.65,0,None,1)
    if not up:footprint(s,1.96*sign,.22,3.72,.366,0)

@lru_cache(maxsize=4)
def sentry_hut(military):
    g,d=Mesh(),Mesh()
    lead=OLIVE if military else NAVAL
    cap(g,0,STONE,0,0,-.261,2.959,3.116,.419)
    cap(g,52,LINEN,0,0,.145,2.768,2.914,.079)
    # Open at the rear. A guard faces the road through the front window.
    for a in (-1,1):
        for x in (-1.289,1.289):
            cap(g,68,lead,x,a*1.391,.17,.137,.168,2.853)
        for z,h in ((.206,.88),(2.493,.492)):
            cap(g,55,lead,a*1.297,0.,z,.123,2.809,h)
            cap(g,55,lead,.0,-1.409,z,2.697,.144,h)
        cap(g,70,GLASS,a*1.313,.0,1.066,.034,2.694,1.458)
        cap(g,68,lead,a*1.323,0.,1.057,.093,.082,1.456)
        cap(g,55,lead,.961*a,1.403,.196,.738,.149,2.629)
        for z in (.296,1.021,2.556):
            box(d,68,BRUSH,a*1.361,0,z,.109,2.766,.051)
            box(d,68,BRUSH,0.,-1.491,z,2.763,.121,.055)
    cap(g,70,GLASS,.0,-1.396,1.059,2.647,.036,1.467)
    cap(g,68,lead,-.723,-1.397,1.052,.078,.107,1.452)
    cap(g,4,WOOD,0.,-1.027,.967,2.491,.571,.091)
    till(d,-.828,-1.148,1.061)
    box(d,69,MILK,.341,-.986,1.087,.333,.229,.053)
    tube(d,22,TILE,(.911,-1.101,1.072),(.911,-1.101,1.212),.064,9)
    cap(g,68,IRON,0.,0.,2.839,3.218,3.416,.223)
    cap(g,55,lead,0.,.0,3.056,3.443,3.612,.157)
    cap(g,68,BRUSH,0.,.0,3.186,3.468,3.612,.064)
    box(d,67,GLINT,0,-.423,2.814,1.52,.256,.118)
    tube(d,68,IRON,(1.124,1.217,3.129),(1.124,1.217,4.932),.041,8,.028)
    return g,d

def booth(s,military=False):
    s.block(0,0,2.84,3.,3.239)
    a,b=sentry_hut(military)
    s.put(a,10,True);s.put(b,1)
    spot(s,.071,-.157,-85.,12 if military else 10,.227,ALL,TALK)
    named(s.sub(.0,-1.848,2.984),'门  岗    /    GUARD' if military else '查 验  ·  SECURITY',
          2.334,.366,'#213425' if military else '#123548',material=68,style='plain')
    s.scene.stats['staffed_gatehouses']+=1
