"""Working end of each quay. A rail-borne dock crane slews above the
coaster's hatch with its spreader parked clear of the cargo and handrails.
"""
from marine import *
from porttown import trace
from passage import lifeline
from quayside import edge,ladder
import freight,wirework

RED=(.628,.116,.038)
SAND=(.861,.654,.291)
SILVER=(.516,.539,.531)
DUST=(.487,.431,.356)
SERVICE=(.072,.131,.145)
VERDIGRIS=(.098,.296,.283)

@lru_cache(maxsize=2)
def crawler(east):
    g,b,d=Mesh(),Mesh(),Mesh()
    main=VERDIGRIS if east else PILOT
    # Four travelling wheel boxes straddle a clear truck route.
    for sign in (-1,1):
        for side in (-1,1):
            x=sign*4.062;y=side*3.64
            box(g,9,SERVICE,x,y,.813,2.394,1.081,.914)
            for u in (-.74,.74):
                tube(b,68,TAR,(x+u,y-.604,.576),(x+u,y+.604,.576),.486,11)
                tube(d,68,BRUSH,(x+u,y-.612,.576),(x+u,y+.612,.576),.184,9)
            for j in range(5):
                b.beam(69,SALT if j%2 else RED,(x-1.108+.423*j,y+.554*side,.697),(x-.862+.423*j,y+.554*side,1.203),.238,.062)
            a=(x,y,1.021);q=(sign*2.851,side*2.392,9.752)
            g.beam(9,main,a,q,.876,.917)
            b.beam(68,main,(x,y,3.353),(0.,2.392*side,9.611),.433,.486)
            b.beam(68,main,(x,y,4.295),(sign*2.832,.0,9.638),.394,.447,(1,0,0))
            box(g,68,SERVICE,x,y,1.319,1.301,1.254,.162)
        box(g,9,main,0.,sign*3.637,2.296,8.532,.552,.79)
        for i in range(5):
            box(b,68,BRUSH,(i-2)*1.73,sign*3.941,2.292,.45,.133,.888)
    box(g,9,SERVICE,.0,.0,9.892,8.344,7.522,.828)
    tube(g,68,SALT,(.0,.0,10.286),(.0,.0,11.036),3.216,16,2.931)
    tube(g,68,TAR,(.0,.0,10.437),(.0,.0,10.604),3.239,16)
    for i in range(31):
        z=.323+.316*i
        box(b,68,BRUSH,4.891,-3.667,z,.109,.691,.064)
    for a in (-1,1):
        box(g,68,BRUSH,4.891,-3.667+a*.331,5.669,.094,.081,10.991)
        for z in (.913,3.161,6.819,9.614):
            box(b,68,BRUSH,4.414,-3.667+a*.331,z,.912,.079,.087)
    return g,b,d

@lru_cache(maxsize=2)
def hoist(east):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=VERDIGRIS if east else PILOT
    box(g,9,c,.0,1.564,11.481,6.878,10.46,.952)
    box(g,68,TAR,.0,1.574,11.044,6.252,10.421,.184)
    box(g,68,SALT,.0,1.322,12.043,7.134,9.774,.137)
    box(g,55,c,.0,3.913,13.887,4.734,4.583,3.612)
    # Counterweight frame, exhaust and ventilated motor room.
    for j in range(3):
        box(g,0,DUST,.0,6.846,12.627+j*.974,5.438,1.074,.954)
    for side in (-1,1):
        lifeline(g,b,(side*3.421,-3.401),(side*3.421,6.177),SALT,BRUSH,12.112)
        for j in range(8):
            box(b,68,SERVICE,side*2.392,4.578,12.997+j*.239,.166,2.712,.137)
        tube(g,68,RUST,(side*1.871,4.437,15.542),(side*1.871,4.437,17.167),.166,8)
    # Suspended offset operator cab. The glazed floor gives a direct
    # sight line to the container twist locks at the end of the boom.
    box(g,9,c,-3.772,-2.793,10.973,2.44,2.699,.446)
    box(g,68,TAR,-3.772,-2.793,14.159,2.838,3.071,.341)
    box(g,70,GLASS,-3.771,-2.793,12.43,2.289,2.536,2.906)
    for a in (-1,1):
        for v in (-1,1):
            box(g,68,c,-3.772+a*1.112,-2.793+v*1.231,12.473,.138,.141,3.041)
        box(g,68,c,-3.772,-2.793+a*1.24,11.43,2.466,.185,.464)
        box(b,66,LAMP,-3.772+a*.764,-4.311,13.95,.376,.224,.227)
    box(b,68,SERVICE,-3.711,-3.752,12.113,1.786,.531,.312)
    # The chord tapers from a 3 m box over the turntable to paired
    # sheaves at the tip. Alternate web diagonals carry the loads.
    def pos(t,side,level):
        return ((1.375-.814*t)*side,-2.528-t*19.678,13.21+13.876*t+level*(1.503-.671*t))
    for k in range(11):
        a=k/11.;v=(k+1)/11.
        for x in (-1,1):
            for z in (0,1):
                g.beam(9,c,pos(a,x,z),pos(v,x,z),.213,.233,(1,0,0))
                b.beam(68,c,pos(a,x,z),pos(a,-x,z),.133,.139)
                b.beam(68,c,pos(a,x,z),pos(v,-x,z),.126,.134,(1,0,0))
            b.beam(68,c,pos(a,x,k%2),pos(v,x,1-k%2),.138,.151,(1,0,0))
            b.beam(68,c,pos(a,x,0),pos(a,x,1),.136,.148)
    for x in (-1,1):
        head=(x*1.271,.239,22.571)
        for y in (-2.012,1.582):
            g.beam(9,c,(x*1.621,y,12.121),head,.369,.427,(1,0,0))
        g.beam(9,c,(x*1.939,6.812,15.147),head,.138,.141,(1,0,0))
        for u in (.67,1.):
            rope(b,head,pos(u,x,1),.27,.046,10,IRON)
        for k in (0.,.261):
            rope(b,(x*.411,-22.203,27.414),(x*.43,-22.203+k,12.647),.013,.036,4,TAR)
        tube(g,68,TAR,(x*.528,-22.229,27.412),(x*.721,-22.229,27.412),.49,12)
        tube(g,68,BRUSH,(x*.562,-22.286,27.413),(x*.76,-22.286,27.413),.22,9)
        tube(g,68,BRUSH,(x*.358,-22.024,12.512),(x*.47,-22.024,12.512),.263,10)
        ring(b,x*.387,-22.166,12.145,.172,.046,PILOT)
        for a in (-1,1):
            rope(b,(x*.377,-22.198,12.132),(x*2.648,-22.184+a*1.048,8.548),.062,.041,7,TAR)
            box(g,68,TAR,a*2.868,-22.161+x*1.079,8.117,.379,.367,.432)
        box(g,9,PILOT,x*2.743,-22.184,8.359,.437,2.631,.496)
        box(g,9,PILOT,.0,-22.184+x*.871,8.359,5.695,.396,.396)
        for j in range(6):
            box(d,69,TAR,-2.212+j*.852,-22.184+x*1.083,8.359,.411,.047,.204)
    box(g,9,c,.0,.241,22.471,2.847,.299,.327)
    box(g,66,RED,.0,-22.217,28.157,.381,.431,.321)
    return g,b,d

def crane(s,east,angle):
    for t,model in ((s,crawler(east)),(s.sub(.0,.0,.0,angle),hoist(east))):
        g,b,d=model
        t.put(g,10,True);t.put(b,11);t.put(d,1)
    u=s.sub(.0,.0,.0,angle)
    spot(u,-3.772,-2.477,-88.,6,11.202,(6,20))
    for sign in (-1,1):
        named(u.sub(sign*2.525,3.738,14.537,sign*pi*.5),'港 务   /   35 t',3.212,.839,'#14434f'if east else '#7e3611',
              material=68,style='plain',kind=11)
    s.scene.stats['portal_cranes']+=1

def feeder(s,east):
    # A low-sided coastal cargo ship moored alongside the loading rails.
    # X runs aft to forward, with the datum at the hatch coaming.
    g,b,d=Mesh(),Mesh(),Mesh()
    main=OCEAN if east else OXIDE
    rows=[(-31.833,4.283,.374),(-30.41,5.437,.076),(-26.8,6.14,.0),
          (16.3,6.14,.0),(22.336,5.761,.047),(26.372,4.525,.573),(30.3,2.149,1.42),(31.7,.127,1.811)]
    for i,((x,w,h),(u,l,k))in enumerate(zip(rows,rows[1:])):
        for a in (-1,1):
            def hull_row(v,r,z):
                return [(v,0,z),(v,a*r*.981,z),(v,r*a,z-.181),(v,r*a,z-1.998),
                        (v,r*a*.97,-2.466),(v,r*a*.82,-4.862),(v,0.,-5.087)]
            f=hull_row(x,w,h);q=hull_row(u,l,k)
            for j,c in enumerate((GRIP,SALT,main,TAR,OXIDE,TAR)):
                v=[f[j],q[j],q[j+1],f[j+1]]
                g.face(9 if j!=2 else 69,c,v if a>0 else v[::-1])
            if i==0:g.face(9,main,f,normal=(-1,0,0))
            if i==6:g.face(9,main,q,normal=(1,0,0))
            tube(g,68,TAR,f[2],q[2],.119,7)
            tube(g,68,SALT,np.add(f[1],[0,0,1.14]),np.add(q[1],[0,0,1.14]),.047,7)
            for t in np.linspace(0.,1.,max(2,round((u-x)*.576))):
                pos=np.array(f[1])*(1.-t)+np.array(q[1])*t
                tube(b,68,SALT,pos,pos+[0.,.0,1.171],.037,6)
    # Stair tower, two decks of crew accommodation with a bridge wing
    # and running lamps. The cargo hatch covers are individually dogged.
    for index in range(3):
        x=-24.986
        z=2.931*index
        w=8.273+index*.224
        cap(g,69,FOAM,x,0.,z,w,8.426,2.93)
        cap(g,68,SALT,x,.0,z+2.868,w+.634,9.421,.193)
        box(g,68,main,x,.0,z+.236,w+.211,8.633,.266)
        for sign in (-1,1):
            for j in range(4):
                dx=(j-1.5)*1.914
                for v in (0,1):
                    span=1.689 if index==2 else .967
                    for r,m,c in ((0.,68,SILVER),(.077,69,SERVICE)):
                        xx=x+(dx if v else sign*(w*.5+.029+r*.483))
                        y=dx if not v else sign*(4.234+r*.49)
                        box(b,m,c,xx,y,z+1.678,span-2.*r if v else .137,.137 if v else span-2.*r,1.469-2.*r)
            box(g,68,SALT,-19.843,sign*4.411,z+.5,.874,.321,.953)
    for sign in (-1,1):
        for x in (-28.412,23.2):bollards(s.sub(x,sign*3.821,.052),True)
        for x in (-18.664,19.243):
            box(g,68,BRUSH,x,sign*4.839,.241,.283,.487,.451)
        tube(g,68,SALT,(-25.142,sign*3.656,8.872),(-25.142,sign*3.656,10.322),.094,7)
        tube(b,66,RED if sign<0 else GREEN,(-25.142,sign*3.656,10.322),(-25.142,sign*3.656,10.511),.144,7)
        named(s.sub(.0,sign*6.173,-.832,pi if sign>0 else .0),'东海集运   ·   57' if east else '南 方 邮 船   09',7.841,.906,'#11334e'if east else '#75271a',style='plain',material=68)
    tube(g,68,SALT,(-24.247,.0,8.891),(-24.247,.0,15.659),.145,8,.069)
    for z,r in ((11.261,2.577),(14.176,1.238)):
        tube(g,68,BRUSH,(-24.247,-r,z),(-24.247,r,z),.056,7)
        for sign in (-1,1):
            tube(b,68,TAR,(-24.247,r*sign,z),(-24.247,r*sign,z+1.628),.026,6)
            rope(b,(-24.247,r*sign,z),(-26.832,3.943*sign,8.864),.082,.017,6)
    for j in range(5):
        x=-14.763+j*6.548
        cap(g,9,GRIP,x,.0,.0,6.31,10.427,.428)
        for k in range(4):
            v=s.sub(x,(k-1.5)*2.527,.438,pi*.5)
            for h in range(1+int((j*7+k+east)%5<3)):
                freight.container(v.sub(.0,.0,2.594*h),(j+3*k+h+east)%5,k*6+2*j+h,False)
    for i in range(2):
        tube(g,68,TAR,(-28.036,-.694+1.284*i,8.935),(-28.036,-.694+1.284*i,11.107),.398,9)
        tube(b,68,BRUSH,(-28.036,-.694+1.284*i,10.441),(-28.036,-.694+1.284*i,10.616),.439,9)
    s.put(g,10,True);s.put(b,11);s.put(d,3)
    footprint(s,.0,.0,62.91,11.671,0,0,1)
    spot(s,21.118,-2.931,-77.,6,.045,DAILY)
    spot(s,-19.225,3.487,67.,5,.07,DAILY,TALK)
    s.scene.stats['cargo_coasters']+=1

def apron(s,east):
    d=-1 if east else 1
    g,b=Mesh(),Mesh()
    t=s.sub(d*127.744,2.083)
    yards.jointed(t,.0,.0,45.596,42.196,60,yards.CONCRETE,.047,3.772)
    box(g,0,STONE,.0,0.,-1.32,45.59,42.191,2.271)
    for i in range(8):
        x=-20.683+i*5.911
        for j in range(7):
            y=-20.217+j*6.701
            tube(g,0,DUST,(x,y,-8.687),(x,y,-1.611),.609,8)
    t.put(g,10,True)
    g=Mesh()
    for i in range(6):
        v=s.sub(d*(108.477+i*7.),-18.731)
        a,q,f=edge(i%4)
        v.put(a,10,True);v.put(q,1);v.put(f,3)
        if i%2==1:bollards(v.sub(.0,1.092,.08),True)
    for sign in (-1,1):
        x=d*(110.144+sign*32.914)
        y=-17.72
        rope(b,(x,y,.468),(d*110.144+sign*24.664,-23.349,-1.039),.633,.087,8)
        bollards(s.sub(x,y,.068),True)
    for a in (-1,1):
        y=-10.918+a*3.64
        box(g,9,RUST,106.314*d,y,.069,77.912,.218,.097)
        box(b,68,BRUSH,106.314*d,y,.125,77.919,.114,.035)
        for xx in np.arange(68.127,144.227,1.619):
            for v in (-1,1):
                box(b,9,IRON,xx*d,y+.128*v,.07,.121,.093,.065)
    for a in (-1,1):
        y=-10.916+a*4.948
        for x in np.arange(66.118,145.442,2.586):
            patchtop(b,69,PILOT,d*x,y,.071,1.552,.142)
    rail(g,(150.237*d,-18.391),(150.237*d,22.321),.073)
    s.put(g,10,True);s.put(b,1)
    crane(s.sub(92.328*d,-10.918,.092),east,.175*d)
    if east:crane(s.sub(130.372*d,-10.918,.102),True,-.051)
    feeder(s.sub(110.149*d,-27.671,-1.376,pi if east else .0),east)
    s.scene.stats['cargo_quays']+=1


def storage(s,east):
    d=-1 if east else 1
    # One-way lorry aisle between stacked boxes. Crossing lanes link the
    # seaward lifting rails, gate inspection and landside distribution.
    for j,x in enumerate((69.779,73.116,76.394,79.811,84.439,94.312,97.548,100.884,104.228,113.612,116.961,120.378,134.682,138.171,141.643)):
        for k in range(2):
            if (j*7+k*17+east)%7==2 or (j%4==1 and k==1):continue
            y=-1.711+13.839*k
            t=s.sub(x*d,y,.056,pi if k else .0)
            for z in range(1+(j*3+5*k+east)%4):
                v=t.sub(.0,.0,2.594*z)
                freight.container(v,(j+2*k+z)%5,13*j+6*k+z,not z)
    yards.lane(s.sub(106.114*d,5.14),82.783,5.966,.062,arrows=False,paint=None)
    wirework.run(s.sub(.0,.0,.049),[(d*65.73,-16.747),(d*65.73,1.65)],harbour=True)
    wirework.run(s.sub(.0,.0,.047),[(d*65.73,8.789),(d*65.73,20.281),(d*121.146,20.281)],harbour=True)
    wirework.run(s.sub(.0,.0,.053),[(d*132.741,20.281),(d*149.682,20.281),(d*149.682,-17.639)],harbour=True)
    wirework.booth(s.sub(d*62.218,11.233,.077,-pi*.5*d))
    wirework.reader(s.sub(d*65.189,8.147,.073,pi*.5*d),False)
    wirework.reader(s.sub(d*65.189,2.285,.073,pi*.5*d),True,False)
    wirework.booth(s.sub(d*118.446,17.913,.071,pi))
    wirework.reader(s.sub(d*131.895,20.124,.083,pi),d>0)
    for j,x in enumerate((70.281,91.771,125.331,140.637)):
        lamp(s.sub(x*d,18.627,.079),1,1.359)
        for i in range(3):
            if j!=2:freight.pallet(s.sub((x+i*1.577)*d,16.993,.065,i*.086),i)
    for j,(x,y) in enumerate(((88.927,-1.12),(110.571,10.47),(127.183,1.03),(60.744,-1.277))):
        freight.forklift(s.sub(x*d,y,.074,.488*d),j%2,(j+1)%4)
        spot(s,(x-1.883)*d,y-1.441,63. if d>0 else 117.,6,.083,ALL,TALK)
        spot(s,(x-1.464)*d,y-.432,-107.,5,.078,DAILY)
    for j in range(3):
        walk(s,(69.415+j*23.186)*d,6.186,(89.538+j*23.186)*d,6.119,.081,5+j%2)
        walk(s,(72.311+j*23.163)*d,-10.612,(90.119+j*23.163)*d,-10.688,.073,6,ALL)
    named(s.sub(d*71.133,20.481,1.716,pi),'货 运 区     /    FREIGHT',7.131,1.079,'#943817',style='transit',material=68)
    trace(s,'cargo'+str(int(east)),[(56.877*d,6.729,.077),(71.112*d,6.729,.067),(145.173*d,6.729,.091)])
    trace(s,'crane'+str(int(east)),[(69.157*d,-11.10,.072),(144.441*d,-11.10,.073)])
    trace(s,'dockexit'+str(int(east)),[(127.445*d,5.331,.064),(127.445*d,28.381,.11)])

def goods(p):
    for j in (4,5):
        s=p.sites[j][1]
        apron(s,j==5)
        storage(s,j==5)

