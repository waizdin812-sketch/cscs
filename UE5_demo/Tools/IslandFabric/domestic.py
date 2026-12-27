"""Local construction details for live/work and farm buildings."""
from mesh import *
from village import iron,zinc,stone,cedar,white,slate,bench

def upper(g,f,fit,w,h,hand):
    # Continuous 1.40 m clear stair, 20 risers and a landing at a 1.2 m return.
    # Frame around the stairwell, with a full slab on either end.
    x=4.035
    # Slab edges split along the opening so there is no hidden collision above the flight.
    # Leave clear headroom for the capsule's step-up sweep on the way down.
    y0=-5.42;y1=-2.383;y2=2.68;y3=4.3
    for a,b in [(y0,y1),(y2,y3)]:
        g.box(0,stone,(0,(a+b)*.5,h),(2*w+.3,b-a,.23))
    for a,b in [(-w-.15,3.238),(4.795,w+.15)]:
        g.box(0,stone,((a+b)*.5,(y1+y2)*.5,h),(b-a,y2-y1,.23))
    rise=(h+.115)/20
    step=.277
    start=y2-20*step
    for k in range(20):
        z=rise*(k+1)
        f.box(4,cedar,(x,start+step*(k+.5),z-.5*rise),(1.47,step,rise),omit=(2,) if k<19 else ())
    # Invisible walk surface follows the pitch line of the nosings. The separate
    # support beams remain solid under the steps. Extend half a tread at the foot.
    g.face(32,1.,[(x-.735,start-.14,0),(x+.735,start-.14,0),
                  (x+.735,y2,h+.115),(x-.735,y2,h+.115)],normal=(0,0,1))
    for along in [-.667,.667]:
        g.beam(4,cedar,(x+along,start+.09,.055),(x+along,y2,h-.198),.12,.273,(1,0,0))
    f.beam(20,iron,(3.34,start,.986),(3.34,y2,h+1.057),.067,.084,(1,0,0))
    for k in (0,5,10,15,19):
        f.box(20,iron,(3.34,start+step*(k+.5),rise*(k+1)+.44),(.059,.062,.924))
    g.box(3,white,(3.177,(y1+y2)*.5,h+.545),(.12,y2-y1,.927))
    g.box(3,white,(x,y1,h+.545),(1.593,.14,.927))
    f.box(4,cedar,(3.177,(y1+y2)*.5,h+1.043),(.185,y2-y1,.079))
    f.box(4,cedar,(x,y1,h+1.043),(1.593,.196,.079))
    # Upstairs furniture is streamed from the top of this finished slab.
    # Passage to an actual balcony, guardrail returns stop people stepping off a bare side.
    for s in (-1,1):
        g.box(20,iron,(s*w,-4.037,h+.827),(.079,2.72,.513))
    for z in (.73,1.05):g.box(20,iron,(0,-5.36,h+z),(2*w,.067,.07))

def homestead(g,f,fit,w,h,hand,farm,extended,plan):
    if farm:
        # Working shed with paired braced doors folded back, and a clear aisle for deliveries.
        for s in (-1,1):
            u=s*2.09
            for k in range(7):
                f.box(4,cedar,(u+.194*(k-3),-4.364,1.244),(.187,.063,2.429))
            f.beam(4,cedar,(u-.622*s,-4.426,.255),(u+.622*s,-4.426,2.214),.07,.122)
            for z in (.222,2.201):f.box(20,iron,(u,-4.473,z),(1.323,.06,.072))
        for y in (1.015,2.283):
            for i in range(2):
                x=-hand*(2.46+i*.97)
                for k in range(1+i):
                    z=k*.697
                    fit.box(6,cedar,(x,y,z+.328),(.876,.876,.656))
                    for a in (-1,1):
                        fit.box(4,stone,(x+a*.319,y,z+.346),(.087,.914,.711))
    else:
        from craft import living
        living(f,fit,g,w,hand,plan)
    if extended:
        # A covered wash or drying area for deep sites, pitched away from the wall.
        side=hand*w
        g.beam(9,zinc,(side-hand*.1,0,2.894),(side+hand*1.725,0,2.34),5.352,.094)
        for y in (-2.331,2.331):
            x=side+hand*1.484
            g.box(0,stone,(x,y,-.294),(.27,.27,1.48))
            g.box(4,cedar,(x,y,1.384),(.15,.15,2.008))
            f.beam(4,cedar,(x,y,1.739),(x-.62*hand,y,2.488),.128,.117)
        f.box(4,cedar,(side+hand*1.484,0,2.299),(.149,5.314,.171))

def hipped(g,f,w,d,h,high):
    """Low eaves on all four coastal exposures. Open rafters end at a continuous fascia."""
    rise=1.945 if high else 1.664
    pitch=rise/(w+.603)
    z=h-.603*pitch+.019
    ridge=1.337 if high else 1.588
    end=d+.603
    corner=w+.603
    for a in (-1,1):
        side=[(a*corner,-end,z),(a*corner,end,z),(0,ridge,z+rise),(0,-ridge,z+rise)]
        front=[(-corner,a*end,z),(corner,a*end,z),(0,a*ridge,z+rise)]
        for pts,along in [(side,1),(front,0)]:
            g.face(5,slate,pts,normal=(0,0,1))
            g.face(4,(.36,.247,.15),[(x,y,b-.096) for x,y,b in pts],normal=(0,0,-1))
        f.box(4,cedar,(a*corner,0,z-.116),(.138,2*end+.09,.247))
        f.box(4,cedar,(0,a*end,z-.116),(corner*2-.136,.145,.246))
        # Hip joint tiles continue to the main ridge cap.
        for s in (-1,1):
            f.beam(5,stone,(a*corner,s*end,z+.033),(0,s*ridge,z+rise+.033),.138,.107,(1,0,0))
        f.rail(9,zinc,[(a*(corner+.156),-end,z-.11),(a*(corner+.156),end,z-.166)],
               [(-.106,.055),(-.073,-.047),(.056,-.047),(.096,.053)])
    f.box(5,stone,(0,0,z+rise+.044),(.16,2*ridge+.11,.112))
    # Timber wall plates close the small gaps where a hip meets the end walls.
    g.box(4,cedar,(0,0,h-.037),(2*w+.215,2*d+.36,.158))
    return rise

def rainline(f,w,d,h,hip,farm):
    # The invert falls towards the rear of the lot. Wrap a hip's eave at
    # the fascia height instead of leaving the outlet below the edge.
    rise=1.945 if farm else 1.664
    fall=.603*rise/(w+.603)
    edge=w+(.603 if hip else .54)
    crest=h+.019-fall if hip else h-.11
    bottom=crest-(.214 if hip else .17)
    run=d+(.603 if hip else .55)
    for s in (-1,1):
        nose=s*(edge+.149)
        if not hip:
            f.rail(9,zinc,[(nose,-run,bottom+.112),(nose,run,bottom+.053)],
                   [(-.115,.061),(-.098,.037),(-.079,-.037),(-.038,-.063),
                    (.037,-.063),(.084,-.036),(.097,.043),(.114,.061)])
        for y in (-4.36,-2.44,-.51,1.414,3.348):
            h0=bottom+.035-.006*y
            f.beam(9,iron,(edge*s,y,crest-.071),(nose,y,h0),.044,.059)
        spout(f,nose,d-.352,bottom+.041,w+.105)

def spout(f,x,y,z,wall):
    # Collector outlet, rigid offsets, straps anchored back into the wall
    # and an open discharge shoe above a concrete channel in the plinth.
    from ergonomics import tube
    from fittings import lathe
    s=1 if x>0 else -1
    v=wall*s
    mat=(.317,.356,.363)
    lathe(f,9,mat,(x,y,z-.192),[(.062,0),(.062,.077),(.111,.147),(.114,.222)],9)
    for a,b in [((x,y,z-.16),(x-s*.06,y,z-.224)),
                ((x-s*.06,y,z-.224),(v+s*.036,y,z-.493)),
                ((v+s*.036,y,z-.493),(v,y,z-.577)),
                ((v,y,z-.577),(v,y,.31))]:
        tube(f,9,mat,a,b,.058,n=8,end=False)
    for b in (z-.601,.352):tube(f,9,iron,(v,y,b-.039),(v,y,b+.039),.071,n=8)
    tube(f,9,mat,(v,y,.323),(v+s*.248,y,.17),.064,n=8,end=False)
    for b in (.51,z-.793):
        f.box(20,iron,(v-.055*s,y,b),(.264,.141,.048))
    f.box(0,stone,(v+s*.201,y,-.274),(.693,.438,.566),omit=(-3,))
    for sign in (-1,1):
        f.box(0,stone,(v+s*.201,y+sign*.19,.058),(.683,.063,.103),omit=(-3,))
    f.beam(0,(.513,.508,.466),(v,y,.066),(v+s*.537,y,.016),.319,.037)

def awning(f,w,trade):
    # Side-folding shade at the shop window, on pivoted arms under the balcony.
    a=-1 if trade in (5,6) else 1
    x=a*(w-1.566)
    shade=(.698,.473,.227) if trade==4 else (.221,.401,.362)
    for u in (-1.032,1.032):
        f.beam(20,iron,(x+u,-4.211,2.078),(x+u,-5.073,2.565),.064,.057,(1,0,0))
    f.beam(23,shade,(x,-4.163,2.896),(x,-5.182,2.548),2.353,.055,(1,0,0))
    f.box(23,shade,(x,-5.193,2.478),(2.353,.049,.142))
