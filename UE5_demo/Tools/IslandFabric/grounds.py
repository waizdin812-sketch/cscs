"""Contour-following yard returns and settlement-specific land cover."""
from mesh import *
from sites import cv2,height
from PIL import Image
from village import iron,zinc,cedar,white,stone,bench
from kitchen_garden import plant

class Parcels:
    def __init__(self,pack,route,roof,clear):
        self.pack=pack
        self.cover=np.zeros((*route.shape,3),'u1')
        self.route,self.roof,self.clear=route,roof,clear
        self.plan=pack.data/'Lanwan/Chart.png'
        self.chart=np.array(Image.open(self.plan).convert('RGB'))
        self.path=np.zeros_like(route)

    def add(self,index,pose,style,hand,door,w,d,point,polygon):
        farm=style=='farm';house=style=='home';hall=style=='market'
        public=not farm and not house
        def mask(pts):return np.floor(1024+np.asarray(pts)).astype('i4')
        def level(u,v):return height(self.pack.h,point(u,v)[None])[0]-pose[7]
        def mark(pts,color):cv2.fillConvexPoly(self.cover,mask(pts),color,lineType=cv2.LINE_AA,shift=0)
        def can_build(pts):
            q=mask(pts)
            a=q.min(0)-4;b=q.max(0)+5
            crop=self.route[a[1]:b[1],a[0]:b[0]]
            test=np.zeros_like(crop)
            cv2.fillConvexPoly(test,q-a,1)
            if not np.all(crop[test>0]==4):return False
            # Test the raster against this *specific* return, including the diagonal
            # corner cells. Omit the return where there is no room for a service walk.
            prior=self.path[a[1]:b[1],a[0]:b[0]]
            open_grid=np.uint8((crop!=0)&(prior==0))
            count=cv2.connectedComponents(open_grid,connectivity=4)[0]
            open_grid[test>0]=0
            return cv2.connectedComponents(open_grid,connectivity=4)[0]==count
        def block(pts):
            q=mask(pts)
            cv2.fillConvexPoly(self.path,q,1)
            cv2.fillConvexPoly(self.clear,q,1)
        # The map pictograms keep the previous coastline and road classification intact.
        rect=mask(polygon(-w,w,-4.,4.))
        cv2.fillConvexPoly(self.chart,rect,(196,200,188) if public else (145,158,147))
        cv2.polylines(self.chart,[rect],True,(103,115,112),1)
        mark(polygon(-w-.57,w+.57,-5.27,4.61),(171,0,0))
        if public:
            # A shared hardstand from the pillars to the pavement, stone in front and
            # compacted delivery access beside the building.
            mark(polygon(-w-.55,w+.55,-d+.3,-4.13),(41,252,0))
            mark(polygon(w+.16,w+1.91,-d+2.,3.94),(160,36,0))
        else:
            a=1.78 if farm else 1.31
            mark([point(door-a-.52,-d+1.),point(door+a+.52,-d+1.),point(door+a,-4.6),point(door-a,-4.6)],(211,0,0))
        g=Mesh();trim=Mesh()
        if not public:
            # Keep the walk and the sightline to the door open. Cap the gates on both
            # sides, and stop at the plot return when a service shed occupies the flank.
            for s in (-1,1):
                edge=w+1.04;gate=1.963 if farm else door*s+1.514
                front=-7.172
                u0,u1=sorted([s*gate,s*edge])
                rect=polygon(u0-.09,u1+.09,front-.146,front+.146)
                if not can_build(rect):continue
                run=np.linspace(u0,u1,max(3,int(np.ceil((u1-u0)/1.65))+1))
                z=[level(u,front) for u in run]
                if np.max(abs(np.diff(z)))>.52:continue
                block(rect)
                for j,u in enumerate(run):
                    end=j==0 or j==len(run)-1
                    if end:
                        g.box(0,stone,(u,front,z[j]+.389),(.244,.263,1.096))
                        trim.box(0,white,(u,front,z[j]+.96),(.319,.339,.083))
                    else:g.box(4,cedar,(u,front,z[j]+.378),(.111,.114,.95))
                    if not j:continue
                    v=run[j-1]
                    for top in (.352,.755):
                        g.beam(4,cedar,(v,front+.041,z[j-1]+top),(u,front+.041,z[j]+top),.078,.124)
                    if farm and j==1:
                        trim.beam(4,cedar,(v,front-.063,z[j-1]+.35),(u,front-.063,z[j]+.761),.054,.086)
            # Small plots behind houses stay within the reserved footprint and avoid steep drops.
            bed=polygon(-3.67,3.67,4.71,7.43)
            levels=height(self.pack.h,bed)-pose[7]
            if can_build(bed) and np.ptp(levels)<.46:
                mark(bed,(0,0,242))
                cv2.fillConvexPoly(self.clear,mask(bed),1)
                # Open furrows separated by timber edging. In the farms one bay has a small cold frame.
                # The south-facing side takes the taller crop. Keep one
                # return free for planting and space below a closed cold frame.
                sunny=0 if pose[8]>.15 else 3
                for ix,u in enumerate((-3.34,-1.71,-.08,1.55,3.18)):
                    a,b=level(u,4.91),level(u,7.16)
                    g.beam(4,cedar,(u,4.91,a+.02),(u,7.16,b+.02),.066,.226,(1,0,0))
                    if ix==4:continue
                    for y in (4.94,7.13):
                        g.beam(4,cedar,(u,y,level(u,y)+.02),(u+1.63,y,level(u+1.63,y)+.02),.074,.226)
                    for k in range(3):
                        x=u+.315+.5*k
                        z1,z2=level(x,4.99),level(x,7.09)
                        trim.rail(36,(.631,.48,.309),[(x,4.99,z1),(x,7.09,z2)],
                                  [(.241,-.03),(.085,.094),(.0,.111),(-.085,.094),(-.241,-.03)])
                        if not (farm and ix==0) and (ix in (1,sunny) or farm and ix==2):
                            plant(self.pack,pose,(z2-z1)/2.1,x,(z1+z2)*.5,'shallot' if ix==sunny else 'greens')
                    if farm and ix==0:
                        for x in [u,u+.815,u+1.63]:
                            trim.beam(20,iron,(x,4.9,a+.18),(x,7.13,b+.368),.05,.05,(1,0,0))
                        for y,z in [(4.9,a+.18),(7.13,b+.368)]:
                            trim.box(4,cedar,(u+.815,y,z-.11),(1.63,.08,.244))
                        trim.face(18,(.49,.62,.65),[(u,4.91,a+.183),(u+1.63,4.91,a+.183),(u+1.63,7.12,b+.371),(u,7.12,b+.371)])
        elif hall:
            # Seating and service bollards stand outside the central loading path.
            for s in (-1,1):
                x=s*(w-.496);y=-d+2.325
                rect=polygon(x-.19,x+.19,y-.19,y+.19)
                if not can_build(rect):continue
                z=level(x,y)
                g.box(0,stone,(x,y,z+.035),(.336,.325,.31))
                g.box(20,iron,(x,y,z+.511),(.133,.131,.651))
                trim.box(9,zinc,(x,y,z+.757),(.151,.146,.08))
                block(rect)
            if d>11.:bench(g,-3.6,-7.078,level(-3.6,-7.078),2.187)
        for tag,o,kind in [('yard',g,10),('yard_detail',trim,14)]:
            if o.parts:
                self.pack.register((tag,index),o)
                self.pack.put((tag,index),tag,pose,kind,solid=(kind==10))

    def finish(self):
        self.route[self.path>0]=0
        print('parcel structures cells',self.path.sum())
        base=np.asarray(Image.open(self.plan).convert('RGB'))
        r,g,b=base.transpose(2,0,1)
        keep=((r==22)&(g==44)&(b==52))|((r>140)&(g>130)&(r>g)&(b<172))
        self.chart[keep]=base[keep]
        Image.fromarray(self.chart).save(self.pack.out/'Chart.png')
        Image.fromarray(cv2.GaussianBlur(self.cover,(5,5),.57)).save(self.pack.out/'LW_Courts.png')
