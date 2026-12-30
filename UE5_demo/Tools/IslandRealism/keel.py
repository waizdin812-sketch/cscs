"""East Cape shipyard. Two aprons share a crane walk. The western
cofferdam contains a hull on keel blocks, and the repair shop looks down
a sloping railway at the working harbour.
"""
from workshed import *
import marine,stevedore,quayside,guild,beacon,wirework
from causeways import coast_noise

GUNMETAL=beacon.GUNMETAL
CHALK=beacon.CHALK
BRINE=beacon.BRINE
PRIMER=(.434,.077,.044)
MANGANESE=(.128,.149,.161)
CADMIUM=(.843,.471,.071)
PLATE=(.238,.274,.257)
CANVAS=(.582,.61,.539)

def underconstruction(t):
    # Building a forty-metre harbour tug. One half has bare ribs and
    # missing plates, the other half is being painted with antifouling.
    g,b,d=Mesh(),Mesh(),Mesh()
    profiles=[(-20.,3.41,6.817),(-19.138,4.193,6.492),(-16.,4.747,6.013),
              (-13.,4.952,5.851),(-9.,4.984,5.736),(-4.,4.992,5.71),
              (1.,4.991,5.711),(6.,4.98,5.782),(11.,4.441,6.11),(15.,3.332,6.642),
              (17.518,2.071,7.163),(19.81,.123,7.969)]
    def frame_at(x,w,h,a,r=1.):
        return np.array([(x,.0,.73),(x,a*w*.56*r,.749),(x,a*w*.789*r,1.51),
                   (x,a*w*.933*r,2.942),(x,a*w*.995*r,4.218),(x,a*w*r,h)])
    stations=0
    for i,((x,w,h),(u,l,r))in enumerate(zip(profiles,profiles[1:])):
        for a in (-1,1):
            f=frame_at(x,w,h,a);q=frame_at(u,l,r,a)
            count=max(1,round((u-x)/1.117))
            if a==1:stations+=count
            for j in range(5):
                if (j<2 or i<2 or i>8 or a<0 and (j<4 or i<4)):
                    face=[f[j],q[j],q[j+1],f[j+1]]
                    c=tint(PRIMER if j<3 else MARINE,.87+.112*cos(i*1.701+j*2.1))
                    g.face(9 if j<3 else 59,c,face if a<0 else face[::-1])
                    inner=[v+[.0,-a*.063,.035]for v in face]
                    g.face(9,PLATE,inner if a>0 else inner[::-1])
                tube(b,9,OXIDE if j<3 else PLATE,f[j],q[j],.071,6)
                if j>0:
                    for k in range(1,6):
                        m=f[j]+k*.16667*(q[j]-f[j])
                        tube(d,68,BRUSH,m,m+(.0,a*.092,.012),.027,5)
            tube(g,68,MANGANESE,f[-1],q[-1],.154,7)
            for j in range(count):
                r0=f+(q-f)*j/count
                for h0,h1 in zip(r0,r0[1:]):
                    b.beam(9,PLATE,h0,h1,.161,.28,(1.,0.,0.))
                    b.beam(68,OXIDE,h0+(.0,-.135*a,.047),h1+(.0,-.135*a,.047),.28,.061,(1.,0.,0.))
                b.beam(9,PLATE,r0[2],(r0[2,0],.0,1.51),.22,.181,(1.,0.,0.))
            if i%2==0:
                b.beam(9,PLATE,f[-1],[x,.0,h],.259,.421,(1.,0.,0.))
            if i==0:
                pts=[*f,[x,.0,h]]
                g.face(9,MANGANESE,pts,normal=(-1,0,0))
    box(g,9,OXIDE,.0,.0,.754,39.813,.719,.487)
    for j in range(13):
        x=(j-6)*2.871
        box(g,0,GRANITE,x,.0,.166,1.09,4.779,.337)
        for a in (-1,1):
            box(b,6,OAK,x,a*.637,.482,.996,1.262,.314)
            if 0<j<11:
                g.beam(9,OXIDE,(x,5.741*a,.0),(x,a*4.038,1.792),.373,.58,(1.,.0,.0))
                box(g,9,PLATE,x,5.384*a,.104,1.412,1.643,.211)
                for dx in (-.511,.513):
                    for dy in (-.615,.613):
                        tube(d,68,BRUSH,(x+dx,a*5.384+dy,.187),(x+dx,a*5.384+dy,.271),.061,6)
        if j in (3,9):
            for a in (-1,1):
                tube(g,9,OXIDE,(x,a*2.245,.81),(x,a*2.245,9.273),.093,8)
            tube(b,68,PLATE,(x,-2.266,9.246),(x,2.266,9.246),.136,8)
    for a in (-1,1):
        for j in range(4):
            x=-14.593+8.349*j
            # Rolling work stages in front of each plate seam.
            y=a*6.281
            for k in range(4):
                for edge in (-1,1):
                    u=x+1.92*(k-1.5);v=y+edge*.813
                    tube(b,68,BRUSH,(u,v,.0),(u,v,6.812),.051,6)
                    if k<3:
                        for tier in range(2):
                            h=2.41*tier
                            tube(b,68,BRUSH,(u,v,h),(u+1.92,v,h+2.41),.037,6)
                            tube(b,68,BRUSH,(u+1.92,v,h),(u,v,h+2.41),.038,6)
            for h in (2.41,4.82):
                for k in range(5):box(g,4,OAK,x,y+(k-2)*.331,h,6.116,.317,.106)
                tube(b,68,CADMIUM,(x-2.9,y+a*.813,h+1.07),(x+2.9,y+a*.813,h+1.07),.041,8)
            if (j+a)%3:spot(t,x,y,90.*-a,5+j%2,4.892,(6,19),TALK)
    place(t,(g,b,d),11)
    t.scene.stats['fitted_frames']+=stations

def drydock(s):
    p=s.scene
    t=s.sub(-21.,19.)
    h,world,u,v=window(t,(-18.,18.,-34.,81.),13.)
    # Drop terrain beneath the floor and keep the approach to the
    # flood gate under sea level. The yard slabs overlap the cut edges.
    cut=1.-smooth(pad(u,v,-11.87,11.87,-27.84,80.)/4.441)
    h[:]=np.minimum(h,h+(-4.418-h)*cut)
    base=-7.981
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,0,BRINE,.0,-.221,base-.342,24.069,57.868,.686)
    box(g,0,GRANITE,.0,-28.173,-4.371,24.518,2.238,8.741)
    for side in (-1,1):
        x=11.109*side
        box(g,0,COBBLE,x,.0,-5.941,2.162,56.231,11.944)
        box(g,53,CHALK,x,.0,-.079,2.437,56.317,.341)
        rail(g,(side*10.486,-26.161),(side*10.486,26.16),.124,1.09,CADMIUM)
        for j in range(14):
            y=-25.787+3.942*j
            box(g,0,GRANITE,10.024*side,y,-4.147,.826,.712,7.884)
            box(b,9,OXIDE,9.631*side,y,-5.894,.241,.87,4.074)
            box(b,69,CADMIUM if j%2 else MANGANESE,x,y,.106,1.969,3.914,.048)
            if j%3==1:
                box(b,68,GUNMETAL,9.44*side,y,-.812,.447,1.193,.238)
                box(b,67,LAMP,9.317*side,y,-.943,.311,1.024,.081)
            for z in (-2.691,-4.687,-6.613):
                box(d,9,PRIMER,9.993*side,y,z,.377,4.049,.19)
        for j in range(3):
            y=2.794+j*5.173
            tube(b,68,GUNMETAL,(9.061*side,y,base),(9.061*side,y,1.479),.286,10)
            tube(b,68,PRIMER,(9.061*side,y,1.422),(13.417*side,y,1.422),.286,10)
            tube(b,68,PRIMER,(13.417*side,y,1.422),(13.417*side,y,.061),.286,10)
    rail(g,(-10.46,-27.442),(10.46,-27.442),.083,1.06,CADMIUM)
    box(g,9,MANGANESE,.0,27.418,-4.285,20.32,1.186,9.161)
    rail(g,(-10.539,27.541),(10.539,27.541),.267,1.14,CADMIUM)
    for j in range(15):
        x=1.344*(j-7)
        for a in (-1,1):box(b,9,PRIMER,x,27.418+a*.61,-4.41,.29,.271,9.276)
    for j in range(5):
        box(b,9,OXIDE,.0,26.747,-.641-j*1.63,20.411,.298,.303)
    place(t,(g,b,d),11)
    footprint(t,.0,.0,22.897,56.443,0,0,1)
    footprint(t,.0,43.887,28.245,31.449,0,0,1)
    underconstruction(t.sub(.0,.0,base,pi*.5))
    named(t.sub(.0,-27.611,.894),'1 号干船坞   /   下水作业区',6.513,.771,'#a53314',style='plain')
    sound(t,'Welding',-.0,-12.056,-2.122,61.,.622,8.,(7,21),(3.,21.))
    sound(t,'Liftpump',9.011,7.138,.322,31.,.437)
    p.stats['graving_docks']+=1



def sliprail(t):
    # Two long I-beams under the cradle. Launched vessels can clear
    # the ends at the actual sea datum. Grade the sides independently.
    h,xy,x,y=window(t,(-31.,24.,-8.,115.),8.)
    fall=-11.882;run=64.6
    slope=fall/run
    cut=1.-smooth((abs(x)-7.341)/8.36)
    deck=t.origin[2]+np.clip(y/run,.0,1.)*fall
    h[:]=np.minimum(h,h+(deck-.561-h)*cut*smooth((y+5.931)/3.614))
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        # Vertical apron returns between the rail bed and the level
        # crane and container lanes. The toe remains below the seabed.
        x=side*6.757
        box(g,0,GRANITE,x,12.046,-7.279,.837,25.161,14.623)
        box(g,9,OXIDE,x,12.024,-2.719,.903,25.368,.252)
        for n in range(8):
            box(g,0,COBBLE,x,1.518+n*3.117,-6.731,1.372,.514,13.583)
        rail(g,(x,.03),(x,24.396),.048,.984,CADMIUM)
        for x in (1.624,4.778):
            g.beam(0,CEMENT,(x*side,0.,-.573),(x*side,run,fall-.573),3.319,1.061,(1.,.0,.0))
        x=2.219*side
        for w,z,r,m,c in ((.58,.04,.086,9,MANGANESE),(.181,.214,.317,9,OXIDE),(.457,.382,.081,68,BRUSH)):
            g.beam(m,c,(x,.0,z),(x,run,fall+z),w,r,(1.,.0,.0))
        for y in np.arange(.817,run,1.297):
            z=slope*y
            box(b,6,OAK,x,y,z,2.017,.316,.13)
            for a in (-1,1):tube(d,68,RIVET,(x+.386*a,y,z+.066),(x+.386*a,y,z+.133),.073,6)
        g.beam(53,GRANITE,(6.28*side,.0,.027),(6.28*side,run,fall+.027),.36,.313,(1.,.0,.0))
        for y in np.arange(.57,42.,2.83):
            z=slope*y
            box(g,68,GUNMETAL,6.28*side,y,z+.573,.091,.091,1.12)
            if y<39.9:
                tube(b,68,CADMIUM,(6.28*side,y,z+1.136),(6.28*side,y+2.83,z+1.136+slope*2.83),.049,6)
        # Horizontal ship on a wedge cradle, wheels follow both rails.
        for y in np.arange(10.86,27.,3.941):
            z=y*slope
            tube(b,9,MANGANESE,(x-.374,y,z+.736),(x+.374,y,z+.736),.346,13)
            tube(d,68,BRUSH,(x-.412,y,z+.736),(x+.412,y,z+.736),.16,10)
            box(g,9,PRIMER,x,y,(z+.74+.998)*.5,.341,.51,.998-z-.74)
            g.beam(9,PRIMER,(x,y,z+.761),(x*.21,y,.931),.234,.241,(0,1,0))
            box(b,9,PLATE,.0,y,.932,5.381,.745,.332)
            for k in range(3):box(d,6,OAK,x*.69,y,1.134+.11*k,.91,.777,.111)
    place(t,(g,b,d),11)
    footprint(t,.0,33.,14.42,68.731,0,0,1)
    v=t.sub(.0,18.871,2.872,pi*.5)
    place(v,marine.boat(3),11)
    for a in (-1,1):
        named(v.sub(.68,a*1.537,1.766,pi if a>0 else .0),'东岬渔   012',2.821,.478,'#682c1b',material=68,style='plain')
        for j in range(2):
            m=Mesh()
            marine.rope(m,(-6.61,a*1.617,1.351),(-19.66,a*3.176,-1.856+.16*j),.464,.036)
            v.put(m,1)
        u=t.sub(3.258*a,-2.101,.031)
        g,b=Mesh(),Mesh()
        box(g,0,GRANITE,.0,.0,.157,2.641,1.971,.448)
        for i in (-1,1):
            box(g,68,CADMIUM,.0,.589*i,.711,1.651,.241,.887)
            tube(b,68,GUNMETAL,(-.69,.0,.928),(.69,.0,.928),.469,13)
        for i in range(19):
            marine.ring(b,.0,-.433+.0482*i,.928,.487,.027,MANGANESE)
        u.put(g,10,True);u.put(b,1)
        footprint(u,.0,.0,2.712,2.031,0)
    sound(t,'Hawser',.0,6.176,1.713,43.,.433,4.,gap=(8.,36.),pitch=1.106)
    t.scene.stats['haul_out_cm']=round(run*100)

@lru_cache(maxsize=8)
def steelwork(k):
    g,d=Mesh(),Mesh()
    for a in (-1,1):
        box(g,6,OAK,a*2.121,.0,.132,.29,2.486,.273)
    if k%2:
        for j in range(4):
            v=.267+.294*j
            for i in range(6-j):
                y=(i-(5-j)*.5)*.349
                x=.216*cos(i*2.7+j)
                tube(g,9,OXIDE if (i+j)%3 else BRUSH,(x-3.33,y,v+.181),(x+3.33,y,v+.181),.166,9)
                for a in (-1,1):
                    tube(d,68,GUNMETAL,(x+a*3.329,y,v+.181),(x+a*3.338,y,v+.181),.14,9)
    else:
        for j in range(9+k//2):
            x=.151*sin(j*2.933)
            y=.091*sin(j*3.831)
            box(g,9,tint(PLATE if j%4 else PRIMER,.731+.267*cos(j*1.674)),x,y,.326+j*.113,6.511,2.021,.103)
    return g,d

def stack(t,k):
    place(t,steelwork(k))
    footprint(t,.0,.0,6.823,2.341,0)

def yard(p):
    import eastbank
    eastbank.bench(p)
    s=parcel(p,'slip',True,13.558,False)
    eastbank.headland(s)
    # Aprons meet under the tracks. Clear both sides for a shore walk.
    for a in (-1,1):
        fence(s,[(7.37*a,-38.46),(42.043*a,-38.46),(42.043*a,35.6)])
    fence(s,[(-42.043,35.6),(-34.228,35.6)])
    fence(s,[(42.043,35.6),(29.,35.6)])
    yards.lane(s.sub(.0,-10.473,.0,.5*pi),55.76,10.14,.074,True,True,GOLD,((-14.,6.),(6.,5.413)))
    yards.jointed(s,.0,-24.211,81.427,26.727,60,COBBLE,.061,4.096)
    yards.jointed(s,-20.781,-9.783,23.112,2.859,60,CEMENT,.091)
    yards.jointed(s,-36.854,13.138,8.561,47.369,60,CEMENT,.093)
    yards.jointed(s,.0,18.019,18.693,58.112,60,CEMENT,.068)
    yards.jointed(s,24.916,1.839,32.619,34.413,60,CEMENT,.067)
    yards.jointed(s,10.76,27.686,5.392,27.781,60,COBBLE,.093)
    yards.jointed(s,34.167,27.053,14.596,30.809,60,COBBLE,.094)
    drydock(s)
    sliprail(s.sub(20.191,18.921,.1))
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        x=a*3.641
        box(g,9,OXIDE,x,22.491,.054,.332,44.795,.131)
        box(b,68,BRUSH,x,22.509,.128,.16,44.818,.031)
        box(g,69,CADMIUM,x,44.291,.483,.532,.583,.851)
        box(b,69,FELT,x,44.117,.581,.456,.331,.381)
        for y in np.arange(.871,43.891,1.62):
            for k in (-1,1):
                box(b,68,BRUSH,x+.147*k,y,.091,.102,.193,.057)
                box(b,69,CADMIUM,x+.871*k,y,.082,.073,1.162,.018)
        footprint(s,x,27.,1.394,40.872,0)
    s.put(g,10,True);s.put(b,1)
    stevedore.crane(s.sub(.0,24.036,.061,.5*pi),True,pi+.17)
    t=s.sub(20.032,-15.441,.121)
    shed(t,'东岬修船厂','OVERHAUL    02 / MARINE ENGINE',24.897,25.684,8.413,OXIDE,'#75311b',11.642,True)
    for a in (-1,1):
        cabinets(t.sub(a*11.468,4.923,.0,-a*pi*.5),5,1)
        freight.rack(t.sub(a*10.792,18.634,.0,-a*pi*.5),3,3)
        for j in range(3):guild.job(t.sub(a*6.49,5.56+6.387*j,.0,-a*pi*.5),j%2)
        walk(t,a*5.096,5.221,a*5.136,18.753,.054,5 if a>0 else 6,OFFICE)
        spot(t,a*8.772,9.369,101.,6,.052,DAILY,TALK)
    freight.forklift(t.sub(-2.813,15.883,.031,.117),1,1)
    sound(t,'Grinder',6.341,12.518,1.033,31.,.368,3.,(7,19),(11.,21.))
    sound(t,'Mill',-6.112,5.33,1.613,33.,.334,4.,(8,20))
    t=s.sub(-22.296,-23.917,.124,pi)
    shed(t,'东岬造船厂','BLOCK ASSEMBLY   /   HULL 01',27.173,11.471,7.181,MOSS,'#174a39',10.721)
    for a in (-1,1):
        freight.rack(t.sub(11.917*a,5.217,.0,-a*pi*.5),3,1)
        for j in range(2):stack(t.sub(6.654*a,3.816+j*3.896,.047),2*j+a%2)
        guild.job(t.sub(a*2.783,9.371,.0,pi),1)
        spot(t,6.721*a,5.757,19.,6,.043,OFFICE,TALK)
    sound(t,'Grinder',-4.561,6.212,1.521,36.,.413,5.,(6,19),(8.,17.))
    for j in range(5):stack(s.sub(-37.166,1.871+j*6.112,.106,pi/2),j)
    for j in range(3):
        for a in range(2):freight.container(s.sub(33.11+2.621*a,15.771+6.729*j,.127),j+a,j+1)
    for y in (-23.167,-3.911,17.341,37.738):
        lamp(s.sub(-6.613,y,.083))
        lamp(s.sub(6.728,y,.086))
    for i in range(3):tree(s,38.931,-35.+i*8.311,i,6.931,False)
    yards.parking(s.sub(20.071,-34.216,.0,pi),10,5.635,2.973,73,.467,.081)
    wirework.booth(s.sub(-9.49,-32.21,.092,pi*.5))
    yards.post(s.sub(-6.941,-25.494,.11),'1 号干船坞','←   NEW BUILDS')
    yards.post(s.sub(7.38,-24.113,.11),'修船滑道','REPAIRS   →','#6c2b1a')
    freight.truck(s.sub(-36.843,-14.841,.107,1.477),1)
    freight.forklift(s.sub(-29.541,-17.82,.082,.262),1,3)
    for i in range(3):marine.bollards(s.sub(7.336,32.147+i*5.846,.118),i==1)
    landmark(s,'东岬造船厂',-22.296,-20.851)
    landmark(s,'东岬修船厂',20.032,-18.778)
    landmark(s,'东岬一号干船坞',-20.994,-10.731)
    walk(s,-6.317,-16.238,-21.063,-16.238,.099,6)
    walk(s,10.616,-19.236,28.633,-19.236,.107,5)
    walk(s,.081,7.324,.047,42.431,.093,6)
    sound(s,'Derrick',.0,23.311,9.441,89.,.349,12.,(5,22))
    sound(s,'Quay',-13.417,48.771,-4.221,95.,.391,19.)
    measured_path(s,'yard_hulls',[(.0,-38.248,.098),(.0,-19.472,.081),(-22.296,-19.472,.096),(-22.296,-31.327,.162)])
    measured_path(s,'yard_slip',[(.0,-20.106,.083),(20.032,-20.106,.083),(20.032,13.143,.114)],True)
    measured_path(s,'yard_keel',[(-22.296,-19.472,.084),(-22.296,-11.265,.106),(-11.021,-11.265,.113),(.0,-11.265,.087)])
    measured_path(s,'yard_crane',[(.0,-19.472,.092),(.0,44.917,.091)],True)
