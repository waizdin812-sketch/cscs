"""Junction freight sidings. Station coordinates, in metres.

A non-electrified branch running off the existing viaduct throat, an
arrival train and the seaward goods apron. The delivery road doubles
back around both buffer stops, clear of the passenger hall.
"""
from waterworks import *
import junctiontrain,hangars,wirework
from causeways import coast_noise
from region import sample,height,smooth

MINERAL=(.195,.165,.133)
MANGANESE=(.106,.098,.083)
BEAM=(.117,.157,.161)
STEELBLUE=(.069,.178,.201)
SAFETY=(.766,.378,.033)
TANGERINE=(.771,.172,.025)
RUSSET=(.358,.124,.063)
TRIM=(.774,.669,.494)
SCRAP=(.192,.141,.112)
SIDING=69.516
GAUGE=.72
RAIL_Z=-.68
SLATE=(.091,.122,.136)

@lru_cache(None)
def wheelset():
    # 686 mm wheel and axle follow the passenger stock. The freight
    # bogie has a shorter wheelbase, brake rigging and bronze axle caps.
    g,b=Mesh(),Mesh()
    box(g,68,BEAM,0,0,.09,1.774,1.493,.141)
    for a in (-1,1):
        x=1.046*a
        y=1.037*a
        box(g,68,MANGANESE,x,0,-.241,.146,2.746,.299)
        tube(g,68,IRON,(-1.182,y,-.342),(1.182,y,-.342),.108,9)
        for j in (-1,1):
            u=j*GAUGE
            tube(g,68,SLATE,(u-.118,y,-.342),(u+.118,y,-.342),.343,18)
            tube(g,68,PEWTER,(u-.118*j,y,-.342),(u-.085*j,y,-.342),.369,17)
            tube(b,68,MINERAL,(u+.086*j,y,-.342),(u+.154*j,y,-.342),.267,14)
            tube(b,68,RUSSET,(u+.362*j,y,-.342),(u+.489*j,y,-.342),.127,9)
            box(b,68,IRON,u+.271*j,y,-.32,.213,.43,.279)
        for m in range(3):
            y=(m-1)*.256
            for n in range(7):
                z=-.397+.061*n
                tube(b,68,RIVET,(a*1.176,y,z),(a*1.176,y,z+.033),.103,7)
            box(b,68,BLACK,a*1.139,y,-.443,.287,.251,.072)
    return g,b

@lru_cache(None)
def bolster(tone):
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,68,tone,.0,.0,.271,2.664,13.166,.222)
    box(g,68,IRON,.0,.0,.066,.739,12.817,.278)
    for a in (-1,1):
        x=a*1.281
        box(g,68,tone,x,.0,.143,.143,13.298,.337)
        box(g,68,MANGANESE,x,.0,-.021,.195,13.247,.063)
        for k in range(10):
            y=(k-4.5)*1.337
            box(b,68,tone,x+.083*a,y,.168,.089,.062,.317)
            if k%3==1:box(b,69,TRIM,x+.105*a,y+.437,.196,.029,.419,.077)
        for j in (-1,1):
            cap(b,69,SAFETY,x*1.067,5.931*j,.073,.097,.266,.424)
            box(b,68,SLATE,x*.926,j*6.093,.395,.19,.281,.072)
        y=6.562*a
        box(g,68,BEAM,.0,y,.089,2.807,.191,.569)
        box(b,68,BLACK,.0,6.836*a,.147,.358,.623,.297)
        for j in (-1,1):
            tube(b,68,IRON,(.828*j,y,.137),(.828*j,6.931*a,.137),.112,9)
            tube(b,68,PEWTER,(.828*j,6.896*a,.137),(.828*j,6.969*a,.137),.216,11)
            for z in (-.167,.128):box(b,68,RIVET,j*1.322,y,z,.364,.189,.048)
        for j in (-1,1):
            x=.482*j
            tube(d,68,MANGANESE,(x,6.656*a,.0),(x,6.87*a,-.327),.034,6)
            tube(d,68,BLACK,(x,6.87*a,-.327),(x,7.01*a,-.237),.032,6)
        marine.ring(d,.0,6.718*a,.108,.192,.023,SAFETY)
    return g,b,d

@lru_cache(None)
def orebox():
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        box(g,55,RUSSET,1.332*side,0.,1.672,.107,12.824,2.917)
        box(g,68,OXIDE,.0,6.391*side,1.662,2.722,.094,2.929)
        box(g,68,SCRAP,1.351*side,0.,3.151,.136,12.922,.118)
        box(g,68,SCRAP,.0,6.401*side,3.151,2.753,.164,.105)
        for k in range(11):
            y=(k-5)*1.272
            box(b,68,OXIDE,1.394*side,y,1.699,.093,.153,2.876)
            for z in (.492,2.886):box(d,68,MINERAL,1.441*side,y,z,.04,.236,.173)
        for j in range(7):
            z=.399+j*.376
            tube(b,68,BRUSH,(-1.432,5.817*side,z),(-1.432,6.323*side,z),.029,7)
    # Mixed aggregate. Keep the load low at the walls instead of
    # covering the entire car with a single flat block.
    def bed(i,j):
        x=i*.323
        y=j*.447
        z=2.424+(.649+.213*sin(j*.33))*(1.-(i*.25)**2)+.173*sin(i*8.729+j*5.575)
        return x,y,z
    for i in range(-4,4):
        for j in range(-14,14):
            g.face(56,tint(MINERAL,.942+.188*cos(i+2.119*j)),
             [bed(i,j),bed(i+1,j),bed(i+1,j+1),bed(i,j+1)],normal=(0.,0.,1.))
    return g,b,d

def freightcar(t,j):
    place(t,bolster((STEELBLUE,BEAM,RUSSET)[j%3]),11)
    for sign in (-1,1):
        u=t.sub(0.,sign*4.641)
        g,b=wheelset()
        u.put(g,11);u.put(b,1)
    if j==6:shunter(t)
    elif j in (0,1):place(t,orebox(),11)
    else:
        for a in (-1,1):
            if j==3 and a<0:continue
            freight.container(t.sub(0.,3.187*a,.414,pi if j%2 else .0),(j+int(a>0))%5,j*3+a,False)
    for a in (-1,1):
        u=t.sub(1.407*a,-1.864,.211,pi*.5*a)
        named(u,'C   %06d'%(113842+813*j),1.323,.188,'#273739',style='plain',back=False)
    footprint(t,.0,.0,3.216,13.933,0,0,1)
    t.scene.stats['rail_freight_units']+=1

def shunter(t):
    # Short-hood diesel with a long engine room, open side walks,
    # guard rails and a glazed central cab. The cab looks up the throat.
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,69,STEELBLUE,0.,-2.627,1.281,1.812,6.927,2.013)
    box(g,69,STEELBLUE,0.,4.713,1.123,1.793,2.519,1.532)
    box(g,69,TRIM,0.,1.994,1.107,2.729,3.078,1.574)
    for j in (-1,1):
        x=1.279*j
        box(b,69,TANGERINE,x,-.031,.427,.193,12.841,.141)
        for z in (.941,1.406):
            for u,v in ((-6.329,.412),(3.561,6.263)):
                tube(g,69,SAFETY,(x,u,z),(x,v,z),.042,7)
        for y in (-6.314,-4.778,-3.172,-1.516,.236,3.878,5.019,6.273):
            tube(b,69,SAFETY,(x,y,.407),(x,y,1.423),.044,7)
        box(g,68,BEAM,.942*j,-2.728,1.47,.099,6.241,1.051)
        for n in range(44):
            y=-5.724+n*.139
            box(b,69,STEELBLUE,.991*j,y,1.456,.108,.069,.985)
        for z in (.719,.811,2.019):box(b,69,TRIM,.929*j,-2.642,z,.069,6.942,.057)
        for n in range(7):
            y=-5.738+n*.968
            tube(d,68,BRUSH,(1.066*j,y,.942),(1.061*j,y,1.137),.016,6)
            box(b,68,IRON,.927*j,y,1.371,.08,.061,1.223)
        box(g,69,TANGERINE,1.37*j,1.963,.998,.069,3.01,.557)
        box(g,68,STEELBLUE,1.393*j,1.183,1.189,.087,.875,1.584)
        box(b,68,PEWTER,1.436*j,1.471,1.321,.049,.186,.069)
        for y in (.556,1.697,3.476):
            cap(g,68,STEELBLUE,1.318*j,y,1.731,.136,.148,1.531)
        for y,w in ((1.083,1.04),(2.574,1.691)):
            box(g,70,GLASS,1.316*j,y,2.426,.061,w,1.236)
        box(g,69,STEELBLUE,0.,2.011+1.526*j,2.436,.112,.141,1.251)
        for a in (-1,1):
            box(b,68,SLATE,x,2.017+.816*a,.516,.47,.221,.083)
            box(g,70,GLASS,.674*a,2.011+1.529*j,2.422,1.257,.058,1.183)
            tube(d,68,IRON,(.923*a,2.014+1.602*j,1.876),(.432*a,2.014+1.602*j,2.584),.022,6)
            tube(d,68,IRON,(.628*a,2.014+1.602*j,2.113),(.278*a,2.014+1.602*j,2.873),.031,6)
            y=-6.098 if j<0 else 5.968
            v=y*.011
            tube(g,68,SLATE,(.699*a,y,1.301),(.699*a,y+2.08*v,1.301),.203,11)
            tube(b,66,TRIM,(.699*a,y+2.03*v,1.301),(.699*a,y+2.426*v,1.301),.144,11)
        box(g,68,STEELBLUE,0.,6.294*j,.641,2.696,.259,.491)
        for n in range(11):
            u=(n-5)*.239
            b.beam(69,SAFETY if n%2==0 else PEWTER,(u-.117,6.439*j,.443),(u+.071,6.439*j,.831),.127,.021)
        named(t.sub(0.,6.192*j,1.681,pi if j>0 else 0.),'DF  /  0307',1.006,.26,'#9b3217',style='plain')
        named(t.sub(1.419*j,2.686,1.217,j*pi*.5),'涧口   ·   机务段',1.473,.301,'#273737',style='plain')
    box(g,68,STEELBLUE,0.,2.012,3.113,2.918,3.536,.264)
    for j in (-1,1):
        g.beam(68,PEWTER,(0.,2.017,3.472),(1.523*j,2.017,3.247),3.639,.123)
        y=-3.827+j*1.05
        tube(g,68,RIVET,(0.,y,2.217),(0.,y,2.542),.786,21)
        for u in range(15):
            x=(u-7)*.096
            box(d,68,BRUSH,x,y,2.561,.041,2.*np.sqrt(.584-x*x),.033)
    tube(g,68,SLATE,(0.,-.883,2.09),(0.,-.883,3.011),.238,13)
    tube(b,68,MINERAL,(0.,-.883,2.996),(0.,-.883,3.133),.269,13)
    box(b,68,TRIM,.0,2.617,3.589,.673,.539,.161)
    # Window seat and control block beneath the windscreens.
    box(b,68,BEAM,.0,2.951,1.993,2.397,.721,.432)
    for j in (-1,1):
        box(b,34,IRON,.766*j,1.918,2.064,.642,.537,.337)
        box(b,34,IRON,.766*j,1.741,2.317,.649,.163,.727)
    place(t,(g,b,d),11)
    sound(t,'Generator',.0,-2.867,1.169,54.,.237,6.,(5,22),pitch=.816)
    sound(t,'Regional',.0,4.689,1.678,76.,.233,7.,(5,22),gap=(33.,76.),pitch=.691)
    t.scene.stats['yard_switchers']+=1

def traveller(t):
    # Twin-girder rail crane straddling the wagon, transfer lane and
    # box stack. The hoist sits directly over the unoccupied twist locks.
    g,b,d=Mesh(),Mesh(),Mesh()
    left,right=65.324,87.093
    mid=(left+right)*.5
    hoist=SIDING
    for side in (-1,1):
        y=2.311*side
        box(g,69,SAFETY,mid,y,10.938,28.337,.688,1.296)
        box(g,68,RIVET,mid,y,11.623,28.355,.394,.191)
        box(b,68,PEWTER,mid,y,10.283,28.357,.741,.107)
        for j in range(23):
            x=mid+(j-11)*1.236
            box(b,69,RUSSET,x,y+.366*side,10.918,.073,.092,1.374)
        box(g,68,PEWTER,mid,side*2.936,10.616,28.192,.961,.138)
        guard(b,d,(mid-14.093,3.316*side,10.68),(mid+14.094,3.316*side,10.68),1.07,SAFETY)
        for i,x in enumerate((left,right)):
            u=3.876*side
            box(g,68,BEAM,x,u,.782,.761,3.516,.883)
            for a in (-1,1):
                tube(g,68,SLATE,(x-.328,u+1.17*a,.454),(x+.328,u+1.17*a,.454),.363,12)
                for h in (-1,1):
                    tube(b,68,SAFETY,(x+.331*h,u+1.17*a,.454),(x+.396*h,u+1.17*a,.454),.214,10)
            g.beam(69,SAFETY,(x,u,1.076),(x,y,10.661),1.051,.831,(1,0,0))
            g.beam(68,RIVET,(x,u,5.184),(x-(i*2-1)*3.611,y,10.47),.317,.431)
            box(g,68,PEWTER,x,u,1.321,1.239,1.484,.182)
            for j in range(4):
                h=1.477+.334*j
                v=u-.167*side*(h-1.076)
                box(b,69,COAL if j%2==0 else AMBER,x,v,h,1.097,1.044,.197)
            box(b,68,RIVET,x,y,10.072,1.216,1.211,.41)
            box(b,66,LAMP,x+(1-2*i)*1.721,y,10.186,.314,.417,.069)
            footprint(t,x,u,1.249,3.824,0,0,1)
        for i in range(9):
            x=mid+(i-4)*3.16
            b.beam(68,PEWTER,(x-1.572,y,10.684),(x+1.582,-y,10.683),.093,.124,(0.,0.,1.))
        # Cab glass and roof, with a landing and access ladder.
        box(g,68,RIVET,right-1.484,3.518*side,9.064,1.719,1.581,.337)
        box(g,70,GLASS,right-1.484,3.518*side,9.943,1.646,1.447,1.512)
        box(g,69,SAFETY,right-1.484,3.518*side,10.681,1.894,1.668,.166)
        for a in (-1,1):
            for v in (-1,1):
                box(b,68,SLATE,right-1.484+.796*a,3.518*side+.712*v,9.836,.11,.097,1.862)
    for x in (left,right):
        box(g,69,SAFETY,x,.0,1.19,.916,8.143,.532)
        box(g,69,SAFETY,x,.0,8.481,.988,6.229,.553)
        footprint(t,x,.0,1.039,8.374,0,0,1)
        for side in (-1,1):
            g.beam(69,SAFETY,(x,.0,8.538),(x,side*3.498,5.148),.358,.422,(1.,0.,0.))
    ladder(g,b,right-.123,-4.606,1.154,10.614)
    box(g,69,BEAM,hoist,.0,12.137,3.926,5.681,.68)
    box(g,69,SEAWHITE,hoist-1.032,.0,13.112,1.45,3.874,1.381)
    for i in (-1,1):
        x=hoist+.977*i
        tube(g,68,SLATE,(x,-2.081,12.626),(x,2.081,12.626),.411,12)
        box(g,69,TANGERINE,hoist,i*2.933,5.529,2.582,.431,.526)
        box(g,68,SAFETY,x,.0,5.678,.436,6.046,.491)
        for j in (-1,1):
            for k in (-1,1):
                tube(b,68,PEWTER,(x+.253*k,1.874*j,12.573),(x+.091*k,2.562*j,5.843),.034,6)
            box(b,68,BLACK,x,j*2.941,5.168,.217,.22,.254)
            tube(b,68,SLATE,(x,2.61*j,5.944),(x,2.79*j,5.944),.183,12)
            box(d,69,AMBER,x,2.711*j,5.944,.181,.069,.143)
    place(t,(g,b,d),11)
    named(t.sub(mid,-2.723,11.063),'涧 口 站   /   货 运   •   35 t',8.246,.957,'#19353e',style='plain',kind=11)
    sound(t,'Derrick',hoist,.0,8.136,61.,.344,9.,(6,22),pitch=.856)
    t.scene.stats['container_gantries']+=1
    freight.container(t.sub(hoist,.0,2.56),2,435,False)

def centre(y):
    u=np.clip((y-42.)/62.,0.,1.)
    return 60.+(SIDING-60.)*(1.-u*u*(3.-2.*u))

def formation(s):
    """A low intertidal point outside the new platform. Ease the toe
    into the old shore without cutting the old main road or the station."""
    p=s.scene
    h,world,u,v=window(s,(-45.,131.,-116.,116.),31.)
    dist=np.minimum.reduce((pad(u,v,51.,117.,-94.,54.,14.),pad(u,v,-46.,76.,-94.,-81.,5.),
                            pad(u,v,53.,79.,30.,94.,11.)))
    spur,wave=coast_noise(h.shape,769401)
    arg=smooth((dist-2.)/(23.+spur*9.+2.*np.sin(v*.33)))
    influence=1.-arg
    z=s.origin[2]
    top=z-.164+.024*np.cos(.13*u-.47*v)+(.478*wave+.129*np.sin(v*.61+.39*u))*np.sqrt(arg)
    d=np.minimum(abs(u-centre(v)),abs(u-60.))
    ditch=(1.-smooth((d-2.43)/2.96))*smooth((v+74.)/3.471)
    top+=ditch*(z-1.116-top)
    influence[(sample(p.road,world)>51)|(sample(p.roof,world)>0)]=0.
    # The platform remains at the original level. Don't change the
    # old track at the bridge abutment beyond the rail junction.
    influence[(u<52.)&(v>-78.)]=0.
    influence*=1.-smooth((v-99.)/7.83)
    before=h.copy()
    h+=influence*(top-h)
    p.stats['goods_new_land_m2']+=int(((h>.0)&(before<=.0)).sum())*4
    footprint(s,84.,-12.,64.,157.,None,None,1)
    footprint(s,65.3,12.5,15.1,167.,0,0,1)

@lru_cache(None)
def sleeper():
    g,b=Mesh(),Mesh()
    box(g,0,yards.TAUPE,.0,.0,-.844,2.694,.248,.088)
    for j in (-1,1):
        u=GAUGE*j
        box(b,68,IRON,u,.0,-.792,.412,.212,.032)
        for a in (-1,1):
            box(b,68,SCRAP,u+a*.132,.0,-.764,.105,.141,.058)
            tube(b,68,MINERAL,(u+a*.145,.0,-.77),(u+a*.145,.0,-.718),.032,6)
    return g,b

def turnout(s):
    # Start the points on the viaduct side of the run-round. Reuse
    # the last sleepers and clip the crossing nose inside the flangeway.
    points=np.linspace(-69.,104.,281)
    for i in range(0,len(points)-1,32):
        part=points[i:i+33]
        y0=float(np.mean(part))
        x0=centre(y0)
        t=s.sub(x0,y0)
        g,b,d=Mesh(),Mesh(),Mesh()
        for lo,hi in zip(part,part[1:]):
            x=centre(lo)
            x1=centre(hi)
            def pt(u,y,z):return (centre(y)-x0+u,y-y0,z)
            turn=atan2(x-x1,hi-lo)
            if x>62.517:
                for a in (-1,1):
                    v,w=1.412*a,2.113*a
                    g.face(56,MINERAL,[pt(v,lo,-.877),pt(w,lo,-1.583),pt(w,hi,-1.583),pt(v,hi,-.877)],normal=(a,0.,1.))
                g.face(56,MINERAL,[pt(-1.412,lo,-.878),pt(1.412,lo,-.878),
                                    pt(1.412,hi,-.878),pt(-1.412,hi,-.878)],normal=(.0,.0,1.))
                u=s.sub(x,lo,0.,turn)
                a1,a2=sleeper();u.put(a1,11);u.put(a2,1)
            elif x>60.371:
                # Long timbers outside the end of the existing sleepers.
                box(b,6,SCRAP,61.153-x0+(x-60)*.5,lo-y0,-.853,x-60.+.381,.216,.099)
                g.beam(56,MINERAL,pt(.0,lo,-1.093),pt(.0,hi,-1.093),3.61,.416,(1.,0.,0.))
            for a in (-1,1):
                u=GAUGE*a
                if x<60.067:continue
                for mesh,c,z,w,h in ((g,BRUSH,RAIL_Z-.021,.09,.042),
                    (b,MANGANESE,-.739,.043,.063),(b,SCRAP,-.789,.162,.036)):
                    if a<0 and abs(x+u-60.-GAUGE)<.115:continue
                    mesh.beam(68,c,pt(u,lo,z),pt(u,hi,z),w,h,(1.,0.,0.))
                if (86.<lo<91. and a>0) or (97.<lo<100. and a<0):
                    b.beam(68,MANGANESE,pt(u*.808,lo,-.723),pt(u*.808,hi,-.723),.087,.107,(1.,0.,0.))
        t.put(g,10,True);t.put(b,11)
    t=s.sub(60.,98.697)
    g,b=Mesh(),Mesh()
    box(g,68,SLATE,1.894,.0,-.648,.541,1.024,.318)
    box(b,69,TANGERINE,1.894,.0,-.457,.532,.877,.092)
    for a in (-1,1):tube(b,68,PEWTER,(-.724,.331*a,-.758),(1.88,.331*a,-.758),.031,7)
    t.put(g,10,True);t.put(b,1)
    t=s.sub(SIDING,-67.864)
    g,b=Mesh(),Mesh()
    for j in (-1,1):
        x=GAUGE*j
        box(g,68,SCRAP,x,0.,-.073,.17,.217,1.376)
        g.beam(68,SCRAP,(x,.0,.392),(x,-1.323,-.731),.133,.162,(1,0,0))
        tube(b,68,IRON,(x,.0,.147),(x,.384,.147),.157,9)
        tube(b,68,BLACK,(x,.351,.147),(x,.426,.147),.227,11)
    box(g,69,CORAL,.0,.0,.162,2.476,.216,.381)
    for j in range(-3,4):box(b,69,MILK,j*.35,.0,.162,.152,.241,.371)
    cap(b,68,TRIM,.0,.0,.284,.061,.073,.791)
    box(b,66,(.893,.034,.012),.0,.0,1.056,.161,.123,.143)
    t.put(g,10,True);t.put(b,1)
    s.scene.stats['branch_rail_metres']+=174

def driveway(s):
    z=.043
    # A lorry takes a 15 m centreline radius. Make the road the full
    # width through the curve, with paired shoulder lines and drains.
    yards.lane(s.sub(18.486,-88.51),121.086,8.532,z,cutouts=((-59.,5.),))
    curve=[-pi*.5+i*pi/36. for i in range(19)]
    g,b=Mesh(),Mesh()
    def q(a,r=15.,h=.0):return (79.+r*cos(a),-73.51+r*sin(a),z+h)
    for i,(a,c) in enumerate(zip(curve,curve[1:])):
        for m,col,r,w,h in ((8,ASPHALT,15.,4.266,.0),(59,MILK,10.97,.064,.012),
                           (59,MILK,19.03,.064,.012),(59,GOLD,15.,.071,.009)):
            if h==.009 and i%5<2:continue
            v=g if not h else b
            v.face(m,col,[q(a,r-w,h),q(a,r+w,h),q(c,r+w,h),q(c,r-w,h)],normal=(0,0,1))
        for r in (10.734,19.266):
            g.face(0,yards.FERRO,[q(a,r,-.624),q(c,r,-.624),q(c,r),q(a,r)])
        footprint(s,*q(a)[:2],8.587,8.587,1,0,1)
    s.put(g,10,True);s.put(b,1)
    yards.lane(s.sub(94.,-14.61,0.,pi*.5),117.856,8.532,z,cutouts=((34.,11.),(-35.,6.)))
    yards.crossing(s.sub(94.,-49.717,0.,pi*.5),8.532)
    for x in np.arange(-36.,78.,21.233):
        lamp(s.sub(x,-93.211,.041,pi),1,1.169)
        grate(s.sub(x-1.021,-92.611,.046))
    for j in range(6):
        y=-67.126+j*21.033
        lamp(s.sub(89.032,y,.046,pi*.5),1,1.234)
        grate(s.sub(90.047,y-1.093,.046))
    # West walkway begins on the existing platform. The central lane
    # on the transfer apron is reserved for pedestrian circulation.
    yards.jointed(s,52.31,-71.871,4.88,8.825,52,yards.PAVEMENT,.071,2.859)
    yards.jointed(s,65.773,-75.26,26.895,4.476,52,yards.PAVEMENT,.067,2.816)
    yards.jointed(s,80.563,-13.924,17.979,127.781,60,yards.CONCRETE,.048,5.416)
    yards.jointed(s,106.782,-10.518,17.873,121.021,60,yards.CONCRETE,.033,5.794)
    yards.jointed(s,94.061,-13.599,14.01,127.125,60,yards.CONCRETE,.029,6.181)
    footprint(s,94.,-14.61,8.45,117.686,1,0,1)
    b,g=Mesh(),Mesh()
    for a in (-1,1):
        x=78.12+a*1.557
        line(b,x,-76.714,x,48.064,.136,.067,GOLD)
        for y in np.arange(-70.58,44.,8.317):line(b,x-.174,y,x+.174,y,.107,.067,MILK)
        line(b,52.19,-75.26+a*1.772,78.12+1.551*a,-75.26+a*1.772,.132,.091,GOLD)
    # Retaining edges where the graded land slopes into the lower
    # rail bed. No step in the approach or across the yard entrance.
    for k in range(6):
        y=-58.679+19.376*k
        box(g,0,yards.FERRO,71.743,y,-.728,.563,19.376,1.532)
        box(g,0,TILE,71.743,y,-.067,.602,19.376,.247)
        for x in (65.324,87.093):
            box(g,0,yards.FERRO,x,y,-.637,.617,19.376,1.42)
            box(b,68,BRUSH,x,y,.136,.129,19.376,.044)
            for i in range(16):box(b,68,IRON,x,y+(i-7.5)*1.199,.091,.534,.171,.041)
    box(g,0,yards.TAUPE,65.,-71.357,-.773,20.,.636,1.6)
    guard(g,b,(54.679,-72.616,.054),(71.571,-72.616,.054),1.114,IRON)
    guard(g,b,(54.679,-72.616,.054),(54.679,-67.62,.054),1.114,IRON)
    guard(g,b,(71.743,-72.616,.054),(71.743,-55.741,.054),1.114,IRON)
    guard(g,b,(71.743,23.119,.054),(71.743,47.714,.054),1.114,IRON)
    s.put(g,10,True);s.put(b,1)
    for x,y in ((55.369,-76.917),(69.814,-76.947),(75.912,-41.611),(75.312,11.471)):
        lamp(s.sub(x,y,.067,pi),0,1.059)
    wirework.run(s,[(80.417,49.176),(114.912,49.176),(114.912,-69.684),(98.302,-69.684)])
    wirework.run(s,[(80.417,49.176),(72.282,49.176),(72.282,41.618)])
    wirework.booth(s.sub(84.643,-68.917,.052,-pi*.24))
    wirework.reader(s.sub(89.382,-65.843,.047),True,True)
    for y in (-71.582,-68.393,-65.29):
        bollard(s.sub(80.913,y,.046),SAFETY)
    yards.post(s.sub(74.348,-66.751,.062),'涧口铁路货场','JIANKOU   /   DEPOT','#164754')
    yards.post(s.sub(88.574,-69.134,.051),'货运查验','SECURITY','#26454a')
    measured_path(s,'goods_lorry',[(-48.,-88.51,.057),(-41.611,-88.51,.057)]+
                       [q(a,15.,.014)for a in curve]+[(94.,40.23,.057)],True)
    measured_path(s,'goods_walk',[(52.31,1.836,.063),(52.31,-75.26,.077),(78.12,-75.26,.064),
                      (78.12,-67.017,.056),(78.12,42.64,.056)],True)
    landmark(s,'涧口铁路货场',78.12,-67.017,.063)
    sound(s,'Quay',111.1,36.12,1.732,73.,.196,8.)
    sound(s,'Mill',71.22,-46.41,.279,51.,.179,5.,(6,21),gap=(7.,22.),pitch=.73)

def shipments(s):
    hangars.depot(s.sub(101.032,21.239,.012,-pi*.5),'涧口  ·  站台零担仓库',('01 / 拆箱','02 / 中转','03 / 到货','04 / 配送'),
                  2,13.454,8.137,(),(1,))
    hangars.depot(s.sub(101.034,-25.773,.012,-pi*.5),'涧口  ·  铁路快运',('05 / 快件','06 / 冷链','07 / 配载','08 / 出库'),
                  3,13.454,8.137,(),(0,))
    for i in range(2):
        u=s.sub(101.032,21.239 if not i else -25.773,.062,-pi*.5)
        for j in (1,2):
            r=u.sub(8.137*(j-1.5),9.545)
            freight.rack(r,2,i+j)
        for j in range(4):
            for a in (-1,1):
                if j==3 or (i==1 and j==2 and a<0):continue
                freight.pallet(u.sub(8.137*(j-1.5)+a*1.872,5.747,.0,j*.487),1+(i+j)%3)
        freight.truck(u.sub(12.205,5.844),3 if i else 2,'铁路快运   ·   涧口站')
        spot(u,3.113,2.707,-88.,6,.011,DAILY,TALK)
        spot(u,1.632,2.077,112.,5,.013,DAILY,CHAT)
        q=-12.205 if not i else -4.069
        measured_path(u,'goods_shed_'+str(i),[(q,-7.062,-.012),(q,-.376,.008),(q,3.492,.012)],True)
    for j,y in enumerate((-58.978,-51.784,-44.317,-37.177,-30.117,6.704,13.648,21.724,28.178,35.099)):
        for k in range(1+(j%3!=1)+(j in (2,3,8))):
            freight.container(s.sub(82.947,y,.066+2.596*k,pi*(j%2)),(j+3*k)%5,97+j*4+k,k==0)
    t=s.sub(109.,-59.111,.047)
    freight.truck(t,3,'铁路快运   ·   涧口站')
    freight.truck(t.sub(-5.54,-.217,.0,pi),1)
    freight.forklift(s.sub(82.378,-20.954,.058,-.837),0,1)
    freight.forklift(s.sub(106.,-4.362,.057,.351),1,3)
    for j in range(6):
        freight.pallet(s.sub(73.474,-33.617+j*2.216,.058,.297*sin(j*2.1)),j%3)
    for x,y,a,k in ((84.,-23.686,130.,6),(74.254,17.312,143.,5),
          (77.153,-41.461,175.,5),(72.861,-54.352,-171.,6),(88.126,-65.432,-88.,9)):
        spot(s,x,y,a,k,.059,DAILY,TALK if k%2 else CHAT)
    for x,y,u,v in ((78.981,-48.311,78.983,-8.614),(77.627,44.971,77.627,21.964),
                    (99.192,29.147,99.192,3.521),(89.171,-36.614,89.171,-14.851)):
        walk(s,x,y,u,v,.055,6)
    sound(s,'Chiller',108.671,-21.236,2.371,31.,.224,6.)
    sound(s,'Trestle',69.624,-17.321,1.613,55.,.163,5.,(6,22),gap=(23.,51.),pitch=.817)
    s.scene.stats['freight_terminals']+=1

def terminal(p):
    s=p.sites[3][1]
    formation(s)
    driveway(s)
    turnout(s)
    for j in range(7):
        freightcar(s.sub(SIDING,-52.+14.*j,RAIL_Z+.685),j)
    traveller(s.sub(.0,-13.187,.063))
    shipments(s)
