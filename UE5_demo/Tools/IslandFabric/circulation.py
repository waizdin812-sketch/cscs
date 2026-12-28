"""Link occupied bays to the stair lobby, using the measured support of the slab.

The fire stair and its cross aisles remain open. A room front is allowed only
where both sides of a new doorway have standing and turning room. Use the same
floor frame as the building, including the original mirrored street corners.
"""
from fittings import *
from ergonomics import Graphite
from displays import sticker
from functools import partial

labels={'cad':0,'project':0,'session':1,'scale_model':1,'printer':2,'files':2,'conference':3,'training':3,
        'server':4,'library':5,'bookcase':5,'screened':6,'reception':6,'kitchen':7,'cafe':7,
        'gallery':8,'desk':9,'engineering':9,'pods':9,'pair':9,'bench':10}
residential={'high_flat','hotel'}
office={'studio','office','conference'}
quiet={'lounge','books','exhibit'}

def legend(g,k,x,y,z,w):
    u,v,a,b=sticker(k)
    h=w*(b-6)/(a-6)
    uv=[((u+i)/2048,(v+j)/2048) for i,j in [(3,b-3),(a-3,b-3),(a-3,3),(3,3)]]
    g.face(44,white,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],
           uv,(0,-1,0))

def room_plaque(k):
    r=Room()
    r.close.box(20,Ink,(0,-.104,1.542),(.618,.037,.168))
    legend(r.close,k,0,-.124,1.542,.586)
    return r

def door(style):
    r=Room()
    g,d=r.fixed,r.close
    paint=Oak if style in ('private','reading') else iron
    m=4 if style in ('private','reading') else 20
    h=2.42
    # An open pocket door or a pair of sliding leaves parked behind the side lights.
    for s in [-1,1]:
        g.box(m,paint,(s*.873,0,h*.5),(.076,.182,h),omit=(3,-3))
        d.box(20,zinc,(s*.827,0,1.17),(.013,.1,2.34))
        if style=='private':continue
        g.box(20,iron,(s*.962,.109,1.182),(.057,.044,2.329))
        for z in (.089,2.341):
            g.box(20,iron,(s*1.345,.109,z),(.718,.044,.057))
        g.face(18,Glass,[(s*x,.108,z) for x,z in [(.985,.117),(1.697,.117),(1.697,2.31),(.985,2.31)]],normal=(0,-1,0))
        d.box(20,Steel,(s*1.04,.181,1.146),(.026,.03,.437))
        for z in (.973,1.325):d.box(20,Steel,(s*1.04,.146,z),(.029,.069,.029))
    g.box(m,paint,(0,0,h-.041),(1.78,.184,.082))
    g.box(3,Bone,(0,0,3.334),(1.794,.135,.62))
    d.box(20,zinc,(0,0,.005),(1.67,.224,.012),omit=(-3,))
    if style=='private':
        # A timber door in a pocket on the room side, recessed hand pull and track.
        g.box(6,Oak,(1.736,.12,1.169),(1.623,.082,2.317))
        d.box(20,Graphite,(1.08,.168,1.107),(.092,.018,.247))
        d.box(9,Steel,(1.097,.18,1.107),(.021,.014,.218))
        d.box(4,cedar,(.845,.131,2.371),(3.499,.101,.064))
        g.box(3,Bone,(0,0,2.722),(1.794,.135,.605))
    else:
        g.box(20,iron,(0,.102,2.42),(3.422,.106,.092))
        g.face(18,Glass,[(-.861,0,h),(.861,0,h),(.861,0,3.016),(-.861,0,3.016)],normal=(0,-1,0))
        g.box(20,iron,(0,0,3.01),(1.80,.153,.079))
        d.box(26,Ink,(0,-.114,2.453),(.223,.079,.055))
    return r

def partition(length,style):
    r=Room()
    g,d=r.fixed,r.close
    h=3.644
    if style=='private':
        g.box(3,Bone,(0,0,h/2),(length,.142,h),omit=(-3,3))
        for s in (-1,1):
            d.box(4,cedar,(0,.084*s,.083),(length,.027,.151),omit=(-3,))
        return r
    solid=style=='reading'
    base=.953 if solid else .132
    if solid:
        g.box(6,Ash,(0,0,.473),(length,.099,.946),omit=(3,-3))
        g.box(4,Oak,(0,0,.952),(length,.168,.061))
    else:g.box(20,iron,(0,0,.066),(length,.086,.132))
    g.box(3,Bone,(0,0,3.329),(length,.123,.63),omit=(3,-3))
    g.box(20,iron,(0,0,3.012),(length,.152,.082))
    pitch=length/max(1,round(length/1.172))
    for j in range(round(length/pitch)+1):
        x=-length/2+j*pitch
        g.box(20,iron,(x,0,(base+3.009)/2),(.052,.091,3.009-base))
    g.face(18,Glass,[(x,0,z) for x,z in ((-length/2,base),(length/2,base),(length/2,3),(-length/2,3))],normal=(0,-1,0))
    for s in [-1,1]:
        d.box(23,Paper,(0,.009*s,1.183),(length,.012,.049))
        d.box(23,Teal,(0,.009*s,1.226),(length,.012,.017))
    return r

# Layout of an aisle in metres. Back-to-back rooms use a different kind of
# enclosure than public counters, and column piers are allowed to split a run.
class Fronts:
    def __init__(self,grid,occupied):
        self.grid=grid
        self.fixed=grid.fixed.copy()
        for x,y,dx,dy in occupied:self.write(x,y,dx+.158,dy+.158)
        self.cost=None
    def write(self,x,y,w,d):
        a,b,c,e=self.grid.rect(x,y,w,d)
        self.fixed[b:e,a:c]=1
        self.cost=None
    def line(self,start,end,fixed,axis,h,clear):
        # Vectorised strip queries for the wall and for the circulation either
        # side of its opening. Never let a new wall close the ends of a stair.
        import cv2
        if self.cost is None:self.cost=cv2.integral(self.fixed)
        stride=self.grid.cell
        pos=np.arange(start,end+.001,.16)
        along=pos*axis
        a,b=(along,fixed+pos*0) if h else (fixed+pos*0,along)
        dx,dy=(.086,clear) if h else (clear,.086)
        x=np.rint(a/stride+self.grid.w).astype(int)
        y=np.rint(b/stride+self.grid.h).astype(int)
        w,d=int(np.ceil(dx/stride)),int(np.ceil(dy/stride))
        mask=(x>w)&(x+w<self.grid.w*2)&(y>d)&(y+d<self.grid.h*2)
        x,y=x[mask],y[mask]
        q=self.cost
        result=mask.copy()
        result[mask]=(q[y+d+1,x+w+1]+q[y-d,x-w]-q[y-d,x+w+1]-q[y+d+1,x-w])==0
        return pos,result
    def find(self,limit,sign,at,h,style,prefer):
        # Require jamb returns at both sides. The private sliding leaf parks at
        # the long return. Open public doors are on a bilateral overhead track.
        start=2.128 if h else 5.776
        pos,safe=self.line(start,limit-.114,at,sign,h,.205)
        if safe.sum()<26:return
        _,doorway=self.line(start,limit-.114,at,sign,h,1.097)
        free=np.flatnonzero(safe)
        best=None
        for run in np.split(free,np.flatnonzero(np.diff(free)>1)+1):
            a,b=pos[run[0]],pos[run[-1]]
            if b-a<4.36:continue
            for i in run[11:-10]:
                if not doorway[i-5:i+6].all():continue
                c=pos[i]
                l=int((c-a-.9)/.32)
                r=int((b-c-.9)/.32)
                if min(l,r)<3 or style=='private' and max(l,r)<6:continue
                score=(l+r)*.32-.3*abs(c-prefer)
                if best is None or score>best[0]:best=(score,c,l,r)
        return best

def divide(p,f,grid,occupied,modules,tenant,install,attach):
    if f.block not in ('tower','hall','civic') or f.w<8.55 or f.d<8.29:return
    use=f.programme
    if not f.office and use not in residential|office|quiet|{'retail','spa'}:return
    import departments
    complete=departments.enclose(p,f,grid,occupied,modules,tenant,install,attach)
    bulk=Fronts(grid,occupied)
    corners=list(modules)
    def install_part(key,build,tag,x,y,theta,flip=1):
        shape=('circulation',key)
        install(p,shape,build)
        attach(p,shape,tag,f.affine(x,y,theta,flip))
    for s in [-1,1]:
        for back in [-1,1]:
            if (s,back) in complete or (s,back) in f.open_corner:continue
            room=next((tag for tag,x,y,a in corners if x*s>2 and y*back>4.92),None)
            if room is None:continue
            if use in ('retail','spa') and back<0:continue
            if use in quiet and room not in ('library','bookcase','files','gallery','parlour'):continue
            if room in ('crates','sofa','bench','boxroom'):continue
            style=('private' if use in residential or use=='spa' else
                   'reading' if use in quiet or room in ('files','server','printer') else 'glazed')
            # At corner columns the long axis of the occupied bay decides
            # which arm of the circulation loop gets a new frontage.
            both=style=='private' or room in ('session','training','server','engineering','project','cad')
            sidefirst=f.d>f.w*1.14 or tenant in ('division','director','records','print','combined')
            made=0
            for horiz in (not sidefirst,sidefirst):
                if made and not both:break
                length=f.w if horiz else f.d
                sign=s if horiz else back
                # The two cross-aisles are offset due to the return stair.
                offsets=((4.963,5.226,5.636) if back<0 else (5.546,5.863,6.165)) if horiz else (2.058,2.416,2.853)
                solutions=[]
                for shift in offsets:
                    at=shift*(back if horiz else s)
                    target=length*(.412 if horiz else .593)
                    solution=bulk.find(length,sign,at,horiz,style,target)
                    if solution:
                        merit,c,l,r=solution
                        solutions.append((merit-.65*(shift-offsets[0]),c,l,r,at))
                if not solutions:continue
                merit,c,l,r,at=max(solutions)
                angle=(0 if back>0 else pi) if horiz else -s*pi/2
                hand=sign*(back if horiz else -s)
                point=lambda u:(u*sign,at) if horiz else (at,u*sign)
                m,n=point(c)
                tag={'glazed':'office_front','reading':'reading_front','private':'suite_front'}[style]
                partsign=(1 if r>=l else -1)*hand
                install_part((style,'door'),partial(door,style),tag,m,n,angle,partsign)
                f.walls.append(('front',s,back,room,round(m,3),round(n,3),'cross' if horiz else 'spine'))
                modules.append((tag,round(m,3),round(n,3),round(angle,5)))
                for direction,steps in [(-1,l),(1,r)]:
                    u=c+direction*(.9+.16*steps)
                    install_part((style,steps),partial(partition,steps*.32,style),'partition_panel',*point(u),angle)
                k=labels.get(room)
                if k is not None and style!='private' and not made:
                    # Face the approach. A mirrored entrance cannot mirror lettering.
                    u=c+1.313*(1 if r>l else -1)
                    install_part(('sign',k),partial(room_plaque,k),'room_sign',*point(u),angle)
                dx=(l+r)*.16+.92
                a,b=point(c+(r-l)*.16)
                bulk.write(a,b,dx if horiz else .196,.196 if horiz else dx)
                made+=1
