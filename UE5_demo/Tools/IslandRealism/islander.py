"""LC-16, a short-field twin for the island air service. +X forward.

The skin is hollow. Passenger views, including the flight-deck view, use
the same open window apertures, sills and instruments as the outside view.
Template origins are the wheel datum and the actual part hinge points.
"""
from interchange import *
from region import Local
import instruments
from aeroplanes import TYRE,AZURE,SAPPHIRE,PEARL,FLAME,ALUMINIUM

WING=(.777,.782,.731)
SKY=(.034,.297,.331)
BELLY=(.066,.117,.147)
SEAM=(.236,.279,.287)
GLARE=(.024,.036,.049)
HEAD=(.682,.636,.541)
CLOTH=(.179,.326,.329)
LEATHER=(.075,.107,.129)
HATCH=-4.41
WIDTH=1.28
MID=2.103
HIGH=1.392
FLOOR=1.082
LOWER=1.761
UPPER=2.754
SEATS=[2.421-i*1.03 for i in range(6)]

def barrel(g,rows,c,m=69,n=28,caps=True):
    """Rows are x, centre y/z, horizontal and vertical radii."""
    bands=[]
    for x,y,z,r,h in rows:
        bands.append([(x,y+r*cos(2.*pi*i/n),z+h*sin(2.*pi*i/n)) for i in range(n)])
    ix=g.start(m)
    for a,b in zip(bands,bands[1:]):
        for i in range(n):
            k=(i+1)%n
            g.face(m,c,[a[i],a[k],b[k],b[i]])
    g.curve(m,ix,.412)
    if caps:
        for k in (0,-1):
            g.face(m,c,bands[k],normal=(-1 if k==0 else 1,0,0))

def skin(x,z,side,off=0.):
    y=WIDTH*max(0.,1.-((z-MID)/HIGH)**2)**.5
    return (x,(y+off)*side,z)

def passenger(g,x,side):
    # A rounded hole in the curved fuselage. Join concentric, tapered
    # reveals from painted sheet aluminium to interior trim.
    x+=.071
    z=2.251
    def ring(a,b,k,offset):
        def power(t):return np.sign(t)*abs(t)**k
        return [skin(x+a*power(cos(i*pi/12)),z+b*power(sin(i*pi/12)),side,offset)for i in range(24)]
    def panel(offset):
        return [skin(x+.515*cos(i*pi/12)/max(abs(cos(i*pi/12)),abs(sin(i*pi/12))),
                  (LOWER+UPPER)*.5+(UPPER-LOWER)*.5*sin(i*pi/12)/max(abs(cos(i*pi/12)),abs(sin(i*pi/12))),side,offset)for i in range(24)]
    rows=[panel(0.),ring(.327,.406,.59,.005),ring(.307,.383,.59,.012),
          ring(.28,.352,.582,.003),ring(.27,.333,.611,-.04),ring(.314,.374,.61,-.12),
          ring(.336,.4,.602,-.14),panel(-.12)]
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        c=[SKY,ALUMINIUM,GLARE,SEAM,HEAD,PEARL,HEAD][j]
        ix=g.start(69)
        for i in range(24):
            k=(i+1)%24
            g.face(69,c,[a[i],a[k],b[k],b[i]] if side<0 else [a[k],a[i],b[i],b[k]])
        g.curve(69,ix,.63)
    for a in (-1,1):
        x0=x+.456*a
        for h in (1.946,2.294,2.588):
            y=skin(x0,h,side,-.132)[1]
            tube(g,68,BRUSH,(x0,y,h),(x0,y+.018*side,h),.009,5)
    # Blind pull and arm rest sit outside the passenger's sight line.
    y=skin(x,2.654,side,-.143)[1]
    box(g,68,BRUSH,x,y,2.634,.243,.023,.023)

def bay(g,x1,x2,side,lo,hi,color,intervals=4):
    angles=np.linspace(np.arcsin(np.clip((lo-MID)/HIGH,-1.,1.)),
                       np.arcsin(np.clip((hi-MID)/HIGH,-1.,1.)),intervals+1)
    for off,c,n in ((0.,color,side),(-.12,HEAD,-side)):
        ix=g.start(69)
        for a,b in zip(angles,angles[1:]):
            # Slim the inner lining at the footwell, retaining the
            # original hull and the full window reveal farther up.
            def v(x,t):
                z=MID+HIGH*sin(t)
                lining=off
                if off<0.:lining+=.078*min(1.,max(0.,(1.53-z)/.246))
                return (x,side*(WIDTH+lining)*cos(t),z)
            g.face(69,c,[v(x1,a),v(x1,b),v(x2,b),v(x2,a)],
                   normal=(0.,n*cos(a),n*side*sin(a)))
        g.curve(69,ix,.67)

def fuselage(g,p):
    for side in (-1,1):
        for x in SEATS:passenger(g,x,side)
        for x1,x2 in ((-5.118,-4.963),(-3.857,SEATS[-1]+.071-.515),(SEATS[0]+.071+.515,3.345)):
            bay(g,x1,x2,side,LOWER,UPPER,SKY)
        if side>0:bay(g,-4.963,-3.857,side,LOWER,UPPER,SKY)
        # Tapered crown, belly keel and the coloured cheat lines.
        for x1,x2 in [(-5.118,-4.963),(-4.963,-3.857),(-3.857,3.345)]:
            for lo,hi,c,n in [(MID-HIGH,FLOOR,BELLY,7),(FLOOR,1.478,PEARL,4),(1.478,1.567,FLAME,1),
                   (1.567,LOWER,PEARL,3),(UPPER,2.971,PEARL,3),(2.971,MID+HIGH,PEARL,9)]:
                if side<0 and x1==-4.963 and lo>=FLOOR and hi<=2.971:continue
                bay(g,x1,x2,side,lo,hi,c,n)
        for z,c in ((1.762,SEAM),(2.761,ALUMINIUM)):
            y=skin(0,z,side,.006)[1]
            box(g,68,c,-.29,y,z,7.105,.036,.061)
            box(g,69,PEARL,-.291,y-side*.15,z,7.108,.087,.084)
        # Seat rail, coving, reading lights, vents and overhead bins.
        box(g,68,BRUSH,-.717,side*.388,FLOOR+.006,8.441,.056,.013)
        stowage(g,side)
        for x in SEATS:
            box(g,68,SEAM,x+.156,.719*side,2.738,.433,.216,.038)
            for j in range(3):
                y=side*.717
                tube(g,67 if j==0 else 68,GLINT if j==0 else GLARE,(x+.041+j*.121,y,2.72),
                     (x+.041+j*.121,y,2.704),.039,9)
        p.atlas.label(g,'海 岬 航 空     LC  16',(-.33,1.095*side,2.929),2.817,.193,'#d7ddd8','#0d5060',(0,side,0),'plain')
        p.atlas.label(g,'L 1 6 0',(-2.962,1.226*side,1.651),1.034,.131,'#e1e8e2','#192633',(0,side,0),'plain')
    # Cabin aft pressure bulkhead and partition to the cockpit.
    box(g,69,HEAD,-5.097,.0,2.133,.091,1.951,2.028)
    box(g,34,LEATHER,.0,.0,FLOOR-.058,10.418,1.706,.121)
    box(g,34,SKY,-.258,.0,FLOOR+.006,9.817,.577,.006)
    for side in (-1,1):
        box(g,69,HEAD,3.263,side*.736,2.031,.084,.758,1.846)
        box(g,68,ALUMINIUM,3.232,side*.386,2.014,.133,.042,1.857)
        box(g,69,PEARL,3.261,side*.731,2.986,.097,.72,.247)
        p.atlas.label(g,'LC     1 6 0',(3.208,side*.714,2.411),.427,.099,'#164454','#ebd6a8',(-1,0,0),'plain')
    box(g,69,GLARE,3.261,.0,2.94,.112,.741,.331)
    p.atlas.label(g,'系好安全带',(3.18,0.,2.893),.615,.141,'#3a2924','#ffe3aa',(-1,0,0),'plain')
    for j in (-1,1):
        x=HATCH+.557*j
        for q in np.arange(1.084,2.918,.119):
            tube(g,68,ALLOY,skin(x,q,-1,.006),skin(x,q+.119,-1,.006),.036,6)
    box(g,68,BRUSH,HATCH,-.981,1.091,1.135,.371,.049)
    box(g,67,GLINT,HATCH,-.926,2.981,.957,.117,.028)
    # Aft taper sweeps up to give clearance at rotation.
    barrel(g,[(-9.064,.0,3.124,.073,.099),(-8.877,.0,3.122,.223,.181),
             (-8.222,.0,3.011,.362,.382),(-7.74,.0,2.896,.452,.559),
             (-6.52,.0,2.457,.851,1.013),(-5.611,.0,2.177,1.18,1.281),(-5.118,.0,MID,WIDTH,HIGH)],PEARL,caps=False)
    for a in (-1,1):
        g.beam(69,BELLY,(-8.79,.145*a,3.161),(-5.194,1.246*a,2.19),.073,.167,(0,0,1))
        g.beam(69,FLAME,(-8.71,.137*a,3.243),(-5.2,1.245*a,2.39),.073,.047,(0,0,1))
    tube(g,67,GLINT,(-9.119,0.,3.124),(-9.034,0.,3.124),.087,9)

def formed(g,m,tone,rings,axis=2):
    """Rolled seat skins and their pressed plastic shells. Rings have
    physical height with section dimensions measured at the upholstery."""
    start=g.start(m)
    previous=None
    for x,y,z,ext1,ext2,power in rings:
        def arch(t):return np.sign(t)*abs(t)**power
        pts=[]
        for k in range(16):
            angle=k*pi*.125
            v=np.array([x,y,z])
            v[(axis+1)%3]+=ext1*arch(cos(angle))
            v[(axis+2)%3]+=ext2*arch(sin(angle))
            pts.append(v)
        if previous is None:g.face(m,tone,pts[::-1])
        else:
            for k in range(16):g.face(m,tone,[previous[k-1],previous[k],pts[k],pts[k-1]])
        previous=pts
    g.face(m,tone,pts)
    g.curve(m,start,.51)

def headrest(g,x,y,tone):
    formed(g,34,tone,[(x+a,y,z,r,w,k) for a,z,r,w,k in (
        (-.174,1.448,.057,.211,.37),(-.187,1.527,.076,.237,.346),
        (-.216,1.741,.083,.241,.347),(-.256,2.014,.069,.23,.31),
        (-.284,2.236,.073,.246,.33),(-.305,2.326,.078,.239,.35),
        (-.316,2.377,.062,.18,.39))])
    formed(g,34,tone,[(x+a,y,z,r,w,k)for a,z,r,w,k in (
        (-.304,2.301,.055,.157,.358),(-.307,2.363,.095,.192,.428),
        (-.313,2.47,.109,.214,.407),(-.318,2.559,.097,.193,.438),
        (-.321,2.596,.069,.156,.521),(-.322,2.605,.039,.092,.51))])
    # Separate folded antimacassar following the radius over the top,
    # with a smaller hem lying flat on the rear of the headrest.
    profile=[(-.199,2.383),(-.195,2.449),(-.201,2.518),(-.223,2.571),(-.261,2.601),
             (-.311,2.617),(-.366,2.611),(-.413,2.561),(-.425,2.482),(-.423,2.449)]
    start=g.start(34)
    for (a,b),(c,d) in zip(profile,profile[1:]):
        g.face(34,HEAD,[(x+a,y-.139,b),(x+a,y+.139,b),(x+c,y+.139,d),(x+c,y-.139,d)])
    g.curve(34,start,.41)
    for s in (-1,1):
        for (a,b),(c,d) in zip(profile,profile[1:]):
            tube(g,34,WING,(x+a,y+s*.139,b),(x+c,y+s*.139,d),.0031,4)
    tube(g,34,SEAM,(x-.424,y-.139,2.449),(x-.424,y+.139,2.449),.0038,5)

def armrest(g,x,y):
    formed(g,69,LEATHER,[(x+a,y,1.847,r,h,.398)for a,r,h in
          ((-.174,.026,.019),(-.142,.036,.033),(.226,.036,.033),(.267,.033,.029),(.278,.017,.012))],0)
    formed(g,34,GLARE,[(x+a,y,1.878,r,h,.539)for a,r,h in
          ((-.15,.022,.006),(-.123,.036,.014),(.213,.036,.014),(.257,.028,.009))],0)
    tube(g,68,SEAM,(x-.144,y-.04,1.847),(x-.144,y+.04,1.847),.024,9)
    tube(g,68,BRUSH,(x+.195,y,1.88),(x+.195,y,1.895),.014,7)

def stowage(g,side):
    # Section through the curved bin. Stay inside the body at its narrow
    # upper cross section; long square boxes used to stick out through it.
    profile=[(.499,3.123),(.484,3.058),(.485,2.957),(.503,2.903),
             (.539,2.843),(.614,2.799),(.706,2.775),(.996,2.775),(.988,2.911),
             (.799,3.134),(.511,3.142)]
    for j in range(7):
        end=3.291-1.005*j
        start=end-.997
        def cut(x):return [(x,side*y,z)for y,z in profile]
        a,b=cut(start),cut(end)
        for face,normal in ((a,(-1,0,0)),(b,(1,0,0))):g.face(68,SEAM,face,normal=normal)
        k=g.start(69)
        for i in range(len(profile)):
            pts=[a[i-1],a[i],b[i],b[i-1]]
            g.face(69,WING if i<7 else HEAD,pts if side>0 else pts[::-1])
        g.curve(69,k,.531)
        x=(start+end)/2.
        box(g,68,SEAM,x,side*.478,2.939,.186,.017,.043)
        tube(g,68,BRUSH,(x-.069,side*.462,2.945),(x+.069,side*.462,2.945),.011,7)
    box(g,67,GLINT,-.224,.491*side,3.126,7.032,.041,.023)

def padseat(g,x,y,color,depth):
    # Rounded front lip, return underneath and shallow piping across
    # the centre of the cushion. Depth is measured to the seated calf.
    rings=[]
    for z,r in ((1.435,.81),(1.463,.973),(1.524,1.),(1.589,.994),
                (1.626,.962),(1.649,.851),(1.659,.639),(1.657,.386)):
        def shape(a):return np.sign(a)*abs(a)**.323
        ring=[(x+depth*shape(cos(i*pi/12))*r,y+.254*shape(sin(i*pi/12))*r,z)for i in range(24)]
        rings.append(ring)
    k=g.start(34)
    for a,b in zip(rings,rings[1:]):
        for j in range(24):
            i=(j+1)%24
            g.face(34,color,[a[j],a[i],b[i],b[j]])
    g.face(34,color,rings[0][::-1])
    g.face(34,color,rings[-1])
    g.curve(34,k,.61)
    for j in range(24):
        tube(g,34,tint(color,1.207),rings[4][j],rings[4][(j+1)%24],.005,4)

def armchairs(g):
    for a in (-1,1):
        for j,x in enumerate(SEATS+[4.034]):
            y=a*(.572 if j<6 else .552)
            c=LEATHER if j==6 else (CLOTH if j%3!=2 else BELLY)
            for k in (-1,1):
                g.beam(68,BRUSH,(x-.176,y+.184*k,FLOOR),(x+.073,y+.187*k,1.468),.043,.045)
                armrest(g,x,y+.274*k)
                box(g,68,IRON,x-.171,y+.274*k,1.719,.051,.043,.269)
                g.beam(34,c,(x-.186,y+.234*k,1.537),(x-.282,y+.203*k,2.309),.062,.151)
                g.beam(34,PEARL,(x-.257,y+.158*k,2.41),(x-.309,y+.128*k,2.586),.039,.037)
            padseat(g,x+.047,y,c,.207 if j==3 and a==1 else .231)
            # Short webbing and a spring buckle at the aisle edge.
            g.beam(34,GLARE,(x-.087,y-a*.239,1.514),(x+.024,y-a*.204,1.693),.039,.013,(1.,0.,0.))
            box(g,68,BRUSH,x+.021,y-a*.206,1.691,.064,.031,.072)
            box(g,69,FLAME,x+.021,y-a*.206,1.729,.054,.024,.016)
            headrest(g,x,y,c)
            # Seat back latch, fold-out tray and instruction pocket.
            if j<6:
                g.beam(69,SEAM,(x-.323,y,1.811),(x-.379,y,2.204),.451,.043)
                g.beam(69,WING,(x-.351,y,1.84),(x-.409,y,2.179),.409,.021)
                box(g,68,IRON,x-.432,y,2.172,.034,.068,.072)
                box(g,34,BELLY,x-.341,y,1.676,.062,.38,.185)
                box(g,69,PEARL,x-.344,y-.062,1.803,.021,.154,.096)
                box(g,69,FLAME,x-.365,y-.077,1.832,.01,.112,.023)

def cockpit(g,p):
    # The windscreen is open all the way to the coaming. Join each post
    # to the brow of the slanted nose and to the lip of the cabin roof.
    zc=2.118
    lower=[(3.345,1.279,2.187),(4.706,1.151,2.151),(5.471,.729,2.099),(5.754,0.,2.069)]
    upper=[(3.345,.961,3.01),(4.294,.899,3.003),(4.921,.611,2.939),(5.133,0.,2.875)]
    for a in (-1,1):
        lo=np.array(lower)*[1,a,1]
        hi=np.array(upper)*[1,a,1]
        for j in range(4):
            u,w=lo[j],hi[j]
            g.beam(69,BELLY,u,w,.091 if j!=1 else .067,.119)
            if j==3:continue
            g.beam(69,PEARL,u,lo[j+1],.106,.128,(0.,0.,1.))
            g.beam(69,SEAM,w,hi[j+1],.112,.114,(0.,0.,1.))
            for r,t in [(0.,.5),(.5,.87),(.87,1.)]:
                def top(j,r):
                    x,y,z=hi[j]
                    return (x,y*(1.-r),z+(.393 if j<2 else .178)*sin(pi*.5*r))
                g.face(69,PEARL,[top(j,r),top(j,t),top(j+1,t),top(j+1,r)],normal=(.1,a*.5,1))
                g.face(69,HEAD,[np.asarray(top(k,u))-[0,0,.057]for k,u in ((j,r),(j,t),(j+1,t),(j+1,r))],normal=(-.1,-a*.49,-1.))
            # Cockpit forward cheek and anti-glare coaming.
            g.face(69,BELLY,[u,lo[j+1],lo[j+1]*[1,1,.574],u*[1,1,.574]],normal=(.2,a,0))
        g.beam(68,SEAM,lo[2]*.881+hi[2]*.119,.876*lo[3]+.124*hi[3]+[-.03,a*.156,.031],.029,.036,(0,0,1))
        g.beam(68,IRON,lo[2]+[.038,.0,.026],.772*lo[2]+.228*hi[2]+[.026,-.19*a,.0],.031,.028)
    # Lower contour of the nose, two-tone radome and nose wheel well.
    rows=[(3.345,0.,MID,WIDTH,HIGH),(4.112,0.,2.088,1.273,1.329),
          (4.891,.0,2.044,1.162,1.228),(5.561,.0,1.976,.973,1.063),
          (6.037,.0,1.891,.787,.806),(6.421,.0,1.822,.639,.586),
          (6.791,.0,1.746,.522,.39),(7.071,.0,1.688,.307,.211),(7.151,.0,1.673,.068,.048)]
    ix=g.start(69)
    def at(r,i,offset=.0):
        x,_,z,w,h=rows[r]
        a=i*pi/20.
        return (x,(w+offset)*cos(a),z-(h+offset)*sin(a))
    for k in range(len(rows)-1):
        for j in range(20):
            g.face(69,BELLY if j>=6 and j<14 or k>5 else PEARL,
                [at(k,j),at(k+1,j),at(k+1,j+1),at(k,j+1)],normal=(.2,cos(j*pi/20.),-sin(j*pi/20.)))
        if k>=3:
            for j in range(10):
                def top(r,i):
                    x,_,z,w,h=rows[r]
                    return (x,w*cos(.1*pi*i),z+.226*h*sin(.1*pi*i))
                g.face(69,GLARE,[top(k,j),top(k+1,j),top(k+1,j+1),top(k,j+1)],normal=(.1,.0,1.))
    g.curve(69,ix,.53)
    for a in (-1,1):
        g.face(69,GLARE,[(4.611,.0,2.029),(4.53,a*1.15,2.043),(5.571,.98*a,1.978),(5.571,.0,1.975)],normal=(0,0,1))
        g.face(69,PEARL,[(3.345,1.281*a,MID),(4.112,1.273*a,2.088),(4.89,1.163*a,2.044),
               (5.56,.973*a,1.976),(5.47,.73*a,2.101),(4.706,1.151*a,2.151),(3.345,1.279*a,2.187)],normal=(0.,a,.1))
    tube(g,69,BELLY,(7.067,.0,1.687),(7.184,.0,1.682),.133,10,.016)
    box(g,69,GLARE,4.843,.0,1.739,.426,2.048,.599)
    box(g,69,LEATHER,4.817,.0,2.028,.571,2.106,.073)
    for a in (-1,1):
        y=a*.525
        instruments.station(g,p,a)
        for j in (-1,1):
            g.beam(69,GLARE,(4.424,y+.048*j,1.736),(4.449,y+.144*j,1.863),.032,.029)
        tube(g,68,IRON,(4.424,y,1.736),(4.64,y,1.722),.032,9)
        box(g,69,GLARE,4.423,y,1.736,.055,.151,.039)
        g.beam(68,SEAM,(4.157,.064*a,1.566),(4.064,.064*a,1.765),.022,.036)
        tube(g,69,GLARE,(4.064,.021*a,1.795),(4.064,.093*a,1.795),.041,9)
    box(g,69,BELLY,4.201,.0,1.311,1.512,.297,.573)
    box(g,69,SEAM,4.128,.0,3.211,1.034,.369,.112)
    for i in range(6):
        for j in range(-1,2):
            box(g,69,FLAME if i==4 else GLARE,3.734+i*.15,j*.094,3.143,.061,.044,.039)

GLOWD=(.213,.872,.348)

def aerofoil(g,rows,a,c):
    profile=[(.0,.0),(.027,.286),(.103,.51),(.264,.649),(.55,.479),(.781,.236),(1.,.053),
             (1.,-.057),(.776,-.156),(.429,-.241),(.131,-.35),(.037,-.298)]
    def at(row):
        x,y,z,w,h=row
        return [(x-w*u,y*a,z+v*h)for u,v in profile]
    ix=g.start(69)
    last=at(rows[0])
    g.face(69,c,last,normal=(0,-a,0))
    for entry in rows[1:]:
        now=at(entry)
        for i in range(len(now)):
            j=(i+1)%len(now)
            g.face(69,ALUMINIUM if i in (0,11)else c,[last[i],now[i],now[j],last[j]],
                   normal=(1. if i in (0,1,10,11)else -.7,.0,1. if i<6 else -1.))
        last=now
    g.curve(69,ix,.59)
    g.face(69,PEARL,last,normal=(.0,a,.0))

def flying_surfaces(g):
    shape=[(-5.801,3.282),(-6.836,3.754),(-7.921,5.819),(-8.315,5.989),
           (-9.268,5.925),(-8.881,3.125),(-7.831,2.912)]
    for a in (-1,1):
        aerofoil(g,[(1.581,.0,3.431,2.311,.411),(1.601,1.31,3.449,2.302,.412),
             (1.573,4.127,3.544,2.241,.382),(1.434,6.759,3.622,2.031,.286),
             (1.159,9.767,3.755,1.65,.214),(1.018,10.109,3.817,1.327,.163)],a,WING)
        aerofoil(g,[(1.018,10.109,3.817,1.327,.163),(.915,10.217,3.882,1.093,.14),
                  (.52,10.339,4.409,.673,.081)],a,SKY)
        aerofoil(g,[(-.613,6.761,3.61,.481,.121),(-.487,9.773,3.738,.286,.089)],a,ALUMINIUM)
        aerofoil(g,[(-.695,.0,3.435,.644,.152),(-.696,1.334,3.428,.637,.161)],a,PEARL)
        aerofoil(g,[(-7.318,.0,3.383,1.671,.258),(-7.656,2.924,3.479,1.269,.163),
                  (-7.753,3.469,3.511,.84,.12)],a,WING)
        # Streamlined wing brace, faired tips, flap links and nav lamps.
        g.beam(69,PEARL,(.051,1.021*a,1.35),(.345,5.761*a,3.545),.177,.066,(1.,.0,.0))
        g.beam(68,BRUSH,(.087,1.118*a,1.422),(.124,1.684*a,1.67),.189,.079,(1.,.0,.0))
        for y in (1.914,4.221,6.091):
            z=3.426+.028*y
            g.beam(68,BRUSH,(-.232,y*a,z-.058),(-.711,y*a,z-.136),.081,.063)
        tube(g,66,FLAME if a<0 else GLOWD,(.968,10.028*a,3.812),(.981,10.191*a,3.848),.079,8)
        g.face(69,SKY,[(x,.106*a,z)for x,z in shape],normal=(0.,a,.0))
        g.face(69,FLAME,[(-6.072,.112*a,3.461),(-7.211,.112*a,4.37),(-8.987,.112*a,5.506),(-9.018,.112*a,5.211)],normal=(0.,a,.0))
        g.beam(69,BELLY,(-8.636,.113*a,5.92),(-8.317,.113*a,3.16),.023,.044)
    for (x,z),(u,v)in zip(shape,shape[1:]+shape[:1]):
        g.face(69,SKY,[(x,-.106,z),(x,.106,z),(u,.106,v),(u,-.106,v)],normal=(z-v,0,u-x))
    tube(g,66,FLAME,(-8.527,.0,5.966),(-8.527,.0,6.071),.066,8)
    for x in (-2.71,-.867):
        g.beam(69,PEARL,(x,.0,3.457),(x-.097,.0,3.705),.059,.102)
    tube(g,68,IRON,(-8.007,.0,5.744),(-2.807,.0,3.703),.007,5)


def propeller(g):
    # Variable chord blades twist as they narrow towards the painted tip.
    tube(g,68,SEAM,(-.137,.0,.0),(.021,.0,.0),.294,16,.277)
    barrel(g,[(-.03,.0,.0,.295,.295),(.163,.0,.0,.235,.235),(.341,.0,.0,.066,.066),
              (.353,.0,.0,.015,.015)],ALUMINIUM,m=68,n=18)
    for j in range(4):
        a=.5*pi*j+.131
        u=np.array([.0,cos(a),sin(a)])
        v=np.array([.0,-sin(a),cos(a)])
        points=[]
        for r,w,b,slide in [(.19,.063,.77,.0),(.33,.117,.58,-.025),(.68,.132,.37,.0),
                             (1.19,.091,.23,.037),(1.264,.084,.187,.078),
                             (1.37,.079,.155,.094),(1.427,.041,.138,.141)]:
            chord=v*cos(b)+np.array([sin(b),0.,0.])
            base=u*r+v*slide
            points.append([base+chord*w*k+[.024*i,0.,0.]for k,i in ((1,1),(1,-1),(-1,-1),(-1,1))])
        for idx,(row,nxt)in enumerate(zip(points,points[1:])):
            c=GLARE if idx<3 else WING if idx==3 else CIDER
            for k in range(4):
                n=(k+1)%4
                g.face(69,c,[row[k],row[n],nxt[n],nxt[k]])
        g.face(69,PEARL,points[-1],normal=u)

def powerplants(g):
    for a in (-1,1):
        y=3.43*a
        barrel(g,[(-1.138,y,3.612,.077,.091),(-.741,y,3.55,.297,.241),
                   (.41,y,3.421,.471,.421),(1.422,y,3.261,.481,.507),
                   (2.734,y,3.231,.434,.451),(2.941,y,3.227,.351,.378)],PEARL)
        for x in (1.374,2.451,2.896):
            barrel(g,[(x,y,3.261,.482,.521),(x+.049,y,3.259,.481,.519)],SKY if x>2. else SEAM,n=18)
        tube(g,69,GLARE,(2.911,y,3.229),(3.075,y,3.229),.318,15)
        tube(g,68,IRON,(2.662,y,2.971),(2.883,y,2.871),.178,14)
        tube(g,69,GLARE,(2.856,y,2.88),(2.901,y,2.871),.139,14)
        tube(g,68,ALUMINIUM,(1.944,y+a*.142,3.224),(.917,y+a*.761,3.235),.14,13,.198)
        tube(g,68,GLARE,(.967,y+a*.734,3.236),(.916,y+a*.779,3.235),.151,12)
        for i in range(7):
            box(g,68,SEAM,1.641+.094*i,y+a*.456,3.21,.034,.067,.209)
        for i in range(3):
            box(g,67,GLINT,1.581,(1.62+.11*i)*a,3.472,.023,.078,.117)

def tyre(g):
    # Sidewall, machined rim and hub. Local axle is +Y.
    ix=g.start(8)
    profile=[(.223,-.131),(.334,-.131),(.38,-.098),(.4,-.047),(.4,.042),
             (.386,.099),(.323,.134),(.22,.131)]
    for j in range(24):
        def point(i,q):
            r,y=q
            k=2.*pi*(i%24)/24
            return (cos(k)*r,y,sin(k)*r)
        for a,b in zip(profile,profile[1:]):
            g.face(8,TYRE,[point(j,a),point(j,b),point(j+1,b),point(j+1,a)])
    g.curve(8,ix,.561)
    tube(g,68,ALUMINIUM,(0.,-.137,.0),(.0,.137,.0),.226,16)
    tube(g,68,IRON,(.0,-.166,.0),(.0,.166,.0),.121,16)
    for a in (-1,1):
        for i in range(7):
            angle=i*.8976
            x=.171*cos(angle);z=.171*sin(angle)
            tube(g,68,GLARE,(x,.133*a,z),(x,.151*a,z),.03,6)
        box(g,69,PRIMER,.271,a*.136,.0,.08,.006,.027)

PRIMER=(.767,.699,.56)
def braces(g):
    # Fixed gear with braced spring legs and fairings. The aircraft
    # rotates about the mains (near X=0), so the nose wheel lifts first.
    for a in (-1,1):
        end=(-.158,1.608*a,.412)
        tube(g,68,BRUSH,(-.358,1.006*a,1.411),end,.087,10,.043)
        g.beam(69,PEARL,(-1.03,.803*a,1.197),end,.211,.082,(1.,0.,0.))
        g.beam(69,PEARL,(.679,.637*a,1.092),end,.221,.093,(1.,0.,0.))
        tube(g,68,BRUSH,end,(-.158,1.811*a,.4),.082,9)
        tube(g,68,BRUSH,(4.587,a*.129,1.092),(4.791,a*.151,.316),.048,9)
        tube(g,68,SEAM,(4.601,a*.031,.883),(4.732,a*.123,.513),.065,9)
        g.beam(68,ALUMINIUM,(4.118,a*.147,.893),(4.724,a*.131,.511),.057,.071)
    tube(g,68,IRON,(4.789,-.181,.313),(4.789,.181,.313),.045,9)
    box(g,67,GLINT,4.777,.0,.668,.071,.163,.12)

def ladder(g):
    # The boarding stair folds flush into the passenger side wall. Its
    # hinge is the origin. Tread surfaces become level at full extension.
    z0=FLOOR
    def pt(x,z):
        return (x,skin(.0,z+z0,-1)[1]+1.175,z)
    for a in (-1,1):
        for j in range(13):
            lo=j*1.888/13.;hi=(j+1)*1.888/13.
            c=SKY if 5<=j<11 else PEARL if j!=3 else FLAME
            if a<0:g.face(69,c,[pt(-.546,lo),pt(-.546,hi),pt(.546,hi),pt(.546,lo)],normal=(.0,-1.,.0))
            g.beam(68,SEAM,pt(.513*a,lo),pt(.513*a,hi),.054,.06,(1.,.0,.0))
            if a>0:continue
            g.face(69,HEAD,[np.array(pt(x,z))+[.0,.043,.0]for x,z in ((-.544,lo),(.544,lo),(.544,hi),(-.544,hi))],normal=(0,1,0))
        g.beam(68,BRUSH,(.458*a,.164,.0),(.458*a,.164,1.821),.05,.054,(1.,.0,.0))
    for j in range(6):
        z=.18+j*.287
        # Inverse X-axis hinge rotation, 124.8 degrees.
        v=np.array([.0,.57,.8216])
        c=np.array([.0,.161,z])
        g.box(68,ALUMINIUM,c,(.894,.269,.04),np.array([[1,0,0],v,[.0,-.8216,.57]]))
        g.box(69,GLARE,c+[.0,.023,-.017],(.771,.213,.015),np.array([[1,0,0],v,[.0,-.8216,.57]]))
        box(g,69,AMBER,.0,.257,z+.094,.848,.023,.023)
    tube(g,68,IRON,(-.583,.0,.013),(.583,.0,.013),.031,9)
    box(g,68,SEAM,.322,-.153,.905,.24,.067,.071)

def vehicle(p):
    s=Local(p,(.0,.0,.0),0.)
    g=Mesh()
    fuselage(g,p)
    cockpit(g,p)
    armchairs(g)
    flying_surfaces(g)
    powerplants(g)
    braces(g)
    s.put(g,90)
    g=Mesh();propeller(g);s.put(g,91)
    g=Mesh();ladder(g);s.put(g,92)
    g=Mesh();tyre(g);s.put(g,93)
    g=Mesh()
    for a in (-1,1):
        aerofoil(g,[(.0,1.339,.0,.639,.151),(.04,4.018,.094,.616,.127),
                    (.092,6.751,.183,.471,.118)],a,WING)
    s.put(g,94)
    instruments.animated(s)
    p.stats['lc16_cabin_seats']=12
    p.stats['lc16_doors']=1
    p.stats['lc16_turboprops']=2
