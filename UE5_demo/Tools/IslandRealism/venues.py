"""Two public evening venues. Dimensions in metres from the open front doors."""
from gardencourt import *
from acoustics import post as sound
import streetvideo
from functools import lru_cache
CLUB=(2124.,1015.,7.515)
SPA=(2210.,136.,8.106)
COPPER=(.571,.283,.112)
DEEP=(.039,.051,.077)
PEARL=(.712,.67,.577)
BLUEGLASS=(.062,.119,.145)
ONYX=(.077,.053,.044)
AMETHYST=(.291,.071,.172)
PINK=(.911,.092,.358)
ICE=(.154,.658,.967)
FLAME=(1.,.45,.126)
AMBER=(.96,.77,.397)
SEAFOAM=(.225,.452,.443)
TIMBER=(.212,.086,.032)
SMOKE=(.157,.166,.17)
EVENING=(17,24)
NIGHT=(0,4)
DAY=(6,24)

def pos(p,spa):
    return Local(p,SPA,-pi*.5).sub(.0,-9.874) if spa else Local(p,CLUB,.0).sub(.0,-13.742)

def entry(s,spa):
    # All access points turn onto the existing verge, through gaps between
    # the two rows of shops. Keep exterior screen cabinets clear of awnings.
    name='baths' if spa else 'nightclub'
    f=-25.17 if spa else -38.26
    road=-42.67 if spa else -58.48
    ground(s,-29.57,29.57,f-.378,36.18,9.)
    walkin(s,name+'_road',f,road,8.84)
    sound(s,'Basin' if spa else 'Rubber',-11.68,f+.5,1.73,31.,.178)
    yards.jointed(s,.0,.5*f,19.374,-f+.23,52,SANDSTONE if spa else GRANITE,.061,2.11)
    for a in (-1,1):
        # Service passages, taxi lane and an opening through the planter strip.
        promenade(s,a*22.843,12.763,3.669,39.291)
        promenade(s,a*15.872,-4.412,15.742,4.178)
        yards.surface(s,a*15.74,f*.61,15.168,6.693,8,ASPHALT,.044,1)
        yards.edging(s.sub(a*16.23,f*.61-3.512),14.78,0,.16)
        lane=s.sub(a*19.497,f*.61,.0,a*pi*.5)
        yards.crossing(lane,6.468,2.546,.063)
        garden=s.sub(a*26.357,6.98,.0,pi*.5)
        for j in range(6):
            t=garden.sub((j-2.5)*8.11,.0)
            border(t,7.65,2.944,j,-a)
            t.plant(10+(j+int(spa))%3,.0,.0,.213,6.193+.93*sin(j),j*1.47,11)
        hedge(s.sub(a*26.336,-11.61,-.057,pi*.5),23.621 if spa else 46.77,3)
        for j in range(2):
            lamp(s.sub(a*21.877,f*(.26+.54*j),.066,-a*pi*.5),1,1.111)
        if spa:
            t=s.sub(a*14.53,-9.2)
            border(t,9.455,3.69,3 if a==1 else 0)
            if a<0:walk(s,-19.381,-4.118,-10.714,-4.116,.09,16,DAILY)
            t=s.sub(a*16.43,-21.696)
            hedge(t.sub(.0,-1.814,-.025),13.63,0)
            for j in range(4):
                t.plant(11+j%2,j*3.47-5.,.0,-.174,4.92+.784*sin(j),j,11)
            bench(s.sub(6.142*a,-16.166,.068,pi*.5*a),3.617)
        else:
            yards.parking(s.sub(a*14.849,-29.638,.016,pi),6,5.216,2.711,36+int(a),.79,.052)
            footprint(s,a*14.849,-29.638,15.919,5.634,0,0,1)
            border(s.sub(a*16.711,-35.26),13.71,2.821,4+int(a))
            for j in range(2):yards.patio(s.sub(a*(11.649+6.14*j),-11.119,.019),int(a+1),1+j)
            yards.jointed(s,15.558*a,-12.415,13.737,11.111,7,GRANITE,.055,2.16)
            for j in range(3):s.plant(11+j%2,a*(11.42+j*4.311),-18.747,-.172,6.477+.79*cos(j),3.12*j,11)
    # The public rooms behind the open entrance are all built to human scale.
    p=s.scene
    w,z=streetvideo.fit(p,s,12 if not spa else 9,7,1 if spa else 2)
    p.stats['video_public_venues']+=1
    p.destination('沧泉洗浴中心' if spa else '夜航夜总会',s,.0,-9.629,.096)
    trace(s,name+'_plaza',[(.0,f+.261,.094),(.0,-.141,.115),(.0,5.735,.131)])
    for a in (-1,1):
        spot(s,a*3.684,-1.848,-102.+14.*a,9 if a>0 else 10,.079,DAY if spa else EVENING)
        walk(s,a*2.533,-7.181,a*2.533,f+4.534,.088,4 if a>0 else 19,DAY if spa else EVENING)
    if not spa:
        t=s.sub(4.792,-6.574,.075,-pi*.5)
        for j in range(2):
            barrier(t.sub(.0,2.061*j),6.477)
        for j in range(5):spot(t,-2.38+1.16*j,.926+.191*sin(j),154.+31.*sin(j*4.),-1,.0,(18,24),TALK if j%2 else 0)
        spot(s,-6.08,-4.478,83.,9,.084,NIGHT)
    for i in range(2):
        a=2*i-1
        point=s.sub(a*7.513,f+2.463)
        yards.post(point,'汤 泉   /   入 口' if spa else '夜 航   /   入 口',
                    'SPRING    LOUNGE'if spa else 'NIGHT    FERRY','#65381e'if spa else '#3f1334')

@lru_cache(maxsize=12)
def bay(spa,k):
    """Repeated window bay. A second skin of timber in the spa, a stepped
    bronze spandrel and a glowing perimeter at the club."""
    g,b=Mesh(),Mesh()
    base=TIMBER if spa else DEEP
    stain=tint(BLUEGLASS if spa else (.064,.085,.115),.861+.184*sin(k*7.487))
    box(g,68,stain,0.,.0,1.96,3.157,.236,3.81)
    box(g,0 if spa else 68,PEARL if spa else DEEP,.0,-.161,.473,3.258,.645,.947)
    box(g,68,COPPER if not spa else ONYX,.0,-.441,.938,3.294,.137,.134)
    for j in range(3):
        x=(j-1)*1.034
        cap(g,68,base,x-.517,-.194,.881,.119,.246,3.296)
        if (k*3+j)%7 in (3,5):
            box(g,67,AMBER if spa else tint((PINK,ICE,PEARL)[(j+k)%3],.684),x,-.127,2.376,.871,.037,2.71)
        else:box(b,68,tint(stain,1.37),x,-.126,1.27,.849,.027,.568)
        box(b,68,base,x,-.19,3.036,1.067,.069,.084)
    if spa:
        for i in range(5):
            cap(g,6,base,-1.31+i*.523,-.582,.207,.087,.23,3.84)
        box(b,68,BRUSH,.0,-.527,1.807,3.256,.054,.068)
    else:
        cap(g,68,SMOKE,-1.495,-.388,.0,.352,.637,3.833)
        cap(b,66,PINK if k%3 else ICE,-1.49,-.714,.033,.069,.027,3.809)
        g.beam(68,COPPER,(-1.386,-.197,.985),(1.426,-.197,3.862),.103,.178)
    return g,b

def tower(s,spa):
    hue=ONYX if spa else DEEP
    # Set the narrow section back from the public lobby; the spa roof steps
    # towards a planted, timber-lined balcony on the street side.
    levels=7 if spa else 11
    for k in range(levels):
        w,h=(10,8) if k<levels-2 else (8,6)
        w2=w*1.591;h2=h*1.591
        t=s.sub((-.419 if spa else 2.644),16.442,12.973+3.831*k)
        g,b=Mesh(),Mesh()
        if k in (0,levels-2):
            box(g,0 if spa else 68,PEARL if spa else DEEP,.0,.0,.228,2*w2+2.089,2*h2+2.114,.634)
        for i in range(4):
            face=t.sub(.0,.0,.0,i*pi*.5)
            count,dist=(w,h2)if i%2==0 else(h,w2)
            for j in range(count):
                v=face.sub((j+.5-count*.5)*3.182,-dist)
                outer,near=bay(spa,(j*3+i+k*11)%6)
                v.put(outer,11);v.put(near,1)
        for a in (-1,1):
            for d in (-1,1):
                cap(g,0 if spa else 68,PEARL if spa else SMOKE,w2*a,h2*d,.0,1.21,1.31,3.839)
                cap(g,68,COPPER,(w2+.448)*a,(h2+.497)*d,.0,.449,.472,3.84)
        if k==levels-1:
            cap(g,0,GRANITE,.0,.0,3.677,2.*w2+1.941,2.*h2+1.94,1.18)
            cap(g,68,TIMBER if spa else COPPER,.0,.0,4.78,2*w2+2.133,2*h2+2.272,.271)
            cap(g,55,SMOKE,.0,1.623,5.035,14.462,10.554,3.12)
            for j in range(5):
                tube(g,68,BRUSH,(-5.191+j*2.57,2.033,8.134),(-5.191+j*2.57,2.033,9.44),1.082,12,.882)
            if not spa:
                tube(g,68,ALLOY,(3.,.0,7.7),(3.,.0,17.31),.137,7,.058)
                tube(g,66,PINK,(3.,.0,17.31),(3.,.0,17.758),.113,7)
            else:
                for j in range(6):cap(b,6,TIMBER,.0,.0,5.054+j*.314,28.-j*1.646,21.743-j*1.54,.359)
        t.put(g,11);t.put(b,1)

def shell(s,spa):
    g,f,b=Mesh(),Mesh(),Mesh()
    c=TIMBER if spa else DEEP
    light=FLAME if spa else ICE
    edge=COPPER if spa else BRUSH
    floor(s,.0,15.984,39.717,32.376,22 if spa else 7,PEARL if spa else SMOKE,1.821 if spa else 2.412,edge,.112)
    footprint(s,0.,15.914,40.46,32.98,None,1,1)
    # The annular canopy leaves an unobstructed view of City TV.
    for a in (-1,1):
        glazing(s.sub(a*6.419,.0),6.681,4.71,.238,c,1.346,rows=False)
        cap(g,0 if spa else 68,PEARL if spa else SMOKE,14.962*a,.0,-.062,10.092,.822,12.712)
        cap(g,6 if spa else 68,c,19.967*a,16.,-.121,.561,32.338,12.931)
        cap(g,68,edge,a*9.859,-.393,.0,.692,1.473,12.794)
        cap(g,68,edge,a*19.367,-.477,.0,1.301,1.728,12.911)
        for j in range(8):
            x=a*(11.176+j*.969)
            cap(f,6 if spa else 68,c,x,-.619,.332,.231,.651,11.962)
            h=7.388+3.881*cos(j*.417+a*.14)
            if not spa:
                cap(b,66,ICE if j%3==0 else PINK,x,-.967,6.43-h*.5,.083,.062,h)
            else:
                cap(b,6,TIMBER,x+.476,-.571,1.043,.121,.439,10.732)
        for j in range(6):
            y=1.619+j*5.692
            cap(g,0,SANDSTONE if spa else GRANITE,a*20.169,y,.0,1.331,.921,12.891)
            cap(g,68,edge,a*20.89,y,.173,.123,.388,12.472)
            box(g,6 if spa else 68,c,a*20.189,y,4.335,.613,5.711,.564)
            box(g,68,edge,a*20.219,y,8.413,.711,5.729,.247)
            if j<5:
                cap(b,67 if spa else 66,light,a*20.26,y+2.968,6.171,.194,3.429,.064)
        tube(g,68,edge,(a*8.946,-3.96,.0),(a*8.946,-3.96,3.929),.259,12,.174)
        footprint(s,14.67*a,-.212,11.193,1.174,0)
        footprint(s,20.*a,15.94,1.482,32.456,0)
        footprint(s,a*8.916,-3.96,1.12,1.01,0,0)
        for y in (10.944,21.279):
            tube(g,0,PEARL if spa else GRANITE,(a*11.933,y,.0),(a*11.933,y,8.731),.402,12)
            for z in (.531,6.68,7.66):
                tube(b,68,COPPER,(a*11.933,y,z),(a*11.933,y,z+.12),.453,12)
            footprint(s,a*11.933,y,1.292,1.292,0)
    portal(s.sub(.0,.0,.094),6.373,c)
    cap(g,6 if spa else 68,c,.0,.0,4.614,20.11,.632,8.139)
    cap(g,6 if spa else 68,c,.0,.0,3.321,6.413,.532,1.477)
    box(g,68,c,.0,-2.163,3.526,19.44,4.681,.402)
    for y in (-.841,-3.431,-4.503):
        box(g,68,edge,.0,y,3.71,19.881,.331,.469)
        box(b,66,light,.0,y,3.282,18.94,.081,.057)
    box(g,0 if spa else 68,PEARL if spa else SMOKE,.0,32.22,6.287,40.39,.682,13.38)
    box(g,0 if spa else 68,PEARL if spa else DEEP,.0,16.032,12.817,41.624,34.883,.618)
    box(g,68,c,.0,16.219,8.911,39.99,32.371,.526)
    box(f,68,edge,.0,15.871,12.526,42.62,35.614,.18)
    for j in range(11):
        y=1.27+j*2.931
        box(f,6 if spa else 68,c,.0,y,8.429,39.65,.21,.536)
        for x in (-16.14,-8.159,8.159,16.14):
            box(b,67,AMBER if spa else ICE,x,y,8.129,3.418,.159,.083)
    footprint(s,0.,32.134,40.47,1.066,0)
    footprint(s,0.,.0,4.1,2.841,2,1,1)
    s.put(g,10,True);s.put(f,11);s.put(b,1)
    named(s.sub(0.,-4.69,4.089),'沧 泉  洗 浴 中 心'if spa else'夜 航   夜 总 会',
          10.446,1.163,'#4f2519'if spa else '#250b36',fg='#ffeda9'if spa else '#ffb2da',
          second='CANG QUAN   •   THERMAL SPA'if spa else'NIGHT  FERRY    /    LIVE  CLUB',material=68,kind=11)
    tower(s,spa)

