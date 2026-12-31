"""The two river communities. Each has its own axis, craft, social space
and material palette. The hamlet road remains open across both courtyards.
"""
import sys
from retail import *
from houses import lot,walk
from routes import HAMLETS

STRAW=srgb('b9904e')
BRAID=srgb('806739')
WEED=srgb('687545')
EMBER=srgb('ec6123')
LACQUER=srgb('804338')
CHAR=srgb('40362e')
BLUE=srgb('286875')
HEMP=srgb('e1c790')
TOBACCO=srgb('734931')

def hamlet(f,key,axis=0):
    k,x,y,z=HAMLETS[key]
    return Plot(f,k,(x,y,z),axis)

def canoe(variant):
    # A dugout has a keel, inner planking, two thwarts and a removable
    # paddle. The reed boats have higher sides and a basket at the stern.
    g=Shape()
    long=variant in (0,1)
    color=(CHAR,LACQUER,BLUE,WEED)[variant]
    h=.521 if long else .682
    w=.508 if long else .731
    length=3.43 if long else 2.735
    ribs=[]
    for j in range(21):
        t=(j-10)*.1
        width=(1.-abs(t)**2.64)*.917+.08
        z=abs(t**3)*h*.638
        rib=[(x*width*w,t*length,y*h+z) for x,y in
             [(-.928,1.),(-1.,1.01),(-.84,.28),(-.52,.074),(0.,.0),(.52,.074),(.84,.28),(1.,1.01),
              (.928,1.),(.766,.326),(.452,.173),(.0,.142),(-.452,.173),(-.766,.326)]]
        if j:
            for k in range(len(rib)):
                m=(k+1)%len(rib)
                a,b=ribs[-1],rib
                c=color if 0<k<7 else HEMP if k in (0,7) else CEDAR
                g.face(86,tone(c,1.+.073*cos(k)),[a[k],a[m],b[m],b[k]])
            if j%3==0:
                for k in range(8,len(rib)):
                    g.pole(-87,NUT,rib[k],rib[(k+1)%len(rib)],.029,n=5)
        ribs.append(rib)
    for j in [0,-1]:
        g.strut(87,NUT,ribs[j][4],(0.,ribs[j][4][1],h+1.),.15,.158)
        g.drum(-96,STRAW,0.,ribs[j][4][1],h+.646,.126,.21,9)
    for y in (-1.,.9):g.block(88,ASH,0.,y,h*.813,w*1.835,.319,.078)
    g.pole(-86,HEMP,(-w*.61,-1.55,h*.956),(w*.6,1.29,h*.952),.037,n=8)
    g.block(-87,ASH,-w*.58,-1.395,h*.932,.238,.741,.042,-.214)
    for i in range(6):
        g.lathe(-96,BRAID,(.0,-.87,.697+i*.017),[(.172,.01),(.239,.019),(.226,.05),(.171,.043),(.172,.01)],13)
    return g

def loom(v):
    a=Shape()
    for sign in (-1.,1.):
        x=sign*.913
        a.block(87,CEDAR,x,0,.978,.103,.128,1.956)
        a.block(87,NUT,x,0,.061,.215,1.045,.12)
        a.strut(87,CEDAR,(x,-.47,.12),(x,.0,.56),.064)
    for z in (.369,1.877,.866):
        a.pole(86,ASH,(-1.044,0,z),(1.047,0,z),.069,n=10)
    for j in range(45):
        x=-.803+.0365*j
        a.strut(-96,BRAID if j%3==1 else HEMP,(x,0,.388),(x,.016,1.911),.009)
    for j in range(22):
        for i in range(9):
            x=(i-4)*.182
            colour=(STRAW,HEMP,BLUE,TOBACCO,WEED,HEMP,STRAW,TOBACCO)[(v+abs(i-4)+abs(j-11)//2)%8]
            a.block(-96,colour,x,-.011-.007*((i+j)%2),.393+j*.035,.185,.029,.036)
    a.strut(87,CHAR,(-.87,-.12,1.22),(.63,-.12,1.27),.044,.06)
    a.block(86,LEAF,.0,-.754,.321,1.236,.437,.086)
    for x in (-.453,.497):a.block(86,CEDAR,x,-.762,.134,.071,.359,.281)
    return a

def oven(v=0):
    a=Shape()
    a.drum(103,GREY,0,0,.0,.891,.076,15)
    a.drum(103,CHAR,0,0,.076,.631,.084,15)
    for i in range(13):
        angle=i*2*pi/13
        a.globe(103,tone(GREY,.678+.269*(i%3)),(.828*cos(angle),.823*sin(angle),.167+.026*cos(angle*5)),.211,7,.76,4)
    for i in range(9):
        a.pole(86,Tobacco(v+i),(.49*cos(i),.49*sin(i),.157),(.077*cos(i),.077*sin(i),.261+.094*(i%3)),.082,.047,8)
        a.globe(-123,EMBER,(.237*cos(i),.213*sin(i),.214),.11,6,.474,3)
    for i in range(3):
        a.pole(87,CEDAR,(cos(i*2.094),sin(i*2.094),0.),(.142*cos(i*2.094),.142*sin(i*2.094),1.622),.038,.023,n=8)
    a.pole(91,BLACK,(0.,.0,1.456),(0.,.0,.835),.016,n=7)
    a.lathe(91,CHAR,(0.,0.,.534),[(.016,.04),(.236,.105),(.319,.293),(.279,.417),(.295,.431),(.279,.45),(.014,.459)],14)
    a.drum(-91,BRONZE,0.,0.,.989,.048,.078,10)
    return a
def Tobacco(v):return (TOBACCO,CHAR,LACQUER)[v%3]

def weaving(p,x,y,yaw,v=0):
    p.model(('loom',v),lambda:loom(v),x,y,0.,yaw,13,dry=True)
    make(p,'basket',x-1.347*cos(yaw),y-1.347*sin(yaw),yaw,var=v)

def salt_rack(v):
    t=Shape()
    for s in (-1.,1.):
        for b in (-1.,1.):
            t.drum(86,CEDAR,1.619*s,.571*b,-.162,.064,1.36,7)
    for y in (-.571,.571):
        t.strut(86,ASH,(-1.742,y,1.122),(1.742,y,1.122),.088)
    for j in range(20):
        x=-1.572+j*.166
        t.block(88,BRAID,x,0.,1.127,.157,1.279,.053)
        for k in range(3):
            y=.371*k-.371
            if v==0:
                t.globe(-114,tone(MIST,.67+.126*(j%3)),(x,y,1.216),.067,7,.526,4)
                t.block(-114,ASH,x,y+.094,1.209,.115,.058,.015,.31)
            elif v==1:
                t.globe(-89,CREAM,(x,y,1.158),.159,7,.51+.321*cos(j),4)
            else:
                t.block(-109,tone(LEAF,.7+.198*(k+j%3)),x,y,1.173,.044,.24,.038,j*2.2)
    return t

def board(p,w,d):
    a=Shape()
    a.block(86,TOBACCO,.0,.0,-.121,w,d,.28)
    for j in range(int(d/.511)):
        a.block(-87,CEDAR,0.,-.5*d+.255+j*.511,.024,w,.502,.014)
    for s in (-1.,1.):
        for y in np.linspace(-d*.5+.33,d*.5-.33,max(2,round(d/2.7))):
            a.drum(87,NUT,s*(w*.5-.186),y,-2.105,.138,2.15,8)
    p.put(a)
    p.parcel(0,0,w,d,1)

def compass(p,v):
    a=Shape()
    a.drum(86,CHAR,0,0,-1.72,.129,4.886,12)
    for i in range(24):
        a.block(96,PAPER if i%5 else CORAL,.0,-.137,i*.129-.88,.12 if i%5 else .279,.027,.054)
    for i in (0,1,2):
        a.drum(86,(BLUE,HEMP,WEED)[i],0.,.0,2.473+i*.189,.182,.163,9)
    a.pole(-86,ASH,(0,.0,3.066),(.721,.0,3.066),.044,n=8)
    a.block(-96,swatch(v),.53,.03,2.757,.37,.038,.579,.176)
    p.put(a)

def roundhouse(p,code,name,r,reed,v,public=False):
    count=8 if reed else 10
    skin=COATS['stilt' if reed else 'hut']
    sz=2.*r*math.tan(pi/count)
    rise=.713 if reed else .583
    top=p.shift(z=rise)
    h=3.145
    label='round'+str(code)
    base=Shape()
    radius=r/cos(pi/count)
    base.drum(88,ASH,.0,r,-.235,radius+.162,.235,2*count)
    for j in range(count):
        angle=j*2*pi/count
        side=top.shift(r*sin(angle),r*(1-cos(angle)),theta=angle)
        length_of_wall(side,skin,sz+.003,h,(.0,) if not j else ())
        x=radius*sin(angle+pi/count);y=r-radius*cos(angle+pi/count)
        base.drum(86,skin.trim,x,y,-2.814,.14,6.02,9)
        for level in (.311,.412,2.801):
            base.drum(-96,BRAID,x,y,level,.157,.072,9)
        base.pole(87,ASH,(x,y,3.076),(.0,r,5.67),.087,.049,n=8)
        base.pole(87,CEDAR,(x,y,-.27),(0.,r,-.31),.093,n=7)
    top.put(base,dry=True)
    for far in (0,1):
        a=Shape()
        eaves=radius+.84
        a.lathe(93,STRAW if reed else BRAID,(.0,r,h),[(eaves,-.12),(eaves+.212,.046),
            (eaves*.607,.811),(eaves*.297,1.728),(.38,2.584),(.15,2.728),(.018,2.778)],count*2)
        for j in range(6):
            t=j/6.
            width=eaves*(1.-t)+.21
            z=h+2.568*t**1.21
            a.drum(-93,tone(STRAW if reed else WEED,.811+.07*(j%3)),0.,r,z,width,.444,count*2,max(.09,width-eaves*.18))
            if not far:
                for i in range(29):
                    angle=i*2*pi/29+.227*j
                    a.pole(-93,HEMP if reed else BRAID,(width*cos(angle),r+width*sin(angle),z-.114-.194*sin(i*4.41)**2),
                           ((width-.329)*cos(angle),r+(width-.329)*sin(angle),z+.211),.024,.012,4)
        a.drum(86,CEDAR,0,r,h+2.629,.116,.86,8,.067)
        a.drum(96,HEMP,0,r,h+2.849,.143,.212,9)
        top.put(a,k=11 if far else 10,hard=False,flag=1 if far else 0)
    stairs_at_door(top,skin,rise,label)
    top.site(code,'home' if not public else 'community',name,0.,1.052,.0,90,extra='苇舟 芦苇 浮台' if reed else '岚叶 山林 编叶')
    p.parcel(0,r,2*radius,2*radius,pad=.25)
    p.parcel(0,-1.802,3.46,3.882,1)
    top.checkpath(label+'door',[(0,-1.95,0),(0.,r,0)])
    if public:
        top.model(('furnace',1),lambda:oven(1),.0,r+1.769,.0,.0,13,dry=True)
        for j in range(6):
            u=j*2*pi/7.92+.41
            x,y=cos(u)*(r-1.251),r+sin(u)*(r-1.251)
            if abs(x)<1.839 and y<r:continue
            make(top,'bench',x,y,u+pi*.5,k=13,var=j%4)
        for i in range(5):
            a=Shape()
            a.block(-96,swatch(i+2),.0,.0,1.621,.633,.049,1.463)
            for n in range(6):
                a.block(-96,HEMP,0,-.033,.933+n*.261,.603,.012,.078)
            top.put(a,(i-2)*.793,2*r-.663,0,k=13,dry=True)
    else:
        pieces(top,[('cot',1.397,1.342*r,0,v),('basket',2.02,.876*r,1,v),
                    ('crate',-1.82,1.412*r),('bench',-2.252,r,-1),('.rug',.0,r-.32,1,v)])
        if v%2:weaving(top,-1.179,1.64*r,.103,v%3)
        else:pieces(top,[('crate',-.594,1.494*r),('stool',.089,r+1.37),('basket',-1.753,r-.882)])
    light(top,0.,r,3.69,'pendant')
    top.shot(label,.21,.594,.0,91,2,hour=16.)
    return top


def workshop(b,kind,v):
    p=b.front
    left=-b.width*.5;right=-left;d=b.depth
    for s in (-1,1):
        light(p,s*2.931,d*.49,3.131,'pendant')
        pieces(p,[('supply',(right-.632)*s,d-1.831,s,v),('basket',(right-1.716)*s,d-1.332,0,v)])
    if kind=='boathouse':
        for j in (-1,1):
            centre=j*(right*.542)
            p.model(('dugout',v%2),lambda:canoe(v%2),centre,d*.5,.581,j*.08,13,dry=True)
            for y in (d*.5-1.775,d*.5+1.77):
                g=Shape()
                for u in (-.68,.68):
                    g.strut(86,CEDAR,(u,0,.0),(-u*.21,0,.822),.086)
                g.block(86,NUT,.0,.0,.516,1.311,.141,.107)
                p.put(g,centre,y,k=13,dry=True)
        make(p,'repair',left+.63,3.13,-pi*.5,var=v)
        make(p,'locker',right-.73,3.72,pi*.5,var=v)
        for i in range(4):
            t=Shape()
            t.pole(87,ASH,(-1.489,0,0),(.937,.0,0),.043,n=8)
            t.block(-87,CEDAR,.768,0.,0.,.659,.044,.246)
            p.put(t,.0,d-.333,.737+i*.451,k=13,dry=True)
    elif kind=='weaver':
        for side in (-1.,1.):
            for j in range(2):
                weaving(p,side*(right-1.32),2.912+4.619*j,side*pi*.5,j+int(side>0))
        pieces(p,[('shelf',2.66,d-.549),('basket',-2.33,d-1.05),('drawing',.0,d-1.462,2)])
    elif kind=='salt':
        for j in (-1,1):
            p.model(('rack',1),lambda:salt_rack(1),j*(right-2.248),4.06,0.,pi*.5,13,dry=True)
        for i in range(5):make(p,'crate',i*1.42-2.643,d-1.24,.0111*i,var=v%4)
    elif kind=='council':
        for i in range(3):
            for s in (-1,1):
                pieces(p,[('bench',s*3.477,2.933+i*3.436,s,v),('basket',s*5.477,2.779+i*3.436,0,v)])
        p.model(('furnace',2),lambda:oven(2),-2.292,d*.616,0.,0.,13,dry=True)
        divide(p,left,d-5.631,right,d-5.631,[(right,1.89)],mat=88,colour=BRAID,trim=CEDAR,leaf=1)
        for s in (-1,1):
            for n in range(2):make(p,'cot',s*(2.263+n*2.671),d-2.176,.0,var=(v+n)%4)
        p.checkpath('council_beds',[(2.,d*.47,0),(2.,d-6.781,0),(.0,d-6.781,0),(0.,d-3.,0)])
    elif kind=='apothecary':
        for i in range(3):
            rack(p,'green',left+.839,2.274+i*2.751,-pi*.5,i)
        for i in range(2):
            make(p,'cot',right-1.93,2.68+3.55*i,-pi*.5,var=v)
            detail(p,'nightstand',right-1.18,3.981+i*3.589,0.)
        pieces(p,[('.sink',.0,d-.571),('case',-1.826,d-.63),('stool',1.351,d-1.526)])
    elif kind=='fish':
        for j in range(2):
            p.model(('rack',0),lambda:salt_rack(0),left+2.651,3.026+j*3.52,0.,0.,13,dry=True)
            checkout(p,right-2.62,3.93+4.3*j,0.,j)
        pieces(p,[('crate',-1.661,d-1.08),('basket',.786,d-1.14)])
    p.checkpath('work'+str(b.code),[(0,1.377,0),(0,d*.491,0)])
    p.shot('craft'+str(b.code),.0,1.075,0.,103,-5,hour=11.42)

def reedbank(f):
    q=hamlet(f,'苇舟部落')
    for side in (-1,1):
        p=q.shift(side*35.)
        # Lower the actual survey under the piles. The shoulder is a
        # shallow bank with a wading exit, even at the highest tide.
        f.record('basement',29,*p.p[:2],18.16,44.29,p.p[2]-1.728)
        skin=Shape()
        skin.block(-108,srgb('537e76'),0.,0.,-.522,38.43,89.751,.03)
        p.put(skin,hard=False)
        board(q.shift(side*14.86),4.914,93.)
        for j in (-2,-1,0,1,2):
            y=j*18.389
            board(q.shift(side*11.08,y,theta=pi*.5),3.516,13.151)
            board(q.shift(side*21.04,y,theta=pi*.5),3.516,11.96)
            pole=q.shift(side*17.677,y+3.113)
            compass(pole,j)
            if j%2:
                q.model(('tender',j),lambda:canoe(2 if j>0 else 3),side*21.376,y-5.523,-.727,0.,10,hard=True)
            for u in (-1,1):
                t=q.shift(side*17.914,y+u*2.87)
                bed=Shape()
                for i in range(14):
                    a=i*2.268
                    x,y0=.57*cos(a),.36*sin(a)
                    bed.pole(-109,tone(WEED,.91+.24*sin(i)),(x,y0,-1.36),(x+.3*cos(i),y0,.569+.493*sin(i)),.021,.011,5)
                    bed.drum(-109,BRAID,x+.3*cos(i),y0,.528+.493*sin(i),.041,.22,5)
                t.put(bed,hard=False)
        board(q.shift(side*43.91),2.569,87.)
    # Left and right bays alternate between pitched bungalows and round
    # houses. The two council circles have different seating traditions.
    names=['苇舟水议庭','苇舟编席社','季水草药屋','苇舟水上市集','南滩舟棚','芦滩小院','环苇人家','浅湾船户','岸草小院','芒花家屋']
    for n,name in enumerate(names):
        side=1 if n%2 else -1
        v=n//2
        y=(v-2)*18.389
        p=q.shift(24.354*side,y,theta=-side*pi*.5)
        key=2970+n
        if n in (0,5,6,9):
            a=roundhouse(p,key,name,5.232 if not n else 4.204,n!=9,n,not n)
            if not n:paint_sign(a,COATS['stilt'],250,'苇舟部落','水议庭')
        else:
            b=Shell(p,key,'stilt' if v%2==1 else 'palapa',13.621 if n<5 else 9.413,12.372 if n<5 else 9.12,
                    elevation=.714+.087*v).build('workshop' if n<5 else 'home',name,extra='苇舟部落 水上人家 手艺')
            if n<5:workshop(b,('','weaver','apothecary','fish','boathouse')[n],n)
            else:
                pieces(b.front,[('cot',-2.554,6.523),('cot',2.617,6.631),('.sink',-3.766,2.842,-1)])
                dining(b.front,2.423,2.738,var=n%5)
                weaving(b.front,0.,8.251,.0,n%3)
                light(b.front,.0,4.563,3.07,'pendant')
        board(q.shift(side*41.69,y,theta=side*pi*.5),3.14,5.64)
        q.checkpath('reed'+str(n),[(side*5.686,y,.01),(side*20.017,y,.01)])
    q.shot('reeds',12.573,16.641,.0,-64,-3,hour=8.35)
    q.shot('basin',29.242,56.,9.083,-109,-16,hour=15.61)
    q.shot('council',-8.779,-35.41,.0,181,5,hour=19.)
    q.shot('rafts',16.522,-28.321,.0,20,-17,hour=13.4)
    f.pack('Reed')

def leafcourt(f):
    q=hamlet(f,'岚叶部落',pi*.5)
    # The ravine opens toward the southeast. The spring sits on the
    # east side of the footpath. The longhouse is on the higher terrace.
    names=['岚叶长屋','南岭独木舟棚','岚叶盐灶','编叶屋','风雨小屋','木鼓人家','泉畔高脚屋','筏匠家屋','南岩棚屋','溪畔草庐']
    for i,(x,y,turn) in enumerate([(-19,-26,.0),(18,-38,.0),(18,-16,.0),(-18,4,.0),
                                    (-15,25,.131),(17,23,-.15),(-19,47,-.114),(14,45,.09),(36,-3,.224),(-38,21,-.231)]):
        key=4770+i;name=names[i]
        side=1 if x>0 else -1
        p=q.shift(x,y,theta=-side*pi*.5+turn)
        reach=abs(x)-3.786
        if i<4:
            b=Shell(p,key,'hut' if i==0 else 'palapa' if i==1 else 'stilt',
                [15.7,14.421,11.213,13.861][i],[23.063,14.166,11.774,11.841][i],elevation=.67+i*.083).build(
                'community' if not i else 'workshop',name,251 if not i else None,'议事 · 火塘' if not i else '',extra='岚叶部落 工艺 山泉')
            workshop(b,('council','boathouse','salt','weaver')[i],i)
            for s in (-1,1):
                drum=Shape()
                drum.drum(86,TOBACCO,.0,.0,.0,.4,.823,11,.547)
                drum.drum(96,HEMP,.0,.0,.825,.529,.039,11)
                for j in range(10):
                    a=j*pi*.2
                    drum.strut(-96,BRAID,(.4*cos(a),.4*sin(a),.01),(.548*cos(a+.17),.548*sin(a+.17),.796),.026)
                p.put(drum,s*2.68,-2.033)
        else:
            roundhouse(p,key,name,4.19-(i%3)*.232,False,i)
        walk(p,reach if i<8 else 6.74,2.534,surface=88,c=CEDAR)
    # Spring, secluded pool, water carriers and an open cooking circle.
    spring=q.shift(24.,4.)
    f.record('basement',q.key,*spring.p[:2],8.11,8.11,spring.p[2]-1.27)
    basin=Shape()
    basin.drum(-108,GLACIER,.0,.0,-.264,7.863,.051,23)
    for j in range(27):
        a=j*2*pi/27
        h=.647+.62*max(.0,cos(a))
        basin.globe(103,tone(GREY,.816+.15*sin(j)),(7.79*cos(a),7.79*sin(a),-.311),1.212,8,h,4)
    spring.put(basin)
    board(q.shift(15.74,4.,theta=pi*.5),2.535,9.361)
    for i in range(4):
        jug=Shape()
        jug.lathe(114,LACQUER,(0,0,.0),[(.211,.0),(.361,.421),(.116,.657),(.13,.716),(.088,.71),(.18,.41),(.0,.064)],13)
        q.put(jug,12.+1.237*i,4.963,.071)
    q.model(('furnace',0),lambda:oven(0),-10.,-10.,.049,0.,10)
    for j in range(5):
        a=j*2*pi/5
        make(q,'bench',-10.+3.246*cos(a),-10.+3.246*sin(a),a+pi*.5,var=j,k=10)
    for i in range(3):
        q.model(('rack',i),lambda:salt_rack(i),10.,-20.+4.2*i,.0,pi*.5,10)
    q.shot('longhouse',-4.881,-34.312,1.179,155,3,hour=13.643)
    q.shot('spring',14.751,3.121,.0,9,-12,hour=12.03)
    q.shot('drum',-7.823,27.774,.0,186,4,hour=16.71)
    q.shot('fire',-8.253,-12.561,.0,121,-21,hour=18.73)
    q.shot('winding',-8.432,52.262,19.,-77,-25,hour=11.73)
    f.pack('Leaf')

def main(f):
    reedbank(f);leafcourt(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Upriver'))

