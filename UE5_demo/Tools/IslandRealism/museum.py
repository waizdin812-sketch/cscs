"""Cape Museum of Art. The east gate, plinth, skylight and foyer share one axis."""
from gardencourt import *
from pathlib import Path
from capepower import profile
import shopfit,wirework
from functools import lru_cache

SITE=(2012.,660.,7.618)
PORPHYRY=(.176,.082,.046)
BRONZE=(.314,.154,.065)
PATINA=(.081,.222,.186)
OBSIDIAN=(.062,.069,.067)
OYSTER=(.673,.627,.514)
SHALE=(.126,.154,.166)
VELVET=(.288,.05,.061)
MARBLE=(.826,.771,.641)
INKSTONE='#252d31'

def mount(s):
    g,b=Mesh(),Mesh()
    levels=[(4.69,-.113),(4.69,.137),(4.39,.137),(4.39,.284),(4.112,.284),(4.112,.437),
            (3.921,.437),(3.921,.602),(3.728,.602),(3.728,.796),(3.696,.867)]
    profile(g,0,GRANITE,levels,56)
    # A square-cut stone step turns into a fluted bronze drum.
    profile(g,60,OBSIDIAN,[(3.664,.821),(3.411,1.183),(3.389,2.202),
                            (3.496,2.387),(3.51,2.576)],64)
    for h,r in ((.88,3.729),(1.247,3.413),(2.228,3.412),(2.526,3.556)):
        profile(b,68,COPPER,[(r-.08,h-.041),(r+.031,h-.041),(r+.045,h+.021),(r-.077,h+.041)],64)
    for j in range(84):
        x,y=cos(j*pi/42.),sin(j*pi/42.)
        b.beam(68,BRONZE,(3.405*x,3.405*y,1.282),(3.391*x,3.391*y,2.196),.049,.041,(x,y,0))
    tube(g,68,BRONZE,(.0,.0,2.519),(.0,.0,2.63),3.54,64)
    s.put(g,10,True);s.put(b,11)
    named(s.sub(.0,-3.517,1.726),'向 海    /    青 铜',3.067,.814,INKSTONE,fg='#e1bb7b',
          second='FACING THE SEA    •    BRONZE',material=68,style='plain')
    # The casting includes its original foot plate. Its world minimum
    # is the upper surface of the cap, without any change of axis scale.
    with np.load(Path(__file__).parent/'Art/CapeFigure.npz',allow_pickle=False)as data:
        v=data['vertices'];tri=data['triangles']
        assert -.003<float(v[:,1].min())<.003 and len(tri)>50000
        s.scene.add(v,tri,68,s.sub(.0,.0,2.627).coord(),11,False)
        s.scene.stats['cape_figure_triangles']=len(tri)
        s.scene.stats['cape_figure_tip_cm']=round(100*(2.627+float(v[:,1].max())))
    footprint(s,.0,.0,9.794,9.794,0,0,1)
    # Radial stone paving, two concentric bronzed seams and narrow uplights.
    for j in range(72):
        a=pi*j/36.;t=s.sub(.0,.0,.0,a)
        t.put(compass(j%4),1)
        if j%6==0:
            t.sub(5.326,.0).put(lens(),1)

@lru_cache(maxsize=4)
def compass(k):
    g=Mesh()
    for i,(r,q,m,c)in enumerate([(4.415,5.897,0,LIMESTONE),(5.921,7.63,22,OYSTER),
         (7.66,7.772,68,COPPER),(7.793,9.022,0,GRANITE),(9.044,9.127,68,COPPER)]):
        arc=pi/36-.002
        def xy(a,d):return (cos(a)*d,sin(a)*d,.017)
        g.face(m,tint(c,1.-.041*k),[xy(.0,r),xy(.0,q),xy(arc,q),xy(arc,r)],normal=(0,0,1))
    return g
@lru_cache(maxsize=1)
def lens():
    g=Mesh()
    tube(g,68,RAIL,(.0,.0,.01),(.0,.0,.047),.177,14)
    tube(g,66,HONEY,(0.,0.,.047),(0.,0.,.056),.129,14)
    return g

def enclosure(s):
    # The sculpture has no intersection with the car lanes. Both gates
    # connect directly to the existing paved street beyond the frontage.
    fence(s,[(-34.,-58.),(-63.,-58.),(-63.,55.),(63.,55.),(63.,-58.),(6.,-58.)],1)
    fence(s,[(-6.,-58.),(-23.,-58.)],1)
    for x in (-34.,-23.,-6.,6.):
        t=s.sub(x,-58.)
        g=Mesh()
        cap(g,0,GRANITE,.0,.0,-.46,1.34,1.359,4.34)
        for z in (.361,2.87,3.83):box(g,68,COPPER,.0,.0,z,1.406,1.406,.126)
        cap(g,66,HONEY,.0,.0,3.888,.989,.989,.38)
        cap(g,68,OBSIDIAN,.0,.0,4.267,1.23,1.23,.148)
        t.put(g,10,True)
        footprint(t,0.,0.,1.642,1.642,0)
    walkin(s,'gallery_entrance',-58.,-89.17,9.817)
    # The parking branch turns onto the same road inside the square.
    walkin(s.sub(-28.5,.0),'gallery_drive',-58.,-91.64,8.61,True)
    g=Mesh()
    cap(g,0,ASH,15.233,-58.612,-.181,14.33,1.207,2.181)
    cap(g,0,SANDSTONE,15.233,-58.612,1.962,14.662,1.314,.28)
    s.put(g,10,True)
    named(s.sub(15.233,-59.267,1.26),'海 岬 城 市 美 术 馆',12.15,1.41,INKSTONE,fg='#edd2a1',
          second='CAPE MUSEUM OF ART',material=68,style='plain',kind=11)
    wirework.booth(s.sub(-37.151,-54.871,.056))
    wirework.reader(s.sub(-31.751,-56.447,.059),True,True)
    yards.post(s.sub(-21.879,-60.17,.0),'停 车 场    P','PARKING',INKSTONE)
    yards.surface(s,-49.,-10.46,20.814,81.391,8,ASPHALT,.043,1)
    yards.surface(s,-39.12,-49.097,29.57,8.711,8,ASPHALT,.049,1)
    yards.surface(s,-28.5,-49.394,8.97,17.633,8,ASPHALT,.053,1)
    yards.surface(s,-49.12,34.62,21.174,9.927,8,ASPHALT,.048,1)
    for side in (-1,1):
        yards.parking(s.sub(-49.+6.884*side,-6.752,.015,-side*pi*.5),25,5.462,2.792,761+side,.689,.041)
        footprint(s,-49.+6.884*side,-6.752,5.616,69.612,0,0,1)
        for i in range(4):
            lamp(s.sub(-49.+10.865*side,-37.1+20.411*i,.0,pi*.5*side),1,1.14)
    promenade(s,-30.,-41.75,36.942,2.993)
    promenade(s,-36.447,2.521,3.217,88.973)
    yards.crossing(s.sub(-49.,-41.75,.008,pi*.5),16.,3.235,.058)
    spot(s,-35.034,-54.614,-56.,9,.077,ALL)
    walk(s,-33.631,-41.96,-11.388,-41.96,.089,4,(8,21))
    trace(s,'gallery_park',[(-28.4,-57.41,.094),(-28.4,-48.231,.104),(-48.816,-48.231,.094),(-48.81,34.77,.088)])

def cloister(t):
    # Covered walk from the garden to the side of the gallery.
    g,b=Mesh(),Mesh()
    for k in range(10):
        y=k*3.39
        for a in (-1,1):
            cap(g,0,GRANITE,1.91*a,y,.0,.391,.412,.537)
            cap(g,6,TEAK,1.91*a,y,.491,.198,.19,2.727)
            b.beam(6,WOOD,(1.91*a,y,2.467),(1.247*a,y,3.079),.139,.16)
        box(g,6,TEAK,.0,y,3.19,4.517,.273,.236)
    for a in (-1,1):box(g,6,TEAK,1.921*a,15.27,3.384,.171,31.626,.193)
    for i in range(67):box(b,4,WOOD,.0,-.733+.481*i,3.579,4.732,.154,.218)
    for d in (5.31,15.72,26.147):
        bench(t.sub(.64,d,.015,-pi*.5),2.169)
    t.put(g,10,True);t.put(b,1)

def avenue(s):
    carpet(s.sub(0.,-28.63),21.471,59.15,1.971)
    mount(s.sub(.0,-25.637,.073))
    for j in range(2):
        a=2*j-1
        promenade(s,21.238*a,-26.,3.38,36.482)
        promenade(s,18.621*a,-6.312,24.16,4.139)
        for i in range(4):
            y=-12.732-i*8.012
            t=s.sub(13.124*a,y,.0,pi*.5)
            border(t,6.53,3.532,i+2*j,a)
            s.plant(11+i%2,17.38*a,y,-.137,6.14+.617*cos(i+a),.617*y,11)
            if i%2==j:lamp(t.sub(-3.909,1.511*a,.0),1,1.124)
        for i in range(3):
            t=s.sub(a*9.181,-47.826+7.651*i,.092,-a*pi*.5)
            bench(t,2.446)
            if not i:spot(t,.12,-.27,-95,19,.0,RETAIL,SEATED)
        walk(s,6.89*a,-53.244,6.89*a,-4.311,.104,3+j,(8,21))
        spot(s,a*1.679,-36.46,96.,19+j,.107,(9,19))
        trace(s,'gallery_side_'+str(j),[(.0,-59.86,.092),(.0,-46.311,.089),
              (6.76*a,-33.769,.089),(6.76*a,-14.1,.103),(.0,-5.814,.101),(.0,8.472,.113)])
    promenade(s,33.33,-42.683,49.977,3.76)
    promenade(s,36.568,44.291,43.784,4.15)
    promenade(s,35.339,16.913,4.568,56.912)
    promenade(s,56.317,.731,4.91,87.756)
    promenade(s,46.147,9.332,20.441,3.767)
    promenade(s,46.167,-10.671,20.434,3.947)
    promenade(s,-11.243,44.174,53.728,3.361)
    cloister(s.sub(56.301,-38.972,.073))
    for x in (27.612,44.927):
        for y in (-32.57,-20.421):
            t=s.sub(x,y,.0)
            border(t,8.432,3.568,int(abs(x+y))%5)
            pit(t.sub(.0,4.42),int(x)%3,7.78)
    for x in (40.196,51.711):
        for j in range(4):
            y=14.529+j*7.69
            border(s.sub(x,y,.0,pi*.5),6.591,3.081,1+j)
    promenade(s,45.893,26.572,3.219,33.411)
    for j in range(3):
        t=s.sub(45.816,14.324+11.707*j,.081)
        t.sub(1.384,.0).put(shortlamp(0),1)
        t.sub(-1.384,.0).put(shortlamp(0),1)
    for x in (-59.,-34.213,-14.981,13.731,26.199,40.332,54.913):
        for y in (-51.741,49.216):
            if x<0 and y<0:continue
            s.plant(12,x,y,-.17,9.38+sin(x)*1.7,y,11)
            for i in range(5):s.plant(2+i%3,x-3.116+1.637*i,y+sin(i),-.078,1.272+.273*cos(i+x),x+i,1)
    for j in range(14):
        y=-48.+7.278*j
        for x in (-61.,60.53):
            s.plant(10+j%3,x,y,-.184,7.6+sin(j)*2.,y,11)
            for k in range(3):s.plant(2+(j+k)%3,x+.563*cos(k),y-2.157+2.438*k,-.081,1.653+.356*sin(k+j),k*.683,1)
    for x,y,w,a in [(-13.03,-55.7,11.88,.0),(38.34,-55.1,31.7,.0),
                     (-48.771,-55.15,15.61,.0),(60.033,16.729,49.4,pi*.5),
                     (-61.48,-2.116,75.461,pi*.5),(-17.628,51.48,67.73,.0)]:
        hedge(s.sub(x,y,-.041,a),w,2)
    for a in (-1,1):
        for j in range(3):
            k=s.sub(16.911*a,-48.61+j*1.364,-.055,.37*a)
            hedge(k,6.51,2+j)
            for i in range(8):k.sub(-3.+.79*i,-.611,.018,.54*i).put(petal((j+1)%5),3)
    for j in range(5):
        s.plant(11+j%2,35.624,-37.593+4.994*j,-.146,5.911+.622*cos(j),1.947*j,11)
    # A low vine running both sides of the covered walk.
    for a in (-1,1):
        t=s.sub(56.301+2.27*a,-23.517,-.031,pi*.5)
        hedge(t,29.874,3)
        for j in range(10):
            t.plant(16,3.39*j-15.42,.043,.852,1.29+.137*cos(j),2.317*j,1)
            t.plant(16,3.39*j-15.42,.043,2.056,1.493+.139*cos(j),2.11*j,1)
            t.plant(16,3.39*j-15.42,.043,3.172,[2.273,2.641,1.113],1.62*j,1)
    walk(s,45.916,13.206,45.913,38.198,.082,16,DAILY)
    walk(s,-2.39,-6.379,-21.079,-6.38,.091,18,(8,22))
    spot(s,9.51,-15.81,-132.,9,.089,ALL)
    s.scene.destination('海岬城市美术馆',s,.0,-44.038,.113)

def estate(p):
    s=Local(p,SITE,pi*.5)
    ground(s,-64.36,64.34,-59.313,56.23,15.)
    enclosure(s)
    avenue(s)
