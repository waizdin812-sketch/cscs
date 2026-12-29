"""District police counters and Beizhu public services annex.
The patrol lanes, entrances and opening arcs come from PoliceRoads.
"""
import sys
from pathlib import Path
from citywork import *
from shopfit import indoor,till
from visitors import spot,walk,TALK,ALL
from medical import gallery,soffit
from terminal import seats
from fleet import response
from civic import desk
from scipy.spatial import cKDTree

NAVY=(.016,.038,.119)
INK='#162d59'
PAPER=(.784,.749,.694)

def wallbadge(s,x,y,z,size):
    g=Mesh()
    outline=[(-.509,.37),(-.18,.476),(0.,.594),(.18,.476),(.509,.37),
             (.448,-.148),(.31,-.376),(0.,-.607),(-.31,-.376),(-.448,-.148)]
    for j,(r,c) in enumerate([(1.,GOLD),(.892,NAVY)]):
        g.face(59,c,[(x+a*size*r,y-.018*j,z+b*size*r) for a,b in outline],normal=(0,-1,0))
    for i in range(8):
        a=i*pi/4
        v=(x,y-.041,z)
        g.face(20,GOLD,[v,(x+.129*size*cos(a-.697),y-.049,z+.129*size*sin(a-.697)),
                        (x+.349*size*cos(a),y-.036,z+.349*size*sin(a)),
                        (x+.129*size*cos(a+.697),y-.049,z+.129*size*sin(a+.697))],normal=(0,-1,0))
    tube(g,20,BRUSH,(x,y-.036,z),(x,y-.057,z),.121*size,9)
    s.put(g,1)

def fixture(s,district):
    # A double-sided flag visible from the side street without obscuring
    # the older address over the moving door and its handle reader.
    g=Mesh()
    x=-4.566 if district.urban else -3.862
    for z in (2.921,3.543):
        box(g,20,BRUSH,x,-4.917,z,.087,1.687,.07)
    box(g,59,NAVY,x,-5.007,3.249,.178,1.393,.876)
    for a in (-1,1):
        s.scene.atlas.label(g,'110',(x+a*.097,-5.007,3.256),1.272,.716,INK,'#ecebdb',(a,0,0),'plain','POLICE')
    box(g,66,LAMP,x,-5.012,2.817,.165,1.297,.05)
    wallbadge(s,-x,-4.342,2.993,.529)
    if district.urban:
        for k in range(2):
            fan(g,3.874,-3.984,3.674+2.941*k,1.177)
        cap(g,20,BRUSH,4.485,-3.959,3.419,.088,.108,5.754)
    s.put(g,1)

@indoor
def pavilion(s):
    g,b=Mesh(),Mesh()
    a=5.712;length=8.509
    cap(g,22,TILE,0.,length*.5,-.46,a*2+.38,length+.429,.496)
    door(g,b,51,PAPER,0,0,.036,2.547,NAVY)
    for sign in (-1,1):
        left,right=sorted((1.2735*sign,a*sign))
        wall(g,0,TILE,left,left+.314,0)
        wall(g,0,TILE,right-.314,right,0)
        window(g,b,51,PAPER,left+.314,right-.314,0,0,.428,2.892,-1,NAVY)
        box(g,51,COOL,sign*a,length*.5,H*.5,.261,length,H)
        cap(g,0,STONE,sign*a,length*.5,.002,.346,length,.438)
        for j in range(4):box(b,59,BLUE,sign*a,j*2.497+.351,1.825,.429,.31,3.65)
        cap(g,59,NAVY,sign*5.3,-.986,-.073,.27,.339,3.379)
        box(b,66,LAMP,sign*3.597,-.869,3.029,1.813,.233,.113)
        box(b,20,BRUSH,sign*5.308,-.987,.316,.367,.412,.377)
        box(b,59,GOLD,sign*5.306,-.986,.671,.291,.353,.108)
    wall(g,51,PAPER,-a,a,length)
    cap(g,0,TILE,0.,length*.5,H-.185,a*2+.316,length+.46,.263)
    cap(g,59,NAVY,0.,-.99,3.086,12.119,2.241,.467)
    box(b,59,GOLD,0,-2.113,3.103,12.157,.095,.062)
    box(g,59,NAVY,0,length-.142,2.02,9.491,.197,2.935)
    desk(g,b,.04,5.987,7.827,NAVY)
    soffit(b,0.,4.179,11.379,8.48,3.389)
    for i in (-1,0,1):
        x=i*2.64
        box(b,59,COOL,x+.86,5.947,1.407,.053,.973,.731)
        spot(s,x,6.861,-90.,1 if i else 2,z=.061,hours=ALL)
        named(s.sub(x,5.717,2.683),['01   受理','02   咨询','03   寻物'][i+1],2.449,.486,INK,style='plain')
        for a1 in (-1,1):
            box(b,20,BRUSH,x+a1*1.022,5.763,3.044,.028,.026,.838)
        box(b,67,WHITE,x,4.528,3.301,1.176,.458,.086)
    named(s.sub(0,8.234,1.963),'为民服务    /    PUBLIC SERVICES',6.248,.764,INK,style='plain')
    for i in (-1,1):seats(s.sub(i*4.652,2.339,.048,-i*pi/2),4,2,10 if i>0 else 1)
    spot(s,.137,5.064,91.,z=.069,clip=TALK)
    spot(s,-2.631,4.887,87.,z=.069)
    named(s.sub(0,-2.169,3.339),'警务服务站     /     24 h',7.112,.964,INK,style='plain')
    wallbadge(s,-4.172,-2.179,3.327,.714)
    parapet(g,PAPER,0.,length*.5,H+.079,a*2+.413,length+.428,.465)
    for x in (-3.218,-1.762,1.932):fan(b,x,4.563,H+.523)
    s.put(g,10,True);s.put(b,3)
    footprint(s,0,length*.5,11.626,length+.36,0,1,1)
    footprint(s,0,1.997,2.137,5.812,3)
    s.scene.destination('北铸警务服务站',s,0.,1.457,.099)

COOL=(.757,.743,.681)

def equipment(s):
    # A tapered, braced communications mast and access cage.
    g,b=Mesh(),Mesh()
    for i in range(3):
        a=i*2*pi/3;a1=(i+1)*2*pi/3
        def pt(t,z):return ((.691-z*.046)*cos(t),(.691-z*.046)*sin(t),z)
        tube(g,20,BRUSH,pt(a,0),pt(a,10.44),.083,8,.031)
        for j in range(9):
            tube(b,20,BRUSH,pt(a,j),pt(a1,j),.026,5)
            tube(b,20,BRUSH,pt(a,j),pt(a1,j+1),.021,5)
        tube(g,20,ALLOY,pt(a,9.416),(cos(a)*.573,sin(a)*.573,9.417),.048,6)
        tube(g,59,LINEN,(cos(a)*.573,sin(a)*.573,8.215),(cos(a)*.573,sin(a)*.573,10.443),.129,8,.097)
    tube(g,20,BRUSH,(0,0,9.912),(0,0,14.489),.097,8,.028)
    tube(g,12,(1.,.021,.014),(0,0,14.474),(0,0,14.69),.094,7)
    s.put(g,11);s.put(b,1)

def services(p):
    sys.path.append(str(Path(__file__).resolve().parents[1]/'IslandBorough'))
    from plots import Blocks
    book=Blocks(p.data/'Lanwan/PoliceRoads.bin')
    patrol=cKDTree(np.vstack([path[:,:2] for door,path in book.routes]))
    for block in book.plots:
        if block.role!=4:continue
        fixture(Local(p,block.p,block.angle),block)
        p.stats['precinct_signs']+=1
    s=Local(p,(2050.,235.,8.16),pi/2-.04)
    gallery(s,False)
    pavilion(s.sub(30.734,15.16))
    equipment(s.sub(30.,21.483,3.754))
    g,b=Mesh(),Mesh()
    # Preserve the gate exits at local X=0 and Y=-19.5. Keep the old duty officer.
    cap(g,52,CURB,30.781,11.933,-.292,13.733,6.344,.313)
    cap(g,52,CURB,22.724,6.897,-.318,2.737,16.422,.339)
    for x in (25.498,35.781):
        plantbed(s.sub(x,10.051,.018),2.602,4.81,4)
        bench(s.sub(x,11.339,.016,pi),2.199)
    cap(g,8,ASPHALT,30.516,2.06,-.314,14.273,22.18,.306)
    for j in range(3):
        x=26.431+j*3.985
        response(s.sub(x,1.861,.002,0. if j!=1 else pi),False)
        for a in (-1,1):
            line(b,x+1.577*a,-1.486,x+1.577*a,5.363,.111,.011)
        line(b,x-1.57,5.324,x+1.565,5.324,.11,.011)
        cap(b,0,STONE,x,4.641,-.013,1.734,.189,.139)
        for a in (-1,0,1):
            box(b,59,GOLD,x+a*.569,4.638,.123,.341,.193,.033)
    for x in (24.286,36.621):
        lamp(s.sub(x,6.298,-.007),1,.863)
        bollard(s.sub(x,-1.948,-.007),NAVY)
    for x in (23.691,30.591,37.223):cap(g,20,BRUSH,x,6.319,0.,.157,.164,3.266)
    cap(g,59,NAVY,30.541,6.316,2.856,13.547,.284,.653)
    named(s.sub(30.544,6.133,3.121),'巡逻车专用    /    PATROL',6.421,.635,INK,style='plain')
    for a in (1,-1):
        bollard(s.sub(a*5.41,-6.663,-.045),NAVY)
    wallbadge(s,0.,1.059,11.711,3.048)
    named(s.sub(0.,1.16,9.022),'澜湾警察局',9.386,1.466,INK,style='plain',kind=11)
    spot(s,27.83,-.427,110.,1,z=.017,hours=ALL)
    walk(s,22.989,-5.171,33.818,-5.227,.015,2)
    walk(s,22.69,.163,22.748,12.795,.039)
    walk(s,25.166,12.969,34.824,13.112,.039)
    s.put(g,10,True);s.put(b,1)
    pts=[s.xy(x,y) for x in np.arange(24.,37.351,.45) for y in np.arange(-1.99,24.1,.45)]
    closest=patrol.query(pts)[0]
    print('precinct route clearance',round(min(closest),2),pts[np.argmin(closest)])
    assert min(closest)>3.
    p.stats['city_police']+=1
