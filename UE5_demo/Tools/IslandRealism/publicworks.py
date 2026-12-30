"""Surveyed lots along existing streets, shared by civic and utility buildings.

A parcel's -Y axis points to its road. Keep navigable points, frontage
geometry, NPC coordinates and entrance verification in one local frame.
"""
from gardencourt import *
from acoustics import post as sound
from math import radians,degrees
from visitors import OFFICE
import shopfit,produce
from region import Local
# Label, centre, finish level, nearest road edge, half-extents.
# Each rectangle was chosen inside an empty inscribed circle. The gate
# and driveway run to a sampled point within the road, not just its verge.
LOTS={
 'laurel':('明湾里',2036.,1292.,7.206,2031.,1249.,28.5,25.5),
 'sprout':('朝晖',2150.,1292.,7.468,2186.,1265.,28.,25.),
 'branch':('银桂路',2120.,110.,8.157,2120.,149.,27.5,22.5),
 'trade':('涧口职业园',1499.,11.,10.931,1441.,-7.,48.,41.5),
 'breakwater':('西汀海防',-778.,2732.,6.056,-762.,2681.,32.5,31.5),
 'slip':('东岬船舶',2828.,798.,8.727,2787.,655.,43.,39.),
 'relief':('海峡应急中心',1415.,1274.,10.524,1473.,1270.,39.,35.),
 'field':('榕河农事社',-352.,1904.,12.748,-327.,1974.,61.,55.5),
 'fishpond':('榕河鲜品',-232.,2141.,5.736,-301.,2188.,51.,45.5),
 'reuse':('西汀再生站',-790.,2375.,6.061,-738.,2375.,29.5,27.),
 'treatment':('南埠公用事业',878.,2225.,5.271,845.,2165.,34.,29.),
 'supply':('鹭溪自来水',11.,1649.,9.336,-24.,1599.,48.,43.),
 'wind':('桥西清洁能源',596.,-124.,6.902,650.,-160.,42.,37.),
 'signal':('南风渡观测站',1730.,2054.,7.139,1711.,2094.,24.,24.),
 'seawater':('天鹅岛淡化厂',1658.,2003.,5.962,1666.,2064.,39.,34.),
}
MOSS=(.069,.156,.103)
OLIVE=(.354,.397,.172)
REDWOOD=(.431,.151,.061)
HARBOR=(.034,.149,.207)
SLATE=(.164,.184,.193)
MAGNOLIA=(.669,.646,.547)
AMETHYST=(.229,.137,.279)
BEIGE=(.553,.442,.28)
MANGO=(.918,.413,.061)
COBBLE=(.316,.322,.316)
CEMENT=(.42,.404,.378)

def frame(p,key):
    _,x,y,z,r,t,w,d=LOTS[key]
    return Local(p,(x,y,z),atan2(y-t,x-r)-.5*pi)

def widths(key):return LOTS[key][-2:]

def landmark(s,title,x,y,z=.091):
    """Search pin on the public apron. Validate both baked walk layers."""
    p=s.scene
    if not hasattr(p,'service_start'):p.service_start=len(p.destinations)
    p.destination(title,s,x,y,z)
    p.stats['public_place_pins']+=1

def measured_path(s,tag,rows,reverse=False):
    trace(s,tag,rows)
    if reverse:trace(s,tag+'_return',rows[::-1])

def outline(s,x,y,w,d,h):
    xy=np.array([s.xy(x+i*w,y+j*d) for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))])
    s.scene.blocks.append(np.rint(np.r_[h,xy.ravel()]*100).astype('<i4'))
    footprint(s,x,y,w,d,0,1,1)

def parcel(p,key,drive=True,width=8.42,fenced=True,entry=True,opening=None,crest=None):
    title,x,y,z,r,t,w,d=LOTS[key]
    s=frame(p,key)
    road=-hypot(x-r,y-t)-2.227
    # Kilns and graves are original three-dimensional ruins without
    # ordinary street addresses. Neither is in the old building raster.
    for centre,avoid in (((2834.,692.),24.),((-460.,1322.),29.)):
        cx,cy=s.local(np.asarray(centre))
        plot_gap=hypot(max(.0,abs(cx)-w),max(.0,abs(cy)-d))
        road_gap=hypot(max(.0,abs(cx)-.5*width),max(.0,road-cy,cy+d))
        assert min(plot_gap,road_gap)>avoid,(key,centre,plot_gap,road_gap)
    # Some shop rows are spawned by the district at run time. They have
    # no pixels in the baked roof mask. Include those lots and all three
    # editions of the housing plans before grading a street.
    if hasattr(p,'rural_plans'):
        import backstreets
        if not hasattr(p,'civic_reserve'):
            plots,_=backstreets.streets(p)
            plots+=[('v',row[0],*row[5:8]) for houses,_ in p.rural_plans.values() for row in houses]
            p.civic_reserve=([(id_,title)for id_,title,*_ in plots],np.asarray([q[2:4] for q in plots]))
        titles,xy=p.civic_reserve
        local=s.local(xy)
        setback=np.linalg.norm(np.maximum(abs(local)-(w,d),0.),axis=1)
        drivegap=np.linalg.norm(np.column_stack((np.maximum(abs(local[:,0])-width*.5,0.),
                  np.maximum.reduce((local[:,1]+d,road-local[:,1],np.zeros(len(xy)))))),axis=1)
        for idx in np.flatnonzero(np.minimum(setback,drivegap)<18.):
            prefix,building=titles[idx]
            clearance=10.5 if prefix.startswith('b') else 7. if prefix.startswith('v') else 8.5
            assert min(setback[idx],drivegap[idx])>=clearance,(key,building,local[idx],setback[idx],drivegap[idx])
        p.stats['reserved_frontage_checks']+=len(xy)
    ground(s,-w,w,-d,d,12.318)
    if entry:
        walkin(s,'approach_'+key,-d+.092,road,width,drive,crest)
        for side in (-1,1):
            x=side*(width*.5-.423)
            for v in np.arange(-d-3.413,road+1.617,-13.67):
                alt=height(p.h,s.xy(x,float(v))[None,:])[0]-z+.082
                lamp(s.sub(x,float(v),alt,side*pi*.5),int(drive))
        # A pair of short bollards at the edge of the gate leave the centre
        # open to a delivery van. The traffic marks follow the local slope.
        for q in (-1,1):
            bollard(s.sub((width*.5-.516)*q,-d+.573,.066),CIDER if drive else SLATE)
    if fenced:
        gap=width*.5+.56 if opening is None else opening
        a,b=w-.37,d-.372
        fence(s,[(-gap,-b),(-a,-b),(-a,b),(a,b),(a,-b),(gap,-b)],1 if not drive else 0)
    if entry:
        # Two inset faces are readable on the approach and on the way out.
        q=s.sub(-width*.5-2.596,-d+.023,.08)
        g=Mesh()
        box(g,0,COBBLE,.0,.0,.727,3.991,.613,1.583)
        box(g,53,MAGNOLIA,.0,.0,1.531,4.098,.721,.149)
        q.put(g,10,True)
        named(q.sub(.0,-.331,1.027),title,3.556,.671,'#223532' if not drive else '#233241',frame=GRANITE,style='plain')
        footprint(q,.0,.0,4.149,.836,0)
        sound(q,'Rustle' if not drive else 'Rubber',.0,-1.,.782,23.,.142,3.,pitch=.97+.084*sin(z))
    p.stats['services_parcels']+=1
    return s

def tree(s,x,y,k,h=6.2,well=True,z=.082):
    t=s.sub(x,y,z)
    if well:
        g=Mesh()
        for i in (-1,1):
            box(g,0,COBBLE,.884*i,.0,.108,.161,1.967,.237)
            box(g,0,COBBLE,.0,.884*i,.108,1.617,.163,.241)
        cap(g,36,FILL,.0,.0,.0,1.66,1.66,.137)
        t.put(g,10,True)
        for i in range(5):
            a=1.257*i
            t.sub(.589*cos(a),.589*sin(a),.091,a+.236*k).put(petal((k+i//4)%5),3)
    t.plant((10,11,12,11)[k%4],.0,.0,.054 if well else -.139,h+.681*sin(2.751*k),k*2.621,11)
    footprint(t,.0,.0,1.75 if well else .934,1.75 if well else .934,0,0,1)

@lru_cache(maxsize=6)
def seatwood(k):
    g,d=Mesh(),Mesh()
    for i in (-1,1):
        x=.814*i
        cap(g,0,GRANITE,x,.0,.0,.132,.45,.474)
        cap(g,68,RAIL,x,.268,.086,.063,.063,.936)
        tube(d,68,RAIL,(x,-.226,.641),(x,.228,.644),.031,8)
        tube(d,68,RAIL,(x,-.216,.438),(x,-.226,.641),.027,7)
    for j in range(6):
        c=tint((REDWOOD,BEIGE,RAIL)[k%3],.87+.198*sin(j*1.64+k))
        box(g,6,c,.0,-.228+j*.088,.462,2.119,.075,.065)
        if j<4:box(g,6,c,.0,.217,.67+j*.093,2.119,.047,.079)
        for i in (-1,1):
            box(d,68,BRUSH,.821*i,-.228+j*.088,.496,.01,.01,.007)
    return g,d

def bench(s,k=0,people=0):
    g,d=seatwood(k%3)
    s.put(g,10,True);s.put(d,3)
    footprint(s,.0,.0,2.021,.683,0)
    for i in range(people):
        spot(s,-.524+.941*i,-.183,-88.+3.*i,-1,.028,DAILY,CHAT if people>1 else SEATED)

def avenues(s,x,y,w,k,z=.071):
    """Plant and protect a strip of rough ground on the outside of a walk."""
    t=s.sub(x,y,z)
    border(t,w,2.631,k%5)
    n=max(1,round(w/7.92))
    for i in range(n):
        xx=w*((i+.5)/n-.5)
        t.plant(10+(i+k)%3,xx,.378,.15,5.646+.691*sin(k+i*2.713),i+k,11)
    if w>12.6:lamp(t.sub(w*.5-.413,-1.56),0)

def verify(p):
    if not hasattr(p,'service_start'):return
    from littoral import islands
    rows=[]
    for variant in ('Lanwan','Classic'):
        old=p.cost if variant=='Lanwan' else np.fromfile(p.data/variant/'Route.bin','u1').reshape(4096,4096)
        cost=np.where(p.nav==255,old,p.nav)
        labels,main,_=islands(cost>0)
        for k,(label,x,y,z) in enumerate(p.destinations[p.service_start:],p.service_start+2410):
            r,c=int(y+1024.),int(x+1024.)
            count=int(np.sum(labels[r-1:r+2,c-1:c+2]==main))
            distance=hypot(c-1023.5-x,r-1023.5-y)
            rows.append((variant,k,label,round(x,3),round(y,3),round(z,3),int(labels[r,c]==main),count,round(distance,3)))
    with (p.out.parent/'Facilities.tsv').open('w',encoding='utf8')as f:
        print('layout','pin','title','x','y','z','connected','cells','metres',sep='\t',file=f)
        for row in rows:print(*row,sep='\t',file=f)
    bad=[row for row in rows if not row[-3] or row[-1]>.71]
    print('service reachability',len(rows)-len(bad),'of',len(rows),'failures',bad)
    p.stats['public_place_checks']=len(rows)
    p.stats['public_place_errors']=len(bad)


def lining(s,w,d,height,accent,k,glass):
    """Washable interior faces, timber protection and a recessed grid.

    The outer shell still carries rain streaks. Backing faces are mounted
    inside the existing concrete so door and collision clearances are fixed.
    """
    b=Mesh();g=Mesh()
    cream=((.662,.636,.557),(.683,.644,.536),(.671,.623,.514),(.642,.676,.646))[k%4]
    dado=tuple(.67*np.array(cream)+.33*np.array(accent))
    trim=tuple(.38*np.array(cream)+.48*np.array(accent))
    def run(t,length):
        a=Mesh()
        box(a,69,cream,0.,.0,height*.5,length,.032,height-.042)
        box(a,69,dado,0.,-.022,.572,length,.031,1.149)
        box(a,6 if k%2==0 else 68,trim,0.,-.045,1.146,length,.035,.093)
        box(a,68,SLATE,0.,-.051,.087,length,.052,.182)
        box(a,69,cream,0.,-.054,height-.252,length,.107,.211)
        for i in np.arange(-length*.5+1.242,length*.5,.992 if k%2 else 1.242):
            box(a,68,trim,i,-.041,.643,.008,.01,1.012)
        t.put(a,1)
    for a in (-1,1):
        run(s.sub((w*.5-.15)*a,d*.5,.0,-a*pi*.5),d-.239)
        if not glass and w>5.641:run(s.sub(a*(w*.25+1.142),.179,.0,pi),w*.5-2.48)
    run(s.sub(.0,d-.154),w-.264)
    box(g,69,tint(cream,.78),.0,.177,height*.5+1.654,w-.299,.046,height-3.367)
    h=height-.175
    box(g,69,tint(cream,.91),.0,d*.5,h,w-.276,d-.27,.048)
    # Seams, access hatches and diffusers clear of the pendant lights.
    for x in np.arange(1.211,w-.377,1.211):
        box(b,68,dado,x-.5*w,d*.5,h-.03,.015,d-.358,.013)
    for y in np.arange(.91,d-.354,.91):
        box(b,68,dado,.0,y,h-.03,w-.342,.014,.014)
    for side in (-1,1):
        x=side*w*.118;y=.571*d
        box(b,69,SLATE,x,y,h-.042,.709,.527,.021)
        for j in range(11):
            box(b,68,cream,x,y+(j-5)*.046,h-.074,.71,.026,.048)
        for off in (-.256,.256):box(b,69,cream,x,y+off,h-.081,.785,.059,.082)
        for off in (-.361,.361):box(b,69,cream,x+off,y,h-.086,.061,.482,.072)
    s.put(g,1);s.put(b,3)

def gardenbuilding(s,title,sub,w,d,k,c,bg,roof=False,glass=True,outer=51,height=4.416,pier=4.56):
    """Public frontage in a deep reveal. Use the same clear opening for
    the collision and the map. Equipment is set with the first floor at z=0.
    """
    e=w*.5
    g,b=Mesh(),Mesh()
    s0=s.sub(.0,d*.5)
    outline(s,.0,d*.5,w,d,height+.597)
    floor(s,.0,d*.5,w,d,22,tint(MAGNOLIA,.841),1.319,c,z=.0)
    for a in (-1,1):
        cap(g,outer,CEMENT,a*e,d*.5,-.071,.271,d+.273,height+.147)
        cap(b,1,SLATE,a*(e+.035),d*.5,-.17,.316,d+.232,.846)
        n=max(2,round(d/3.731))
        for j in range(n):
            y=d*(j+.5)/n
            cap(g,53,BEIGE if k==2 else MAGNOLIA,a*(e+.104),y-d/(2*n),-.043,.382,.462,height+.127)
            box(b,68,c,a*(e+.172),y,2.331,.113,d/n-.651,2.929)
            box(b,38,tint(SLATE,.72),a*(e+.241),y,2.332,.061,d/n-.864,2.702)
            for r in (1.038,2.981,3.629):
                box(b,68,c,a*(e+.271),y,r,.087,d/n-.792,.061)
            box(b,68,c,a*(e+.264),y,2.223,.089,.071,2.622)
        # Door has exposed returns under one of three styles of porch.
        x=a*(e+2.117)*.5
        if glass:
            glazing(s.sub(x,.0),e-2.089,3.397,.372,c,1.446,1,True)
        else:
            cap(g,outer,BEIGE if k==2 else MAGNOLIA,x,.0,-.173,e-2.081,.321,3.676)
            cap(b,0,SLATE,x,-.073,.0,e-2.127,.286,.71)
        cap(g,0,GRANITE,a*2.183,.0,.0,.288,.56,3.497)
        if a<0:cap(g,outer,c,.0,.0,3.351,w,.38,height-3.35)
        tube(b,68,SLATE,(a*(e+.157),d-.433,-.024),(a*(e+.147),d-.433,height+.186),.068,8)
        for z in np.arange(.613,height,1.292):
            cap(b,68,BRUSH,a*(e+.148),d-.433,z,.164,.177,.089)
        for i in range(max(2,round((e-1.241)/pier))):
            u=(e-.086-i*pier)*a
            if abs(u)<2.1:continue
            cap(g,1 if k==1 else 53,REDWOOD if k==1 else MAGNOLIA,u,-.096,-.147,.48,.738,height+.241)
            box(b,0,GRANITE,u,-.123,.41,.57,.798,.83)
            box(b,53,CEMENT,u,-.092,height-.137,.63,.828,.342)
            if k in (0,2,3):
                cap(b,68,SLATE,u,-.492,2.121,.211,.142,.773)
                cap(b,66,LAMP,u,-.569,2.211,.161,.13,.614)
    cap(g,outer,MAGNOLIA,.0,d,-.097,w,.274,height+.118)
    box(g,0,SLATE,.0,d*.5,height,w+.87,d+1.,.266)
    for a in (-1,1):
        box(b,68,BEIGE if k==2 else c,.0,d*.5+(d*.5+.497)*a,height+.187,w+.931,.168,.311)
        box(b,68,c,(e+.437)*a,d*.5,height+.19,.22,d+.93,.317)
    if roof:
        rise=min(3.1,.184*d)
        for j in (-1,1):
            y1=d*.5+(d*.5+.648)*j
            for i in range(2):
                x=(i*2-1)*e*.5
                b.beam(55,tint(c,.915+.072*i),(x,y1,height+.326),(x,d*.5,height+.326+rise),
                        e+.857,.157,(1.,0.,0.))
            box(b,68,c,.0,y1,height+.311,w+1.38,.163,.282)
        tube(b,55,SLATE,(-e-.74,d*.5,height+rise+.367),(e+.74,d*.5,height+rise+.367),.139,8)
        for side in (-1,1):
            b.face(51,BEIGE,[(side*(e+.365),-.513,height+.249),(side*(e+.365),d+.513,height+.249),
                    (side*(e+.365),d*.5,height+rise+.272)],normal=(side,0,0))
    else:
        for j in range(2):
            dx=e-2.18-2.168*j
            box(b,68,STEELWORK,dx,d-2.637,height+.641,1.718,2.213,1.017)
            tube(b,68,GRANITE,(dx,d-2.637,height+1.14),(dx,d-2.637,height+1.242),.571,15)
            for n in range(11):
                box(b,68,BRUSH,dx+.098*(n-5),d-2.637,height+1.254,.056,.578+.49*cos((n-5)*.31),.012)
            for m in range(8):box(b,68,BLACK,dx,d-3.748,height+.38+.083*m,1.316,.031,.036)
    span=min(10.231,w-.716)
    box(g,68,c,.0,-.849,3.445,span+1.062,2.299,.217)
    box(b,69,COBBLE,.0,-1.947,3.52,span+1.114,.167,.292)
    for x in np.arange(-span*.393,span*.421,.837):box(b,67,LAMP,x,-1.691,3.323,.231,.201,.047)
    custom=9.416 if k==2 else 7.771 if k==3 else 5.837
    box(b,68,c,.0,-1.674,4.073,min(custom+.246,w),.331,1.086)
    named(s.sub(.0,-1.881,4.103),title,min(custom,w-.412),.981,bg,second=sub,material=68,frame=c,style='plain',kind=11)
    s.put(g,10,True);s.put(b,11)
    portal(s,4.287,c)
    lining(s,w,d,height,c,k,glass)
    shopfit.fixtures(s,w,d,height)
    footprint(s,.0,-.11,w+.313,.59,0,1,1)
    footprint(s,.0,.186,2.063,3.619,2,1,1)
    for a in (-1,1):
        footprint(s,a*e,d*.5,.629,d,.0,1,1)
        grate(s.sub(a*(e-.571),-.877,-.029))
    footprint(s,.0,d,w,.724,0,1,1)

STEELWORK=(.267,.286,.274)

@lru_cache(maxsize=12)
def ribbed(k):
    # Utility lockers with a pressed front, hinges, vents and card label.
    g,d=Mesh(),Mesh()
    c=(SLATE,TEAL,CORAL,HARBOR)[k%4]
    cap(g,68,c,.0,.0,.051,.594,.531,1.906)
    for h in (.52,1.47):
        box(d,69,tint(c,1.137),.0,-.271,h,.549,.023,.896)
        box(d,68,BRUSH,.0,-.299,h+.191,.161,.039,.101)
        box(d,59,CREAM,.0,-.321,h+.192,.117,.009,.061)
        box(d,68,BLACK,.187,-.312,h,.049,.051,.122)
        for j in range(5):box(d,68,COAL,.0,-.291,h-.379+j*.043,.279,.011,.016)
        for i in (-1,1):box(d,68,BRUSH,-.266,-.303,h+.327*i,.026,.041,.08)
    box(g,8,COAL,.0,.0,.043,.55,.512,.086)
    return g,d

def lockers(s,n,k):
    for j in range(n):
        t=s.sub((j-(n-1)*.5)*.606,.0)
        g,d=ribbed((k+j//3)%4)
        t.put(g,10,True);t.put(d,3)
    footprint(s,.0,.0,.606*n,.573,0)

def certify(p):
    verify(p)
    assert p.stats['public_place_checks'] and not p.stats['public_place_errors']
