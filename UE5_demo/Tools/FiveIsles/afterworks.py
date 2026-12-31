"""Settlements left behind by the mines and the salt canal.
Occupied households share the road with shuttered work yards. The theatre,
tram stop, mechanic and inn all have actual entrances and interior routes.
"""
import sys
from courtyards import *

SALT=srgb('d3ccad')
CINDER=srgb('535356')
VERDIGRIS=srgb('37635d')

def scar(b,seed,salt):
    a=Shape()
    w=b.width;d=b.depth
    shell=DIRTY if salt else SLAG
    rng=np.random.default_rng(5822+seed*343)
    # Raised mineral deposits form an uneven band from floor level up.
    # The frame and the door swing are left intact in all vacant premises.
    for edge in (-1.,1.):
        for j in range(19):
            t=(j+.5)/19
            x=edge*(w*.5+.183)
            h=rng.uniform(.211,1.286)
            a.block(-99,tone(SALT if salt else CINDER,rng.uniform(.687,1.122)),x,d*t,h*.5,.064,d/18.78,h)
            if j%3==0:
                a.block(-99,tone(shell,rng.uniform(.67,1.)),x+edge*.047,d*t,2.274,.04,.185,.852)
    for x in np.linspace(-w*.5+.246,w*.5-.246,23):
        if abs(x-b.entry)<1.15:continue
        h=.24+.19*sin(2.17*x+seed)
        a.block(-99,tone(SALT if salt else CINDER,rng.uniform(.631,.981)),x,-.246,.5*h,w/22.,.051,h)
    if seed%3!=1:
        x=(1 if seed%2 else -1)*w*.314
        width=min(2.831,w*.31)
        for j in range(4):
            angle=.146*sin(j*2.01+seed)
            a.strut(87,tone(CEDAR,.67+j*.054),(x-width*.46,-.303,1.097+j*.358-angle),
                (x+width*.46,-.298,1.097+j*.358+angle),.067,.173)
            for s in (-1,1):
                a.block(-91,GREY,x+s*width*.419,-.349,1.097+j*.358+s*angle,.026,.034,.027)
        if seed%2:
            a.strut(87,ASH,(x-.45*width,-.376,1.101),(x+.45*width,-.376,2.139),.056,.184)
    if salt:
        for t in np.linspace(-w*.5,w*.5,int(w//3)+2):
            if abs(t)<1.738:continue
            a.block(80,DIRTY,t,-3.041,1.498,.321,.426,3.197)
            a.block(81,SLAG,t,-3.041,.332,.478,.512,.83)
            a.block(81,SALT,t,-3.041,2.887,.591,.621,.496)
        a.block(81,DIRTY,0,-1.699,3.076,w+.46,3.442,.18)
        a.block(92,GRAYBLUE,0,-3.281,2.891,w+.473,.176,.348)
        for j in range(5):
            a.block(-99,SALT,-w*.5+w*.171*j,-3.374,2.975,w*.126,.017,.084)
    else:
        a.drum(80,CINDER,.362*w,d*.74,2.982,.277,3.292,9)
        a.drum(91,RUST,.362*w,d*.74,6.274,.331,.157,10)
        for n in range(7):
            a.block(-81,GRAYBLUE,-w*.5+.287*n,d+.217,.971+n*.082,.291,.076,.117)
        lean=4.71 if b.levels>1 else 3.02
        a.pole(91,GRAYBLUE,(-w*.427,-.343,lean),(-w*.427-.234,-.609,lean+2.312),.026,n=6)
        for j in range(4):
            a.strut(-91,SLAG,(-w*.427-.697,-.617,lean+1.676+.147*j),
                               (-w*.427+.276,-.617,lean+1.676+.144*j),.024)
    b.front.put(a)

def locomotive():
    a=Shape()
    a.block(91,SLAG,0.,0.,.709,2.418,6.667,.294)
    for s in (-1,1):
        for t in (-1.,1.):
            a.block(91,RUST,1.248*s,1.883*t,.507,.167,2.327,.213)
            for y in (1.325*t,2.467*t):
                a.pole(91,CINDER,(s*.947,y,.392),(s*1.207,y,.392),.408,.408,13)
                a.pole(-91,SLAG,(s*1.21,y,.392),(s*1.308,y,.392),.171,.12,11)
        a.block(91,SLAG,.0,3.336*s,.73,2.624,.312,.522)
        for x in (-.893,.893):
            a.pole(91,RUST,(x,3.32*s,.72),(x,3.771*s,.72),.118,.252,10)
            a.pole(-89,CREAM,(x,3.38*s,1.17),(x,3.471*s,1.17),.117,n=13)
    a.block(92,VERDIGRIS,0.,-1.186,1.541,2.096,4.117,1.471)
    for s in (-1,1):
        for j in range(11):a.block(-91,CINDER,s*1.06,-1.373,1.17+j*.057,.044,2.682,.03)
        a.pole(91,GRAYBLUE,(s*1.23,-3.138,1.493),(s*1.23,2.861,1.493),.036,n=7)
        for i in range(5):a.drum(91,GALV,s*1.234,-3.13+1.477*i,.921,.029,.56,8)
        a.block(91,VERDIGRIS,s*1.076,1.983,1.596,.115,2.073,1.618)
        a.block(111,GRAYBLUE,s*1.076,1.896,2.85,.084,1.828,1.041)
        for j in (-1.,1.):
            a.block(91,GALV,s*1.076,1.938+j*.991,2.826,.128,.145,1.079)
    a.block(91,VERDIGRIS,.0,2.951,1.73,2.22,.172,1.759)
    a.block(111,GLAZE,.0,2.957,2.809,2.049,.124,1.2)
    a.block(92,RUST,.0,1.976,3.434,2.455,2.436,.243)
    a.drum(91,CINDER,-.406,-1.356,2.202,.211,.914,10)
    a.drum(91,GREY,.446,-.6,2.201,.213,.493,10)
    return a

def rails(p,salt=False):
    a=Shape()
    for j in range(111):
        y=j*.856-47.611
        if j%17 in (0,1,2) and j<36:continue
        a.block(87,tone(CHAR,.78+.218*cos(j*3.04)),.0,y,.073,3.063,.272,.18,.022*sin(j*1.3))
        for s in (-1.,1.):a.block(-91,SLAG,1.109*s,y,.18,.052,.071,.051)
    for x in (-1.028,1.028):
        for first,end in [(-47.,-37.),(-36.3,-31.),(-28.9,13.),(13.,46.)]:
            a.block(91,RUST,x,.5*(first+end),.186,.134,end-first,.112)
            a.block(91,SLAG,x,.5*(first+end),.247,.175,end-first,.062)
    for s in (-1,1):
        a.strut(91,RUST,(s*1.01,42.18,.161),(s*1.01,44.616,1.076),.156)
    a.block(87,CHAR,.0,44.531,1.112,2.945,.39,.378)
    a.block(-96,CORAL,.0,44.314,1.112,1.44,.05,.264)
    p.put(a)
    p.put(locomotive(),.0,20.,.262,.0)
    p.parcel(0,20,3.61,8.64)
    for i in range(3):
        t=Shape()
        t.block(91,SLAG,.0,.0,.636,2.437,4.041,.193)
        for s in (-1,1):
            for y in (-1.377,1.377):
                t.pole(91,RUST,(s*.89,y,.427),(s*1.26,y,.427),.434,n=12)
            t.block(92,VERDIGRIS if salt else RUST,s*1.152,0.,1.427,.167,3.91,1.633)
            t.block(92,RUST,0.,s*1.953,1.427,2.423,.156,1.633)
        for j in range(11):
            t.globe(103,tone(SALT if salt else CINDER,.83+.19*cos(j)),(.56*cos(j*2.42),1.267*sin(j*2.42),1.753),.684,7,.94+.782*cos(j),4)
        p.put(t,0.,13.177-4.286*i,.252)
    p.shot('halt'+str(p.key),-1.763,-12.66,.0,89,-4,hour=16.2)


def shuttered_stage(b):
    p=b.front
    d=b.depth;w=b.width
    a=Shape()
    a.block(86,NUT,0.,d-2.817,.31,w-.317,5.592,.62)
    for side in (-1,1):
        for j in range(4):
            a.block(86,CEDAR,(w*.5-1.261)*side,d-6.797+j*.351,.079*(j+1),1.527,.374,(j+1)*.158)
        for j in range(14):
            a.block(96,tone(PLUM,.744+.28*cos(j*2.93)),side*(w*.5-1.81+j*.109),d-5.389+.17*sin(j*2.49),
                1.79,.138,.174,2.337)
    a.block(-99,DIRTY,0.,d-1.948,1.891,w-4.24,.055,2.201)
    for j in range(8):
        a.block(-99,tone(DIRTY,.733+.181*sin(j*1.28)),(j-3.5)*1.221,d-1.982,2.747,.314,.021,.341+.308*sin(2.392*j))
    p.put(a,dry=True)
    for j in range(6):
        for s in (-1.,1.):
            for i in range(6):
                # The two exceptions are torn-out seats, not missing backs.
                if i+j==5 and s==1:continue
                make(p,'dine',s*(1.471+i*.815),3.247+j*1.152,pi+.026*sin(j*1.973),var=(i+j)%4)
    for i in (-1,0,1):light(p,4.4*i,7.,3.02,'pendant')
    p.checkpath('show',[(.0,1.1,0),(.0,9.18,0)])
    p.shot('lastshow',.0,1.685,.0,87,-3,hour=10.)

def station_room(b,use,v):
    p=b.front;d=b.depth;w=b.width
    left=-w*.5;right=-left
    if use=='station':
        for j in range(3):
            pieces(p,[('bench',left+1.196,2.933+2.857*j,-1),('case',right-.674,2.331+2.592*j,1)])
        for s in (-1.,1.):
            make(p,'desk',s*2.36,d-2.926,0.,var=v)
            make(p,'school',s*2.38,d-1.959,2.,var=v)
        pieces(p,[('archive',0,d-.671),('.clock',0,d-.236)])
        p.shot('counter'+str(b.code),.71,1.681,.0,98,-5,hour=10.9)
    elif use=='parts':
        rack(p,'radio',left+.773,3.41,-pi*.5,v)
        rack(p,'tools',left+.748,6.941,-pi*.5,v)
        pieces(p,[('repair',right-.734,2.894,1),('stool',right-1.677,2.714,1),
            ('supply',right-.611,6.012,1),('drawing',2.,d-.812),('crate',-.741,d-1.123)])
    elif use=='film':
        shuttered_stage(b)
    elif use=='salt':
        workshop(b,'salt',v)
    elif use=='empty':
        pieces(p,[('box',left+1.371,d-1.234,1),('box',left+1.598,d-1.921,-.16),
            ('crate',right-.937,1.344),('stool',right-1.131,3.186),('bench',left+.893,4.416,-1)])
        # Old paint marks where counters used to stand. Keep all exits.
        a=Shape()
        for i in range(5):
            a.block(-99,SLAG,left+1.484+i*1.281,d-.163,1.477,.991,.018,1.237+.361*cos(i*1.643))
        p.put(a,k=13,dry=True,hard=False)
    elif use=='eating':
        for s in (-1,1):
            for j in range(2):dining(p,s*3.013,3.179+3.267*j,var=(v+j)%5)
        galley(p.shift(y=d-4.091),w-.432,4.091,v)
    elif use=='pump':
        shared(b,'tap',v)
    elif use=='junk':
        for s in (-1,1):
            for j in range(3):rack(p,('books','radio','laptop','tools')[j+int(s>0)],s*(right-.967),2.267+j*2.877,s*pi*.5,v+j)
        checkout(p,.0,d-2.244,v=v)
    light(p,.0,d*.521,3.094,'lamp' if v%2 else 'tube')
    p.checkpath('work'+str(b.code),[(.0,1.37,.0),(.0,d*.522,.0)])

def derelict(f,salt):
    name='白碱埠' if salt else '断轨镇'
    q=hamlet(f,name)
    base=q.key*100+70
    first=[('旧盐戏院','film'),('晒盐工棚','salt'),('碱埠泵站','pump'),('盐运修理棚','parts'),
           ('白碱旧货行','junk'),('老盐局遗址','empty')] if salt else [
           ('断轨旧车站','station'),('矿班修理铺','parts'),('矿灯寄放处','empty'),('末班车食堂','eating'),
           ('北坡零件行','junk'),('矿工档案室','station')]
    # The shuttered second floor of the north inn is part of the lodging
    # register at 2040. Keep its front clear, including the approach ramp.
    sites=[(-14,-31,1),(14,-32,-1),(-14,-5,1),(14,-6,-1),(-14,20,1),(14,21,-1)] if salt else [
        (-14,2,1),(14,-31,-1),(-14,29,1),(14,-7,-1),(14,17,-1),(14,38,-1)]
    rails(q.shift(31.596 if not salt else 35.263),salt)
    for j,((x,y,sign),(title,usage)) in enumerate(zip(sites,first)):
        w=15.411 if usage=='film' else 12.977 if usage=='eating' else 11.124+(j%3)*1.195
        d=18.26 if usage=='film' else 12.346 if usage=='eating' else 10.374
        skin=('row','kiosk','precast','orchard','rust','brick')[j] if salt else ('slate','rust','precast','lodge','kiosk','station')[j]
        p=q.shift(x,y,theta=sign*pi*.5)
        b=Shell(p,base+j,skin,w,d,shop=usage in ('junk','eating','parts'),inner=85 if usage=='station' else 112).build(
            {'station':'history','film':'theatre','parts':'repair','eating':'meal','junk':'shop','empty':'vacant',
             'pump':'utility','salt':'workshop'}[usage],title,262+int(salt)*6+j,name,extra=name+' 老街 遗址 '+title,hours=(6,21) if usage=='junk' else (0,24))
        station_room(b,usage,j)
        scar(b,j,salt)
        walk(p,9.2,3.513,surface=81,c=DIRTY)
        p.shot('old'+str(b.code),.134,-9.321,.0,89,9,hour=15.6)
        if usage=='junk':
            for s in (-1,1):
                rack(p,'radio' if s>0 else 'shoes',s*3.713,-4.471,0.,j)
                make(p,'box',s*4.863,-5.381,0.,k=10,var=j)
    for i in range(18):
        s=1 if i%2 else -1
        # The salt quay faces the abandoned narrow gauge from further east.
        x=s*(44.95+.361*sin(i)) if s>0 else -41.763+.71*sin(i)
        y=i//2*10.513-42.051
        p=q.shift(x,y,theta=-s*pi*.5+.032*sin(i*.93))
        code=q.key*100+105000+i
        w=7.117+(i%4)*.256;d=8.236+.411*cos(i)
        empty=(i+int(salt))%4==0
        b=Shell(p,code,('rust','row','brick','ochre' if salt else 'timber')[i%4],w,d,elevation=.123+(i%3)*.075).build(
            'vacant' if empty else 'home',name+('空屋' if empty else '老街')+str(i+1)+' 号',extra=name+' 老住户')
        scar(b,i+1,salt)
        if empty:station_room(b,'empty',i)
        else:life(b,i)
        walk(p,7.217,2.426,surface=81,c=SLAG)
    for j in range(3):
        make(q,'bench',-9.623,8.745+6.12*j,-pi*.5,k=10,var=j)
    q.shot('end'+str(q.key),.612,45.377,.0,-94,-2,hour=11.8)
    q.shot('jobs'+str(q.key),.0,-50.785,18.26,87,-21,hour=15.51)
    f.pack('Salt' if salt else 'Line')

def main(f):
    derelict(f,False)
    derelict(f,True)
    f.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Backwater'))

