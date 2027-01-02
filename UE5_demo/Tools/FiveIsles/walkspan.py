"""Red Bow walk, a signed route across the cutting on the approach to the port.

The span is perpendicular to the grade. Paths are in metres relative to
the road centre, +y uphill. Ramp faces, step nosings, deck expansion gaps,
lighting, low detail silhouette and walk tests share the same section.
"""
from pathlib import Path
from math import atan2,ceil,cos,sin,pi,degrees
import sys
import numpy as np
from atlas import frame
from forms import Shape,BRASS,BRONZE,DARK,WHITE,MIST,NUT,ASH,CREAM,LAMP,srgb,tone
from parcels import Plot,Plans
from roads import STEEL,ROADSTONE
from roadbook import Survey
from motorgraph import check
from flights import ramp
from parks import sit,SLATE,PAVERS,BLOCK,SCORIA

RED=srgb('bf472d')
SHADOW=srgb('77322a')
CAP=srgb('793d26')
GOLD=srgb('efac53')
GREEN=srgb('235c5c')
DUSK=srgb('1e3342')
STONE=srgb('b1a698')
BEIGE=srgb('e0d4bd')
NAME='丹弦步桥'
NUMBER=18409
STREET='36_32'
AT=204.
DECK=7.55
WIDTH=2.24
HALF=1.84
COUNT=17
GO=.304
RISE=COUNT*GO
REST=1.629
TOP=HALF+3*RISE+2*REST
ENTRY=TOP+1.438

def section(link):
    centre=link.at(AT)
    forward=link.at(AT)-link.at(AT-ENTRY)
    angle=atan2(-forward[0],forward[1])
    return centre,angle,link.edge+2.024

def rail(a,p,q,glow=False):
    p=np.array(p,float)
    q=np.array(q,float)
    u=q-p
    length=np.linalg.norm(u[:2])
    n=ceil(length/1.578)
    def join(m,col,h,w,d):
        a.strut(m,col,p+(0,0,h),q+(0,0,h),w,d)
    join(91,DUSK,.113,.052,.083)
    join(-91,DUSK,.947,.052,.051)
    join(87,CAP,1.067,.102,.074)
    if glow:join(-110,LAMP,.995,.067,.025)
    for j in range(n+1):
        v=p+u*(j/n)
        a.strut(91,DUSK,v-(0,0,.069),v+(0,0,1.071),.069,.069)
        a.strut(-90,BRONZE,v,v+(0,0,.086),.143,.137)
        if j==n:continue
        bars=ceil(length/(n*.149))
        for k in range(1,bars):
            b=v+u*(k/(n*bars))
            a.strut(-91,STEEL,b+(0,0,.115),b+(0,0,.941),.017,.031)

def arch(p,h):
    # A warm painted open box with a dark soffit and gold edge reveals.
    # The bottom chords are also the fascia of the dry cable trays.
    fine=Shape()
    low=Shape()
    for a in (fine,low):
        a.block(81,STONE,.0,.0,-.231,2*h+3.12,2*HALF,.326)
        a.block(82,BEIGE,.0,.0,-.034,2*h+3.12,2*HALF-.041,.068)
    for step in np.linspace(-h,h,21):
        fine.block(-91,SLATE,step,.0,.002,.025,2*HALF-.19,.005)
    bearing=h-1.368
    for side in (-1.,1.):
        y=side*(HALF-.159)
        end=h-.16 if side>0 else h-1.037
        rail(fine,(-end,y,.0),(end,y,.0),True)
        lip=side*(HALF+.124)
        for a in (fine,low):
            a.block(91,RED,.0,lip,-.230,bearing*2+.773,.308,.647)
        fine.block(-91,SHADOW,.0,lip,-.548,bearing*2+.781,.394,.087)
        fine.block(-90,BRASS,.0,lip,.053,bearing*2+.788,.367,.058)
        fine.block(-81,BEIGE,.0,lip,.156,bearing*2+.798,.333,.127)
        fine.block(91,DUSK,.0,side*1.253,-.549,h*2+.42,.428,.359)
        fine.block(-91,STEEL,.0,side*1.253,-.729,h*2+.451,.635,.077)
        fine.block(-110,LAMP,.0,side*1.645,-.429,h*2+.215,.115,.107)
        low.block(-91,RED,.0,y,.995,end*2,.074,.061)
        # Incline both arch crowns toward one another, preserving headroom
        # on the full width of the path at both bearings.
        def trace(t,z=.0):
            k=1.-t*t
            return np.array((t*bearing,lip-side*.426*k,.191+k*4.829+z))
        knots=np.linspace(-1.,1.,45)
        for t,u in zip(knots,knots[1:]):
            b,c=trace(t),trace(u)
            for a in (fine,low):a.strut(91,RED,b,c,.324,.412)
            fine.strut(-91,SHADOW,trace(t,-.184),trace(u,-.184),.362,.085)
            fine.strut(-90,GOLD,trace(t,.213),trace(u,.213),.362,.035)
        for j,t in enumerate(np.linspace(-1.,1.,13)):
            b=trace(t)
            if j in (0,12):
                fine.block(91,SHADOW,b[0],lip,.136,.861,.492,.527)
                for dx in (-.319,.319):
                    fine.drum(-91,STEEL,b[0]+dx,lip,.391,.068,.082,n=6)
                continue
            c=np.array((b[0],lip,.11))
            fine.pole(-91,MIST,c,b,.024,n=8,cap=False)
            fine.pole(-91,DUSK,c,c+.168*(b-c),.052,n=8)
            fine.pole(-90,BRASS,b,b-.133*(b-c),.071,n=8)
            low.strut(-91,MIST,c,b,.062)
            if side>0:
                fine.block(91,SLATE,b[0],.0,-.502,.146,3.21,.209)
                if j in (3,6,9):
                    fine.block(-91,DUSK,b[0],.0,-.632,.692,1.341,.196)
                    fine.block(-110,LAMP,b[0],.0,-.741,.545,1.219,.055)
                if 3<=j<=9 and j%2:
                    far=b.copy()
                    far[1]*=-1
                    for a in (fine,low):a.strut(91,RED,b,far,.199,.177)
                    fine.strut(-110,LAMP,b-(0.,0.,.109),far-(0.,0.,.109),.082,.059)
    p.pair(fine,low)
    for dy in (-.727,-.014,.723):
        p.checkpath('span'+str(dy),[(-h-1.433,dy,0.),(h+1.433,dy,.0)],.241)

def footing(a,x,y,z,ground,w,d,broad=False):
    bottom=min(z-1.03,ground-1.691)
    a.block(81,SLATE,x,y,bottom+.877,w+.776,d+.693,1.75)
    a.block(81,BLOCK,x,y,(bottom+z)*.5,w,d,z-bottom)
    if broad:
        for side in (-1.,1.):
            a.block(-81,STONE,x+side*(w*.5-.072),y,(z+bottom)*.5,.177,d+.125,z-bottom)
            for h in np.arange(bottom+.84,z-.38,1.092):
                a.block(-91,SLATE,x,y+side*(d*.5+.012),h,w-.224,.036,.031)
    a.block(81,PAVERS,x,y,z-.171,w+.368,d+.439,.342)
    a.block(-91,SLATE,x,y,z-.304,w+.398,d+.461,.071)

def plinths(p,h,side,terrain):
    a=Shape()
    m=Shape()
    x=side*h
    for y in (-.894,.894):
        ground=terrain(x,y)
        footing(a,x,y,-.919,ground,.876,1.034,True)
        m.block(81,STONE,x,y,ground*.5-.23,1.034,1.143,.94-ground)
        for j in (-1.,1.):
            a.strut(81,STONE,(x,y,-2.83),(x+j*1.181,y,-.783),.763,.515)
            a.block(91,DUSK,x+j*.603,y,-.794,.475,.694,.263)
        a.block(81,STONE,x,y,-.571,3.381,.867,.358)
        a.drum(-91,DUSK,x-side*.43,y,ground-.23,.131,-.382-ground)
        for z in np.arange(ground+.275,-.512,1.644):
            a.drum(-91,STEEL,x-side*.43,y,z,.149,.063)
    p.pair(a,m)


def foot(p,r,h,side):
    # Match the uphill curb at its original vertex heights instead of
    # levelling the sidewalk or covering a street light with the landing.
    s=AT-ENTRY
    chain=np.unique([s-1.409,s,s+1.409,*r.s[(r.s>s-1.28)&(r.s<s+1.28)]])
    right=np.stack([np.interp(chain,r.s,q) for q in r.axes.T],axis=-1)
    edge=r.at(chain)-side*(r.edge-.28)*right+[0.,0.,.095]
    xyz=(edge-p.p)@frame(p.a).T
    centre=h*side
    pivot=centre-side*WIDTH*.5
    x=side*(r.edge-.835)
    level=float(np.mean(xyz[:,2]))+.139
    plate=Shape()
    m=Shape()
    for a in (plate,m):
        a.block(81,STONE,centre,-ENTRY,level-.381,WIDTH+.017,2.891,.754)
    plate.block(82,PAVERS,centre,-ENTRY,level-.038,WIDTH+.031,2.901,.076)
    corners=np.c_[np.full_like(chain,pivot),chain-AT,np.full_like(chain,level)]
    for a,b,d,e in zip(xyz,xyz[1:],corners,corners[1:]):
        q=np.array([a,d,e,b])
        if side<0:q=q[::-1]
        plate.face(82,BEIGE,q)
        for u,v in ((0,1),(2,3)):
            plate.face(81,SLATE,[q[u]-(0.,0.,.687),q[v]-(0.,0.,.687),q[v],q[u]])
    rail(plate,(centre+side*1.067,-TOP,level),(centre+side*1.067,-TOP-2.847,level))
    rail(plate,(centre-side*1.067,-TOP-2.847,level),(centre+side*1.067,-TOP-2.847,level))
    for k in range(8):
        plate.block(-90,GOLD,centre-.869+.247*k,-TOP-.393,level+.006,.126,.364,.014)
    p.pair(plate,m)
    y=-ENTRY
    entry=p.at(x,y)
    curb=r.at(s)[2]+.078-p.p[2]
    p.checkpath('curb'+str(side),[(x,y,curb),tuple(xyz[len(chain)//2]),(pivot,y,level),(centre,y,level)],.176)
    print(side,'curb',entry[:2].round(4),'to deck',round(-level,3),'step',round(-level/(3*COUNT),3),
          'gap',np.round(xyz[:,0]*side,2),'to',round(WIDTH*-.5+h,2))
    return level

def stair(p,r,h,side,ground):
    z=foot(p,r,h,side)
    step=-z/(COUNT*3)
    assert .126<step<.202
    y=-TOP
    x=side*h
    detail=Shape()
    proxy=Shape()
    path=[(x,-ENTRY,z)]
    margin=[]
    half=WIDTH*.5
    for j in range(3):
        stop=y+RISE
        v=z+step*COUNT
        path.extend(((x,y,z),(x,stop,v)))
        for a in (detail,proxy):ramp(a,81,SLATE,WIDTH,y,z,stop,v,.306)
        for i in range(COUNT):
            t=y+GO*(i+.5)
            height=z+step*(i+1)
            margin.append(height-ground(x,t))
            detail.block(-82,PAVERS if i%3 else tone(PAVERS,.932),.0,t,height-.127,WIDTH-.057,GO+.002,.254)
            detail.block(-91,DUSK,.0,t-GO*.384,height+.003,WIDTH-.128,.028,.007)
            if i in (0,COUNT-1):detail.block(-90,GOLD,.0,t,height+.004,WIDTH-.202,.034,.007)
        for left in (-1.,1.):
            a=left*(half-.083)
            rail(detail,(a,y,z+step*.5),(a,stop,v+step*.5),True)
            for sheet in (detail,proxy):
                sheet.strut(91,RED,(a,y-.054,z-.053),(a,stop+.042,v-.025),.193,.423)
            detail.strut(-91,SHADOW,(a,y-.082,z-.202),(a,stop+.041,v-.214),.214,.094)
        if j<2:
            landing=stop+REST*.5
            for a in (detail,proxy):
                a.block(81,STONE,.0,landing,v-.157,WIDTH+.052,REST+.014,.314)
                for left in (-1.,1.):
                    a.block(91,RED,left*(half-.083),landing,v-.012,.193,REST+.01,.393)
            for left in (-1.,1.):
                rail(detail,(left*(half-.083),stop,v+step*.5),(left*(half-.083),stop+REST,v+step*.5),True)
            base=ground(x,landing)
            footing(detail,.0,landing,v-.311,base,.676,1.092)
            proxy.block(81,STONE,.0,landing,(v+base)*.5-.45,1.01,1.146,max(.391,v-base+.9))
            detail.block(81,BEIGE,.0,landing,v-.538,2.143,.934,.446)
            for post in (-.935,.935):
                detail.strut(-91,DUSK,(post,landing,v-.231),(post,landing,v+1.964),.103)
                detail.block(-110,LAMP,post,landing,v+1.882,.198,.177,.336)
                detail.block(-91,RED,post,landing,v+2.057,.232,.263,.047)
        y,z=stop+REST,v
    print(side,'treads min margin',round(min(margin),3))
    p.pair(detail,proxy,x=x)
    path.append((x,.0,.0))
    for j,dx in enumerate((-.404,.0,.404)):
        p.checkpath(f'flight{side}{j}',[(u+dx,t,z0) for u,t,z0 in path],.163)
    p.shot('climb'+str(side),x,-ENTRY,path[0][-1],90.,23.,hour=13.834)
    p.shot('descent'+str(side),x,-.657,.0,-90.,-24.,hour=17.122)

def periscope():
    # Cast bronze and black rubber twin viewing head. Axis looks down
    # the road. Two parts of the stand meet at the azimuth scale.
    a=Shape()
    a.drum(81,SLATE,.0,.0,.0,.334,.115,16,.288)
    a.drum(90,BRONZE,.0,.0,.114,.218,.069,16)
    a.drum(91,DUSK,.0,.0,.173,.143,.889,12,.071)
    for i in range(8):
        t=i*pi*.25
        a.drum(-91,STEEL,.185*cos(t),.185*sin(t),.18,.021,.03,6)
    a.drum(90,BRASS,.0,.0,.995,.156,.168,16,.189)
    a.drum(91,DUSK,.0,.0,1.111,.166,.115,16)
    for s in (-1.,1.):
        x=s*.169
        a.block(-91,DUSK,x,.0,1.327,.054,.119,.389)
        a.pole(-90,BRONZE,(x,.0,1.451),(s*.214,.0,1.451),.084,n=12)
        a.pole(91,GREEN,(s*.061,.224,1.50),(s*.073,-.289,1.414),.036,.072,16)
        a.pole(-91,DUSK,(s*.061,.233,1.502),(s*.061,.179,1.493),.04,n=16)
        a.pole(-90,BRASS,(s*.073,-.254,1.419),(s*.073,-.299,1.411),.075,n=16,cap=False)
        a.pole(-91,srgb('22293d'),(s*.073,-.287,1.413),(s*.073,-.293,1.412),.066,n=16)
    a.block(-91,GREEN,.0,.0,1.453,.254,.187,.157)
    a.drum(-91,RED,.0,.0,1.525,.043,.041)
    return a


def terrace(p,h,side,terrain,plants):
    from parks import refuse
    # Hillside ends in different lengths, one an observation bay and
    # the other a covered bench with an open screen against the sun.
    width=4.632 if side>0 else 5.053
    near=h+1.556
    far=near+width
    mid=(near+far)*.5
    depth=5.762
    outer=depth*.5
    a=Shape()
    low=Shape()
    for plate in (a,low):
        plate.block(81,STONE,side*mid,.0,-.291,width,depth,.467)
        plate.block(87,ASH,side*mid,.0,-.029,width,depth,.058)
        plate.block(81,BLOCK,side*mid,-outer,-.331,width+.043,.095,.455)
        plate.block(81,BLOCK,side*mid,outer,-.331,width+.043,.095,.455)
    for y in np.linspace(-outer+.19,outer-.19,29):
        a.block(-87,NUT,side*mid,y,.002,width,.013,.006)
    for y in (-1.,1.):
        position=side*(mid+.529)
        v=y*(outer-.924)
        z=terrain(position,v)
        footing(a,position,v,-.499,z,1.251,1.325,True)
        low.block(81,BLOCK,position,v,(z-.94)*.5,1.369,1.423,max(.711,-z+.15))
        rail(a,(side*(near+.056),y*(outer-.102),.0),(side*(far-.097),y*(outer-.102),.0))
        rail(a,(side*(near+.056),y*(outer-.102),.0),(side*(near+.056),y*(HALF-.159),.0))
        if y>0:
            rail(a,(side*(h-.16),HALF-.159,.0),(side*(near+.056),HALF-.159,.0),True)
        else:
            rail(a,(side*(h+1.037),-HALF+.159,.0),(side*(near+.056),-HALF+.159,.0))
    rail(a,(side*(far-.097),-outer+.102,.0),(side*(far-.097),outer-.102,.0))
    for y in (-1.563,1.563):
        x=side*(far-.537)
        a.block(81,SLATE,x,y,.271,.744,1.836,.535)
        a.block(81,BEIGE,x,y,.553,.833,1.896,.092)
        a.block(84,SCORIA,x,y,.612,.679,1.754,.042)
        for j in range(9):
            plants.pins(p,x+.137*cos(j*pi),y-.714+.18*j,('Heath',16,22,19,17)[j%5],.397,.632,.558)
        a.block(-110,LAMP,x-.397*side,y,.376,.053,1.579,.089)
    if side>0:
        p.put(periscope(),mid-.114,-2.35)
        sit(p,mid+.407,1.93,-.08,1)
        refuse(p,near+.522,2.163,2)
        p.checkpath('optics',[(h,.37,0.),(mid-.114,.37,0.),(mid-.114,-1.464,0.)])
        p.shot('optics',mid-.281,-1.558,.0,-77.,-8,hour=8.42)
        p.shot('crown',mid,1.139,.0,-164.,6.,hour=11.19)
        p.shot('overroad',mid-1.101,-2.194,.0,-110.,-13,hour=13.6)
        p.site(NUMBER,'park',NAME,mid-.114,-1.464,.0,-90.,extra='帆港 观景台 望远镜 人行桥')
    else:
        for front in (-1.,1.):
            y=front*2.166
            for i in (-1.,1.):
                u=-mid+i*1.647
                for sheet in (a,low):
                    sheet.strut(91,DUSK,(u,y,.0),(u+.411*i,y,3.22+.257*i),.185,.219)
                a.block(91,STEEL,u,y,.103,.37,.321,.229)
                a.block(-110,LAMP,u+.379*i,y,2.807+.257*i,.214,.238,.237)
                a.block(91,STEEL,u+.379*i,y,2.911+.257*i,.241,.259,.091)
            a.strut(91,RED,(-mid-2.192,y,2.962),(-mid+2.192,y,3.477),.188,.215)
            a.strut(-110,LAMP,(-mid-1.421,y,2.945),(-mid+1.417,y,3.29),.061,.038)
        for sheet in (a,low):
            sheet.strut(91,GREEN,(-mid-2.358,0.,3.123),(-mid+2.358,0.,3.679),5.466,.136)
            for j in (-1.,1.):
                sheet.block(91,RED,-mid+2.355*j,.0,3.402+j*.277,.12,5.54,.228)
        for i in range(19):
            dx=i*.233-2.089
            a.block(-87,ASH,-mid+dx,.0,3.289+dx*.118,.066,5.404,.105)
            a.block(-87,CAP,-mid+dx,.0,3.269+dx*.118,.074,5.526,.117)
        for y in np.linspace(-1.919,1.928,18):
            a.strut(-87,NUT,(-mid-1.616,y,.169),(-mid-1.987,y,3.0),.098,.153)
        sit(p,-mid-1.098,.464,pi*.5,2,True)
        refuse(p,-mid+1.53,1.301,1)
        p.checkpath('awning',[(-h,.0,.0),(-mid+.11,.0,.0),(-mid+.11,1.484,.0)])
        p.shot('shade',-mid+.841,-1.622,.0,129.,7,hour=16.351)
        p.shot('borrow',-mid+.11,.036,.0,.51,5,hour=20.643)
    p.pair(a,low)

def install(data,fields,target,proof):
    from gardens import Nursery
    info=Survey(data,fields)
    r=info.links[STREET]
    b=Plans(target,proof,'ZZOverlook')
    plants=Nursery(183991)
    centre,angle,h=section(r)
    p=Plot(b,36,centre+[.0,.0,DECK],angle)
    def terrain(x,y):
        return float(info.ground(p.at(x,y)[:2]))-p.p[2]
    print('axis',p.p,degrees(p.a),'road',r.half,'offset',h)
    p.parcel(.0,.0,h*2+14.321,6.196,1)
    arch(p,h)
    for side in (-1.,1.):
        p.parcel(side*h,-ENTRY*.5,4.122,ENTRY+4.366,1)
        print('terrain profiles',side)
        for x in [h-1.,h+1.,h+4.,h+6.7]:
            print(round(x,1),np.round([terrain(side*x,y) for y in range(-22,5,2)],2))
        plinths(p,h,side,terrain)
        stair(p,r,h,side,terrain)
        terrace(p,h,side,terrain,plants)
        p.shot('corner'+str(side),-side*1.897,-32.594,-8.87,83.87,13.,hour=15.133)
    p.shot('overview',-18.12,-40.01,9.05,66.23,-17.31,hour=9.721)
    p.shot('under',1.802,-11.6,-8.118,90.,25.1,hour=11.171)
    p.shot('entry',.24,-58.041,-10.661,90.,7.,hour=18.948)
    p.shot('afterdark',-1.661,-27.881,-8.733,90.,11.,hour=21.536)
    p.shot('guard',h-1.861,-ENTRY,-9.182,68.,14.,hour=10.44)
    for j,s in enumerate((66.,128.,168.,234.,276.,356.)):
        along=1. if s<AT else -1.
        v=r.at(s)
        v[:2]+=along*r.cross(s)*r.half*.47
        aim=p.at(.0,.0,-.733)-v
        yaw=degrees(atan2(aim[1],aim[0]))
        b.stamp('motor'+str(j),v+[.0,.0,.114],yaw,2.132,hour=13.141)
    from cutgardens import cutting
    cutting(p,r,AT,info,plants)
    with (target/'Plants_ZZOverlook.tsv').open('w') as f:
        for q in plants.planted:print(*q,file=f,sep='\t')
    with (proof/'wheels.views').open('w') as out:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=out)
        for way in (-1.,1.):
            t=np.linspace(AT-35.*way,AT+23.*way,173)
            for y in (1.349,2.44,r.half-1.417):
                xyz=r.at(t)
                xyz[:,:2]+=r.cross(t)*way*y
                xyz[:,2]+=.017
                check(out,'over'+str(way)+'.'+str(y),xyz,.261)
    height=float(p.p[2]-.769-np.max(r.at(np.linspace(AT-2.411,AT+2.411,61))[:,2]))
    print('minimum clearance',round(height,3),'m')
    assert height>6.2
    b.end()

if __name__=='__main__':install(*map(Path,sys.argv[1:]))

