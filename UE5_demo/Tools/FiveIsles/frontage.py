"""The strip of land between a driveway and the neighbouring shoulders.

Edges follow the final triangular ground, independent of the flat yard.
Lots over a drop keep the open view under the trestle. No pier, hedge or
rail can use the waiting area, a carriageway or an adjacent road's margin.
"""
from collections import Counter
from pathlib import Path
from math import pi,ceil,atan2,sin,cos
import random,sys
import numpy as np
from scipy.spatial import cKDTree
from forms import Shape,srgb,ASH,CEDAR,NUT,BRASS,BRONZE,TEAL,COPPER,CREAM,DARK,MIST,PLUM,WHITE,LAMP,GREY,tone
from parcels import Plans
from gardens import Nursery
from parks import PINE,SCORIA,BRICK,IVY,STRAW,STONE,CHAR,SLATE,ZINC
from verges import parcel_frame,app_width,lip
from caravan import lots
from postmarks import assign
from roadbook import Survey
from land import sample_world,pixel
from laybys import reserve
from tradepoles import place as trade_pole

SALMON=srgb('c37d5a')
MOSS=srgb('6a703a')
MILK=srgb('cab999')
CHALK=srgb('d8cbb8')
PERIMETER={
    'N':'split timber stone split cut pine',
    'W':'timber hurdle clinker country cut hurdle',
    'S':'coral braid screen coral cut braid',
    'E':'brick town clinker town steel steel'
}
SPECIES={'W':'Pear Holm Copper Poplar','S':'Palm Banana Bay Bay',
         'E':'Holm Copper Plane Plane','N':'Birch Pine Larch Spruce'}

def lamp(style,v):
    # The light plane is below its hood and participates in the same
    # finite pool as street lamps and porch lights.
    a=Shape()
    height=(3.217,2.462,3.853,3.557)[style]
    colour=[PINE,BRICK,DARK,TEAL][style]
    a.block(81,STONE,.0,.0,.084,.638,.655,.944)
    a.block(-81,CHAR,.0,.0,.537,.686,.671,.147)
    if style==2:
        a.block(91,DARK,.0,.0,height*.55,.176,.198,height*.908)
        a.block(91,ZINC,.0,.0,1.127,.249,.261,1.133)
        a.block(91,PLUM,.0,.0,1.756,.254,.266,.151)
        a.strut(91,DARK,(.0,.0,height-.61),(.0,-.763,height-.01),.111,.088)
        a.block(91,DARK,.0,-.384,height,.263,1.289,.173)
        a.block(-110,LAMP,.0,-.581,height-.107,.239,.807,.046)
    elif style==1:
        a.block(80,BRICK,.0,.0,1.004,.527,.506,.847)
        a.block(81,ASH,.0,.0,1.431,.617,.606,.116)
        a.drum(91,CHAR,.0,.0,1.463,.112,.345,9)
        a.drum(91,DARK,.0,.0,1.751,.246,.079,11)
        a.globe(-110,LAMP,(.0,.0,2.021),.269,n=13,high=1.184)
        a.drum(-91,BRASS,.0,.0,2.284,.224,.117,12,.122)
        a.drum(-91,BRONZE,.0,.0,2.393,.044,.137,8)
    else:
        crown=height-.18
        a.block(87,NUT,.0,.0,(crown+.509)*.5,.241,.222,crown-.496)
        a.strut(87,CEDAR,(.0,.0,crown-.754),(.0,-.561,crown-.043),.089)
        a.block(87,CEDAR,.0,-.256,crown,.211,1.156,.14)
        for z in (.688,1.566,crown-.182):
            a.block(-91,colour,.0,.0,z,.274,.279,.106)
        a.drum(-90,BRASS,.0,-.61,crown-.368,.033,.337,8)
        a.drum(-92,colour,.0,-.61,crown-.529,.337,.194,10,.104)
        a.drum(-110,LAMP,.0,-.61,crown-.854,.184,.346,10)
        a.drum(-91,DARK,.0,-.61,crown-.927,.237,.095,10,.211)
        for j in range(4):
            t=j*pi*.5+v*.41
            a.drum(-90,BRONZE,.196*cos(t),-.61+.196*sin(t),crown-.878,.017,.37,6)
    return a

def reveal(style,v):
    a=Shape()
    if style in ('timber','split','hurdle','pine','screen','braid'):
        c=ASH if style in ('screen','braid') else CEDAR if v!=2 else NUT
        a.block(87,c,.0,.0,.389,.161,.181,1.536)
        a.block(-91,BRONZE,.0,.0,1.074,.193,.206,.119)
        if style in ('screen','braid'):
            for i in range(4):
                a.block(-96,STRAW,.0,.0,.781+i*.048,.172,.197,.038)
        a.block(-87,tone(c,.83),.0,.0,1.168,.187,.202,.073)
    elif style=='steel':
        a.block(81,STONE,.0,.0,.026,.391,.405,.795)
        a.block(91,CHAR,.0,.0,.721,.114,.168,.912)
        a.block(-120,STRAW,.0,.0,1.034,.125,.178,.114)
    else:
        clinker=style in ('brick','clinker','country')
        stone=CREAM if style=='coral' else SLATE if style=='town' else STONE
        a.block(80 if clinker else 81,BRICK if clinker else stone,.0,.0,.312,.48,.456,1.431)
        a.block(81,stone,.0,.0,1.036,.557,.524,.139)
        if style=='town':a.block(-91,DARK,.0,.0,1.127,.509,.487,.062)
    return a

def panel(style,v,rise):
    # A two-metre bay. Both ends match the measured sockets even where
    # the slope runs against the longitudinal grade of the main drive.
    a=Shape()
    wood=(ASH,CEDAR,NUT)[v]
    def rail(m,c,z,b,h,offset=.0):
        a.strut(m,c,(.0,offset,z),(2.,offset,z+rise),b,h)
    if style in ('timber','split','hurdle','pine','country'):
        for z in (.415,.879):rail(87,wood,z,.135,.112)
        if style in ('hurdle','split'):
            a.strut(87,NUT,(0.,.089,.279),(2.,.089,1.013+rise),.071,.091)
            if style=='split':a.strut(87,NUT,(0.,-.089,1.013),(2.,-.089,.279+rise),.071,.091)
        elif style=='pine':
            for i in range(6):a.block(87,wood,(i+.5)/3.,.082,.631+rise*(i+.5)/6.,.179,.069,.808)
    elif style=='steel':
        for z in (.439,1.132):rail(91,CHAR,z,.111,.087)
        for i in range(6):a.block(91,SLATE,(i+.5)/3.,.0,.766+rise*(i+.5)/6.,.039,.065,.722)
    elif style=='braid':
        for z in (.478,.867):
            def curve(t):
                return t*2.,.0,z+rise*t-.167*sin(t*pi)
            for i in range(5):a.pole(96,STRAW,curve(i/5.),curve((i+1)/5.),.046,n=7)
    elif style=='screen':
        for z in (.287,.884):rail(87,wood,z,.122,.113)
        for i in range(11):
            a.drum(87,ASH if i%3 else CEDAR,(i+.5)*2./11.,.09,-.12+rise*(i+.5)/11.,.063,
                   1.174+.093*sin(i+v),7)
    else:
        mat=80 if style in ('brick','clinker') else 98 if style=='coral' else 81
        c={'coral':MILK,'brick':BRICK,'clinker':SALMON,'cut':SCORIA,'town':SLATE,'stone':GREY}[style]
        rail(mat,c,.071,.301,.797)
        rail(81,STONE if style!='coral' else CHALK,.496,.367,.109)
        if style=='brick':
            for i in range(6):a.block(91,CHAR,(i+.5)/3.,.0,.746+rise*(i+.5)/6.,.048,.053,.461)
            rail(91,CHAR,.979,.08,.063)
    return a

def obstructions(survey):
    roads=[];widths=[]
    for branch in survey.links.values():
        markers=np.linspace(.0,branch.run,1+int(ceil(branch.run/1.21)))
        roads.extend(branch.at(markers)[:,:2])
        widths.extend([branch.edge]*len(markers))
    return cKDTree(roads),np.asarray(widths),reserve(survey)

class Frame:
    def __init__(self,court,profile,original,limits,book,nursery):
        self.info=profile
        self.old=original
        self.tree,self.widths,self.mask=limits
        self.n=nursery
        self.yard=court
        self.plot=parcel_frame(book,court.lot)
        self.rng=random.Random(court.seed+87691)
        self.c=court.coast
        self.w=court.width*.5
        self.d=court.lot.start-court.lot.edge
        self.inset=max(app_width(court.lot),lip(court.lot))+1.091
        self.record=Counter()
        self.boxes=[]
    def sample(self,x,y,extra=0.):
        if abs(x)<self.inset+extra or abs(x)>self.w-.673-extra:return None
        if y>-.831-extra or y< -self.d+2.08+extra:return None
        pt=self.plot.at(x,y,.0)
        dist,j=self.tree.query(pt[:2])
        if dist<self.widths[j]+2.238+extra:return None
        col,row=pixel(pt[:2])
        if self.mask[row,col]:return None
        z=float(sample_world(self.info,pt[0],pt[1]))
        if z<.71 or abs(z-self.yard.lot.doorbase)>3.93:return None
        if abs(z-self.old.h[row,col])>6.1:return None
        return z-self.yard.lot.doorbase
    def fence(self,sign,style):
        rng=self.rng
        # Sometimes return down the side towards the apron instead of
        # building a straight wall all the way across the frontage.
        start=self.inset+1.436
        run=self.w-start-1.411
        if run<2.65:return
        length=rng.uniform(.583,.913)*run
        back=rng.uniform(.34,.493)*self.d
        yaw=sign*rng.uniform(-.16,.16)
        if rng.random()<.27:
            start=self.w-.979-length
            yaw*=1.55
        bays=max(1,int(length/1.911))
        gap=length/bays
        last=None
        v=rng.randrange(3)
        for j in range(bays+1):
            x=sign*(start+cos(yaw)*j*gap)
            y=-back+sin(yaw)*j*gap
            z=self.sample(x,y,.21)
            if z is None:break
            if last is not None:
                delta=z-last[2]
                if abs(delta)>.551:break
                mid=self.sample((x+last[0])*.5,(y+last[1])*.5)
                if mid is None or abs(mid-.5*(z+last[2]))>.214:break
                if j==1:self.plot.model(('bank.post',style,v),lambda:reveal(style,v),*last,k=10)
                self.plot.model(('bank.post',style,v),lambda:reveal(style,v),x,y,z,k=10)
                angle=atan2(y-last[1],x-last[0])
                rise=round(delta*20)*.05
                self.plot.model(('bank.rail',style,v,rise),lambda:panel(style,v,rise),
                                *last,angle,10,size=(gap*.5,1.,1.))
                self.plot.parcel(.5*(last[0]+x),.5*(last[1]+y),gap+.78,1.456,4)
                self.boxes.append((.5*(x+last[0]),.5*(y+last[1]),gap*.5+.547,1.077))
                self.record[style]+=1
            last=(x,y,z)
    def lantern(self,sign,style):
        x=sign*(self.inset+.152)
        y=-self.d*.532
        z=self.sample(x,y)
        if z is None or abs(z)>1.891:return
        v=self.rng.randrange(3)
        angle=pi*.5 if sign<0 else -pi*.5
        self.plot.model(('bank.lamp',style,v),lambda:lamp(style,v),x,y,z,angle,10)
        self.plot.parcel(x,y,1.37,1.37,4)
        self.boxes.append((x,y,1.042,1.042))
        self.record['lights']+=1
    def bank(self,sign,qty):
        rng=self.rng
        if self.inset>self.w-2.34:return
        species=rng.choice(SPECIES[self.c].split())
        for j in range(qty):
            x=sign*rng.uniform(self.inset+1.622,self.w-.788)
            y=-rng.uniform(1.052,self.d-2.413)
            if any(abs(x-u)<w and abs(y-v)<d for u,v,w,d in self.boxes):continue
            z=self.sample(x,y)
            if z is None:continue
            k='Heath' if rng.random()<.585 else species
            if k!='Heath' and (y>-2.16 or any(abs(x-m)<3.236 and abs(y-a)<2.672 for m,a,_,_ in self.boxes)):
                k='Heath'
            width=rng.uniform(.463,.704)
            height=width*rng.uniform(.957,1.227)
            self.n.pins(self.plot,x,y,k,width,z-.093,height)
            self.record['shrubs' if k=='Heath' else 'trees']+=1
            self.boxes.append((x,y,1.39 if k=='Heath' else 3.291,1.387 if k=='Heath' else 2.863))
            self.plot.parcel(x,y,2.756,2.756,4)
            for i in range(rng.randint(1,3)):
                u=x+rng.uniform(-.769,.769)
                v=y+rng.uniform(-.552,.552)
                a=self.sample(u,v)
                if a is None or abs(a-z)>.471:continue
                self.n.pins(self.plot,u,v,rng.choice((16,18,19,22,23)),.794,a-.041,.846)
                self.record['ground']+=1
    def compose(self):
        rng=self.rng
        lot=self.yard.lot
        a=rng.choice([-1,1])
        if self.d<4.673:return
        if not lot.elevated and self.w>10.3 and rng.random()<.72:
            style=rng.choice(PERIMETER[self.c].split())
            self.fence(a,style)
            if self.w>16.11 and rng.random()<.533:self.fence(-a,style)
        if any(h.sign for h in self.yard.doors) or rng.random()<.251:
            style='NWES'.index(self.c)
            self.lantern(-a,style)
            if self.w>19.4 and rng.random()<.388:self.lantern(a,style)
        trade_pole(self)
        for side in (-1,1):
            self.bank(side,rng.randint(2,3+int(self.w*.186)))

def install(base,datum,survey,selection,dest,review):
    plan=assign(lots(selection))
    info=Survey(survey,base/'fields.npz')
    limits=obstructions(info)
    final=np.load(datum/'fields.npz')['h']
    book=Plans(dest,review,'ZZFringes')
    n=Nursery(183795)
    summary=Counter()
    with (review/'verge.tsv').open('w') as f:
        for court in plan:
            edge=Frame(court,final,info,limits,book,n)
            edge.compose()
            summary.update(edge.record)
            print(court.rank,court.label,court.ward,*[k+'='+str(v) for k,v in edge.record.items()],sep='\t',file=f)
            if edge.record:
                p=edge.plot
                lot=court.lot
                for side in (1,-1):
                    x=.782*lot.lane*side
                    p.checkpath('edge'+str(court.rank)+'_'+str(side),
                                [(x,-lot.start+lot.edge+.39,lot.z-lot.doorbase+.094),(x,.66,.0)],step=.722)
    with (dest/'Plants_ZZFringes.tsv').open('w') as f:
        for row in n.planted:print(*row,file=f,sep='\t')
    print('features',summary,len(n.planted))
    assert len(n.planted)<14500
    book.end()

if __name__=='__main__':install(*map(Path,sys.argv[1:]))
