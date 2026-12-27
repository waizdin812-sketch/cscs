"""Two-sided flats on the existing 14 m stair tower. Clear corridors align with the front landing."""
from fittings import *

def partition(r,x,y,length,h=3.49,thick=.132,material=3,tone=Bone):
    g=r.fixed
    g.box(material,tone,(x,y,h*.5),(length,thick,h),omit=(3,-3))
    for s in [-1,1]:
        r.close.box(4,cedar,(x,y+s*(thick*.5+.011),.078),(length,.032,.155),omit=(2*-s,-3))

def opening(r,x,y,l,rh,centre,width=1.31,h=3.49,door=2.356,tone=Bone,slide=False):
    # A lining returns through the opening. A sliding leaf parks clear of the doorway.
    left=centre-width/2;right=centre+width/2
    for low,high in [(l,left),(right,rh)]:
        if high-low>.014:partition(r,(low+high)*.5+x,y,high-low,h,tone=tone)
    r.fixed.box(3,tone,(x+centre,y,(h+door)/2),(width,.132,h-door),omit=(-1,1,3))
    for side in [-1,1]:
        u=x+centre+side*(width/2-.031)
        r.fixed.box(4,Oak,(u,y,(door-.032)*.5),(.066,.211,door-.032),omit=(3,-3))
        for j in [-1,1]:r.close.box(4,Oak,(u+side*.053,y+j*.092,door*.5),(.102,.046,door+.02))
    r.fixed.box(4,Oak,(x+centre,y,door-.046),(width+.117,.207,.097))
    r.close.box(9,zinc,(x+centre,y,.009),(width,.231,.016))
    if slide:
        z=x+centre+width
        r.close.box(9,iron,(x+centre+width/2,y+.133,door+.03),(width*2+.164,.063,.067))
        r.fixed.box(6,Oak,(z,y+.137,door*.5),(width-.133,.072,door-.078))
        r.close.box(4,Ash,(z,y+.18,door*.5),(width-.308,.016,door-.34))
        r.close.box(9,zinc,(z-width*.5+.16,y+.211,1.06),(.025,.051,.181))

def bathroom(r,h):
    g,d=r.fixed,r.close
    # The return off the back of the dogleg houses the wet services.
    opening(r,0,4.24,2.225,3.996,3.04,1.163,h=h,door=2.216)
    partition(r.at(3.94,5.55,pi*.5),0,0,2.58,h=h,material=7,tone=white)
    g.box(7,white,(3.047,5.561,.015),(1.63,2.48,.029),omit=(-3,))
    cupboard(r.at(2.497,4.934,pi*.5,z=.03),.816,.441,.742,2,Bone)
    sink(r.at(2.504,4.946,pi*.5,z=.786),bowl=True)
    g.box(9,zinc,(2.246,4.934,1.507),(.048,.721,.882))
    d.box(20,(.516,.638,.643),(2.28,4.934,1.507),(.023,.645,.798))
    # Floor-standing pan and cistern, fittings clear of the waste pipe.
    g.box(22,Bone,(2.382,5.961,.491),(.236,.439,.876))
    lathe(g,22,Paper,(2.657,5.95,.03),[(.137,0),(.109,.19),(.211,.327),(.223,.383),(.18,.411),(.153,.36)],10)
    padded(d,Bone,(2.669,5.95,.464),(.498,.435,.066))
    d.box(9,zinc,(2.399,5.951,.947),(.079,.081,.023))
    d.box(12,Light,(2.297,4.937,2.046),(.099,.51,.051))

def unit(plan,upper):
    r=Room()
    h=3.78
    g,b=r.fixed,r.close
    # Shift the party wall into the solid outside pier at both ends.
    # Entry opens off the landing before the first riser. Keep the inside turn 1.3 m clear.
    opening(r.at(2.172,0,pi/2),0,0,-5.145,5.997,-3.57,1.63,h)
    for s,y in [(-1,-5.12),(1,5.967)]:
        partition(r,1.789,y,.845,h)
        edge=-6.86 if s<0 else 6.86
        partition(r.at(1.393,(y+edge)/2,pi/2),0,0,abs(y-edge),h)
    opening(r,0,1.402,2.24,6.828,4.083,1.326,h,slide=True)
    bathroom(r,h)
    kitchen(r.at(2.551,-.242,pi/2),Teal if plan!=2 else Felt)
    sofa(r.at(6.048,-.652,-pi/2),[Felt,Clay,Sea,Night][plan],2.136)
    # End window seating, or a generous dining table in the larger households.
    if plan in (0,3):
        table(r.at(4.826,-5.267),1.365,.81,.756,Oak)
        for k in [-1,1]:
            chair(r.at(4.826,-5.267+.771*k,pi if k==1 else 0),Oak,Teal)
        mug(b,4.539,-5.215,.759,white)
        book(b,5.152,-5.229,.76)
        fixture(b,4.826,-5.267,h,2.142,.302,Teal)
    else:
        # Corner study keeps a separate working surface clear of the dining counter.
        table(r.at(4.521,-6.077,pi),1.79,.785,.759,Ash,True)
        chair(r.at(4.652,-5.339,pi+.204),Oak,Felt)
        tasklight(b,3.854,-6.184,.767)
        book(b,4.612,-6.016,.76,Night)
        mug(b,5.043,-6.076,.759,Clay)
        table(r.at(4.945,-3.143),1.27,.73,.793,Oak)
        chair(r.at(5.744,-3.183,pi*.5),Oak,Clay)
        mug(b,4.944,-3.15,.8)
        fixture(b,4.945,-3.143,h,2.147,.178,Clay)
    table(r.at(4.849,-.613,pi/2),1.08,.549,.434,Ash)
    book(b,4.838,-.748,.442,Night)
    mug(b,4.905,-.221,.439)
    # Low dresser can open toward the front of the room, clear of the entrance.
    cupboard(r.at(2.92,-6.288,pi),.964,.407,.745,2,Oak,True)
    for s in (1,-1):
        b.box(4,cedar,(2.306,-4.786,.46+s*.169),(.212,.432,.058))
    blind(r.at(6.588,.054,-pi/2,z=.71),2.03,2.236,Bone)
    blind(r.at(5.43,-6.601,pi,z=.735),1.92,2.201,Canvas)
    cupboard(r.at(2.571,2.851,pi/2),1.779,.549,2.432,3,Ash)
    if plan in (1,3):
        bed(r.at(5.354,5.369),1.569,[Night,Teal,Clay,Canvas][plan])
        cupboard(r.at(6.294,6.037),.416,.48,.504,1,Oak,True)
        tasklight(b,6.27,6.045,.523,iron)
    else:
        bed(r.at(5.373,5.407,-pi/2),1.438,[Sea,Teal,Clay,Night][plan])
        cupboard(r.at(6.156,4.37,-pi/2),.557,.47,.5,1,Oak,True)
        tasklight(b,6.07,4.34,.52,Clay)
    blind(r.at(5.431,6.618,z=.64),1.875,2.268,Paper)
    fixture(b,4.503,3.632,h,2.42,.22,Felt)
    # Parquet is a metric surface over the retained stair slab. Leave the threshold and wet room clear.
    for x1,x2,y1,y2 in [(2.247,6.84,1.49,4.16),(4.015,6.84,4.16,6.839),(2.246,6.84,-6.841,1.315)]:
        g.face(33,(.93,.872,.783),[(x1,y1,.007),(x2,y1,.007),(x2,y2,.007),(x1,y2,.007)],normal=(0,0,1))
    return r
