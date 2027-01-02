"""Street trades, small workshops and shelters on the intercity approaches.

One counter operation is backed by a public service and two measured walks
on the staff side. Fixtures are fitted using actual bounds (including the
stock on top), with both guest and staff approaches kept out of the solve.
"""
import math
from functools import lru_cache
from collections import Counter
import random
import numpy as np

from forms import Shape,srgb,pi,CREAM,ASH,BRONZE,NUT,MIST,DARK,GREY,PLUM,BRASS,TEAL,tone
from benchstock import object_model,reach

from civic import station
from joinery import make,light
from rooms import divide,detail
from trailrooms import Space,Aisles,path,apartment_wing,rug
from postmarks import DEPARTMENTS,HOME

WALLS={
 'watch':'receiver paper locker supply show:map store',
 'tanks':'pump gas tools pump locker box',
 'forge':'tools gas tyres show:motor saw crate',
 'cargo':'offer:boxes:post supply locker show:dispatch box crate',
 'store':'store shelf crate box locker supply',
 'timber':'saw timber tools show:bench crate',
 'boats':'show:chart saw timber show:motor tools locker',
 'nets':'loom folded show:sail basket shelf crate',
 'garden':'sprout show:bulb flowers shelf basket planter',
 'packer':'offer:market:fresh show:dispatch saw crate store box',
 'grain':'bin bin supply offer:boxes:scale basket crate',
 'office':'writing paper archive show:map desk bookcase planter',
 'radio':'receiver receiver locker show:optic paper archive',
 'archive':'archive bookcase show:reader bookcase desk shelf',
 'artist':'drawing show:clay show:map show:bulb bookcase case',
 'music':'show:keys show:sound desk case shelf lounge',
 'baker':'oven offer:counter:bake kit:sink offer:booth:bake kitchen meal',
 'cook':'kit:range kit:sink bottles offer:booth:soup kitchen meal',
 'grill':'kit:range kit:sink offer:counter:grill bottles meal',
 'coffee':'offer:counter:coffee bottles offer:high:tea meal kit:sink',
 'fresh':'offer:market:fresh bottles basket offer:market:provision shelf',
 'fish':'offer:market:fish bottles kit:sink crate offer:market:smoke',
 'milk':'bottles offer:market:dairy bottles store kit:chiller',
 'grocer':'offer:market:provision bottles offer:facing:provision store supply',
 'iron':'tools show:bench offer:boxes:tool gas show:mill shelf',
 'parts':'show:motor offer:boxes:salvage tyres tools crate',
 'wheel':'tyres tools tyres gas show:motor',
 'plant':'sprout show:bulb offer:market:floral basket planter',
 'book':'bookcase show:reader offer:facing:book bookcase lounge',
 'studio':'drawing show:clay show:map shelf offer:living:design',
 'loom':'folded loom outfit show:stitch locker',
 'basket':'offer:market:basket basket folded show:bulb shelf',
 'post':'show:dispatch archive offer:boxes:post paper shelf',
 'aid':'offer:market:pharma locker archive kit:vanity case cot',
 'toy':'offer:train:toy offer:facing:toy shelf offer:train:toy case',
 'camera':'show:camera show:optic archive desk case',
 'climb':'offer:outerwear:climb outfit locker show:map shelf',
 'tackle':'rods show:chart offer:outerwear:tackle rods shelf show:optic crate',
 'boat':'oars show:chart locker outfit show:motor oars supply',
 'dive':'air offer:outerwear:dive outfit supply air show:chart locker',
 'jewel':'show:jewels show:bench case desk show:optic',
 'kiln':'show:clay offer:boxes:kiln show:bulb shelf',
 'around':'lounge writing flowers kit:screen planter bookcase',
}
ISLANDS={
    'watch':'show:map lounge','tanks':'pump tools','forge':'gas saw show:motor',
    'cargo':'offer:boxes:post crate','store':'supply crate offer:boxes:post',
    'timber':'saw timber','boats':'timber show:chart','nets':'loom basket',
    'garden':'sprout planter show:bulb','packer':'crate offer:market:fresh',
    'grain':'bin offer:boxes:scale','office':'writing paper','radio':'show:optic paper',
    'archive':'show:reader writing bookcase','artist':'show:map show:clay',
    'music':'show:keys show:sound','book':'show:reader offer:facing:book',
    'wheel':'tyres show:motor','toy':'offer:train:toy','aid':'bench lounge',
    'climb':'offer:outerwear:climb','dive':'air offer:outerwear:dive','loom':'show:stitch',
    'tackle':'rods offer:outerwear:tackle','boat':'oars show:motor',
    'grocer':'offer:facing:provision offer:market:provision',
    'coffee':'offer:booth:coffee offer:high:coffee','grill':'meal offer:high:grill',
    'cook':'offer:booth:noodle meal','baker':'offer:counter:bake meal',
}
# Account category versus the equipment actually on the work surface.

@lru_cache(None)
def dimensions(label,v,spin):
    base,end=reach(label,v)
    length,breadth=end[:2]-base[:2]
    mid=(end[:2]+base[:2])*.5
    c,s=round(math.cos(spin*pi*.5)),round(math.sin(spin*pi*.5))
    dx,dy=c*mid[0]-s*mid[1],s*mid[0]+c*mid[1]
    assert end[2]<3.125,(label,end)
    if spin%2:length,breadth=breadth,length
    return float(length),float(breadth),float(dx),float(dy)

class Floor:
    def __init__(self,p,width,d,style,v,seed):
        self.p=p
        self.left=-width*.5+.206;self.right=-self.left
        self.begin=.232;self.back=d-.202
        self.w=self.right-self.left;self.d=self.back-self.begin
        self.used=[]
        self.style=style
        self.variant=v
        self.rng=random.Random(seed)
        self.placed=[]
    def clear(self,x,y,w,d,extra=.0):
        if x<self.left+w*.5-.001 or x>self.right-w*.5+.001:return False
        if y<self.begin+d*.5-.001 or y>self.back-d*.5+.001:return False
        return all((abs(x-u)>=(w+a)*.5+extra or abs(y-z)>=(d+b)*.5+extra) for u,z,a,b in self.used)
    def keep(self,x,y,w,d):self.used.append((x,y,w,d))
    def walk(self,x,y,u,v,r=.68):
        self.keep((x+u)*.5,(y+v)*.5,abs(x-u)+r*2,abs(y-v)+r*2)
    def put(self,tag,x,y,spin=0,margin=.087):
        i=(len(self.placed)+self.variant)%3
        w,d,dx,dy=dimensions(tag,i,spin)
        if not self.clear(x,y,w,d,margin):return False
        self.p.model(('stops.stock',tag,i),lambda:object_model(tag,i),x-dx,y-dy,.0,spin*pi*.5,13,dry=True)
        self.keep(x,y,w,d)
        self.placed.append((tag,x,y,w,d))
        return True
    def wall(self,k,names):
        """A work run is built end to end, not scattered across the room."""
        side=k%2
        low,high=(self.begin,self.back) if side else (self.left,self.right)
        reverse=1 if self.rng.random()<.5 else -1
        count=0
        while count<len(names)*2:
            tag=names[count%len(names)]
            i=(len(self.placed)+self.variant)%3
            w,d,dx,dy=dimensions(tag,i,k)
            span=d if side else w
            if low+span>high:break
            along=low+.5*span if reverse==1 else high-.5*span
            if k==1:x,y=self.left+w*.5,along
            elif k==3:x,y=self.right-w*.5,along
            elif k==2:x,y=along,self.begin+d*.5
            else:x,y=along,self.back-d*.5
            if self.put(tag,x,y,k):step=span+self.rng.uniform(.108,.338)
            else:step=.351
            if reverse==1:low+=step
            else:high-=step
            count+=1
            if high-low<.48:break
    def fill(self,main,front=True):
        names=WALLS[self.style].split()
        order=[0,1,3] if main else [1,3,0]
        if self.variant%2:order[0],order[2]=order[2],order[0]
        for n,k in enumerate(order):
            # Keep the trade-specific lead fixture but vary the returns.
            delta=0 if not n else (n*2+self.variant+self.rng.randrange(len(names)))%len(names)
            self.wall(k,names[delta:]+names[:delta])
        if front and self.d>4.:
            extras='bench planter' if self.style in ('office','around','artist','book') else 'bench locker' if self.style=='watch' else 'stool basket'
            self.wall(2,extras.split())
        # A freestanding set has its own working clearance and open
        # approach. Additional islands require a real third aisle.
        objects=ISLANDS.get(self.style,names[0]).split()
        spin=self.variant%2
        for x,y in main:
            for tag in objects:
                if self.put(tag,x,y,spin,.513):break
        if self.w*self.d>65.:
            candidates=[(x,y) for x in np.linspace(self.left+1.767,self.right-1.767,int(self.w/1.11))
                         for y in np.linspace(self.begin+1.527,self.back-1.527,int(self.d/1.03))]
            self.rng.shuffle(candidates)
            for i,(x,y) in enumerate(candidates):
                if sum(w*d for _,_,_,w,d in self.placed)>.32*self.w*self.d:break
                self.put(objects[i%len(objects)],x,y,(self.variant//2)%2,.924)
        if not self.placed:
            for f in ('case','bench','box'):
                w,d,*_=dimensions(f,self.variant%3,0)
                if self.put(f,.0,self.back-.5*d):break
        assert self.placed,(self.style,self.w,self.d)

def fill_rear(p,role,w,d,v):
    if role in ('utility','study','single','drawing','galley','bunks'):
        apartment_wing(p,role,w,d,v)
        return
    store=Floor(p,w,d,role,v,int(w*333+v*293+d*512))
    store.keep(.0,1.177,2.793,3.126)
    store.walk(.0,1.1,.0,d*.564)
    store.fill([(-w*.198,d*.497),(w*.199,d*.497)])
    light(p,.0,d*.542,3.067,'tube' if v%2 else 'lamp')

def workshop_rooms(sp,usage):
    n=sp.width
    wants=sp.unit.job
    if wants in ('archive','office','radio','music','artist','watch'):
        roles=['study','archive','artist'] if sp.level%2 else ['around',usage,'utility']
    elif usage in ('baker','cook','coffee','grill','fish','milk'):
        roles=['galley','store','utility']
    elif usage=='aid':roles=['office','utility','aid']
    elif usage in ('plant','fresh','packer','garden','grain'):
        roles=['garden','store','office']
    elif usage in ('post','studio','toy','jewel','book','kiln','camera'):
        roles=['office',usage,'store']
    else:roles=[usage,'office','store']
    if sp.id%2:roles[:2]=roles[1::-1]
    if n>=14.7:
        units=[(roles[0],n*.348),(roles[1],n*.326),(roles[2],0.)]
    elif n>=8.381:
        units=[(roles[0],n*.479),(roles[1],0.)]
    else:units=[(roles[0],n)]
    sp.rooms(units,fill_rear)


def till(sp):
    if sp.small:
        a=.0
        x=.247*sp.door+sp.side*(.473+.095*(sp.id%4))
        y=sp.d-(2.785+.071*(sp.id%4))
        u,v=x,y-1.24
        swing=sp.side
    else:
        a=-sp.side*pi*.5
        x=sp.side*(sp.w*.5-2.326-.139*(sp.id%4))
        y=min(3.794,sp.limit*.5)
        u,v=x-sp.side*1.24,y
        swing=-sp.side
    return x,y,a,u,v,swing

def work_start(sp):
    last=sp.d if sp.small else sp.limit
    end=min(last*.64,sp.lane) if sp.small else sp.lane
    bank=sp.side*sp.w*(.253 if sp.id%2 else .195)
    y=min(last*(.473+.093*(sp.id%3)),end)
    return end,bank,y

def walk_in(unit):
    """Continue inside along the same passages reserved by Floor.walk."""
    if unit.job in HOME:return []
    sp=Aisles(unit)
    if unit.job not in DEPARTMENTS:
        _,bank,y=work_start(sp)
        return [(sp.door,y),(bank,y)]
    # At the short end, keep the customer's point, the clerk and the
    # clerk's two work stations clear. Do not cut through a display case.
    x,y,a,u,v,swing=till(sp)
    side=(u+math.cos(a)*1.682*swing,v+math.sin(a)*1.682*swing)
    return [(sp.door,v),(u,v),side]

def counter(sp,ft,cases):
    """Keep a clear passage past a short end, including the seller's return."""
    h=sp.unit
    p=sp.p
    x,y,a,u,v,swing=till(sp)
    if sp.small:ft.keep(x,y+.048,4.634,3.931)
    else:ft.keep(x+sp.side*.045,y,3.932,4.574)
    ft.walk(sp.door,1.53,sp.door,v)
    ft.walk(sp.door,v,u,v)
    path(p,sp.tag+'.serve',[(sp.door,1.53),(sp.door,v),(u,v)])
    q=p.shift(x,y,theta=a)
    from shopfitting import install
    install(q,h.job,h.sign,cases,h.key)
    station(q,h.key,h.title,.0,-1.24,90.,h.job,alt=(.0,1.075))
    for j,side in enumerate((-1,1)):
        dx=side*(.804+.109*((sp.id+j)%4))
        points=[(.0,1.075),(dx,1.075),(dx,1.277)]
        for xx,yy in points:q.plans.record('duty',2200000+10*h.key,j,*q.at(xx,yy,.0))
        path(q,sp.tag+'.shop'+str(j),points)
    path(q,sp.tag+'.service',[(.0,-1.24),(1.864*swing,-1.24),(1.864*swing,1.075),(.0,1.075)])
    q.shot('till'+str(h.key),-1.193*swing,-2.904,.0,90.-swing*21.,-13.25,hour=14.23)

def business(sp,cases):
    h=sp.unit
    job=h.job
    use=DEPARTMENTS[job][2] if job in DEPARTMENTS else job
    office=job in ('watch','artist','radio','office','archive','music','book')
    last=sp.d if sp.small else sp.limit
    p=sp.p
    ft=Floor(p,sp.w,last,use,sp.v,59451+h.key*229+sp.level*727)
    ft.keep(sp.door,.591,2.932,3.157)
    sp.corridor()
    if job in DEPARTMENTS:
        assert not sp.upper
        if not sp.small:ft.walk(sp.door,.0,sp.door,sp.lane)
        counter(sp,ft,cases)
    else:
        end,bank,y=work_start(sp)
        ft.walk(sp.door,.0,sp.door,end)
        ft.walk(sp.door,y,bank,y)
        path(p,sp.tag+'.work',[(sp.door,1.641),(sp.door,y),(bank,y)])
        if sp.small:path(p,sp.tag+'.end',[(sp.door,y),(sp.door,end)])
    spaces=[(-sp.side*sp.w*.236,last*.473),(sp.side*sp.w*.255,last*.631)]
    if sp.id%3==2:spaces.reverse()
    ft.fill(spaces)
    over='lamp' if office else 'tube'
    light(p,sp.door,last*.422,3.032,over)
    if sp.w>10.19:
        light(p,-sp.side*sp.w*.32,last*.679,3.031,over)
        if job not in DEPARTMENTS:light(p,sp.side*sp.w*.31,last*.559,3.062,over)
    if not sp.small:workshop_rooms(sp,use)
    p.shot(sp.tag+'_floor',sp.door,1.172,.0,90.-sp.side*31.,-14.,hour=13.672)

