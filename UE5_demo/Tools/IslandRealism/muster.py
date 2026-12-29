"""Neighbourhood inside the northwest garrison perimeter."""
from interchange import *
from porttown import trace
import billets,rotorcraft,hangars,freight,yards,wirework,aerials
from wirework import MOSS,OLIVE,ZINC_GRAY,SIGNAL
from functools import lru_cache

CANVAS=(.29,.311,.187)
SAND=(.47,.402,.291)
DARK=(.103,.122,.11)

def barracks(p):
    s=p.sites[0][1]
    # Preserve the previous service positions and the original M1 shaft.
    blocks=[(.0,.0,'西 北 基 地  ·  值 勤 楼','DUTY OFFICE   /   01',3),
            (-102.75,-68.,'勤务一舍','LIVING QUARTERS   /   A',2),
            (-163.91,-66.,'勤务二舍','LIVING QUARTERS   /   B',3),
            (-41.181,-67.632,'驻地餐厅','MESS HALL   /   06',1)]
    for i,(x,y,name,subt,n)in enumerate(blocks):
        yards.jointed(s,x,y+6.661,49.,27.,52,yards.PAVEMENT,.034,2.271)
        billets.block(s.sub(x,y),i,name,subt,n)
        for a in (-1,1):
            yards.planter(s.sub(x+a*12.41,y-1.964,.04),9.156,i%3)
            if i>0:
                pit(s.sub(x+18.99*a,y-4.576,.057),i,7.236)
                binbox(s.sub(x+6.692*a,y-1.094,.051))
                spot(s,x+7.638*a,y-4.073,-74.,11 if a<0 else 12,.069,DAILY)
        if i:
            yards.surface(s,x,(y-96.)*.5,4.419,y+96.,52,yards.PAVEMENT,.063)
            yards.crossing(s.sub(x,-100.066,.0),8.771)
            walk(s,x+1.414,y-6.821,x+1.414,-93.737,.089,11 if i%2 else 12,DAILY)
            trace(s,'court_%d'%i,[(x,-99.,.074),(x,y-6.284,.072),(x,y+.011,.093)])
            p.destination('西北基地 · '+name,s,x,y-1.41,.071)
    for a in (-1,1):
        spot(s,a*2.737,-2.18,-90.,12 if a>0 else 11,.097,ALL)
        walk(s,a*6.264,-9.638,a*21.294,-9.638,.09,12 if a<0 else 11,ALL)
    for i in range(3):
        t=s.sub(-155.224+i*39.797,-83.858,.021)
        for a in (-1,1):
            for j in range(3):
                pit(t.sub(a*5.216,3.21*(j-1)),(j+i+1)%3,6.4+j*.541)
        yards.surface(t,.0,.0,6.14,13.085,52,yards.PAVEMENT,.034)
        seats(t.sub(.0,4.422,.071),5,1,0)
        seats(t.sub(.0,-4.411,.071,pi),5,0,0)
    # Direct route between M1 and reception, clear of the municipal shaft.
    yards.jointed(s,-23.,-38.1,24.71,16.193,52,yards.PAVEMENT,.034,2.361)
    yards.surface(s,-12.913,-35.,14.,5.053,52,yards.PAVEMENT,.045)
    yards.surface(s,-20.157,-26.677,4.487,18.938,52,yards.PAVEMENT,.064)
    yards.post(s.sub(-10.096,-36.433,.083,-pi*.5),'M1   环岛地铁    ↑','METRO')
    yards.post(s.sub(9.361,-27.718,.079),'01   值勤楼    ↑','VISITORS')
    trace(s,'base_metro',[(-18.818,-38.,.09),(-16.55,-38.,.076),(-16.55,-34.625,.075),
                          (-5.791,-34.625,.108),(-5.791,-13.031,.09),(.0,-13.031,.071)])

def flight(p):
    s=p.sites[0][1]
    yards.jointed(s,98.571,16.542,111.124,72.327,60,(.374,.361,.304),.026,5.466)
    for i,x in enumerate((62.662,97.994,133.213)):
        rotorcraft.helipad(s.sub(x,12.374,.0),i+21,(1,0,-1)[i])
        if i<2:
            hangars.tools(s.sub(x-6.451,18.141,.067,-.417),MOSS)
            walk(s,x-6.48,7.662,x-6.48,15.961,.069,12,ALL)
            spot(s,x+2.346,8.041,96.,11,.08,DAILY,TALK)
            spot(s,x+2.463,9.104,268.,12,.08,DAILY)
    for a in (-1,1):
        for i in range(7):
            t=s.sub(49.812+i*16.3,16.312+a*33.852,.05)
            for j in range(3):t.put(hangars.runway.cone(),1);t=t.sub(.973,.0)
    yards.surface(s,81.472,89.716,65.,85.177,60,yards.CONCRETE,.037)
    hall=s.sub(84.791,77.071,.0)
    hangars.wide(hall,True)
    rotorcraft.aircraft(hall.sub(7.693,13.451,.058,.43),27,2)
    freight.truck(hall.sub(-15.31,10.419,.052),1)
    for j in range(3):
        freight.rack(hall.sub(-15.,24.526+j*4.291,.076),3,j)
        for i in range(4):freight.pallet(hall.sub(14.*(-1)**i+2.274*i,34.+2.316*j,.059),i)
    spot(hall,-6.613,6.392,97.,12,.063,ALL)
    walk(hall,-1.883,5.613,-1.883,31.638,.052,11,ALL)
    trace(hall,'flight_hall',[(0.,-4.612,.081),(0.,1.917,.064),(0.,23.911,.066)])
    trace(s,'flight_lanes',[(47.121,-8.211,.052),(138.951,-8.211,.046)])
    tower(s.sub(149.,42.681,.0),2,'飞行保障')
    yards.post(s.sub(47.347,-11.228,.071),'机场区   /   飞行勤务','AIRFIELD')
    p.destination('驻地 · 飞行勤务库',hall,.0,-2.433,.081)

@lru_cache(maxsize=2)
def tower_parts(sec):
    g,b,d=Mesh(),Mesh(),Mesh()
    h=9.27 if not sec else 14.882
    r=2.314 if not sec else 3.801
    n=3 if not sec else 4
    for a in (-1,1):
        for y in (-r,r):
            cap(g,0,CAMEL,a*r,y,-.861,1.249,1.341,1.559)
            cap(g,68,OLIVE,a*r,y,.27,.449,.489,h-.266)
            cap(g,68,MOSS,a*r,y+(.357 if y>0 else -.357),h,.184,.191,3.121)
        for i in range(n):
            z=.657+i*(h-.613)/n
            end=z+(h-.617)/n
            for start,stop in [((-a*r,r*a,z),(a*r,r*a,end)),((a*r,r*a,z),(a*r,-r*a,end))]:
                g.beam(68,MOSS,start,stop,.158,.172,(0,0,1))
                b.beam(68,ZINC_GRAY,(*stop[:2],z),(*start[:2],end),.096,.116,(0,0,1))
                g.beam(68,OLIVE,start,(*stop[:2],z),.194,.18,(0,0,1))
                x,y=(np.array(start[:2])+stop[:2])*.5
                box(b,68,OLIVE,x,y,(z+end)*.5,.284,.319,.342)
        for x,y,w,l in [(.0,a*(r+.21),2*r+.518,.191),(a*(r+.21),.0,.191,2*r+.518)]:
            cap(g,55,OLIVE,x,y,h+.062,w,l,.823)
            cap(g,70,GLASS,x,y,h+.859,w*.97,l*.97,1.696)
            cap(g,68,MOSS,x,y,h+2.555,w,l,.519)
        for v in np.linspace(-r,r,5):
            box(b,68,MOSS,v,a*(r+.23),h+1.641,.072,.219,1.921)
            box(b,68,MOSS,a*(r+.23),v,h+1.641,.221,.072,1.921)
        cap(g,68,BRUSH,a*.483,-r-.33,.0,.057,.071,h+.964)
        for v in (-1,1):
            box(b,68,IRON,r*.69*a,(r+.564)*v,h+2.779,.868,.379,.406)
            box(b,67,GLINT,r*.69*a,(r+.752)*v,h+2.736,.743,.061,.32)
    for i in np.arange(.216,h+.421,.31):box(b,68,ZINC_GRAY,.0,-r-.341,i,1.028,.056,.051)
    for z,width,m,c in ((h,2*r+1.914,0,STONE),(h+3.073,2*r+1.673,55,MOSS),
                        (h+3.288,2*r+1.821,68,OLIVE)):
        box(g,m,c,.0,.0,z,width,width,.246)
    tube(g,68,IRON,(r,.391,h+3.14),(r,.391,h+7.844),.074,7,.032)
    tube(b,66,CORAL,(r,.391,h+7.761),(r,.391,h+7.961),.092,8)
    return g,b,d,h,r

CAMEL=(.402,.383,.321)
def tower(s,k,title):
    g,b,_,h,r=tower_parts(k==2)
    s.put(g,10,True);s.put(b,1)
    s.block(0.,.0,2.*r+.431,2.*r+.489,h+3.221)
    spot(s,.818,-r+.932,-94.,11+k%2,h+.132,ALL,TALK)
    aerials.equipment(s.sub(-1.32,.411,h+3.462),3 if not k else 4,0)
    named(s.sub(.0,-r-.356,h+.571),title,2*r-.376,.638,'#2e372e',material=68,kind=11,style='plain')
    s.scene.stats['lookout_posts']+=1

def grounds(p):
    s=p.sites[0][1]
    # Public squares are repaved independently of the protected runway.
    for j,y in enumerate((-100.11,-23.23,61.742,139.442)):
        x=0. if j!=3 else 2.
        t=s.sub(x,y)
        cuts=[(u-x,6.68) for u in (-195.,-70.,.0,34.39,164.46)]+[(-41.111,3.342),(-102.75,3.412),(-163.91,3.348)]
        yards.lane(t,393.457,9.062,.051+j*.003,cutouts=cuts,signals=())
        for a in (-1,1):
            yards.surface(t,0.,a*5.613,393.,2.278,52,yards.PAVEMENT,.118,2)
        for i in range(14):
            u=-189.117+28.556*i
            if min(abs(u-v)for v in (-195,-70,0,34.39,164.46))<7:continue
            for side in (-1,1):lamp(t.sub(u,6.722*side,.121,.0 if side>0 else pi),1,1.28)
    for j,x in enumerate((-194.393,-70.271,34.391,164.461,194.626)):
        t=s.sub(x,19.263,.0,pi*.5)
        yards.lane(t,239.677,9.251,.079,cutouts=[(y-19.263,5.748)for y in (-100.11,-23.23,61.742,139.442)])
        yards.surface(t,.0,-5.684,238.714,2.212,52,yards.PAVEMENT,.132)
    for j,(x,y,q) in enumerate([(-203.4,-117.,.0),(197.21,-122.,.0),(-213.341,143.348,pi),
        (199.,153.,pi),(-218.441,6.61,-pi*.5),(209.446,-8.811,pi*.5)]):
        tower(s.sub(x,y,.0,q),j+3,'执 勤 哨     0'+str(j+1))
    for x in (21.316,-28.711):
        yards.parking(s.sub(x,-117.434,.0),4,4.8,2.643,211+int(abs(x)),.68,.124)
    for a in (-1,1):
        for i in range(7):
            y=-100.11 if i<4 else 61.742
            x=a*(24.81+21.256*i)
            spot(s,x,y+5.473,87.*a,11+i%2,.136,DAILY)
            if i%3==2:walk(s,x,y+5.764,x-12.392*a,y+5.763,.144,11+i%2,ALL)
    trace(s,'base_road_a',[(-187.,-100.11,.081),(190.,-100.11,.066)])
    trace(s,'base_road_b',[(-194.393,-96.313,.092),(-194.393,134.58,.091)])
    trace(s,'base_road_c',[(164.461,-96.313,.093),(164.461,134.58,.092)])
