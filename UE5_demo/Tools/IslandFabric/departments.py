"""Architectural returns for the perimeter departments on large floorplates.

A room occupies a supported corner between the two *existing* cross-aisles
and the facade. Its two internal walls meet at a common post. The lobby,
crossings and fire stairs remain in their original positions. A cabinet,
pod or suspended light is never a substitute for the enclosing wall.
"""
from functools import partial
from fittings import *
from ergonomics import Powder,Graphite,Alloy
import circulation as front

uses={'office','studio','conference','high_flat','hotel','lounge','books','spa','exhibit','foyer'}
anchor=2.035
def applicable(f):
    return (f.block in ('tower','civic','hall') and f.programme in uses and f.w>=8.55 and f.d>=8.29
            and (f.office or (f.programme!='foyer' and f.w>=9.6 and f.d>=10.)))

def corner(f,side,back):
    if (side,back) in f.layout:return f.layout[side,back]
    # Step the wet core wall out, directly behind the stair landing.
    # The two crossings are offset by the existing switchback return.
    private=f.programme in ('hotel','high_flat','spa')
    shaft=anchor+(.387 if private else 0)
    if f.programme=='conference' and side>0 and f.w>=12.:shaft+=.42
    if f.programme=='office' and f.w>=12. and back>0 and side<0:shaft+=.34
    depth=(5.028 if back<0 else 5.531)
    if f.programme=='lounge' and back>0 and f.d>12.5:depth+=.29
    return shaft,depth

def reserve(f,grid):
    f.sides={}
    if not applicable(f):return
    for kind,s in f.links:
        if kind=='side':
            grid.reserve(s*(f.w-1.36),.414,1.37,4.465)
        else:
            grid.reserve(0,s*(f.d-1.612),1.957,1.641)
    for s in (-1,1):
        for b in (-1,1):
            if (s,b) in f.open_corner:continue
            x,y=corner(f,s,b)
            # Include the thickness of the stud, track and power skirting.
            # If the service wall is placed first, a full-width equipment
            # bay cannot take away the only return at a corner.
            edge=.334 if f.office and f.programme in ('office','studio','conference') else .161
            grid.reserve(s*x,b*(y+f.d)/2,edge,(f.d-y)*.5)
            grid.reserve(s*(x+f.w)/2,b*y,(f.w-x)*.5,max(.165,edge))
            if f.office and f.d<10.25:
                grid.reserve(s*(x+2.234),b*y,1.054,1.315)
            if f.office and f.block=='hall' and f.level>1:
                grid.reserve(s*6.681,0,.997,f.d)
                grid.reserve(s*x,b*(y+8.112),1.277,1.027)
                grid.reserve(s*(x+f.w)/2,b*16.61,(f.w-x)*.5,.177)
    if f.office and f.block=='hall' and f.level>1:
        # Keep both lateral galleries open. The diagonal braces occupy the
        # inside edge, so the quiet print / reference rooms sit outboard.
        for s in (-1,1):
            x,y,z=9.332,-3.496 if s<0 else -4.294,4.681
            f.sides[s]=(x,y,z)
            grid.reserve(x*s,(y+z)/2,.124,(z-y)/2)
            for v in (y,z):grid.reserve(s*(x+f.w)/2,v,(f.w-x)/2,.136)
    if f.office and f.w>10.74 and f.programme!='foyer' and f.block!='hall':
        # A stack of utility rooms on the lift side. The wider plates can
        # also take an enclosed staff kitchenette opposite the print room.
        import organisations
        group=organisations.group[f.trade]
        hands=(-1,) if group in ('clients','public') else (1,)
        if f.d<10.25:hands=(-1,1)
        if f.w>13.6 and f.programme in ('office','conference'):hands=(-1,1)
        for s in hands:
            if ('side',s) in f.links:continue
            x=max(4.312,f.w-(6.576 if group in ('operations','production') else 5.871))
            if f.d<10.25:x=4.913
            y,z=(-2.673,3.818) if s==1 else (-2.526,3.652)
            grid.reserve(x*s,(y+z)/2,.178,(z-y)/2)
            for v in (y,z):grid.reserve(s*(x+f.w)/2,v,(f.w-x)/2,.163)
            if f.d<10.25:grid.reserve(s*x,.542,1.313,1.056)
            f.sides[s]=(x,y,z)
    grid.update()

def wall(style):
    """One metre of a continuous non-loadbearing wall between fixing posts.
    Runs are scaled on the long axis; stud depth and lining stay invariant.
    """
    r=Room()
    a,d=r.fixed,r.close
    acoustic=style in ('opaque','lined','blind')
    high=3.622
    top=high if style=='opaque' else 2.274 if acoustic else 1.117
    a.box(3,Paper if style=='opaque' else Bone,(0.,0.,top*.5),(1.,.158,top),omit=(1,-1,3,-3))
    if top<high:
        a.box(3,Bone,(0.,0.,(high+3.026)*.5),(1.,.158,high-3.026),omit=(1,-1,3,-3))
        a.face(18,Glass,[(-.5,.0,top),(.5,.0,top),(.5,.0,3.026),(-.5,.0,3.026)],normal=(0,-1,0))
        for z in (top,3.026):
            a.box(20,Graphite,(0,0,z),(1.,.177,.063),omit=(1,-1))
        if style=='vision':
            for s in (-1,1):
                d.box(23,Paper,(0.,s*.008,1.402),(1.,.013,.065),omit=(1,-1))
                d.box(23,Teal,(0.,s*.008,1.471),(1.,.012,.026),omit=(1,-1))
        elif style=='blind':
            # The archive shades only the upper light on the room side.
            d.box(20,Powder,(0,.101,3.038),(1.,.089,.083),omit=(1,-1))
            for j in range(6):
                d.box(20,Alloy,(0,.096,2.412+j*.098),(1.,.075,.014),
                      [(1,0,0),(0,.812,-.584),(0,.584,.812)],omit=(1,-1))
    for s in (-1,1):
        d.box(20,Graphite,(0.,s*.089,.073),(1.,.028,.129),omit=(1,-1,-3))
        d.box(20,Powder,(0.,s*.091,3.604),(1.,.022,.036),omit=(1,-1,3))
    if style in ('vision','lined'):
        # Impact rail at cart height on the circulation side. Wiring
        # trunking with a removable lid runs on the department side.
        d.box(6,Ash,(0.,-.093,.865),(1.,.037,.123),omit=(1,-1,2))
        d.box(20,Powder,(0.,.104,.388),(1.,.062,.128),omit=(1,-1,-2))
    return r

def post(is_junction,sill=1.117):
    r=Room()
    if is_junction:
        r.fixed.box(20,Graphite,(0,0,1.814),(.188,.188,3.628),omit=(3,-3))
        r.close.box(20,Alloy,(0,0,.119),(.197,.197,.221),omit=(-3,))
    else:
        r.fixed.box(20,Graphite,(0,0,(3.026+sill)/2),(.044,.172,3.026-sill),omit=(3,-3))
    return r

def controls():
    r=Room()
    b=r.close
    # Light switch inside the door, steel escutcheon for the access reader
    # on the aisle side and a pair of sockets in the service race.
    b.box(26,Paper,(0,.09,1.203),(.157,.027,.093))
    for i in [-1,1]:b.box(26,Bone,(i*.033,.109,1.205),(.059,.013,.066))
    b.box(9,Alloy,(0,-.104,1.196),(.097,.031,.178))
    b.box(26,Graphite,(0,-.13,1.201),(.092,.024,.164))
    b.box(22,Teal,(0,-.145,1.263),(.052,.008,.009))
    b.box(26,Paper,(0.,.142,.389),(.194,.029,.103))
    for x in (-.062,-.021,.021,.062):b.box(26,Ink,(x,.159,.398),(.005,.006,.022))
    return r

class Edge:
    """An axis on the plate, outward along the room; +local Y points inside."""
    def __init__(self,f,bulk,side,back,horizontal):
        self.f,self.horizontal=f,horizontal
        x,y=corner(f,side,back)
        self.start,self.end,self.fixed,self.sign=(x,f.w,y*back,side) if horizontal else (y,f.d,x*side,back)
        self.yaw=(0 if back>0 else pi) if horizontal else -side*pi/2
        self.hand=self.sign*(back if horizontal else -side)
        self.opens=[]
        # Snap to the last supported cell against the curtain wall. Interior
        # obstacles are handled as breaks, not built through. A short break at
        # a solid pier is already closed by the actual pier.
        pos,free=bulk.line(self.start+.189,self.end-.028,self.fixed,self.sign,horizontal,.115)
        available=np.flatnonzero(free)
        if not len(available):self.runs=[];return
        runs=np.split(available,np.flatnonzero(np.diff(available)>1)+1)
        self.runs=[]
        _,clear=bulk.line(self.start+.189,self.end-.028,self.fixed,self.sign,horizontal,1.087 if f.office else 1.167)
        for run in runs:
            p0,p1=run[0],run[-1]
            low=self.start+.066 if p0<=1 else pos[p0]-.084
            high=min(pos[p1]+.105,self.end-.051)
            if self.end-high<.43:high=self.end-.056
            if high-low<.336:continue
            self.runs.append((low,high))
            for k in run:
                u=pos[k]
                if u-low<1.763 or high-u<1.763:continue
                if clear[k-5:k+6].all():self.opens.append((u,low,high))
    def point(self,u):
        return (self.sign*u,self.fixed) if self.horizontal else (self.fixed,self.sign*u)

def gallery_room(bulk,s,w,centre,low,high):
    """Find a full side room outside the gallery trusses.

    The tips of the braces project several decimetres beyond the atrium.
    Fit the head and sill tracks continuously, with enough depth for the
    two parked sliding panels and a clear approach on BOTH sides.
    """
    for x in (centre,centre+.115,centre-.117,centre+.229,centre-.238,centre+.345):
        candidates=[]
        for limit,sign in ((low,-1),(high,1)):
            cap=None
            for margin in (0,.32,-.32,.64,-.599,.97):
                y=limit+margin*sign
                sample,clear=bulk.line(x+.179,w-.027,y,s,True,.152)
                if not len(sample) or not clear[0]:continue
                end=sample[np.flatnonzero(~clear)[0]]-.108 if not clear.all() else w-.077
                if end<w-.474:continue
                cap=(y,end)
                break
            if cap:candidates.append(cap)
        if len(candidates)!=2:continue
        a,b=[v[0] for v in candidates]
        samples,clear=bulk.line(a+.139,b-.137,s*x,1,False,.129)
        if not len(samples) or not clear.all():continue
        # The gallery carries through traffic at the balustrade. The
        # interior landing is a shallow recess in front of the shelves.
        _,free=bulk.line(a+.139,b-.137,s*x,1,False,.82)
        doors=[u for i,u in enumerate(samples) if min(u-a,b-u)>1.918 and free[i-5:i+6].all()]
        if doors:return x,a,b,min(doors,key=lambda q:abs(q-(b-2.13 if s<0 else a+2.13))),candidates

def enclose(p,f,grid,occupied,modules,tenant,install,attach):
    """Return enclosed quadrants so compact irregular bays can use the fallback."""
    if not applicable(f):return set()
    closed=set()
    bulk=front.Fronts(grid,occupied)
    def add(key,build,family,point,yaw=0,flip=1,length=1.):
        register=('department',key)
        install(p,register,build)
        pose=f.affine(*point,yaw,flip)
        pose[[0,4,8]]*=length
        attach(p,register,family,pose)
    corners=list(modules)
    for s in (-1,1):
        for b in (-1,1):
            if (s,b) in f.open_corner:continue
            room=next((tag for tag,x,y,theta in corners if x*s>2 and y*b>4.9),None)
            if not room:continue
            use=f.programme
            private=use in ('hotel','high_flat','spa')
            if not f.office and use in front.quiet and room not in ('library','gallery','bookcase','files','parlour'):continue
            # A perimeter office needs both a corridor frontage and a
            # transverse party wall. At atria, clip each run to actual support.
            along=Edge(f,bulk,s,b,False)
            across=Edge(f,bulk,s,b,True)
            if not all(e.runs and e.runs[0][0]<e.start+.624 and sum(h-l for l,h in e.runs)>2.131 for e in (along,across)):
                continue
            primary=along if (private or room in ('files','server','project','kitchen','printer') or
                    tenant in ('director','division','associates','records','print')) else across
            if (s,b) in f.entry_lane:primary=along if f.entry_lane[s,b]=='spine' else across
            if not primary.opens:primary=along if primary is across else across
            if not primary.opens:continue
            def cost(q):
                return abs(q[0]-primary.start-(primary.end-primary.start)*(.378 if primary.horizontal else .521))
            feasible=primary.opens
            if private:feasible=[q for q in feasible if max(q[0]-q[1],q[2]-q[0])>2.61]
            if not feasible:continue
            u,l,h=min(feasible,key=cost)
            secure=room in ('server','files','printer')
            quiet=room in ('library','gallery','files','bookcase') or use in front.quiet
            joint=along.point(along.start)
            f.walls.append(('corner',s,b,room,*np.round(joint,3),'cross' if primary is across else 'spine',round(u,3)))
            add('corner',partial(post,True),'department_corner',joint)
            for edge in (along,across):
                if private:skin='opaque'
                elif secure:skin='blind' if edge is primary else 'opaque'
                elif quiet:skin='lined'
                elif edge is primary:skin='vision' if room in ('session','cad','desk','parlour','scale_model','reception') else 'lined'
                else:skin='opaque' if room in ('server','conference','project','training') else 'lined'
                def panel(a,z):
                    if z-a<.036:return
                    at=edge.point((a+z)*.5)
                    add(skin,partial(wall,skin),'room_return',at,edge.yaw,1,z-a)
                    if skin!='opaque':
                        count=max(1,round((z-a)/1.338))
                        sill=2.274 if skin in ('blind','lined') else 1.117
                        for k in range(1,count):
                            add(('stud',sill),partial(post,False,sill),'mullion',edge.point(a+(z-a)*k/count),edge.yaw)
                for low,high in edge.runs:
                    if edge is primary and low==l and high==h:
                        style='private' if private else 'reading' if quiet else 'glazed'
                        tag={'private':'suite_front','glazed':'office_front','reading':'reading_front'}[style]
                        hand=1 if high-u>=u-low else -1
                        point=edge.point(u)
                        add(('doors',style),partial(front.door,style),tag,point,edge.yaw,edge.hand*hand)
                        modules.append((tag,round(point[0],3),round(point[1],3),round(edge.yaw,5)))
                        panel(low,u-.895)
                        panel(u+.895,high)
                        if not private:
                            name=front.labels.get(room,5 if quiet else 9)
                            at=edge.point(u+hand*1.315)
                            add(('sign',name),partial(front.room_plaque,name),'room_sign',at,edge.yaw)
                            add('switch',controls,'door_controls',at,edge.yaw)
                    else:panel(low,high)
            closed.add((s,b))
            f.partitions.add((s,b))
            if f.block=='hall' and f.level>1:
                x=along.fixed
                a=abs(x)+.043
                lo,ok=bulk.line(a,f.w-.355,b*16.61,s,True,.114)
                if len(ok) and ok.all():
                    add('opaque',partial(wall,'opaque'),'room_return',
                        (s*.5*(a+f.w-.173),b*16.61),pi if b>0 else 0,1,f.w-.173-a)
    for s,(x,y,z) in f.sides.items():
        room=next((tag for tag,u,v,_ in corners if u*s>x and y<v<z),None)
        if not room:continue
        if f.block=='hall':
            fit=gallery_room(bulk,s,f.w,x,y,z)
            if fit is None:continue
            x,y,z,u,edges=fit
        else:
            positions,ok=bulk.line(y+.195,z-.218,s*x,1,False,.158)
            if not len(ok) or not ok.all():continue
            _,space=bulk.line(y+.195,z-.218,s*x,1,False,1.271)
            doors=[u for k,u in enumerate(positions) if min(u-y,z-u)>1.991 and space[k-5:k+6].all()]
            if not doors:continue
            u=min(doors,key=lambda p:abs(p-(z-2.1 if s<0 else y+2.1)))
            edges=[]
            for v in (y,z):
                t,safe=bulk.line(x+.191,f.w-.029,v,s,True,.154)
                if not len(safe):break
                stop=t[np.flatnonzero(~safe)[0]]-.126 if not safe.all() else f.w-.077
                if stop<f.w-.657:break
                edges.append((v,stop))
            if len(edges)<2:continue
        theta=-s*pi/2
        secure=room in ('files','flatfile','printer','server')
        skin='lined' if secure else 'vision'
        for v,stop in edges:
            add('corner',partial(post,True),'department_corner',(s*x,v))
            add('opaque',partial(wall,'opaque'),'room_return',(s*(x+stop+.081)*.5,v),pi if v==z else 0,1,stop-x-.081)
        for a,h in ((y+.078,u-.893),(u+.893,z-.078)):
            add(skin,partial(wall,skin),'room_return',(s*x,(a+h)*.5),theta,1,h-a)
            sill=2.274 if skin=='lined' else 1.117
            if h-a>2.1:add(('stud',sill),partial(post,False,sill),'mullion',(s*x,(a+h)*.5),theta)
        tag='office_front'
        add(('doors','glazed'),partial(front.door,'glazed'),tag,(s*x,u),theta)
        modules.append((tag,round(s*x,3),round(float(u),3),round(theta,5)))
        sign=front.labels.get(room,9)
        at=(s*x,u+(1.419 if u<.5 else -1.419))
        add(('sign',sign),partial(front.room_plaque,sign),'room_sign',at,theta)
        add('switch',controls,'door_controls',at,theta)
        f.walls.append(('side',s,0,room,x,round(float(u),3),'lobby'))
    return closed
