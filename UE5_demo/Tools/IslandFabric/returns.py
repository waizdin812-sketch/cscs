"""Work surfaces assigned to the unused wall in an enclosed department.

Use the real room, door orientation and slab mask. A conference sideboard
does not require the same depth as a plan file or a checks desk.
"""
from math import pi,cos,sin
from fittings import Room,Bone,Oak,Ash,Steel,Teal,Ink,Felt,Paper,Sea,Clay,Night,Canvas,lathe,book,cupboard,mug
from ergonomics import tube,Graphite,Alloy,Powder
import numpy as np

def folio(r):
    """Double pedestal with one open pigeonhole for circulating dossiers."""
    a,b=r.fixed,r.close
    for s in (-1,1):cupboard(r.at(.738*s),.736,.48,.742,2,Oak)
    a.box(6,Ash,(0,.007,.769),(2.249,.529,.043))
    a.box(6,Oak,(0,.229,.441),(.746,.021,.633))
    for j in range(5):
        z=.124+.129*j
        a.box(6,Ash,(0,0,z),(.738,.455,.019),omit=(1,-1,2))
        if j==1:continue
        width=.561 if j!=3 else .321
        b.box(22,Paper,(-.3+width/2,-.013,z+.041),(width,.387,.062),omit=(-3,))
        b.box(23,Sea if j==3 else Clay,(-.3+width/2,-.018,z+.077),(width+.013,.396,.009))
    # Two pressed steel bookends and individual inward-facing A4 binders.
    for s in (-1,1):
        x=-.573+s*.352
        a.box(20,Graphite,(x,.02,.91),(.016,.304,.243))
        b.box(20,Alloy,(x-.091*s,.015,.798),(.186,.298,.014))
    for j,c in enumerate([Teal,Felt,Clay,Clay,Teal,Sea,Sea,Night]):
        x=-.878+j*.085
        h=.316 if j not in (2,3) else .334
        a.box(23,c,(x,.02,.808+h/2),(.078,.304,h),omit=(-3,))
        b.box(22,Paper,(x,-.134,1.025),(.049,.004,.104))
        b.box(22,Canvas,(x,.02,.807+h),(.062,.265,.006))
        tube(b,9,Alloy,(x,-.132,.882),(x,-.138,.882),.015,6)
    # Stacked wire trays. The front lip stops short to expose the paper.
    for k in range(2):
        z=.795+.092*k
        b.box(20,Graphite,(.712,.018,z),(.298,.382,.01))
        for s in [-1,1]:b.box(20,Alloy,(.712+s*.147,.018,z+.045),(.01,.383,.09))
        b.box(20,Graphite,(.712,.207,z+.043),(.294,.009,.083))
        b.box(22,Paper,(.712,.001,z+.029),(.213,.313,.044),omit=(-3,))

def buffet(r):
    """Tea credenza with an urn, recessed draw-off, drip bowl and stacking cups."""
    a,b=r.fixed,r.close
    cupboard(r,1.914,.605,.87,4,Teal)
    a.box(6,Ash,(0,.259,.912),(1.923,.037,.092))
    a.box(20,Alloy,(-.562,.045,.904),(.447,.381,.052))
    lathe(a,9,Steel,(-.562,.049,.927),[(.141,0),(.166,.024),(.166,.452),(.151,.472),(.151,.487),(.113,.503),(0,.506)],12)
    lathe(b,26,Graphite,(-.562,.049,1.428),[(.038,0),(.03,.037),(.035,.055),(0,.055)])
    for sign in (-1,1):
        x=-.562+.155*sign
        for z in (1.173,1.324):
            b.box(26,Graphite,(x+sign*.027,.044,z),(.093,.036,.025))
        b.box(26,Graphite,(x+.072*sign,.044,1.247),(.026,.037,.16))
    tube(b,9,Steel,(-.562,-.105,1.124),(-.562,-.196,1.124),.012)
    tube(b,9,Steel,(-.562,-.184,1.124),(-.562,-.184,1.083),.012)
    tube(b,20,Clay,(-.562,-.167,1.116),(-.562,-.132,1.197),.014)
    lathe(b,20,Graphite,(-.562,-.188,.876),[(.077,0),(.081,.029),(.072,.031),(.07,.009),(0,.009)])
    for i in range(3):
        x=-.158+.101*i
        lathe(b,22,Paper,(x,-.121,.877),[(.028,0),(.039,.137),(.035,.14),(.028,.084),(0,.083)],8)
        for j in range(3):
            lathe(b,22,Bone,(x,-.121,.969+.014*j),[(.036,0),(.04,.005),(.037,.009)],8)
    a.box(6,Oak,(.521,-.012,.887),(.626,.417,.021))
    for s in (-1,1):
        a.box(6,Ash,(.521+s*.302,-.012,.919),(.018,.417,.061))
        b.box(6,Oak,(.521,s*.198-.012,.907),(.606,.014,.027))
        for x in (.367,.517,.667):mug(b,x,s*.097,.899,Bone)
    for i,c in enumerate((Night,Felt,Clay)):
        lathe(b,20,c,(-.189+i*.152,.113,.876),[(.066,0),(.066,.16),(.071,.162),(.071,.19),(0,.19)],8)

def checkbench(r):
    """Counter for proofing drawings. A sloped writing bed is carried on a
    horizontal trestle with a stop and a hinge at the operator's edge."""
    a,d=r.fixed,r.close
    for s in [-1,1]:
        x=.872*s
        a.box(20,Graphite,(x,.031,.037),(.085,.664,.074))
        a.beam(20,Alloy,(x,-.197,.051),(x,.039,.918),.063,.081,(1,0,0))
        a.beam(20,Alloy,(x,.289,.051),(x,.039,.918),.063,.081,(1,0,0))
        a.box(20,Graphite,(x,.032,.921),(.071,.694,.051))
    a.box(20,Alloy,(0,.026,.835),(1.775,.071,.082))
    a.box(6,Ash,(0,0,.965),(2.152,.795,.049))
    a.box(20,Graphite,(-.173,.27,1.059),(1.274,.047,.14))
    def tilt(x,y,z):
        c,s=cos(.21),sin(.21)
        return (x,y*c-z*s,1.087+y*s+z*c)
    basis=((1,0,0),(0,cos(.21),sin(.21)),(0,-sin(.21),cos(.21)))
    a.box(6,Oak,tilt(-.173,0,0),(1.402,.715,.043),basis)
    d.box(22,Paper,tilt(-.164,0,.026),(1.143,.619,.009),basis)
    d.box(9,Steel,tilt(-.171,-.324,.041),(1.349,.023,.039),basis)
    d.box(20,Graphite,tilt(-.721,.003,.037),(.024,.683,.017),basis)
    for x in (.593,.784):
        tube(d,22,Paper,(x,-.326,1.046),(x,.308,1.046),.055,10)
        tube(d,4,Canvas,(x,-.331,1.046),(x,.312,1.046),.039,9)
    for x in (-.754,.345):tube(d,9,Alloy,(x-.069,-.322,1.),(x+.069,-.322,1.),.017)
    d.box(20,Graphite,(0,.18,1.013),(.062,.338,.023))
    r.at(-.223,-.704).post('review',3)

def locate(f,spot):
    """Furnish the return clear of the door, choosing wall length before style."""
    if not f.office or f.programme=='foyer':return
    for wall in f.walls:
        if wall[0]!='corner':continue
        _,s,b,room,corner_x,corner_y,opening,entry=wall
        x,y=abs(corner_x),abs(corner_y)
        w,h=f.w-x,f.d-y
        if w<5.15 or h<4.28:continue
        # +Y goes toward the wall. Shelving has its back on the closed
        # return, with the outlook toward the curtain wall left open.
        if opening=='spine':
            face=pi if b>0 else 0
            origin=(s*(x+.621*w),b*(y+.626))
        else:
            face=s*pi*.5
            origin=(s*(x+.626),b*(y+.616*h))
        if room in ('session','training','conference','huddle','parlour','reception','sofa'):
            tag='buffet'
        elif room in ('cad','scale_model','project','gallery') and f.trade in ('architecture','engineering'):
            tag='checkbench' if w*h>=42 and room!='project' else 'flatfile'
        elif room in ('files','server','printer','engineering'):
            tag='boxroom'
        else:tag='folio'
        bounds=(s,b,x+.307,y+.307,f.w-.239,f.d-.289)
        spot(tag,*origin,face,1.247,bounds)
        if w*h>52. and room in ('desk','engineering','cad','pods','pair','files','project'):
            # Match daylight to a second bench or low storage at the side,
            # never along the dark gallery or across the entrance.
            if room not in ('files','pods') and spot('pair',s*(f.w-1.468),b*(y+.501*h),-s*pi/2,.81,bounds):continue
            spot('flatfile' if f.trade=='architecture' else 'folio',s*(f.w-.626),b*(y+.374*h),-s*pi/2,1.37,bounds)
