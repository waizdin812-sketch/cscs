"""Finish the three estate streets beyond the public turn.

The extra paving follows the original aprons in clubyards. The street
survey stops short of the end of each apron. The bays, their crossovers
and the reverse pull-ups remain usable at the same street addresses.
"""
from math import sin,cos,pi
import numpy as np
from forms import (Shape,BLACK,DARK,CREAM,WHITE,PAPER,BRASS,MIST,TEAL,
                   NUT,ASH,CEDAR,LEAF,COPPER,BRONZE,tone,srgb)
from roads import ROADSTONE,ASPHALT,STEEL,SAFETY
from parcels import Plot
from outfittings import seats
from routes import HAMLETS

def reflect(g,x,y,h=0.,radius=.109):
    g.drum(81,ROADSTONE,x,y,h-.113,radius+.058,.188,10)
    g.drum(91,DARK,x,y,h+.061,radius,.706,12,radius*.87)
    g.drum(-120,CREAM,x,y,h+.489,radius,.078,12)
    g.drum(-120,SAFETY,x,y,h+.617,radius,.061,12)
    g.drum(-91,STEEL,x,y,h+.764,radius*.908,.031,12,.013)

def medallion(g):
    # A flush stone compass with a three-part sail. The wheel lane
    # around the inlay is continuous across both garage entrances.
    g.drum(-81,TEAL,.0,.0,.003,1.894,.012,48)
    def p(a,r):return (r*cos(a),r*sin(a),.019)
    for k in range(48):
        a=k*pi/24
        b=(k+1)*pi/24
        g.face(-81,CREAM if k%3 else BRASS,[p(a,1.77),p(a,1.907),p(b,1.907),p(b,1.77)])
        if k%3==0:
            g.face(-81,CREAM,[p(a,1.367 if k%12==0 else 1.564),
                                p(a+.054,1.742),p(a-.054,1.742)])
    for shade,points in (
          (WHITE,[(-.92,-.136),(.315,-1.),(.315,-.136)]),
          (BRASS,[(-1.31,-.03),(.316,-.03),(.316,1.023)]),
          (PAPER,[(.451,-1.15),(.622,-.759),(.654,.731),(.451,1.2)])):
        g.face(-120,shade,[(x,y,.024) for x,y in points],normal=(0.,0.,1.))

def bow(g,lod):
    # Round shoulders at the end of the residential promenade.
    # The paving courses overlap the raw end and return into grass.
    def point(s,d,h):
        return (8.26+d*cos(s),d*sin(s),h)
    for k in range(28):
        a,b=(k-14)*pi/28,(k-13)*pi/28
        g.face(106,ASPHALT,[(8.26,0.,0.),point(a,6.42,.0),point(b,6.42,.0)])
        for r0,r1,z0,z1,mat,c in [(6.42,6.613,.0,.0,81,ROADSTONE),
                                  (6.613,6.756,.0,.104,81,CREAM),
                                  (6.756,8.165,.104,.103,82,tone(MIST,.934)),
                                  (8.165,8.165,.103,-1.484,81,ROADSTONE)]:
            g.face(mat,c,[point(a,r0,z0),point(a,r1,z1),point(b,r1,z1),point(b,r0,z0)])
        if lod:continue
        if k%2==0:
            g.face(-120,CREAM,[point(a,6.11,.012),point(a,6.228,.012),
                               point(b,6.228,.012),point(b,6.11,.012)])
        if k%4==0:
            g.strut(-81,BRONZE,point(a,6.777,.108),point(a,8.13,.107),.024,.012)
    for s in (-1.,1.):
        # The two driveways cross the whole verge. Leave these flat.
        for t,u,h,k in [(-7.19,-3.94,-.054,.0),(-3.94,8.26,.0,.0)]:
            for a,b,c,m in [(0.,6.42,ASPHALT,106),(6.42,6.613,CREAM,81),(6.613,8.165,MIST,82)]:
                g.face(m,c,[(t,a*s,h),(u,a*s,k),(u,b*s,k),(t,b*s,h)],normal=(.0,.0,1.))
            g.face(81,ROADSTONE,[(t,8.165*s,h),(u,8.165*s,k),(u,8.165*s,-1.372),(t,8.165*s,-1.372)],
                   normal=(.0,s,.0))
        g.face(81,ROADSTONE,[(8.26,s*6.613,0.),(8.26,s*6.756,.104),(8.26,s*8.165,.103),
                             (8.26,s*8.165,0.)],normal=(-1.,.0,.0))
        # Close the open return into the sloping lawn. Keep the paved
        # crossover edges flush, including the centre between the bays.
        g.face(81,ROADSTONE,[(-7.19,.0,-.054),(-7.19,s*8.165,-.054),
                             (-7.19,s*8.165,-1.372),(-7.19,.0,-1.372)],normal=(-1.,0.,0.))

def terrace(p):
    a=Shape()
    far=Shape()
    bow(a,False)
    bow(far,True)
    medallion(a)
    for side in (-1,1):
        reflect(a,8.861,7.23*side,.104)
        reflect(a,14.51,4.103*side,.104)
        a.block(81,BRONZE,16.365,3.23*side,-.28,1.613,3.022,1.434)
        a.block(81,CREAM,16.362,3.23*side,.453,1.798,3.177,.162)
        a.block(81,NUT,16.35,3.23*side,.535,1.523,2.832,.04)
        far.block(81,CREAM,16.36,3.23*side,-.206,1.72,3.08,1.428)
        # Rosettes with a fan of long leaves in each stone trough.
        for j in range(5):
            x=16.336+sin(j*5.96+side)*.26
            y=side*(2.206+j*.501)
            for k in range(13):
                d=k*2.4+side*j
                r=.61-.032*k
                z=.789+k*.046+.143*sin(j*3.31+d)
                tip=(x+r*cos(d),y+r*sin(d),z)
                shoulder=.092+.023*cos(j+d)
                a.face(-94,tone(LEAF,.68+.08*k),[(x,y,.533),
                      (x+.29*r*cos(d)-shoulder*sin(d),y+.29*r*sin(d)+shoulder*cos(d),.767),tip,
                      (x+.38*r*cos(d)+shoulder*sin(d),y+.38*r*sin(d)-shoulder*cos(d),.763)],
                      normal=(.0,.0,1.))
            far.globe(-94,LEAF,(x,y,.793),.399,6,1.26,3)
    p.pair(a,far)
    p.model('silver seat',seats,15.817,.0,.104,-pi/2,k=10)
    p.parcel(4.9,.0,25.28,16.43,1)

def marker(g,lower):
    # Engraved relief board. The trail winds up the sawback east of
    # the picnic stop and passes three blazed trail posts.
    for side in (-1,1):
        y=side*1.473
        g.block(87,NUT,.0,y,.937,.208,.208,3.295)
        g.block(81,ROADSTONE,0.,y,-.136,.337,.337,.893)
        g.block(91,DARK,.0,y,.355,.254,.242,.21)
        for k in (-1,1):
            g.strut(87,CEDAR,(.0,y,2.524),(.62*k,y,2.296),.136,.107)
            if side<0:g.strut(92,tone(TEAL,.77),(.0,.0,2.623),(.764*k,.0,2.342),3.69,.099)
    g.block(87,CEDAR,-.034,0.,1.461,.144,2.889,1.74)
    if lower:return
    for i in range(9):
        g.block(-91,STEEL,-.631,i*.396-1.586,2.448,.235,.018,.038)
    g.block(91,DARK,-.116,0.,1.493,.052,2.711,1.54)
    g.block(-96,PAPER,-.152,.0,1.495,.012,2.57,1.433)
    for i in range(4):
        g.block(-87,tone(NUT,.98+i*.086),.056,.0,.797+i*.435,.058,2.755,.153)
    for j in range(2):
        for i in range(5):
            def spot(t):
                u=1.-.145*i
                w=u*(.376+.052*sin(5.*t+i*.17+j)+.028*cos(3.*t+.641))
                return (-.164,(j-.5)*1.13+w*1.153*cos(t),1.491+w*1.38*sin(t))
            for m in range(27):g.strut(-96,tone(LEAF,1.76-i*.13),spot(m*pi/13.5),spot((m+1)*pi/13.5),.009,.006)
    trail=[(-1.194,-.465),(-.48,-.363),(-.257,-.057),(-.47,.13),(-.234,.308),
           (.13,.144),(.339,-.194),(.842,-.439),(1.083,.053),(.513,.413)]
    for j,((s,z),(t,h)) in enumerate(zip(trail,trail[1:])):
        g.strut(-96,COPPER,(-.183,s,1.476+z),(-.183,t,1.476+h),.031,.018)
        if j%4==0:g.pole(-96,TEAL,(-.179,s,z+1.476),(-.197,s,z+1.476),.071,n=15)
    for y in (-.855,.855):
        g.strut(87,NUT,(-.047,y,.784),(-.522,y,.581),.077,.121)
    g.block(87,CEDAR,-.263,.0,.763,.593,2.79,.067)

def trailhead(p):
    full=Shape()
    far=Shape()
    for g,lower in ((full,False),(far,True)):
        # The old pad reaches 5.217 m to the west. Extend it beyond
        # the full tyre track on the outer arc and return into the verge.
        for a,b in [((-8.5,-4.93,-.056),(-4.03,-7.52,.0)),
                    ((-4.03,-7.52,.0),(7.86,-7.52,.0))]:
            t,r,h=a
            u,s,k=b
            g.face(106,tone(ASPHALT,1.14),[(t,-4.631,h),(t,r,h),(u,s,k),(u,-4.631,k)])
            g.face(81,ROADSTONE,[a,(t,r,-1.383),(u,s,-1.383),b])
            if not lower:
                g.strut(-120,CREAM,(t,r+.52,h+.009),(u,s+.52,k+.009),.116,.009)
        g.block(81,ROADSTONE,10.625,4.279,-.681,5.565,23.598,1.377)
        for j in range(4):
            x=-1.86+2.423*j
            g.drum(87,NUT,x,-7.17,-.38,.117,1.253,9)
            if not lower:
                g.drum(-91,BRASS,x,-7.17,.715,.124,.075,9)
                g.drum(-120,CREAM,x,-7.17,.797,.125,.044,9)
        g.pole(87,CEDAR,(-2.036,-7.19,.533),(5.75,-7.19,.533),.094,n=9)
        # Do not fence across the motorcycle pull-up at the end bay.
        for s in (-1,1):
            y=4.31*s
            g.block(81,tone(ROADSTONE,.79),12.661,y,-.018,.512,3.115,.994)
            if not lower:
                for j in range(6):
                    g.block(87,tone(ASH,.91+.017*j),12.38+j*.111,y,.503,.095,3.275,.075)
                for t in (-1.,1.):reflect(g,11.92,y+t*1.82,.009,.089)
        if not lower:
            for j in range(9):
                y=-6.56+j*1.441
                g.block(91,STEEL,8.157,y,.022,.253,1.41,.048)
                for k in range(14):
                    g.block(-91,BLACK,8.157,y+(k-6.5)*.096,.049,.18,.048,.008)
    p.pair(full,far)
    for lower in (False,True):
        p.model(('ridge trail',lower),lambda:map_board(lower),11.516,.0,.005,
                k=11 if lower else 10,flag=int(lower),hard=not lower)
    p.parcel(3.,3.85,21.837,23.918,1)

def map_board(lower):
    result=Shape()
    marker(result,lower)
    return result


def landing(p):
    g=Shape()
    low=Shape()
    oxide=srgb('773323')
    # The sawmill drive runs at right angles to the public lane. Keep
    # this entire arm open. The tally rail faces the channel beyond it.
    for a,far in ((g,False),(low,True)):
        a.block(84,tone(ASPHALT,1.4),8.954,15.033,-.855,7.686,44.796,1.738)
        a.block(81,ROADSTONE,12.895,15.03,-.624,.47,44.812,1.686)
        for j in range(16):
            y=-6.94+2.936*j
            a.block(91,STEEL,12.295,y,.51,.168,.161,1.117)
            if j:
                for z in (.473,1.002):
                    a.block(91,STEEL,12.268,y-1.468,z,.139,2.945,.09)
            if far:continue
            a.block(91,BLACK,12.295,y,.094,.328,.378,.134)
            a.block(-120,SAFETY,12.19,y,.804,.067,.129,.195)
        for s in (-1,1):
            x=10.127
            y=-5.803 if s<0 else 8.574
            # Chamfered wooden end stop on steel feet. Clear of the
            # main stock rail by the full width of an inspection path.
            a.pole(87,NUT,(x,y-.973,.65),(x,y+.973,.65),.141,n=9)
            for j in (-1,1):
                a.strut(91,oxide,(x+.419,y+j*.653,.0),(x-.074,y+j*.653,.74),.143)
                a.block(81,ROADSTONE,x+.314,y+j*.653,.059,.842,.413,.151)
                if not far:
                    a.block(-120,CREAM,x-.162,y+j*.573,.651,.016,.236,.157)
        for row in range(2):
            y=15.16+row*10.11
            for k in range(4):
                x=7.677+k*.699
                a.pole(87,tone(CEDAR,.674+.118*k),(x,y-3.945,.369),(x,y+3.812,.369),.298,.341,9)
                if k<3:a.pole(87,NUT,(x+.361,y-3.843,.961),(x+.361,y+3.705,.961),.329,n=10)
                if far:continue
                for h in range(3):
                    a.pole(-87,(ASH,CEDAR,ASH)[h],(x,y-3.947-h*.012,.369),
                           (x,y-3.959-h*.012,.369),(.264,.204,.096)[h],n=12)
            for j in (-1,1):
                u=y+j*2.69
                a.block(91,oxide,8.786,u,.111,3.776,.213,.187)
                if far:continue
                for x in (7.157,10.416):
                    a.block(91,STEEL,x,u,.721,.126,.186,1.417)
                    a.block(-91,COPPER,x,u,1.177,.156,.212,.175)
                a.block(-91,BLACK,8.786,u,1.303,3.362,.094,.04)
    for j in range(8):
        y=-4.9+1.303*j
        g.strut(-120,SAFETY,(7.736,y,.022),(9.984,y+.628,.022),.124,.012)
    p.pair(g,low)
    p.parcel(9.07,15.03,8.56,45.217,1)

# Use the native orientation of the existing garages. The feeder tangents
# can differ by as much as a degree as the approach rounds a hillside.
SITES={'silver':('银湾台',pi,.107,terrace),'ridge':('灰脊驿站',-pi/2,.064,trailhead),
       'logyard':('黑松寨',pi,.061,landing)}

def port_crossovers(plans):
    # The bowling club's rear apron and the bays stop 1.18 m apart.
    # The turf between them is up to 87 cm lower than the footway.
    # Carry each pair of tyre tracks over a paved, drained crossover.
    from flights import ramp
    for x in (4943.,4950.,4966.,4973.,4980.):
        p=Plot(plans,36,(x,-277.925,11.116))
        g=Shape()
        ramp(g,81,ROADSTONE,4.346,-.022,.0002,1.202,-.057,.654)
        def inset(c,offset,start,width,length,h):
            g.face(-91,c,[(offset+dx,y,h-.046732*y)
                          for dx,y in ((-width,start),(width,start),
                                       (width,start+length),(-width,start+length))])
        for side in (-1.,1.):
            inset(STEEL,side*1.916,.027,.138,.37,.002)
            for k in range(7):inset(DARK,side*1.916,.059+.047*k,.1025,.021,.004)
        p.put(g)
        p.parcel(0.,.59,4.346,1.18,1)

def finish(plot,slot):
    if slot.route not in SITES:return
    if slot.route=='silver':port_crossovers(plot.plans)
    address,bearing,height,draw=SITES[slot.route]
    ward,x,y,z=HAMLETS[address]
    node=slot.origin+slot.length*slot.forward
    axis=np.array([cos(bearing),sin(bearing)])
    base=np.array([x,y],float)
    along=(node[:2]-base)@axis
    assert abs(along-(32.6+slot.length))<.06 and ward==slot.l.ward
    pin=base+along*axis
    draw(Plot(plot.plans,ward,(*pin,z+height),bearing))
