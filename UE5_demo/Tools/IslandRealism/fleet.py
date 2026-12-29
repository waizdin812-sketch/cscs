"""Service vehicles seen at kerb height. Local -Y faces the street."""
from citywork import *
from shopfit import indoor

CHINA=(.773,.79,.771)
FIRE=(.646,.027,.016)
INK=(.011,.02,.028)
FROST=(.102,.164,.199)
ROYAL=(.02,.061,.341)
STEEL=(.336,.351,.344)
TYRE=(.018,.017,.016)
AMBER=(.88,.293,.01)

def mould(g,c,profile,m=59,rad=.14):
    # Sections along Z, specified as (height, half-width, nose, tail).
    def contour(h,w,y,t):
        r=min(rad,.42*w,.37*(t-y))
        return [(s*(w-r+r*cos(a)),(t-r+r*sin(a) if end else y+r+r*sin(a)),h)
                for s,end,arc in ((1,0,[-pi/2,0]),(1,1,[0,pi/2]),(-1,1,[pi/2,0]),(-1,0,[0,-pi/2]))
                for a in np.linspace(*arc,4)]
    rows=[contour(*q) for q in profile]
    i=g.start(m)
    for row,nextrow in zip(rows,rows[1:]):
        for j in range(len(row)):
            g.face(m,c,[row[j-1],row[j],nextrow[j],nextrow[j-1]])
    g.curve(m,i,.45)
    for row,d in ((rows[0],-1),(rows[-1],1)):
        g.face(m,c,row,normal=(0,0,d))

def tyre(b,a,x,y,r):
    def pt(u,k=0.,l=0.):return ((x+u)*a,y+k,r+l)
    tube(b,59,TYRE,pt(-.168),pt(.069),r,18)
    tube(b,59,TYRE,pt(.069),pt(.103),r,18,r*.884)
    tube(b,20,STEEL,pt(.088),pt(.112),r*.657,18)
    tube(b,59,INK,pt(.109),pt(.119),r*.586,18)
    tube(b,20,ALLOY,pt(.114),pt(.148),r*.241,9)
    for i in range(7):
        t=i*2*pi/7
        b.beam(20,BRUSH,pt(.139),pt(.119,.601*r*cos(t),.601*r*sin(t)),.043,.02,(1.,0.,0.))
    for i in range(12):
        t=i*pi/12;u=(i+1)*pi/12
        b.beam(59,TYRE,pt(.045,1.081*r*cos(t),1.081*r*sin(t)),
               pt(.045,1.081*r*cos(u),1.081*r*sin(u)),.101,.049,(1,0,0))

def cab(g,b,r,w,long):
    nose=-2.749 if long else -2.431
    tail=-.289 if long else 1.63
    top=2.141 if long else 1.586
    belt=1.237 if long else .928
    bonnet=nose+(1.034 if long else 1.228)
    brow=bonnet+(.58 if long else .673)
    aft=tail if long else tail-.68
    mould(g,CHINA,[(.239,w-.204,nose+.144,tail-.059),(.36,w-.091,nose+.041,tail),
                    (belt*.745,w-.037,nose,tail),(belt-.038,w-.052,bonnet-.24,tail),(belt,w-.084,bonnet,tail)])
    mould(g,INK,[(belt,w-.087,bonnet-.019,tail-.031),(top-.138,w-.159,brow,aft),(top-.101,w-.172,brow+.061,aft-.02)],m=20)
    mould(g,CHINA,[(top-.127,w-.146,brow-.014,aft+.015),(top-.052,w-.176,brow+.06,aft-.039),
                  (top,w-.252,brow+.164,aft-.096)])
    # Sealed wraparound screen, wiper arms and the rain gutters either side.
    for a in (-1,1):
        c=FIRE if long else ROYAL
        g.beam(59,CHINA,(a*(w-.114),bonnet+.033,belt-.02),(a*(w-.172),brow+.044,top-.074),.085,.103,(1,0,0))
        x=a*(w-.093)
        for y in ([tail-.136] if long else [.117,tail-.131]):
            b.beam(59,CHINA,(x,y,belt-.042),(a*(w-.16),min(y,aft-.096),top-.093),.083,.083,(1,0,0))
        b.beam(9,INK,(a*.113,bonnet-.022,belt+.008),(a*.591,bonnet+.042,belt+.096),.043,.024)
        b.beam(20,INK,(x,bonnet+.262,belt+.074),(a*(w+.107),bonnet+.342,belt+.124),.051,.053)
        box(g,59,INK,a*(w+.117),bonnet+.332,belt+.159,.231,.158,.219 if long else .138)
        box(b,20,STEEL,a*(w+.117),bonnet+.419,belt+.168,.211,.02,.179 if long else .109)
        box(b,20,IRON,a*(w-.047),-.566,belt-.144,.047,.193,.042)
        box(b,59,c,a*(w-.04),(bonnet+tail)*.5,belt-.31,.042,tail-bonnet-.073,.168)
        y=tail-.08 if long else .068
        box(b,59,ASH,a*(w-.04),y,(belt+.28)*.5,.023,.021,belt-.26)
        box(b,59,IRON,a*(w-.096),(bonnet+tail)*.5,.319,.143,tail-bonnet+.22,.108)
        box(b,20,STEEL,a*.711,nose+.01,.69,.421,.086,.203)
        for j in (-1,1):
            tube(b,59,WHITE,(a*.689+j*.094,nose,.705),(a*.689+j*.094,nose-.043,.705),.083,11)
        box(b,59,AMBER,a*(w-.172),nose-.024,.824,.184,.057,.057)
        box(b,59,INK,a*.732,nose-.026,.419,.39,.062,.097)
    cap(g,59,INK,0,nose+.008,.275,w*1.77,.177,.231)
    box(g,59,INK,0,nose+.012,.698,1.026,.077,.389)
    for j in range(5):box(b,20,STEEL,0,nose-.031,.56+j*.069,1.003,.032,.028)
    box(b,20,WHITE,0,nose-.092,.395,.447,.021,.156)
    tube(b,20,ALLOY,(0,nose-.047,.73),(0,nose-.084,.73),.072,9)
    for side in (-1,1):
        box(b,20,INK,side*.438,brow+.24,top+.041,.068,.198,.108)
        box(g,59,FIRE if side>0 else ROYAL,side*.412,brow+.24,top+.131,.51,.297,.135)
        for j in range(4):
            cap(b,20,WHITE,side*(.243+.105*j),brow+.087,top+.109,.049,.009,.051)
    box(g,59,INK,0,brow+.24,top+.067,1.433,.322,.055)
    box(g,59,CHINA,0,brow+.24,top+.144,.319,.316,.115)
    return top

@indoor
def response(s,van=True):
    g,b,hull=Mesh(),Mesh(),Mesh()
    w=1.064 if van else 1.023
    radius=.381 if van else .349
    front=-1.737 if van else -1.48
    rear=1.636 if van else 1.432
    top=cab(g,b,radius,w,van)
    for a in (-1,1):
        tyre(b,a,w-.058,front,radius)
        tyre(b,a,w-.058,rear,radius)
    if van:
        mould(g,CHINA,[(.356,.962,-.347,2.728),(.561,1.08,-.369,2.813),(2.409,1.078,-.373,2.803),
                         (2.583,1.038,-.35,2.71),(2.694,.934,-.307,2.606)])
        for a in (-1,1):
            x=a*1.083
            for z,d,c in [(.628,.052,FIRE),(.994,.187,FIRE),(2.301,.097,FIRE),(2.389,.033,AMBER)]:
                box(g,59,c,x,1.218,z,.014,2.887,d)
            for j in (-1,1):
                box(b,59,FIRE,x,1.983,1.761,.027,.691 if j==1 else .213,.211 if j==1 else .684)
            box(b,20,INK,x,.337,1.718,.035,1.028,.677)
            box(b,20,FROST,x*1.012,.337,1.72,.018,.953,.591)
            s.scene.atlas.label(b,'120   /   急救中心',(x*1.013,1.508,1.293),1.757,.273,'#efeceb','#b52116',(a,0,0),'plain')
            box(b,59,INK,a*.483,2.816,1.437,.923,.023,1.914)
            box(b,59,CHINA,a*.483,2.833,1.437,.892,.023,1.878)
            box(b,20,INK,a*.483,2.859,1.823,.733,.051,.684)
            box(b,59,FIRE,a*.483,2.864,1.097,.89,.059,.221)
            box(b,59,FIRE,a*.941,2.826,.901,.102,.081,.538)
            box(b,20,IRON,a*.079,2.878,1.296,.067,.074,.287)
            for y in (.037,2.387):
                box(b,59,ROYAL,x,y,2.506,.072,.332,.093)
        box(g,59,IRON,0,2.788,.412,2.024,.331,.122)
        box(b,20,STEEL,0,1.88,2.704,1.153,.827,.118)
        cap(hull,32,BLACK,0,1.173,.196,2.112,3.314,2.398)
        cap(hull,32,BLACK,0,-1.526,.185,1.929,2.314,1.066)
        cap(hull,32,BLACK,0,-.888,.592,1.806,1.139,1.556)
    else:
        mould(g,CHINA,[(.263,.817,.952,2.217),(.391,.929,.911,2.412),
                       (.781,.954,1.302,2.421),(.921,.908,1.585,2.299)])
        for a in (-1,1):
            s.scene.atlas.label(b,'巡   警',(a*1.01,-.612,.674),.839,.229,'#102d67','#fffddf',(a,0,0),'plain')
            box(b,59,FIRE,a*.621,2.412,.682,.56,.124,.129)
            box(g,59,ROYAL,a*.95,1.672,.613,.041,.964,.157)
            box(b,20,IRON,a*.25,2.341,.272,.152,.243,.087)
        box(b,20,BLACK,0,2.423,.466,1.698,.078,.119)
        box(b,20,WHITE,0,2.467,.565,.452,.038,.153)
        cap(hull,32,BLACK,0,0,.171,1.941,4.74,.734)
        cap(hull,32,BLACK,0,.148,.827,1.781,2.454,.747)
    s.put(g,1);s.put(b,3);s.put(hull,21,True)
    footprint(s,0,0,2.298,5.53 if van else 4.8,0)
    s.scene.stats['emergency_vehicles']+=1
