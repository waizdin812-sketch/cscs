"""松鸦岭。墓位、残墙、老树根与巡查通道的测点不动。局部坐标为米。

The same fitted surface places roots, the foot of a marker, and the grass.
Banking depends on slope. Footfall runs from the gate to marker fronts.
"""
from mesh import Mesh,transform
from math import sin,cos,pi,sqrt,hypot,atan2
import random,csv,math
import numpy as np
from village import iron,cedar,stone

SLAB,EARTH,BARK,LEAF=46,47,48,49
UP=np.array([0.,0.,1.])
TREES=[(-9,8,8.9),(9.7,-4.25,6.3),(-6,-10.8,5.3),(3.6,12.4,7.5)]
def clamp(t):return min(1.,max(0.,t))
def smooth(t):return clamp(t)**2*(3-2*clamp(t))
def unit(x):return x/max(1.e-10,np.linalg.norm(x))

def skin(g,m,rows,colors,uv,wrap=False):
    # Indexed continuous surface with shared slope normals. Loops run CCW
    # outside to inside. UVs must also be continuous around the seam.
    points=np.stack(rows).astype(float)
    attributes=np.broadcast_to(colors,points.shape)
    n,l=points.shape[:2]
    idx=np.arange(n*l).reshape(n,l)
    a,b=idx[:-1],idx[1:]
    c,d=np.roll(b,-1,1),np.roll(a,-1,1)
    tr=np.stack([a,d,c,a,c,b],axis=-1)
    if not wrap:tr=tr[:,:-1]
    tr=tr.reshape(-1,3)
    vertices=points.reshape(-1,3)
    va,vb,vc=vertices[tr].transpose(1,0,2)
    normals=np.zeros_like(vertices)
    cross=np.cross(vb-va,vc-va)
    valid=np.linalg.norm(cross,axis=1)>1.2e-7
    tr=tr[valid]
    for i in range(3):np.add.at(normals,tr[:,i],cross[valid])
    length=np.linalg.norm(normals,axis=1)
    normals/=np.maximum(length[:,None],1.e-10)
    unique,inv=np.unique(tr.ravel(),return_inverse=True)
    v,t=g.parts[m]
    offset=len(v)
    data=np.c_[vertices[:,[0,2,1]],normals[:,[0,2,1]],attributes.reshape(-1,3),np.reshape(uv,(-1,2))]
    v.extend(map(tuple,data[unique]))
    t.extend(map(tuple,offset+inv.reshape(-1,3)[:,[0,2,1]]))

class Plot:
    def __init__(self,i,x,y,a,ground,tilt,width,top):
        self.i=i
        self.ground=ground
        self.x,self.y=x,y
        self.cs,self.sn=cos(a),sin(a)
        self.phi=a
        self.width,self.high=width,top
        self.tilt=tilt
        self.rng=random.Random(6184+i*71)
        self.shade=max([.12]+[1-smooth(hypot(x-xx,y-yy)/4.7) for xx,yy,_ in TREES])
        self.grade=(self.z(0,1.12)-self.z(0,-1.22))/2.34
        # Near the entrance there is a tended strip. Along the old wall
        # the markers have been undermined by the returning forest.
        self.age=clamp(.28+.49*self.shade+.19*smooth((y+5)/14)+.18*(abs(x)>8.3)+self.rng.uniform(-.16,.16))
        self.bank=self.grade>.062 and self.age<.58 or self.age<.322
        self.h=.596-.296*self.age+.081*self.rng.random()
        self.w=.754+.187*self.age-.057*cos(i*4)
        self.sink=smooth((self.age-.269)/.471)
        self.drop=min(.294,.067+abs(self.grade)*.881+.079*self.age)
        self.breach=.4*sin(i*7.98)+(-1.72 if self.grade>0 else .81)
        self.coat=self.rng.randrange(4)
        self.plinth=self.z(0,1.06)
        self.rocks=np.array([(.332,.303,.267),(.197,.223,.212),(.376,.354,.319),(.269,.265,.233)][self.coat])
        if i%6==0:self.form='wood' if self.age<.675 else 'lost'
        elif self.age>.75:self.form='break'
        elif self.bank and top>1.04:self.form='hood'
        elif width>.36:self.form='shoulders'
        else:self.form='arch' if top>.826 else 'raked'
        self.high=max(.703,top*(1.-max(self.age-.51,0)*.47)+.119)
        self.inscription=-1 if self.age>.784 or self.form in ('wood','lost') else (i*7+self.coat)%16
    def xy(self,u,v):return self.x+u*self.cs-v*self.sn,self.y+u*self.sn+v*self.cs
    def uv(self,x,y):return (x-self.x)*self.cs+(y-self.y)*self.sn,(y-self.y)*self.cs-(x-self.x)*self.sn
    def z(self,u,v):return self.ground(*self.xy(u,v))
    def at(self,u,v,z=0):return np.array([*self.xy(u,v),z+self.z(u,v)])
    def post(self,u,v,z):
        # One rigid slab, including its inscription and rebate. Its buried
        # toe extends into the slot irrespective of left/right ground slope.
        drift=self.tilt*(.44+1.125*self.age)
        return np.array([*self.xy(u+drift*(z-.146),1.06+v+.042*(z-.146)*sin(self.i)),self.plinth+z])
    def bankpoint(self,t,a):
        # Eroded head and slumping downhill toe, with a hollow where the
        # fill has settled. A compacted ridge survives on the protected side.
        x=cos(a)
        y=sin(a)
        # Earth has slipped around the toe of the marker. A collapse
        # follows water downhill, leaving a short ridge on each side.
        gully=math.exp(-((1.-cos(a-self.breach))*18.)**1.2)
        base=t*(1.+.131*sin(3*a+self.i)+.063*sin(7*a+.6*self.i)+.043*cos(5*a))
        u=self.w*x*base*(1+.094*y)+.079*sin(self.i)*t
        v=-.104+t*y*(1.217-.178*y+.083*cos(4*a+self.i)+.079*sin(7*a+self.i))
        u+=self.age*.19*(1-t*t)*sin(self.i)-.051*v*v*x
        v-=max(-.31,min(.31,self.grade*2.4))*(1.-t)
        ridge=.079*sin(3*a+self.i*.67)+.055*cos(7*a+self.i)
        z=self.h*(1.-min(t,1.)**2.47)**1.91
        z+=t*(1.-t)*ridge-.177*self.sink*(1.-t*t)**4
        z-=self.drop*gully*sin(pi*t)**1.3
        z+=.048*(1.-t)*sin(8.43*v+u*5.5+self.i)+.029*(1-t)*cos(u*11.4-7.81*v+.39*self.i)
        z+=.014*sin(15*u+5.7*v)*cos(16*v-.77*u)
        return u,v,z-.092*smooth((t-.79)/.21)

def earth(f,plot):
    rows,colors=[],[]
    p=plot
    n=28
    for radius in (1.,.899,.766,.613,.446,.279,.133,.044):
        row=[]
        paint=[]
        for j in range(n):
            a=j*2*pi/n
            u,v,z=p.bankpoint(radius,a)
            row.append(p.at(u,v,z))
            grow=smooth((radius-.29)*1.51)*.67+.77*p.age+.195*sin(a*3+p.i)
            shade=clamp(.6*p.shade+.22*smooth((v-.13)*1.53)+.23*radius)
            paint.append((clamp(grow),shade,0.))
        rows.append(row)
        colors.append(paint)
    skin(f,EARTH,rows,colors,np.array(rows)[:,:,:2],True)
    centre=np.mean(rows[-1],axis=0)
    for j,a in enumerate(rows[-1]):
        f.face(EARTH,colors[-1][j],[rows[-1][j-1],a,centre],normal=UP)
    from craft import loft
    if not p.bank:return
    # Short dry-set retaining courses driven by the fall of the site.
    rng=p.rng
    for sign in (-1,1):
        pieces=4 if p.grade>.03 else 3
        for j in range(pieces):
            if rng.random()<.14+p.age*.523:continue
            a=-pi*.5+2*pi*(j+.071)/(2*pieces+1)
            b=a+pi/(pieces+.5)-.128
            def edge(t,dk):
                x,y,_=p.bankpoint(.84+dk,t)
                return x*sign,y
            h=rng.uniform(.078,.179)
            rings=[]
            for z,out in [(-.131,.118),(h*.67,.109),(h,.058)]:
                ring=[]
                for t,d in ((a,-.115),(a,out),(b,out),(b,-.106)):
                    ring.append(p.at(*edge(t,d+rng.uniform(-.031,.031)),z+rng.uniform(-.033,.021)))
                rings.append(ring[::sign])
            loft(f,35,p.rocks*rng.uniform(.675,.91),rings)

def marker(g,f,p,block):
    from craft import loft
    if p.form=='lost':return
    rng=p.rng
    A=p.post
    if p.form=='wood':
        # A split stake left where there is no masonry shoe.
        w=.078
        rings=[[A(u*w,k*.032,z+t) for u,k,t in [(-1,-1,0),(1,-1,dh),(1,1,dh),(-1,1,.007)]]
                for z,dh in [(-.22,0),(.721,.036),(.986,.075)]]
        loft(f,4,(.28,.22,.166),rings)
        f.beam(4,(.28,.217,.156),A(-.203,-.052,.753),A(.238,-.052,.764),.048,.049)
        for h in [.738,.774]:
            f.beam(23,(.62,.574,.471),A(-.018,-.082,h),A(.046,-.082,h-.005),.007,.019)
        last=A(.184,-.081,.764)
        for i in range(9):
            t=(i+1)/9.
            end=A(.184+.066*sin(t*5),-.081-.107*t*t,.764-.466*t)
            f.face(23,(.59,.546,.466),[last,last+[.046,0,0],end+[.046,0,0],end])
            last=end
        return
    w=p.width
    h=p.high
    shoe=p.form not in ('break','raked') and p.age<.8
    # The footing is cut in two courses. A narrow raised lip grips the
    # headstone on both sides. A worn record stone is narrower than a hood.
    def blockring(W,D,H,Z,clip):
        return [A(x,y,Z+H) for x,y in [(-W+clip,-D),(W-clip,-D),(W,-D+clip),
                (W,D-clip),(W-clip,D),(-W+clip,D),(-W,D-clip),(-W,-D+clip)]]
    if shoe:
        loft(g,35,p.rocks*.78,[blockring(w+x,d,z,0,.061) for x,d,z in
                              [(.129,.292,-.249),(.13,.291,.049),(.092,.256,.109)]])
        loft(f,35,p.rocks*.95,[blockring(w+x,d,z,0,.035) for x,d,z in
                               [(.058,.224,.103),(.044,.216,.193),(.023,.19,.218)]])
        for sign in [-1,1]:
            f.beam(35,p.rocks*.73,A(-w+.036,sign*.142,.22),A(w-.038,sign*.142,.22),.054,.041)
    w*=.766 if shoe else .677
    cap=[(-w,h+.009)]
    if p.form=='arch':
        cap=[(-w*cos(q),h+.834*w*sin(q)) for q in np.linspace(0,pi,15)]
    elif p.form=='break':
        cap=[(-w,h+.168),(-w*.82,h+.142),(-w*.61,h+.079),(-w*.55,h+.099),
             (-w*.13,h+.042),(w*.17,h-.021),(w*.39,h-.194),(w*.67,h-.166),(w,h-.219)]
    elif p.form=='shoulders':
        cap+=[(-w+.044,h+.032),(-w+.063,h+.082),(-w+.094,h+.09),
              (-w+.141,h+.147),(-w+.186,h+.164),(w-.133,h+.164),
              (w-.091,h+.112),(w-.04,h+.074),(w,h+.014)]
    elif p.form=='raked':
        cap+=[(-w+.117,h+.041),(w-.069,h-.024),(w,h-.088)]
    else:cap+=[(w,h+.009)]
    # Inset inscription face, separately tooled rebates, full thickness
    # side and rear. Top fibres of a break expose cooler uncolonised stone.
    low=.286 if shoe else .161
    high=h-(.266 if p.form=='break' else .133 if p.form=='raked' else .049)
    high=max(high,low+.185)
    bottom=.047 if shoe else -.312
    d=.122 if p.form=='hood' else .096 if shoe else .089
    tone=p.rocks
    x0=w*.75
    p0,p1,p2,p3=[A(x,-d,z) for x,z in [(-w,bottom),(w,bottom),(w,high),(-w,high)]]
    # Front panel centre. Irregular fracture contours never scale the text.
    def rim(u,v,s,t):return [A(x,v,z) for x,z in [(-u,s),(u,s),(u,t),(-u,t)]]
    a=rim(w,-d,bottom,high)
    b=rim(x0+.028,-d,low-.034,high-.011)
    c=rim(x0,-d+.024,low,high-.036)
    for outside,inside,col in [(a,b,tone),(b,c,tone*.791)]:
        for j in range(4):g.face(35,col,[outside[j-1],outside[j],inside[j],inside[j-1]])
    if p.inscription>=0:
        n=p.inscription
        # UE faces +Y, so visually right is local -X.
        uv=[((n%4+u)/4,(n//4+v)/5) for u,v in [(.996,.998),(.004,.998),(.004,.002),(.996,.002)]]
        g.face(SLAB,tone*.96,c,uv)
    else:g.face(35,tone*.94,c)
    for v,normal in [(-d,(p.sn,-p.cs,0)),(d,(-p.sn,p.cs,0))]:
        if v>0:g.face(35,tone*.92,rim(w,v,bottom,high),normal=normal)
        for (x,z),(y,t) in zip(cap,cap[1:]):
            g.face(35,tone,[A(x,v,high),A(y,v,high),A(y,v,t),A(x,v,z)],normal=normal)
    loop=[(-w,bottom),(w,bottom),*cap[::-1]]
    for j,(x,z) in enumerate(loop):
        y,t=loop[j-1]
        g.face(35,tone*(1.09 if j>2 and p.form=='break' else .91),
               [A(y,-d,t),A(y,d,t),A(x,d,z),A(x,-d,z)])
    if p.form=='hood':
        # Cover slab spans the stem. Genuine underside, lip and weathered
        # ridge. No overhang on the ordinary country stones.
        loft(g,35,tone*.96,[blockring(w+dx,D,H,h,.032) for dx,D,H in [
             (.029,.132,-.023),(.041,.144,.056),(.12,.223,.074),
             (.113,.216,.109),(.018,.096,.193),(-.006,.071,.213)]])
    a=A(0,0,0)
    block(a,a,1)

def tribute(f,p):
    # A low table let into the bank holds objects on level surfaces.
    # The old plots have only a chipped cup or a shallow incense socket.
    if p.form in ('lost','wood','break') or p.age>.605 or p.i%4==0:return
    from craft import loft,lathe
    w=.415 if p.bank else .291
    z=max(p.z(a,b) for a in (-w,w) for b in (.406,.711))+.225
    A=lambda u,v,h:np.array([*p.xy(u,v),h+z])
    for side in (-1,1):
        center=side*(w-.091)
        loft(f,35,p.rocks*.78,[[A(center+u*.051,.577+v*.116,h) for u,v in
                 [(-1,-1),(1,-1),(1,1),(-1,1)]] for h in (-.346,-.062)])
    loft(f,35,p.rocks,[[A(a*w,.572+b*.164,h) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                       for h in (-.068,0)])
    pot=A(-.046,.566,.001)
    begin=f.start(22)
    lathe(f,22,(.326,.269,.174) if p.i%3 else (.612,.657,.597),pot,
           [(0,.073),(.025,.071),(.045,.117),(.117,.124),(.145,.1),(.146,.088),(.113,.091),(.095,.079)],18)
    f.curve(22,begin,.63)
    lathe(f,0,(.326,.304,.264),pot,[(.09,.087),(.114,.093)],11)
    if p.bank:
        for i,s in enumerate((-1,0,1)):
            f.beam(4,(.371,.218,.143),pot+[s*.021,0,.106],pot+[s*.037,.016,.289-i*.039],.004,.004)
    if p.i%3==1:
        for u in ([.216,-.249] if w>.31 else [.177]):
            begin=f.start(22)
            lathe(f,22,(.558,.653,.691),A(u,.574,.001),
                  [(0,.034),(.02,.036),(.041,.05),(.075,.062),(.079,.056),(.031,.034)],14)
            f.curve(22,begin,.57)

def low_cover(pack,gnd,f,X,Y,Z,ground,plots):
    """A through path, short worn approaches, intact sod and loose litter."""
    v=lambda x,y,d=0.:np.array([x,y,ground(x,y)+d])
    # One contour for each tread. Only the recently attended plots have
    # paths. The upper edge is broken by tree roots and abandoned spoil.
    def cover(x,y):
        dx=x-.291*sin(.413*y)+.105*sin(.791*y)
        access=1.-smooth((abs(dx)-.251-.091*cos(y*.9))/.621)
        access*=smooth((y+16.3)/3.1)*smooth((14.9-y)/5.7)
        shade=0
        for tx,ty,_ in TREES:
            shade=max(shade,1-smooth(hypot(x-tx,y-ty)/4.68))
        buttress=1-smooth(min(hypot(x-2,y+9),hypot(x+2,y+9))/1.426)
        edge=min(abs(x+12) if -9<y<6 else 10,abs(y+9) if 2<abs(x)<12 else 10)
        shade=max(shade,.7*(1-smooth(edge/1.7)),buttress*.7)
        for p in plots:
            if abs(y-p.y)>2.8:continue
            u,t=p.uv(x,y)
            if abs(u)<1.8:
                shade=max(shade,.61*(1-smooth(hypot(u,(t-1.15)*1.6)/1.28)))
            if p.age>.394 or x*p.x<0 or abs(x)>abs(p.x)+.42:continue
            branch=abs(y-p.y+1.46+.281*sin(x*1.499)+.06*x)
            access=max(access,(1-smooth((branch-.085)/.396))*(1-smooth((abs(x)-abs(p.x))/.42))*.579)
        growth=clamp(.632+.271*cos(x*1.91-y*.176)*cos(y*.831)+.161*sin(y*1.29+x*.34)
                     +.119*sin(3.12*x-y*2.35)+.283*(1-smooth(edge/1.67))-.969*access)
        return growth,shade,access
    def skinz(x,y,c):
        grow,shade,walk=c
        rim=1-smooth((max(abs(x),abs(y))-13.77+.405*cos(x*1.92+y*.97))/2.41)
        # On the worn centre line the humus is pressed into the turf.
        # The old entry marker has 2 cm of clearance over the base terrain.
        # Keep the same compacted bed through the portal to the turning area.
        edge=smooth((abs(x)-.55)/.71)
        loose=grow*(.047+.037*cos(y*3.492-x)+.029*cos(x*3.91+y*2.317))+.021*shade
        return .005+edge*(.013+loose)-.209*(1-rim)
    rows,paint=[],[]
    for y in np.arange(-17.,17.01,.5):
        vertices,attrib=[],[]
        for x in np.arange(-17.,17.01,.5):
            col=cover(x,y)
            vertices.append(v(x,y,skinz(x,y,col)))
            attrib.append(col)
        rows.append(vertices)
        paint.append(attrib)
    skin(gnd,EARTH,rows,paint,np.array(rows)[:,:,:2])
    import underwood
    underwood.lay(pack,(X,Y,Z),cover,ground,skinz,plots)

def rootstock(g,f,ground,block):
    """Hollow limbs, forked leaders and root flares at the existing hulls."""
    rng=random.Random(2411)
    r=rng.uniform
    v=lambda x,y,h:np.array([x,y,ground(x,y)+h])
    def wood(mesh,line,radii,shade,sides=8,cut=False):
        rows,uvs,cols=[],[],[]
        tangent=np.gradient(line,axis=0)
        u=np.array([.735,.645,0])
        step=0
        for k,(p,z,radius) in enumerate(zip(line,tangent,radii)):
            if k:step+=np.linalg.norm(p-line[k-1])
            t=unit(z)
            if abs(np.dot(t,u))>.96:u=np.array([.271,.663,.72])
            side=unit(np.cross(t,u))
            u=np.cross(side,t)
            row=[]
            for j in range(sides):
                a=2*pi*j/sides
                b=radius*(1+.116*cos(3*a+shade[1]*21)+.05*sin(5*a+k*.2))
                row.append(p+b*(u*cos(a)+side*sin(a)))
            rows.append(row)
            uvs.append([(step,j/sides*2*pi*radii[0]) for j in range(sides)])
            cols.append([np.asarray(shade)*(.66+.41*smooth((p[2]+.036)/.721))]*sides)
        skin(mesh,BARK,rows,cols,uvs,True)
        if cut:
            lip=rows[-1]
            cap=line[-1]-t*.053
            for j,b in enumerate(lip):
                a=lip[j-1]
                f.face(4,(.268,.186,.119),[a,b,cap])
    for i,(x,y,h) in enumerate(TREES):
        block((x,y),(x,y),2)
        tint=np.array([(.224,.166,.117),(.143,.134,.101),(.23,.183,.147),(.182,.134,.092)][i])
        base=v(x,y,-.164)
        trunk=[base,base+[.049,.03,.359],base+[.138,-.043,.719],
               base+[.184,.112,1.69],base+[.045,.269,h*.433],
               base+[-.374,.271,h*.65],base+[-.322,.335,h*.789],base+[-.737,.298,h*.813]]
        wood(g,trunk,[.49,.42,.324,.277,.218,.143,.116,.071],tint,14,True)
        for j in range(8):
            a=j*2.4+i
            dx,dy=cos(a),sin(a)
            l=r(1.243,2.43)
            line=[v(x+dx*t*l-.219*sin(pi*t)*dy,y+dy*t*l+.219*sin(pi*t)*dx,z)
                  for t,z in [(.018,1.151),(.148,.438),(.271,.147),(.56,.061),(.82,.022),(1,-.076)]]
            wood(f,line,[.151,.192,.135,.081,.053,.025],tint,8)
        def fork(p,d,width,n):
            bend=np.array([r(-.2,.2),r(-.21,.21),r(-.065,.269)])*np.linalg.norm(d)
            q=p+d
            wood(f,[p,p+d*.371+bend*.26,q,q+d*.287+bend],[width,width*.812,width*.592,width*.267],
                 tint,7 if n else 5,not n)
            if not n:return
            normal=unit(np.cross([0.,0.,1.],d))*np.linalg.norm(d)
            for sign in (-1,1):
                tip=d*r(.32,.627)+bend+normal*sign*r(.205,.533)
                fork(q+bend*.026 if sign<0 else p+d*.371+bend*.26,tip,width*r(.47,.67),n-1)
        for j in range(6):
            a=j*2.398+i
            shift=h*(.18 if j<3 else .138)
            fork(trunk[3+j//2],shift*np.array([cos(a),sin(a),r(.26,1.276)]),.128 if j<4 else .091,2)

def compose(pack,g,f,marks,ground,block,origin):
    plots=[Plot(i+1,*a[:3],ground,*a[3:]) for i,a in enumerate(marks)]
    with (pack.out/'burials.tsv').open('w',encoding='utf-8-sig') as out:
        log=csv.writer(out,delimiter='\t')
        log.writerow(('index','x','y','angle','grade','shade','age','form','bank','panel','top','marker_x','marker_y','base'))
        for p in plots:
            earth(g,p)
            marker(g,f,p,block)
            tribute(f,p)
            log.writerow((p.i,p.x,p.y,p.phi,p.grade,p.shade,p.age,p.form,int(p.bank),p.inscription,p.high,*p.xy(0,1.06),p.plinth))
    rootstock(g,f,ground,block)
    low_cover(pack,g,f,*origin,ground,plots)
    print('mounds',len(plots),'inscribed',sum(p.inscription>=0 for p in plots))
