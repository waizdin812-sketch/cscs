"""Cold chain and ore railway yards. Only the marked routes are alarm sites.
The visitor can still cross both districts using the main road.
"""
import sys
from waterside import *
from flights import frame_deck,steps
OIL=srgb('323638')
OXIDE=srgb('833d2c')
COAL=srgb('3c4547')
SULFUR=srgb('da9928')
CRUST=srgb('b3c8c9')
STAIN=srgb('657a7e')
SALINE=srgb('498087')

def wheel(s,x,y,z,r,m,c,n=20):
    # Axis along X, leaving the gaps between the spokes open to the sky.
    s.pole(m,c,(x-.285,y,z),(x+.285,y,z),r*.141,n=n)
    for j in range(n):
        a=j*2*pi/n
        def rim(t):return (x,y+r*cos(t),z+r*sin(t))
        s.strut(m,c,rim(a),rim(a+2*pi/n),r*.102,.17)
        if not j%2:s.strut(m,c,(x,y,z),rim(a),r*.059,.094)

def winding_house(p):
    def frame(high):
        a=Shape()
        for s in (-1,1):
            x=2.419*s
            for y in (-3.,3.):
                a.strut(91,OXIDE,(x*1.32,y*1.59,0),(x,y*.45,18.62),.412)
            for j in range(5):
                h=j*3.62
                dx=x*(1.32-.32*h/18.62)
                d=4.77-3.42*h/18.62
                a.strut(91,OXIDE,(dx,d,h),(dx,-d,h),.207)
                if high:
                    a.strut(-91,OXIDE,(dx,d*(-1)**j,h),(dx-x*.062,-(d-.665)*(-1)**j,h+3.62),.168)
                    for k in (-1.,1.):a.strut(-91,OXIDE,(dx,d*k,h),(-dx,d*k,h),.168)
            a.block(91,COAL,x,0,18.75,.64,3.91,.394)
            wheel(a,s*1.672,0,20.51,2.291,-91,OXIDE,32 if high else 12)
            a.pole(-91,OIL,(s*1.672,1.151,22.496),(s*1.672,16.38,.92),.073,n=7)
            a.pole(-91,OIL,(s*1.672,-2.229,20.51),(s*1.672,-2.229,1.16),.061,n=7)
        a.pole(91,COAL,(-3.2,0,20.51),(3.2,0,20.51),.268)
        a.block(91,OXIDE,0.,0,18.31,6.431,4.68,.35)
        a.block(91,OIL,0.,0.,.186,5.828,5.579,.52)
        # A partly raised lift cage with tracks and a locked gate.
        for k in (-1,1):
            a.block(92,COAL,k*2.036,0,2.123,.462,4.11,3.517)
            a.block(91,OXIDE,0,0,2.145+k*1.786,4.29,4.27,.293)
            a.block(91,COAL,0,k*1.99,1.142,4.05,.151,1.533)
            for i in range(-8,9):a.block(91,OIL,.209*i,k*1.979,2.98,.035,.05,1.972)
        if high:
            a.baluster(91,SULFUR,(-3.11,-2.19,18.49),(3.11,-2.19,18.49))
            for side in (-1,1):
                a.block(91,COAL,side*2.71,16.3,.662,1.204,1.853,1.452)
                wheel(a,1.609*side,16.42,1.34,1.26,91,OXIDE)
            a.pole(91,COAL,(-2.1,16.42,1.34),(2.1,16.42,1.34),.794,n=24)
            for j in range(-10,11):
                a.pole(-91,OIL,(j*.151-.035,16.42,1.34),(j*.151+.035,16.42,1.34),.836,n=19)
        return a
    p.pair(frame(True),frame(False))
    p.parcel(0,6,7.5,24.,pad=1.)
    p.site(2082,'wreck','七号井架',0,-6.117,.021,extra='停摆 矿车 提升机')
    p.test('winding',0,-6.117)
    p.shot('drum',-12.,-15.,.1,58,24,hour=16.7)

def alarm_spot(p,set_id,index,x,y,angle,area):
    key=820000+set_id*100+index
    p.site(key,'activity',area,x,y,.02,angle,extra='alert')
    p.test('alert'+str(key),x,y)

def wet_gallery(b):
    p=b.front
    floor=p.shift(z=-RISE)
    # The cut follows the actual stair void only. The floor above the
    # gallery covers the rest. The gallery never reaches outside the house.
    w,d=b.width,b.depth
    v=p.shift(y=d*.5)
    p.plans.record('basement',p.key,*v.p[:2],d*.5-.03,w*.5-.03,floor.p[2]-.23)
    slab=Shape()
    frame_deck(slab,81,STAIN,w,d,0,d*.5,-6.224,10.63,0.)
    slab.block(81,OIL,0,d*.5,-RISE-.097,w,d,.194)
    for sign in (-1,1):
        slab.block(94,COAL,w*.5*sign,d*.5,-RISE*.5,.45,d,RISE)
        slab.block(94,COAL,0,d*.5+sign*d*.5,-RISE*.5,w,.42,RISE)
    # The dip under the service conduit holds standing water.
    slab.block(-111,SALINE,6.43,10.596,-RISE+.017,7.18,8.018,.028)
    p.put(slab,k=10,dry=True)
    steps(floor.shift(-6.224,10.63),1,c=STAIN,metal=SULFUR,top=True,qa='mine.')
    divide(floor,1.4,.2,1.4,d-.2,[(3.1,2.31),(11.25,1.583)],COAL,OXIDE,mat=81)
    divide(floor,-1.4,7.11,-1.4,d-.2,colour=STAIN,mat=81)
    for k in range(7):
        a=Shape()
        for j in (-1.,1.):
            x=j*1.21
            a.strut(86,NUT,(x,0,0),(x*.835,0,2.668),.19)
        a.block(86,CEDAR,0,0,2.782,2.58,.276,.232)
        a.block(-91,SULFUR,.68,-.172,2.621,.431,.12,.137)
        a.block(-96,CREAM,.68,-.215,2.562,.349,.14,.092)
        # Leave the cross-cut at 3.286 free on both sides of the track.
        floor.put(a,0,4.446 if k==1 else 1.441+k*2.097,k=13,dry=True)
    for j in range(4):
        a=Shape()
        a.pole(91,OXIDE if j<2 else STAIN,(0.,0.,0.),(0.,d-.51,0.),.138,n=14)
        for t in (1,4,8,12):a.pole(-91,COAL,(0,t,0),(0,t+.136,0),.179)
        floor.put(a,9.61,.24,.719+j*.465,k=13,dry=True)
    for j in range(21):
        y=1.4+.643*j
        # Sink the track into the pedestrian crossing. A flush timber
        # insert between the two narrow rails carries feet and stretchers.
        floor.put(plank(86,NUT,1.77,.193,.083),5.713,y,-.027 if abs(y-3.286)<1.04 else .034,k=13,dry=True)
    for x in (5.32,6.11):
        for start,end,top in ((1.241,2.171,.133),(2.171,4.394,.028),(4.394,14.441,.133)):
            floor.put(plank(91,OXIDE,.081,end-start,.067),x,(start+end)*.5,top-.0335,k=13,dry=True)
    floor.put(plank(86,ASH,.692,2.186,.1),5.715,3.283,-.03,k=13,dry=True)
    pieces(floor,[('repair',-6.716,1.358),('box',-3.15,13.6),('crate',2.67,6.737),('supply',8.455,12.912)])
    floor.site(820099,'activity','被困检修员',-3.39,10.735,0.,-90,extra='rescue')
    floor.checkpath('mining',[(-7.24,8.12,0.),(-7.24,4.56,0.),(-3.31,4.56,0.),(-3.31,10.735,0.)])
    floor.checkpath('adit',[(-3.31,3.286,0.),(0,3.286,0.),(0,11.453,0.),(3.79,11.453,0.),(3.79,3.286,0.),(7.681,3.286,0.)])
    floor.shot('rails',5.718,2.612,0,79,-10,hour=16)
    for j in range(6):
        floor.test('crib'+str(j),.0,.965+j*.381,0.)
        floor.test('pipes'+str(j),8.261,1.11+j*2.066,.0)
    floor.shot('crib',0,1.242,0,90,-2,hour=12)
    alarm_spot(floor,0,4,3.79,11.49,264,'积水矿巷')
    alarm_spot(floor,0,5,7.42,9.349,256,'积水矿巷')


def compressor(cold):
    a=Shape()
    for j in range(2):
        c=ICE if cold else COAL
        x=j*1.77-.885
        a.drum(91,c,x,0,.264,.659,2.163,20)
        a.lathe(91,c,(x,0.,.264),[(.04,0.),(.659,.102),(.659,2.16),(.58,2.269),(.396,2.372),(.219,2.412)],18)
        a.drum(91,OXIDE,x,0,2.64,.082,.224)
        a.pole(91,COAL,(x,0,1.15),(x,-.873,1.15),.072)
        for z in (.233,1.02,1.127,2.289):a.drum(-91,SULFUR if cold else STAIN,x,0,z,.683,.052,21)
        a.pole(-91,BRASS,(x,-.83,1.064),(x,-.83,1.781),.034)
        a.pole(-91,CREAM,(x,-.913,1.516),(x,-.796,1.516),.112,n=20)
        a.pole(-91,OIL,(x,-.926,1.516),(x+.06,-.926,1.542),.01)
        a.pole(-91,OXIDE,(x,-.851,1.035),(x,-.851,1.237),.034)
    a.pole(-91,COAL,(-.971,0,2.817),(.971,0,2.817),.073)
    a.block(91,OIL,0,0,.112,3.397,1.487,.224)
    return a

def danger(p,code,title,skin,w,d,serial,heading,base=True,rise=.097):
    b=Shell(p,code,skin,w,d,elevation=rise,inner=81,base=base).build(
        'hazard',title,serial,heading,extra='警报 撤离 感染 '+heading)
    walk(p,10.87,4.116,surface=81,c=STAIN)
    p.shot('block'+str(b.code),1.438,-10.705,.0,95,5,hour=14.1)
    return b

def mine(f):
    q=hamlet(f,'七号矿井')
    b=danger(q.shift(-16,-18,theta=pi*.5),2080,'七号矿井','rust',20.346,15.685,274,'停产矿井',False)
    wet_gallery(b)
    p=b.front
    p.model('minecompressor',lambda:compressor(False),6.133,13.82,k=13)
    for x in (3.218,7.731):
        for j in range(3):make(p,'crate',x,4.917+j*1.63,var=j+1)
    pieces(p,[('locker',-9.135,2.126,1),('archive',-9.147,4.914,1),('bench',-3.711,1.21),
        ('supply',9.216,2.234,-1),('box',6.294,2.218),('repair',-1.79,13.516),('tube',-6.167,4.712)])
    p.checkpath('lifthall',[(0.,1.53,0.),(0.,4.617,0.),(-5.171,4.617,0.),(-5.171,8.13,0.)])
    alarm_spot(p,0,0,0.,10.47,270,'矿井机房')
    alarm_spot(p,0,1,5.43,7.57,187,'矿井机房')
    p.shot('hoist',.168,1.819,.0,108,-6,hour=14.4)
    winding_house(q.shift(-41.82,-18.26))
    c=danger(q.shift(16,-13,theta=-pi*.5),2081,'矿工浴室','row',20.653,13.91,275,'停水检修')
    p=c.front
    divide(p,-10.14,6.31,10.14,6.31,[(6.71,2.01),(14.11,2.13)],STAIN,OIL,False,mat=89)
    for s in (-1.,1.):
        for j in range(6):make(p,'locker',s*(2.051+1.387*j),.642,pi,var=j%5)
        for j in range(3):make(p,'bench',s*(2.593+j*2.483),3.681,var=j)
        for j in range(5):detail(p,'shower',s*(1.524+j*1.784),12.985,v=j%5)
        detail(p,'sink',s*9.519,9.238,-s*pi*.5)
        p.checkpath('showers',[(0,1.71,0.),(0.,5.03,0.),(-3.434 if s<0 else 3.969,5.03,0.),
            (-3.434 if s<0 else 3.969,9.474,0.),(s*7.121,9.474,0.)])
    for j in range(4):make(p,'tube',-6+j*3.94,8.492,var=j)
    alarm_spot(p,0,2,-6.969,9.46,4,'矿工浴室')
    alarm_spot(p,0,3,6.891,9.12,179,'矿工浴室')
    p.shot('wash',0.,8.36,0,42,-8,hour=19.1)
    for i in range(4):
        x=(1 if i%2 else -1)
        b=Shell(q.shift(x*15.7,12.75+(i//2)*19.672,theta=-x*pi*.5),2083+i,
                ('brick','precast','kiosk','timber')[i],12.7,9.26).build('vacant',
            ('旧值班所','压气站','井口换灯房','废弃班舍')[i],extra='七号矿井 旧班室')
        if i==1:
            b.front.model('minecompressor',lambda:compressor(False),0,7.56)
            make(b.front,'repair',-5.226,3.27,pi*.5,var=2)
            make(b.front,'box',4.172,6.749,var=1)
        elif i==3:
            for s in (-1.,1.):
                for j in range(3):make(b.front,'bunks',s*4.914,1.943+j*2.727,-s*pi*.5,var=j+2)
        else:
            deskwork(b.front.shift(0,.2),10.734,8.8,i,'desk' if not i else 'repair')
        walk(b.node,10.026,2.71,surface=81,c=STAIN)
    q.shot('adit',-9.237,32.16,12.521,-116,-17,hour=16.8)
    f.pack('Incline')

def reefer(v,full):
    # Empty insulated box with external refrigeration unit and a tractor.
    a=Shape()
    c=(OXIDE,SULFUR,SALINE,STAIN)[v%4]
    a.block(91,COAL,0.,0.,.732,2.44,10.97,.612)
    a.block(91,CRUST,0.,-1.662,2.353,2.441,7.712,2.61)
    a.block(92,c,0,4.123,1.923,2.36,2.732,2.044)
    a.block(91,c,0,3.394,3.222,2.309,1.24,.62)
    for s in (-1.,1.):
        for y in (-4.34,-3.,2.654,4.84):
            a.pole(114,OIL,(s*.98,y,.561),(s*1.354,y,.561),.558,n=17 if full else 9)
            if full:
                a.pole(-91,STAIN,(s*1.35,y,.561),(s*1.383,y,.561),.296,n=17)
                a.pole(-91,COAL,(s*1.381,y,.561),(s*1.42,y,.561),.166,n=13)
        a.block(-91,c,1.235*s,-1.661,1.218,.036,7.68,.103)
        a.block(-111,DENIM,1.192*s,4.536,2.411,.04,1.376,.662)
        a.block(-91,COAL,.59*s,-5.551,2.356,1.161,.061,2.44)
        a.block(-92,STAIN,.59*s,-5.594,2.353,1.113,.071,2.316)
        if full:
            for j in range(14):
                a.block(-91,STAIN,1.224*s,-5.372+.553*j,2.443,.036,.033,2.234)
            for x in (.196,.946):
                a.pole(-91,BRASS,(s*x,-5.683,1.322),(s*x,-5.683,3.443),.032)
            a.block(-91,CREAM,s*.827,5.515,1.368,.475,.132,.217)
            a.pole(-91,OIL,(s*1.139,4.248,2.616),(s*1.559,4.248,2.616),.032)
            a.block(-91,COAL,s*1.532,4.248,2.455,.178,.146,.381)
    a.block(-111,DENIM,0.,5.499,2.453,2.155,.063,.734)
    a.block(91,STAIN,0,2.48,3.272,1.752,.606,.794)
    a.block(91,COAL,0,5.532,.92,2.45,.241,.205)
    for j in range(6):a.block(-91,OIL,0,5.529,1.226+j*.118,1.392,.137,.056)
    return a


def coldstore(f):
    q=hamlet(f,'零号冷库')
    b=danger(q.shift(17.1,2,theta=-pi*.5),3970,'零号冷库','harbor',36.61,25.419,276,'废弃装卸场',rise=.652)
    p=b.front
    # Two cold aisles can be approached independently from the service hall.
    divide(p,-18.14,5.82,18.14,5.82,[(8.91,2.29),(27.369,2.29)],ICE,COAL,mat=91,leaf=1)
    divide(p,0.,5.82,0.,25.28,[(8.95,3.06)],CRUST,STAIN,mat=91)
    p.checkpath('eject',[(0,1.712,0.),(0.,3.73,0.),(-9.23,3.73,0.),(-9.23,14.76,0.),
        (9.231,14.76,0.),(9.231,3.73,0.),(0.,3.73,0.)])
    def frosted(v):
        a=Shape()
        a.block(91,STAIN,0.,0.,.128,1.473,3.781,.256)
        for side in (-1,1):
            for k in (-1.,1.):a.block(91,COAL,k*.657,1.792*side,1.295,.067,.12,2.596)
        for j in range(3):
            z=.27+j*.763
            a.block(91,STAIN,0.,0.,z,1.468,3.821,.089)
            for i in range(4):
                if (3*v+i+j)%7==0:continue
                y=(i-1.5)*.932
                tint=(CRUST,WHITE,ICE,HEMP)[(v+j+i)%4]
                a.block(96,tint,0.,y,z+.338,1.343,.863,.583)
                a.block(-99,WHITE,0.,y,z+.627,1.377,.873,.073)
                for s in (-1.,1.):
                    a.block(-96,NAVY,.671*s,y,z+.334,.026,.36,.141)
                    a.block(-96,WHITE,.686*s,y,z+.35,.017,.247,.066)
                    for k in range(4):
                        r=.042+.024*sin(j*41+i+v+k*17)
                        a.pole(-111,ICE,(s*.674,y+.172*k-.228,z+.308+r),(s*.674,y+.172*k-.228,z+.628),.005,r,n=5)
        return a
    for side in (-1.,1.):
        for j,x in enumerate((3.069,6.323,12.16,15.431)):
            for k,y in enumerate((9.896,18.38,22.676)):
                variant=(j+k*3)%4
                p.model(('frozen',variant),lambda:frosted(variant),x*side,y,0,k=13,dry=True)
        for x in (4.728,9.246,13.878):make(p,'tube',x*side,13.11,var=1)
        for x in (4.722,14.321):p.model('freezer',lambda:compressor(True),x*side,1.447,0,pi,k=13,dry=True)
        for k in range(2):
            n=int(side>0)*2+k
            alarm_spot(p,1,n,side*(9.232 if k else 4.685),20.012-k*10.211,-90,'冷藏间')
    p.shot('iceboxes',9.232,7.191,0,80,-8,hour=14)
    p.shot('cooling',-8.42,4.265,0,-39,-12,hour=14)
    c=danger(q.shift(16.83,-31,theta=-pi*.5),3971,'冷库值班室','precast',12.73,10.21,277,'电力班')
    r=c.front
    divide(r,1.,.202,1.,10.046,[(4.242,1.93)],CRUST,OIL,True,leaf=1)
    pieces(r,[('desk',-3.1,5.682),('chair',-3.32,6.53,2),('locker',-5.612,8.231,1),
        ('coat',-4.213,9.641),('sofa',-5.335,2.369,1),('supply',5.519,2.143,-1),('box',5.116,8.687),('tube',3.42,6.216)])
    a=Shape()
    a.block(91,STAIN,0.,0.,1.251,1.972,.418,2.472)
    for x in (-.634,0.,.634):
        a.block(-91,COAL,x,-.216,1.261,.578,.059,2.378)
        a.block(-91,SAFFRON,x,-.259,1.836,.453,.061,.213)
        for j in range(4):a.block(-91,CRUST,x,-.276,.715+j*.237,.366,.071,.1)
    r.put(a,3.61,9.479,k=13)
    r.site(820199,'activity','冷库总电闸',3.61,8.363,0.,90,extra='breaker')
    r.checkpath('breaker',[(0,1.71,0.),(0,4.44,0.),(3.61,4.44,0.),(3.61,8.363,0.)])
    r.shot('switch',3.41,5.162,.0,85,-6,hour=17.73)
    for i in range(8):
        x=-18.512-19.5*(i//4)
        y=-31.62+i%4*19.5
        a=pi*.5-.014+.095*sin(i*3.46)
        v=i%4
        for dx in (0.,5.233):
            q.pair(q.b.family(('reefer',v,1),lambda:reefer(v,True)),q.b.family(('reefer',v,0),lambda:reefer(v,False)),x,y+dx,0.,a)
            q.parcel(x,y+dx,11.862,3.128,pad=.143)
            v=(v+3)%4
    alarm_spot(q,1,4,-17.2,17.93,187,'冷藏车队')
    alarm_spot(q,1,5,-33.21,-1.388,167,'冷藏车队')
    q.checkpath('dockline',[(-28.327,-37.,0.),(-28.327,39.,0.)])
    q.shot('trucks',-28.,-41.,.015,93,-2,hour=17.3)
    q.shot('silence',0.,-40.3,18.,91,-22,hour=13.48)
    f.pack('Freight')

def main(f):
    mine(f)
    coldstore(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'AlertSites'))

