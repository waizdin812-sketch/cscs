"""Small canvas camp on the service road east of the valley."""
from interchange import *
from functools import lru_cache
from southpass import CAMP
from wirework import OLIVE,MOSS,ZINC_GRAY
from porttown import trace
import wirework,freight,logistics,yards,billets,valley,hangars,aerials

KHAKI=(.279,.262,.147)
CLOTH=(.306,.318,.179)
EARTH=(.382,.321,.209)
FLAP=(.138,.171,.105)
GAUZE=(.116,.119,.083)

@lru_cache(maxsize=6)
def canvas(k,cover=None):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=cover or (KHAKI,CLOTH,MOSS)[k]
    for a in (-1,1):
        # A ridge pole and two rows of uprights hold individual bowed bays.
        for x in (1.217,2.682):
            cap(g,68,OLIVE,x*a,0.,.0,.068,.089,2.37)
        box(g,51,c,a*1.962,.0,1.173,1.77,.093,2.338)
        box(g,51,FLAP,a*1.102,-.373,1.163,.096,.861,2.274)
        for sign in (-1,1):
            box(b,51,c,a*1.093+sign*.073,-.369,1.231,.067,.763,2.251)
        for j in range(5):
            y=j*2.429
            tube(g,68,OLIVE,(a*2.779,y,.0),(a*2.779,y,2.456),.057,8)
            g.beam(68,ZINC_GRAY,(a*2.782,y,2.344),(.0,y,3.623),.062,.064)
            if j%2==0:
                tube(b,68,BRUSH,(a*3.892,y,-.241),(a*3.892,y,.317),.033,7)
                tube(b,4,TEAK,(a*3.892,y,.163),(a*2.762,y,2.443),.013,5)
                box(b,69,GOLD,a*3.876,y,.266,.108,.104,.075)
            if j==4:continue
            for i in range(4):
                def pt(u,h):
                    left=(1.-h)*2.927
                    return (a*left,y+2.429*u,2.367+1.348*h-.135*sin(h*pi)-.104*sin(u*pi))
                for m in range(4):
                    u=i*.25;v=m*.25
                    quad=[pt(u,v),pt(u+.25,v),pt(u+.25,v+.25),pt(u,v+.25)]
                    g.face(51,c,quad,normal=(a*.39,0.,1.))
                    # A separate liner keeps the lit exterior from fighting
                    # the inner cloth along the bowed tent bays.
                    liner=[(x1,y1,z1-.035) for x1,y1,z1 in reversed(quad)]
                    g.face(51,CLOTH,liner,normal=(-a*.39,0.,-1.))
            for h,z in ((.0,.942),(1.797,2.431)):
                cap(g,51,c,a*2.727,y+1.209,h,.126,2.43,z-h)
            for shift in (.313,2.116):box(g,51,c,a*2.729,y+shift,1.386,.127,.628,.923)
            box(g,51,GAUZE,a*2.721,y+1.208,1.399,.078,1.194,.922)
            for m in range(5):box(d,51,OLIVE,a*2.811,y+.739+.251*m,1.365,.054,.034,.941)
            tube(b,51,FLAP,(a*2.848,y+.41,1.838),(a*2.848,y+2.021,1.838),.098,9)
    for y in (.0,9.716):
        for a in (-1,1):
            g.face(51,c,[(-2.773,y,2.279),(2.773,y,2.279),(.0,y,3.708)],normal=(.0,a,0.))
        tube(g,68,MOSS,(-2.72,y,2.266),(2.72,y,2.266),.057,7)
    cap(g,51,c,0.,9.716,0.,5.422,.14,2.379)
    tube(g,68,OLIVE,(0,0,3.627),(0,9.716,3.627),.066,8)
    for j in range(3):
        box(b,67,GLINT,.0,1.349+j*3.224,3.17,.721,.142,.079)
        cap(b,68,IRON,0.,1.349+j*3.224,3.203,.029,.029,.465)
    cap(g,4,TEAK,0.,4.811,-.257,5.491,10.483,.274)
    return g,b,d

def shelter(s,k):
    g,b,d=canvas(k%3)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    s.block(.0,4.861,5.596,9.972,3.692)
    footprint(s,0.,3.021,1.624,8.331,4,1,1)
    for j in range(3):
        for a in (-1,1):
            t=s.sub(a*1.799,1.827+2.91*j,.017)
            if k!=0 and k!=5:
                valley.bed(t,k+j)
            elif k==0:billets.desk(t,j%3)
            else:
                freight.pallet(t,(j+1)%4)
                freight.pallet(t.sub(.0,1.179),(j+2)%4)
    if k!=5:spot(s,.013,5.722,19. if k%2 else 167.,11+k%2,.023,ALL,TALK)
    trace(s,'tent_%d'%k,[(.0,-2.357,.047),(.0,.631,.053),(.0,5.616,.061)])
    s.scene.stats['field_tents']+=1

def camp(p):
    s=Local(p,CAMP,0.)
    # Set back the gate to let the approach straighten before the posts.
    yards.surface(s,-22.97,-41.343,20.971,15.581,60,yards.CONCRETE,.042)
    yards.surface(s,-19.,-28.931,14.637,23.849,60,yards.CONCRETE,.049)
    yards.surface(s,-18.991,4.661,11.726,54.832,56,EARTH,.016)
    wirework.run(s,[(-24.777,-29.),(-34.621,-29.),(-34.621,-39.16),(-57.313,-39.16),(-57.313,41.447),(-48.,49.331),
        (58.301,49.331),(58.301,-47.),(-6.432,-47.),(-6.432,-29.),(-12.441,-29.)],True)
    yard=s.sub(-19.,-29.,.053)
    for a in (-1,1):
        wirework.booth(yard.sub(a*6.964,2.283),True)
        bollard(yard.sub(a*4.014,.21),AMBER)
        footprint(yard,a*5.696,1.237,4.798,5.077,0)
        spot(yard,a*4.721,1.334,-91.,12 if a<0 else 11,.038,ALL)
        lamp(yard.sub(a*9.213,1.71),1,1.22)
    yards.post(s.sub(-5.854,-47.33,.033),'松 湾 驻 训 营','PINE CAMP','#2a412e')
    p.destination('松湾驻训营',s,-19.02,-26.73,.074)
    # A gravel parade yard, a sparse tree line, and a double line of tents.
    yards.surface(s,-2.38,-19.815,93.832,7.94,56,EARTH,.029)
    yards.surface(s,16.968,2.341,64.734,8.738,56,EARTH,.025)
    for i in range(6):
        x=8.83+i%3*12.021
        t=s.sub(x,8.67 if i>=3 else -5.339,.034,0. if i>=3 else pi)
        yards.surface(t,.0,5.072,9.374,16.872,56,EARTH,-.018)
        shelter(t,i)
        spot(t,2.44,-2.654,83.,11+i%2,.038,DAILY)
        freight.pallet(t.sub(-2.171,-1.381,.021),i%3)
    for i in range(5):
        t=s.sub(-39.431,-9.011+7.251*i,.039,pi*.5)
        yards.surface(t,.0,.0,6.831,20.218,56,EARTH,-.021)
        freight.truck(t,(1,2,4,1,2)[i])
        if i%2:hangars.tools(t.sub(2.11,-3.441),MOSS)
    for i in range(3):
        t=s.sub(-47.54+i*4.318,-35.326,.016)
        logistics.generator(t,i)
    for i in range(2):
        freight.container(s.sub(-44.713+3.419*i,34.82,.0),4+i,411+i)
    for i in range(4):
        t=s.sub(14.372+i*6.329,-34.082,.036)
        freight.truck(t,(2,1,4,1)[i])
    yards.surface(s,21.227,34.246,61.293,18.817,56,EARTH,.014)
    for j in range(3):
        for i in range(6):
            spot(s,1.784+2.14*i,32.15+j*1.847,-90.,11+i%2,.019,DAILY)
    spot(s,6.843,27.553,98.,12,.022,ALL,TALK)
    logistics.mast(s.sub(42.338,36.381,.0),4)
    for i in range(4):logistics.parallel(s.sub(21.464+i*3.739,32.33,.035))
    for j in range(7):
        for a in (-1,1):
            x=a*52.69;y=-36.711+11.93*j
            s.plant(10+(j%3),x,y,-.451,10.59+2.534*sin(2.681*j),.383*j,11)
            if j%2:lamp(s.sub(x-2.711*a,y,.0),1,1.33)
    # The camp has its own patrol routes rather than the old public garrison.
    for j in range(3):
        walk(s,-19.061+2.121*j,-33.447,-19.061+2.121*j,21.971,.047,11+j%2,ALL)
    walk(s,-12.034,1.78,38.751,1.78,.059,12,ALL)
    trace(s,'camp_gate',[(-19.,-47.,.055),(-19.,-38.031,.071),(-19.,31.634,.05)])
    trace(s,'camp_path',[(-19.,2.342,.068),(38.62,2.342,.065)])
