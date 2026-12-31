"""Double-return stair with landings and continuous handrails.
A 4.2 x 6.8 m open well. Access from y=-3.4, exit in the same direction.
Each flight has ten steps. Set the floor level at the top of the slab.
"""
from parcels import *

RISE=3.26
WIDTH=4.2
LENGTH=6.8
RUN=3.2
SPAN=1.996

def ramp(a,m,c,width,start,z0,end,z1,thickness=.204):
    # Keep the collision surface continuous below the visible treads.
    # Sorting the ends gives the same top-face winding in both directions.
    if end<start:start,end,z0,z1=end,start,z1,z0
    assert end>start and width>0
    x=width*.5
    slab=np.array([(-x,start,z0),(x,start,z0),(x,end,z1),(-x,end,z1)])
    bottom=slab-(0.,0.,thickness)
    a.face(m,c,slab)
    a.face(m,tone(c,.83),bottom[::-1])
    for j in range(4):a.face(m,c,[bottom[j-1],bottom[j],slab[j],slab[j-1]])

def stairhalf(m,c,h,rail,metal):
    a=Shape()
    unit=h/20.
    # A visible nosing on every riser, over one continuous solid inclined
    # slab. The capsule rolls over the ascent without catching the next lip.
    for j in range(10):
        y=-1.44+j*.32
        z=unit*(j+1.)
        a.block(-m,c,0,y,z-.14,SPAN,.323,.28)
        a.block(-m,tone(c,.78),0,y-.143,z+.004,SPAN,.024,.006)
        if j in (0,9):a.block(-90,BRASS,0,y+.082,z+.006,SPAN,.02,.012)
    ramp(a,m,c,SPAN,-1.60,0.,1.60,h*.5,.27)
    for sign in (-1.,1.):
        x=sign*.916
        for j in (0,3,6,9):
            y=-1.44+j*.32
            z=unit*(j+1)
            a.block(91,metal,x,y,z+.474,.052,.052,.95)
        for z in (.42,.671,1.004):
            a.strut(rail if z>.8 else -91,metal,(x,-1.606,z+unit*.5),(x,1.606,z+unit*10.5),.061 if z>.8 else .028)
    return a

def steps(plot,count,rise=RISE,surface=81,c=CREAM,metal=DARK,top=False,qa='',range_kind=10):
    stairs=plot.b.family(('return',surface,c,metal,rise),lambda:stairhalf(surface,c,rise,91,metal))
    turn=plot.b.family(('turn',surface,c),lambda:plank(surface,c,WIDTH,1.802,.196))
    for level in range(count+1):
        z=level*rise
        plot.put(turn,0,-2.50,z-.098,k=range_kind,dry=True)
        if level==count:
            if top:
                # Keep the final half floor open above the high landing.
                a=Shape()
                a.baluster(91,metal,(-2.095,-1.614,0),(-.01,-1.614,0))
                a.baluster(91,metal,(-2.095,-1.614,0),(-2.095,3.40,0))
                a.baluster(91,metal,(-2.095,3.40,0),(2.095,3.40,0))
                a.baluster(91,metal,(2.095,3.40,0),(2.095,-1.614,0))
                plot.put(a,0,0,z,k=range_kind,dry=True)
            break
        plot.put(turn,0,2.50,z+rise*.5-.098,k=range_kind,dry=True)
        plot.put(stairs,-1.02,0,z,k=range_kind,dry=True)
        plot.put(stairs,1.02,0,z+rise*.5,pi,k=range_kind,dry=True)
        if not qa:continue
        for j in range(11):
            plot.test(qa+'up'+str(level),-1.02,-1.76+j*.32,z+rise*j/20.)
            plot.test(qa+'back'+str(level),1.02,1.76-j*.32,z+rise*.5+rise*j/20.)
        for x in (-1.,0,1.):
            plot.test(qa+'turn'+str(level),x,2.35,z+rise*.5)
            plot.test(qa+'step'+str(level),x,-2.35,z+rise)

def frame_deck(sheet,mat,color,width,depth,cx,cy,wellx,welly,top,thickness=.18):
    x0=cx-width*.5;x1=cx+width*.5
    y0=cy-depth*.5;y1=cy+depth*.5
    left=wellx-WIDTH*.5;right=wellx+WIDTH*.5
    front=welly-LENGTH*.5;rear=welly+LENGTH*.5
    for u,v,a,b in ((x0,y0,left,y1),(right,y0,x1,y1),(left,y0,right,front),(left,rear,right,y1)):
        if a-u>.0001 and b-v>.0001:
            sheet.block(mat,color,(u+a)*.5,(v+b)*.5,top-thickness*.5,a-u,b-v,thickness)

