"""Five independent, walk-in basements. Coordinates define individual rooms,
not a dungeon generator. Shared edges produce both solid walls and the local
map; a passage can never be painted where the player hits a solid panel.
"""
import sys
from collections import defaultdict
from joinery import *

# Street, ward, datum, indoor span, gathering capacity, facade, inside finish.
CAVES=[
('旧放映厅',1,(2160,172,8.19),14.,24,'河灯电影资料室','旧片库',99,srgb('ac9c78'),87,NUT),
('回声硐',20,(1976,-2400,91.11),15.5,28,'岩庭旧机房','二段索轨',100,srgb('767571'),84,srgb('737674')),
('盐砖窖',30,(-3160,2104,5.11),12.,20,'潮田盐仓','北门地磅',80,srgb('b58561'),82,srgb('b69575')),
('幕后社',37,(6060,180,24.11),17.,32,'蓝雀小剧场','道具间',116,srgb('938076'),97,srgb('6a3939')),
('潮洞屋',41,(364,4092,7.11),13.,22,'白桨船棚','补帆坊',98,srgb('a88766'),86,srgb('a67548'))]
WALL_COLOURS=[PLUM,DENIM,srgb('66503d'),srgb('6d2341'),TEAL]
DEPTH=3.42
TOP=2.94
RUN=6.27
RISE=.18
COUNT=19
TREAD=RUN/COUNT
START=-4.94
END=START+RUN
LIFT=2.4
class House:
    def __init__(self,plans,k):
        self.k=k
        self.name,ward,point,width,total,label,sub,wall,c,floor,fc=CAVES[k-1]
        self.w=width*.5
        self.wall=wall;self.c=c;self.fac=WALL_COLOURS[k-1]
        self.street=g=Plot(plans,ward,point)
        self.base=b=g.shift(z=-DEPTH)
        self.book=plans
        self.m=Shape()
        self.outside=Shape()
        self.twin=k==5
        self.right=self.w+(LIFT if self.twin else 0)
        self.left=-self.w-LIFT
        self.rects=[]
        self.openings={}
        self.tagline=label
        plans.record('cut',k,ward,self.name,*point,DEPTH,width,10,total)
        self.m.block(floor,fc,0,0,-.19,width+.19,10.16,.38)
        self.m.block(116,tone(c,1.44),0,0,3.036,width,10,.192)
        self.room('石阶' if k==5 else '下行梯',self.left,-5.,-self.w,5.)
        self.door(-self.w,3.18,2.04)
        if self.twin:
            self.room('后阶',self.w,-5.,self.right,5.)
            self.door(self.w,3.18,1.92)
        g.parcel(0,0,32.,24.,4)
        g.parcel(self.left+1.2,-.62,2.65,12.1)
        if self.twin:g.parcel(self.right-1.2,-.62,2.65,12.1)
        g.site(8000+k,'cellar',self.name,self.left+1.2,-8.33,0,extra='地下 旧址 '+sub)
        g.site(8100+k,'yard',label,0,-9.38,0,extra=sub)
        self.deck()
        self.dogleg()
        if self.twin:self.dogleg(1)
        self.front(label,sub)
    def room(self,title,x,y,u,v):
        assert x<u and y<v
        for _,(a,b,d,e) in self.rects:assert max(a,x)>=min(u,d) or max(y,b)>=min(v,e),(self.name,title)
        self.book.record('room',self.k,len(self.rects),title,x,y,u,v)
        self.rects.append((title,(x,y,u,v)))
    def door(self,x,y,w=1.66,hidden=False):
        assert (x,y) not in self.openings
        self.openings[x,y]=(1.514 if hidden else w,hidden)
    def check(self,tag,*points):
        self.base.checkpath(f'cell{self.k}.{tag}',[(x,y,0.) for x,y in points])
    def deck(self):
        # A single dry roof below the yard. Only the stair openings are
        # hollow. Taper into the existing paving beyond the excavation.
        s=self.outside
        finish,tint=[(106,GREY),(82,srgb('958c79')),(80,ASH),(82,srgb('99918a')),(86,ASH)][self.k-1]
        def slab(x1,y1,x2,y2):
            s.block(finish,tint,(x1+x2)*.5,(y1+y2)*.5,-.138,x2-x1,y2-y1,.276)
        slab(-16,-12,16,-5.03)
        slab(-16,5.,16,12.)
        slab(-16,-5.03,self.left,5)
        slab(-self.w,-5.03,self.w if self.twin else 16.,5.)
        if self.twin:slab(self.right,-5.03,16,5)
        for x in range(-14,16,4):
            s.block(-91,DARK,x,-10.07,.003,1.08,.174,.018)
            for j in range(21):s.block(-91,GREY,x-.5+.05*j,-10.07,.014,.02,.173,.015)
        for i in (-1,1):
            for j in range(7):
                x=-11.4+j*3.8
                s.block(-81,tone(tint,.56),x,11.91*i,.002,3.755,.17,.008)
    def dogleg(self,direction=-1):
        a=self.outside
        mid=direction*(self.w+1.2)
        outside=direction*(self.w+2.4)
        k=self.k;hue=self.fac
        x=mid
        # The landing at the bottom turns through the shared partition.
        self.m.block(81,GREY,x,3.136,-.208,2.4,3.75,.414)
        riser=Shape()
        riser.face(84,tone(GREY,.66),[(-1.19,START,DEPTH),(1.19,START,DEPTH),(1.19,END,.0),(-1.19,END,.0)])
        for i in range(COUNT):
            y=START+i*TREAD
            z=DEPTH-i*RISE
            riser.block(-84,tone(GREY,.84+.07*(i%3)),0,y+TREAD*.5,z-RISE*.5,2.34,TREAD+.009,RISE+.019)
            riser.block(-90,BRONZE,0,y+TREAD-.031,z+.014,2.34,.053,.009)
        for sign in (-1,1):
            ux=sign*1.019
            riser.pole(91,DARK,(ux,START-.36,DEPTH+.91),(ux,START,DEPTH+.91),.035)
            riser.pole(90,BRASS,(ux,START,DEPTH+.91),(ux,END,.91),.035)
            for t in np.linspace(0,1,6):
                pt=(ux,START+RUN*t,.913+DEPTH*(1-t))
                riser.pole(-91,GREY,pt,(1.17*sign,pt[1],pt[2]-.062),.022)
        self.base.put(riser,x,0.,k=13,dry=True)
        # Walls along both sides of the stairwell continue above the slab.
        for sign in (-1,1):
            a.block(self.wall,self.c,x+sign*1.196,-.75,1.419,.171,11.52,2.842)
            for y in (-6.432,-3.,1.5,4.88):
                a.block(91,DARK,x+sign*1.3,y,1.445,.092,.106,2.89)
            a.block(self.wall,self.c,x+sign*.976,-6.5,1.42,.441,.171,2.84)
        a.block(self.wall,self.c,x,5.,1.443,2.43,.192,2.886)
        a.block(91,hue,x,-6.5,2.692,1.55,.18,.349)
        a.block(92,hue,x,-.803,2.938,2.99,12.06,.201)
        for j in range(11):a.block(-92,tone(hue,.77),x-1.37+.274*j,-.8,3.057,.041,12.068,.062)
        self.street.door(('yard',k),x-.747,-6.5,.0,-pi*.5,lambda:entrance(92 if k in (2,4) else 88,hue,BRASS,k==2,1))
        light(self.street,x,-5.66,2.834)
        # Short, low ceiling over the last few steps.
        self.m.block(116,tone(self.c,1.33),x,3.137,3.024,2.4,3.73,.164)
        a.block(116,tone(self.c,1.17),x,1.37,-.13,2.4,.15,.267)
        light(self.base,x,3.33,2.93,'tube')
        # First step and top wall below the lip.
        self.m.block(81,GREY,x,-4.991,DEPTH*.5,2.41,.09,DEPTH)
        trace=[(x,-9.3,DEPTH),(x,-7.96,DEPTH),(x,START,DEPTH),(x,END,0),(x,3.18,0),
               (direction*(self.w-.89),3.18,0)]
        self.base.checkpath(f'cell{k}.steps{direction}',trace,.24)
        if direction==-1:
            for point in trace:self.book.record('step',k,*self.base.at(*point))
        self.street.shot(f'c{k}_entry{abs(direction+1)}',x-1.8,-11.11,.0,68,-7)
        self.street.shot(f'c{k}_stair{abs(direction+1)}',x,-5.721,.0,90,-25)
    def front(self,label,sub):
        k=self.k;s=self.outside
        g=self.street
        mat=(80,81,80,99,86)[k-1]
        col=(srgb('ac6044'),GREY,srgb('c5906d'),CREAM,NUT)[k-1]
        w=self.w-.12
        height=(5.32,4.12,4.87,6.12,3.82)[k-1]
        y=-3.55
        # The yard lies in the lee of one old, shuttered workshop. Street
        # access to the basement is around the poster wall or roller track.
        s.block(mat,col,0,.218,height*.5,2*w,7.54,height)
        s.block(81,tone(col,.68),0,y-.04,.421,2*w+.12,.174,.842)
        s.block(91,self.fac,0,y-.16,height-.18,2*w+.54,.524,.281)
        if k in (2,3,5):
            center=.22
            for sign in (-1,1):
                top=height+(.92 if k==5 else 1.9)
                s.strut(93 if k==5 else 92,self.fac,(0,center,top),(sign*(w+.7),center,height-.04),8.32,.196)
                s.face(mat,col,[(0,y,top),(sign*w,y,height),(.0,y,height)],normal=(0,-1,0))
                s.face(mat,col,[(0,center+3.77,top),(sign*w,center+3.77,height),(0,center+3.77,height)],normal=(0,1,0))
                if k==5:
                    for j in range(10):
                        s.strut(-87,ASH,(0,-3.81+.88*j,top-.136),(sign*(w+.821),-3.81+.88*j,height-.185),.094,.13)
            s.block(87,BRONZE,0,.22,top+.081,.267,8.56,.17)
        else:
            s.block(81,GREY,0,.22,height+.131,2*w+.52,8.06,.278)
            s.block(91,DARK,w-.151,.16,height+.403,.16,7.61,.65)
            for i in (-1,1):
                s.block(116,CREAM,i*w,y-.164,height*.49,.413,.42,height)
                s.block(91,self.fac,i*w,y-.411,height-.323,.539,.114,.77)
        if k==1:
            # Faded one-sheets, brass poster boxes, canopy bulbs.
            for j in range(5):
                x=-5.06+j*2.365
                s.block(90,BRONZE,x,y-.121,1.735,1.692,.221,2.237)
                s.block(96,(PLUM,TEAL,DENIM,LEAF,COPPER)[j],x,y-.241,1.762,1.519,.056,2.056)
                s.pole(-96,ASH,(x,y-.28,1.99),(x,y-.296,1.99),.554,n=23)
                for d in range(7):
                    s.block(-96,PAPER,x,y-.298,1.231-d*.057,.602+.354*cos(j+d),.017,.023)
                s.strut(-96,DARK,(x-.66,y-.323,1.38),(x+.66,y-.323,1.616+.195*j),.03,.164)
            s.block(91,PLUM,0,y-1.14,3.575,13.92,2.34,.261)
            for x in np.linspace(-6.65,6.65,51):s.globe(-123,LAMP,(x,y-2.328,3.61),.069,n=7,rows=4)
        elif k==2:
            for x in (-4.84,4.84):
                s.block(91,DARK,x,y-.11,1.81,4.72,.22,3.59)
                for i in range(15):s.block(-92,GREY,x,y-.234,.16+i*.229,4.641,.098,.172)
                s.pole(91,TEAL,(x+2.547,y-.237,.11),(x+2.547,y-.237,4.1),.112,n=10)
            for i in (-1,1):g.put(fitting('crate',k),i*5.,-6.336,0,.29*i)
        elif k==3:
            for x in (-4.94,-1.66,1.66,4.94):
                s.block(80,tone(col,.72),x,y-.15,2.19,.53,.387,4.38)
                for j in range(3):s.block(-81,CREAM,x,y-.348,.41+j*.36,.528,.04,.091)
            for x in (-3.3,0,3.3):
                s.block(87,NUT,x,y-.13,1.47,2.56,.18,2.94)
                for z in (.48,2.26):s.block(-87,CEDAR,x,y-.27,z,2.42,.124,.141)
                s.strut(-87,CEDAR,(x-1.1,y-.29,2.25),(x+1.1,y-.29,.48),.112,.14)
        elif k==4:
            for x in (-6.2,-3.46,3.46,6.2):
                s.block(91,BRASS,x,y-.184,2.75,1.31,.306,4.681)
                s.block(97,self.fac,x,y-.40,2.74,1.147,.135,4.39)
                for i in range(3):s.block(-90,BRASS,x-.17+.17*i,y-.483,2.72,.04,.026,3.6-i*.81)
            s.block(91,self.fac,.0,y-1.08,3.422,14.96,2.17,.558)
            for j in range(-20,21):s.block(-123,PAPER,j*.337,y-2.181,3.44,.236,.044,.072)
        else:
            for j in range(32):
                s.block(-86,tone(col,.78+.10*(j%4)),(j-15.5)*.381,y-.104,1.737,.308,.105,3.474)
            for x in (-5.,-2.63,2.63,5.):
                s.strut(86,ASH,(x,y-.838,.043),(x+.596,y-.413,3.151),.099,.108)
                s.strut(86,CEDAR,(x-.123,y-.866,.16),(x+.021,y-.73,.881),.256,.155)
        g.parcel(0,.23,2*w,7.62)
        g.parcel(self.left+1.2,-7.91,1.52,.31,2)
        g.sign(440+k,label,sub,0,y-(2.445 if k==1 else 2.259 if k==4 else .545),3.53 if k!=4 else 3.398,4.26,.535,0,
               bg=('582933','304a52','554533','1c3644','21515a')[k-1],motif=k)
        # A screen just beyond the entry avoids a door in full view.
        for j in range(4):
            x=self.left-1.04
            s.block(87 if k in (3,5) else 91,self.fac,x,-6.69-j*.947,.87,1.031,.906,1.74)
            s.block(-92,tone(self.fac,1.32),x,-6.69-j*.947,1.789,1.09,.933,.109)
        g.shot(f'c{k}_street',-8.74,-16.175,-.068,55,5)
        far=Shape()
        far.block(mat,col,0.,.22,height*.5,w*2,7.51,height)
        far.block(92,self.fac,0.,.22,height+.171,2*w+.473,7.91,.36)
        for d in [-1,1] if self.twin else [-1]:
            far.block(mat,self.c,d*(self.w+1.2),-.75,1.44,2.39,11.4,2.88)
        g.pair(s,far)

    def finish(self):
        k=self.k
        g=self.base
        # Split collinear edges first. Adjacent rooms of unequal size can
        # share only part of a wall. Never double up a sheet or a doorway.
        edges=defaultdict(list)
        for ix,(_,bounds) in enumerate(self.rects):
            for axis in range(2):
                for p in (bounds[axis],bounds[axis+2]):
                    edges[axis,p].append((bounds[1-axis],bounds[3-axis],1<<ix))
        remains=self.openings.copy()
        area=0.
        for title,(x0,y0,x1,y1) in self.rects:area+=(x1-x0)*(y1-y0)
        assert abs(area-10*(self.right-self.left))<.01,(self.name,area)
        for (axis,p),spans in edges.items():
            pts=sorted(set(z for l,r,_ in spans for z in (l,r)))
            def at(d,h):return (p,d,h) if axis==0 else (d,p,h)
            def key(d):return at(d,0)[:2]
            def part(l,r,mask,kind=0):
                if r-l<.01:return
                self.book.record('wall',k,mask,kind,*key(l),*key(r))
                lo=0 if not kind else (2.514 if kind==2 else (2.22 if k==2 else 2.44))
                s=self.m
                s.strut(self.wall,self.c,at(l,(TOP+lo)*.5),at(r,(TOP+lo)*.5),.155,TOP-lo)
                s.strut(-87 if k in (1,4) else -81,tone(self.c,.69),at(l,TOP-.129),at(r,TOP-.129),.218,.212)
                if kind:
                    for d in (l,r):
                        s.block(87 if k in (1,4) else 81,tone(self.c,.77),*at(d,lo*.5),.174,.174,lo)
                    if kind==2:
                        def liner():
                            a=Shape()
                            a.block(self.wall,self.c,0,.745,1.252,.108,1.473,2.491)
                            for side in (-1,1):
                                a.block(-90,BRONZE,.063*side,1.284,1.069,.022,.097,.142)
                                a.block(-90,BLACK,.077*side,1.284,1.069,.012,.047,.104)
                                for n in range(5):
                                    a.block(-self.wall,tone(self.c,.893+.017*n),.062*side,.149+n*.296,1.184,.015,.278,2.19)
                            return a
                        # At both bends swing back into the larger room,
                        # leaving the full width of the concealed passage.
                        reverse=axis==1 and k in (1,4)
                        g.door(('hatch',k),*at(r-.012 if reverse else l+.012,.0),
                               .0 if axis==0 else pi*.5 if reverse else -pi*.5,liner)
                    if k==3 and kind==1:
                        a=at((l+r)*.5,0)
                        radius=(r-l)*.51
                        def arch(t):return at((r+l)*.5+radius*cos(t),lo-.43+.446*sin(t))
                        for ix in range(11):
                            self.m.strut(80,tone(self.c,1.-.077*(ix%3)),arch(pi*ix/11),arch(pi*(ix+1)/11),.283,.141,up=(1,0,0) if not axis else (0,1,0))
                else:
                    s.strut(-87 if k in (1,4) else -81,tone(self.c,.56),at(l,.125),at(r,.125),.209,.244)
                    if k==1 and r-l>1.:
                        # Padded wall panels and a brass chair rail.
                        for i in range(int((r-l)/.48)):
                            u=l+.18+i*.47
                            s.strut(-115,PLUM,at(u-.179,1.369),at(u+.194,1.369),.226,2.27)
                        s.strut(-90,BRONZE,at(l,.925),at(r,.925),.25,.028)
                    if k==4 and r-l>1.4:
                        for i in range(int((r-l)/.196)):
                            s.drum(-97,tone(self.fac,1.+.13*(i%3)),*at(l+.103+i*.194,.27),.136,2.401,9,.108)
                    if k in (2,5):
                        for i in range(int((r-l)/.549)):
                            s.globe(-self.wall,tone(self.c,.64+.18*(i%4)),at(l+.264+i*.548,.48+i%2*1.83),
                                    .182+.04*(i%3),n=7,high=2.+.42*(i%3),rows=4)
            for l,r in zip(pts,pts[1:]):
                mask=sum(flag for a,b,flag in spans if l>=a and r<=b)
                if not mask:continue
                cursor=l
                for centre,v in sorted(self.openings.items(),key=lambda e:e[0][1-axis]):
                    if centre[axis]!=p or not l<centre[1-axis]<r:continue
                    width,hidden=v
                    q=centre[1-axis]
                    assert mask.bit_count()==2 and l<=q-width*.5 and r>=q+width*.5,(k,centre,l,r,width,mask)
                    part(cursor,q-width*.5,mask)
                    part(q-width*.5,q+width*.5,mask,2 if hidden else 1)
                    cursor=q+width*.5
                    remains.pop(centre)
                part(cursor,r,mask)
        assert not remains,(self.name,remains)
        # Old conduits, brackets, valves and worn ventilation grille.
        for j in range(3):
            z=2.513+.111*j
            self.m.pole(-91 if j!=1 else -90,(DARK,BRONZE,GREY)[j],(-self.w+.132,-4.761,z),(self.w-.132,-4.761,z),.041,n=10)
        for x in np.arange(-self.w+.38,self.w-.1,1.47):
            self.m.block(-91,DARK,x,-4.731,2.659,.062,.159,.374)
            for z in (2.516,2.802):self.m.pole(-90,BRASS,(x,-4.642,z),(x,-4.626,z),.022,n=6)
        self.m.block(91,DARK,-self.w+.163,2.651,2.716,.085,1.22,.306)
        for j in range(7):self.m.block(-91,GREY,-self.w+.211,2.65,2.583+j*.044,.02,1.18,.016)
        g.put(self.m,k=13,dry=True)
        g.shot(f'c{k}_approach',-self.w-.473,3.18,0,0,-8)
        g.shot(f'c{k}_map',-self.w-.473,3.18,0,0,-8,mode='cellar')
        g.shot(f'c{k}_plan',-self.w-.473,3.18,0,0,-8,mode='known')
        g.shot(f'c{k}_night',-self.w-.473,3.18,0,0,-8,hour=23)
    def trail(self,*points):
        for x,y in points:self.book.record('step',self.k,*self.base.at(x,y,0.))
        self.check('visits',(-self.w+.89,3.18),*points)
    def shoot(self,*shots):
        for index,(x,y,yaw) in enumerate(shots):
            self.base.shot(f'c{self.k}_room{index}',x,y,0,yaw,-9)
            self.base.test(f'c{self.k}.view{index}',x,y)
    def lights(self,*points):
        for i,(x,y) in enumerate(points):
            light(self.base,x,y,TOP,'pendant' if i==0 and self.k in (1,3,5) else 'tube' if self.k in (1,2,4) else 'lamp')
    def puts(self,*items):
        for i,item in enumerate(items):
            make(self.base,*item,var=self.k*3+i%3)


def cinema(t):
    b=t.base
    t.room('前厅',-7,.8,-3.65,5)
    t.room('洗手间',-7,-5,-3.65,.8)
    t.room('放映厅',-3.65,0,3,5)
    t.room('休息室',-3.65,-5,3,0)
    t.room('旧票柜',3,0,7,5)
    t.room('幕墙后',3,-1.83,7,0)
    t.room('储物间',3,-5,7,-1.83)
    t.door(-5.12,.8)
    t.door(-3.65,3.18,1.93)
    t.door(-2.25,0)
    t.door(3,3.18)
    t.door(5.6,0,hidden=True)
    t.door(4.36,-1.83,1.68)
    t.door(3,-3.41)
    t.lights((.25,1.61),(-5.42,2.21),(-5.19,-2.45),(.5,-3.21),(5.99,1.95),(4.23,-3.13),(5.5,-.85))
    t.puts(('coat',-5.09,4.57),('wash',-6.509,-2.34,pi*.5),('locker',-4.91,-4.53,pi),
           ('bunks',-2.92,-3.532),('cot',1.881,-1.04,pi*.5),('curtain',.777,-2.317),
           ('box',-.766,-4.352),('desk',6.47,2.816,-pi*.5),('stool',5.5,3.16),
           ('archive',4.195,4.55),('crate',6.173,-3.301),('box',6.17,-3.351,0,.59),('supply',5.11,-4.564,pi))
    dining(b,.28,1.59,var=3,people=6)
    # Slack acoustic screen, old projector reels and shutter stack.
    m=t.m
    m.block(91,DARK,-.43,4.839,1.54,4.91,.125,2.55)
    for j in range(25):
        x=-2.718+j*.19;dip=.069*cos((x+.43)*.741)
        m.block(-96,tone(PAPER,.970+.028*cos(1.41*j)),x,4.746+.013*sin(.76*j),1.545-dip,.191,.043,2.234)
    m.block(91,BLACK,4.4,.562,.871,1.066,.561,1.742)
    for x in (4.11,4.671):
        m.pole(91,GREY,(x,.721,1.944),(x,.844,1.944),.306,n=24)
        for j in range(5):
            q,z=x+.177*cos(j*pi*.4),1.944+.177*sin(j*pi*.4)
            m.pole(-91,BLACK,(q,.841,z),(q,.856,z),.084,n=10)
    m.pole(-90,BRASS,(4.1,.776,1.36),(4.1,1.094,1.36),.132,n=13)
    t.trail((-4.65,3.18),(-2.31,3.18),(.6,3.18))
    t.check('sink',(-5.12,3.18),(-5.12,-3.36))
    t.check('loop',(-2.25,3.18),(-.5,3.4),(3.931,3.12),(4.47,2.11),(5.6,1.55),
            (5.6,-.926),(4.36,-.926),(4.36,-3.41),(-1.51,-3.41),(-1.51,-1.26),(-2.25,-1.26),(-2.25,3.18))
    t.shoot((-2.52,.77,31),(1.62,3.38,-128),(-1.566,-1.121,-108),(4.195,3.57,-67),(5.617,-.857,-145))

def mine(t):
    b=t.base
    t.room('烘衣间',-7.75,.31,-4,5)
    t.room('工具间',-7.75,-5,-4,.31)
    t.room('岩厅',-4,-.83,4.25,1.616)
    t.room('南铺',-4,1.616,4.25,5)
    t.room('北铺',-4,-3.27,4.25,-.83)
    t.room('岩缝',-4,-5,4.25,-3.27)
    t.room('伙房',4.25,-5,7.75,5)
    t.door(-4,.977,1.206)
    t.door(-5.26,.31,1.444)
    t.door(-1.813,1.616)
    t.door(1.344,-.83)
    t.door(4.25,.12)
    t.door(4.25,-4.115,hidden=True)
    t.door(-4,-4.115,1.343)
    t.lights((.04,.421),(-5.921,2.87),(-5.642,-2.223),(-1.571,2.701),(.803,-2.056),(6.41,2.22),(5.33,-2.67),(-2.11,-4.11))
    t.puts(('locker',-6.21,4.472),('locker',-4.922,4.472),('repair',-7.18,-1.54,pi*.5),
           ('supply',-4.377,-1.31,-pi*.5),('bunks',-3.12,3.46),
           ('bunks',2.842,3.34),('bunks',-2.511,-2.497,pi*.5),('cot',2.969,-2.429,pi*.5),
           ('kitchen',7.261,-2.113,-pi*.5),('wash',7.31,-.622,-pi*.5),('box',.441,4.266),
           ('meal',6.047,2.509,pi*.5),('bench',5.237,2.482,pi*.5),('bench',6.92,2.442,pi*.5))
    m=t.m
    for x in (-3.36,-.33,2.676):
        m.block(87,NUT,x,.399,2.62,.257,2.522,.322)
        for y,sign in ((-.635,1),(1.446,-1)):
            m.block(87,CEDAR,x,y,1.226,.211,.206,2.45)
            m.strut(91,GREY,(x,y,1.98),(x,y+.51*sign,2.51),.134)
            for z in (.545,2.119):m.block(-91,DARK,x,y,z,.244,.232,.085)
    for x in np.linspace(-6.894,-4.921,5):
        m.block(92,GREY,x,4.487,2.32,.286,.324,.398)
        m.pole(-91,BRASS,(x,4.39,2.487),(x,4.272,2.13),.024,n=8)
    for j in range(18):
        x=-3.572+j*.415
        m.globe(-100,tone(t.c,.72+.09*(j%4)),(x,-4.16,2.715),.467,n=7,rows=5,high=1.19 if j%3 else 1.37)
    t.trail((-5.29,3.18),(-5.29,.973),(-3.856,.973),(-2.89,.424),(1.344,.424),(5.361,.13))
    t.check('north',(1.344,.424),(1.344,-2.29))
    t.check('south',(-1.813,.42),(-1.813,3.927))
    t.check('cut',(5.46,.192),(5.274,-4.115),(-5.431,-4.115),(-5.26,2.56))
    t.shoot((-5.319,3.473,-63),(-3.647,.784,-5),(1.344,-2.11,-167),(5.715,.213,76),(3.154,-4.174,178))

def salt(t):
    t.room('拱顶饭厅',-6,1.01,6,5)
    for l,r,name in [(-6,-2,'修补间'),(-2,2,'卧铺'),(2,6,'杂物格')]:
        t.room(name,l,-3.,r,1.01)
        t.door((l+r)*.5,1.01,1.984)
    t.room('横廊',-6,-5,6,-3.)
    t.door(-4,-3.,hidden=True)
    t.door(4,-3.,1.81)
    t.lights((.21,3.391),(-4.11,-.97),(.569,-.79),(3.577,-.344),(4.382,2.551),(-4.46,3.454),(-2.315,-4.1),(3.435,-4.1))
    t.puts(('repair',-5.411,-1.71,pi/2),('stool',-5.19,.106),('supply',-2.452,-1.585,-pi/2),
           ('bunks',-1.213,-.987),('cot',1.212,-1.261),('crate',5.253,-2.031),('crate',2.694,-1.237),('crate',5.274,-1.131),
           ('box',5.23,-2.051,.4,.621),('basket',5.118,-.231),('wash',-4.34,4.52),('kitchen',4.43,4.492))
    dining(t.base,.051,3.44,var=4,people=6)
    m=t.m
    for x in (-2.952,2.883):
        for y in (1.213,4.8):
            m.block(80,t.c,x,y,.877,.321,.347,1.754)
            m.block(81,GREY,x,y,1.771,.456,.462,.154)
        for j in range(13):
            def p(i):return (x,3.018+1.811*cos(i*pi/13),1.799+.976*sin(i*pi/13))
            m.strut(80,tone(t.c,1.-.089*(j%3)),p(j),p(j+1),.254,.301,up=(1,0,0))
    t.trail((-4.069,3.12),(-3.838,2.112),(-1.666,2.112),(.0,1.827))
    t.check('arch',(-4.132,3.096),(-3.811,1.815),(-3.927,.392),(-4,-1.022),(-4,-4.017),(4,-4.017),(4,2.119),(1.748,2.106),(-.03,1.818),(0,-2.229))
    t.shoot((-4.635,2.561,11),(3.997,2.261,148),(.0,.678,-112),(-2.814,-4.035,3))


def theatre(t):
    t.room('候场室',-8.5,-1.65,-4.31,5)
    t.room('化妆间',-8.5,-5,-4.31,-1.65)
    t.room('后台',-4.31,-5,4.62,-3.124)
    t.room('下沉厅',-4.31,-3.124,4.62,5)
    t.room('经理室',4.62,-5,8.5,1.11)
    t.room('账房',4.62,1.11,8.5,5)
    t.door(-4.31,3.18,2.26)
    t.door(-6,-1.65)
    t.door(-4.31,-4.026,1.54)
    t.door(2.974,-3.124,hidden=True)
    # Access to the raised manager room is through the accounts office.
    t.door(6.98,1.11)
    t.door(4.62,3.18)
    t.lights((.442,.022),(-6.41,2.213),(-6.411,-3.43),(-.673,-4.03),(6.52,2.884),(6.93,-2.417),(-2.531,2.667),(3.384,2.418))
    b=t.base;m=t.m
    # Low risers on a common sloped contact bed, continuous with both floors.
    m.face(87,CEDAR,[(4.71,-.231,.396),(8.412,-.231,.396),(8.412,1.121,.0),(4.71,1.121,.0)])
    for j in range(3):
        m.block(-87,ASH,6.558,.894-.45*j,.066*(j+1),3.696,.453,.132*(j+1))
        m.block(-90,BRONZE,6.558,1.083-.45*j,.132*(j+1)+.004,3.684,.046,.009)
    m.block(87,CEDAR,6.56,-2.578,.198,3.765,4.71,.396)
    t.puts(('sofa',-7.791,.924,pi/2),('coat',-5.591,4.456),('club',-5.185,-.27,-pi/2),
           ('drawing',-7.912,-3.364,pi/2),('stool',-6.873,-3.374),('case',-4.973,-2.095),
           ('archive',6.73,4.453),('desk',6.6,-4.28,pi,.396),('dine',6.69,-3.42,0,.396),
           ('shelf',8.107,-2.812,-pi/2,.396),('planter',5.219,-4.28,0,.396))
    for x in (-2.879,-1.821,1.542,2.673):
        for y in (1.711,.582):
            make(b,'club',x,y,var=6)
    m.block(87,srgb('633a30'),-.882,-2.067,.066,5.324,1.664,.132)
    for j in range(26):
        m.drum(-97,tone(PLUM,.79+.16*(j%3)),-3.934+.206*j,-2.834,.13,.141,2.674,n=9)
    for side in (-1,1):
        m.pole(-91,BRONZE,(-1.312,-2.549,2.782),(side*1.941-1.312,-2.549,2.782),.047,n=9)
        for j in range(5):
            x=-1.312+side*(j+.52)*.37
            m.drum(-91,BLACK,x,-2.56,2.528,.094,.23,8,.075)
            m.drum(-123,BRASS,x,-2.554,2.516,.09,.021)
    t.trail((-6.154,3.18),(-3.059,3.18),(-.091,3.18),(-.091,1.107))
    t.check('back',(-6,3.18),(-6,-4.026),(2.974,-4.026),(2.974,-1.038),(3.986,-1.011),(3.986,3.18),
        (6.98,3.18),(6.98,1.212))
    b.checkpath('cell4.office',[(6.98,1.27,.0),(6.98,-.24,.396),(6.98,-2.18,.396)])
    t.shoot((-3.688,3.643,-46),(.036,1.724,-101),(3.436,-1.061,122),(-2.655,-4.06,-3))
    b.shot('c4_box',5.489,-1.417,.396,-58,-11)

def tidal(t):
    t.room('前库',-6.5,1.08,-2.881,5)
    t.room('船材间',-6.5,-5,-2.881,1.08)
    t.room('弯洞',-2.881,-5,.627,-2.442)
    t.room('暗礁后',.627,-5,3.511,-2.442)
    t.room('潮台',-2.881,-2.442,3.511,5)
    t.room('干燥壁龛',3.511,-5,6.5,1)
    t.room('高门',3.511,1,6.5,5)
    t.door(-2.881,3.053,1.811)
    t.door(-4.917,1.08)
    t.door(-2.881,-3.32)
    t.door(.627,-3.794,hidden=True)
    t.door(3.511,-3.618,1.52)
    t.door(4.566,1,1.718)
    t.door(3.511,3.34,1.927)
    t.lights((-.241,.422),(-4.449,2.523),(-4.841,-2.842),(-1.242,-3.79),(2.332,-3.53),(4.97,-1.571),(5.432,2.348))
    t.puts(('basket',-5.722,4.356),('crate',-4.399,4.232),('box',-4.371,4.261,.0,.589),
           ('supply',-6.067,-2.475,pi*.5),('crate',-3.729,-.543),('basket',-5.829,.326),
           ('kitchen',-1.664,-2.001,pi),('wash',1.212,-1.988,pi),('bunks',5.694,-.684),
           ('box',5.913,4.364),('basket',5.316,4.212))
    m=t.m
    for i in range(16):
        m.block(86,tone(ASH,1.-.06*(i%3)),-1.96+i*.273,.441,.064,.257,3.181,.128)
    dining(t.base.shift(z=.128),.113,.521,.127,seat='stool',var=5,people=6)
    for x in (-2.411,2.648):
        for y in (-1.678,1.966):
            m.drum(87,NUT,x,y,0,.133,2.92,n=9,top=.112)
            for j in range(6):m.drum(-96,ASH,x,y,.222+.033*j,.151,.029,n=11)
        m.block(87,NUT,x,.019,2.704,.309,4.767,.302)
    t.trail((-4.973,3.17),(-2.744,3.18),(.743,3.182),(3.492,3.212),(5.236,3.231))
    t.check('stone',(-4.917,3.183),(-4.917,-3.32),(-1.87,-3.32),(.627,-3.794),(4.576,-3.623),(4.491,3.19),(6.17,3.18))
    t.shoot((-2.12,3.799,-47),(.373,3.81,-100),(-4.892,-.018,-97),(4.61,-3.85,77))

def main(plans):
    for i,builder in enumerate((cinema,mine,salt,theatre,tidal),1):
        t=House(plans,i);builder(t);t.finish()
    plans.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Cellars'))

