"""Formed driveways, flush gravel turnouts and supported road approaches.

The parking datum faces the head of the bay. X is distance in from the edge
of moving traffic, Y is parallel to the gutter and Z is above the graded bed.
"""
import csv, math
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from mesh import Mesh,transform
from sites import height

rim=(.474,.46,.408)
fill=(.371,.328,.279)
silt=(.246,.218,.17)
iron=(.202,.243,.268)
seal=(.257,.262,.259)
stripe=(.845,.823,.721)
grit=(.436,.391,.316)
damp=(.227,.222,.202)
light=(.494,.485,.422)

def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t'))

def hardstanding(kind,end,step):
    m=Mesh()
    built=kind in ('apartment','trade','retail')
    tar=kind=='trade'
    # The channel invert remains visible before the engine climbs the fan.
    # A parking surface takes over roughly 20 cm behind the curb lip.
    if built:
        ramp=[(-.028,.029),(.102,.057),(.246,.069),(1.83,.147)]
        field=[(1.83,.147),(5.44,.158),(6.38,.157),(6.747,.062)]
    else:
        ramp=[(-.064,.033),(.208,.082),(.789,.102),(1.68,.105)]
        field=[(1.68,.105),(4.71,.119),(6.31,.096),(6.692,-.051)]
    ramp=[(x,z+step*min(1.,max(0.,x/1.75))) for x,z in ramp]
    field=[(x,z+step) for x,z in field]
    def strip(p,q,y,w,mat,c):
        x0,z0=p;x1,z1=q
        uv=[(a/5.8,b/5.8) for a,b in ((y,x0),(y,x1),(w,x1),(w,x0))] if mat==8 else None
        m.face(mat,c,[(x0,y,z0),(x1,y,z1),(x1,w,z1),(x0,w,z0)],uv,normal=(0,0,1))
    def side(a,b,y,d):
        m.face(0 if built else 36,damp if built else silt,
               [(a[0],y,a[1]),(b[0],y,b[1]),(b[0],y,-.174),(a[0],y,-.174)],normal=(0,y,0))
    y=1.743
    for path in (ramp,field):
        for a,b in zip(path,path[1:]):
            # The less exposed apron is broom-finished concrete. The parking
            # construction beyond matches its use, pavers, tarmac or gravel.
            if path is ramp:
                strip(a,b,-y,y,0 if built else 36,rim if built else grit)
            elif built:strip(a,b,-y,y,8 if tar else 7,seal if tar else (.613,.576,.508))
            else:
                # Deeper ruts run under the tyres only. Grass and soil are
                # left at the middle and shoulders of a farm pull-off.
                for lo,hi,tint in ((-y,-1.2,silt),(-1.2,-.55,grit),(-.55,.55,fill),(.55,1.2,grit),(1.2,y,silt)):
                    strip(a,b,lo,hi,36,tint)
            for flag in (-1,1):side(a,b,y*flag,flag)
    x,z=field[-1]
    m.face(0 if built else 36,silt,[(x,-y,z),(x,y,z),(x,y,-.16),(x,-y,-.16)],normal=(1,0,0))
    if not built:return m
    # Wear bars are left short of the ramp and the raised wheel stop. The
    # threshold across the public footpath is kept free of posts and bumps.
    base=step+.158
    if kind in ('trade','retail'):
        for sign in (-1,1):
            strip((2.05,step+.154),(5.84,step+.168),1.534*sign,1.617*sign,3,stripe)
        m.box(3,stripe,(5.874,0,base+.008),(.085,3.232,.01),omit=(1,-1,2,-2,-3))
    if end:
        # Low cast wheel stops sit beyond both axles, under the overhang,
        # with an opening between them for gutter drainage and sweeping.
        for sign in (-1,1):
            section=[(5.576,0),(5.636,.091),(5.75,.115),(5.86,.085),(5.889,0)]
            q=np.array([(x,.846*sign,z+base) for x,z in section])
            a=q-(0,.357,0);b=q+(0,.357,0)
            for j in range(len(a)-1):
                m.face(0,light,[a[j],a[j+1],b[j+1],b[j]],normal=(0,0,1))
            for r,s in ((a,-1),(b,1)):m.face(0,rim,r,normal=(0,s,0))
        if kind=='retail':
            m.box(3,(.815,.538,.176),(5.704,.851,base+.112),(.082,.294,.011),omit=(1,-1,2,-2,-3))
    return m

class Edges:
    def __init__(self,root):
        self.stalls=rows(root/'stalls.tsv')
        self.p=np.asarray([[float(r[k]) for k in ('x','y','z')] for r in self.stalls])
        self.n=np.array([[float(r[k]) for k in ('nx','ny')] for r in self.stalls])
        self.xy=self.p[:,:2]
        self.t=np.column_stack([-self.n[:,1],self.n[:,0]])
        self.lip=np.asarray([[float(r[k]) for k in ('lip_x','lip_y')] for r in self.stalls])
        self.z=np.asarray([[float(r[k]) for k in ('sx','sy')] for r in self.stalls])
        self.risers=[]
        self.sections=defaultdict(list)
        for r in rows(root/'sections.tsv'):
            values=list(r.values())
            self.sections[values[0],values[1]].append([float(x) for x in values[2:]])
        self.road=[]
        for key,values in self.sections.items():
            p=np.array(values)
            if key[1]=='old':continue
            self.road.extend(p[:,:2]+p[:,2:4]*k*p[:,4:5] for k in (-.75,0.,.75))
        self.unit=cKDTree(self.xy)
        self.opening=cKDTree(np.vstack([self.lip+i*self.t for i in (-1.275,0.,1.275)]+self.road))
        samples=[self.lip+self.n*d+self.t*side for d in (.75,2.5,3.82,5.96) for side in (-1.21,0.,1.21)]
        self.clear=cKDTree(np.vstack(samples+self.road))

    def cut(self,p):
        # Account for the spacing of the existing edge samples. Interpolate
        # either side of an opening onto the same lower face of the lip.
        return np.clip((3.48-self.opening.query(p)[0])/1.79,0.,1.)

    def place(self,pack):
        done=Counter()
        for j,r in enumerate(self.stalls):
            angle=math.atan2(self.n[j,1],self.n[j,0])
            use=r['use']
            rural=int(r['town'])>0
            kind=('farm' if use in ('home','farm') else 'market') if rural else (
                'trade' if use in ('depot','repair','terminal') else 'apartment' if use in ('home','lodge') else 'retail')
            if r['region'].startswith('松岭') and kind!='retail':kind='market'
            # Group crossfalls into a few reusable sections. A single linear
            # transform adds the surveyed longitudinal and lateral gradients.
            step=min(.108,.036*round(float(r['error'])/.044))
            # A crossing gate remains clear at ordinary homes.
            end=(kind in ('trade','retail') or (kind=='apartment' and float(r['road_half'])>4.6))
            key=('layby',kind,end,step)
            if key not in pack.cache:pack.register(key,hardstanding(kind,end,step))
            x,y=self.lip[j]
            z=self.p[j,2]+self.z[j]@(self.lip[j]-self.xy[j])
            pose=transform((x,y,z),angle)
            pose[4]=self.z[j]@self.n[j]
            pose[6]=self.z[j]@self.t[j]
            pack.put(key,'layby_'+kind,pose,10,solid=True)
            done[kind]+=1
        # Trees in the former verge are not allowed to clip the driver-side
        # opening, mirrors or through route. Preserve every other instance.
        old={(p,s) for p,s,i in pack.cull}
        for p,(tag,_x,_y,records) in enumerate(pack.pages):
            if not len(records):continue
            plants=np.flatnonzero(records.view('<i4')[:,0]<0)
            if not len(plants):continue
            points=records[plants][:,[9,17]]
            for s in plants[self.clear.query(points,distance_upper_bound=1.52)[0]<1.52]:
                if (p,s) in old:continue
                pack.cull.append((p,int(s),int(records[s].view('<i4')[0])))
                old.add((p,s))
        print('street parking',done,flush=True)
        for (key,family),table in sorted(self.sections.items()):
            if family!='old':approach(pack,key,family,np.asarray(table))

def approach(pack,key,family,rows):
    """Emit deck, abutment returns, drainage lips and edge barriers in metre space."""
    m=Mesh()
    trim=Mesh()
    coast=family in ('ramp','causeway')
    wall=coast or family=='retained'
    origin=np.r_[rows[len(rows)//2,:2],0.]
    p=rows[:,:2]-origin[:2];n=rows[:,2:4]
    w=rows[:,4]
    top=rows[:,5:8];s=rows[:,-1]
    hl=np.clip((np.minimum(s,s[-1]-s)-1.34)/2.7,0.,1.)
    if family=='ramp':hl[-1]=hl[-2]=1.
    if family=='causeway':
        # Retain the two junctions at the western end, in particular the
        # emergency exit of the police precinct. No rails across a turn.
        hl*=np.clip((rows[:,0]-905.)/5.1,0.,1.)
    def deck(t,u,above=0.):
        # A centre crown sheds surface water towards the invert.
        e=top[t,0 if u<0 else 2]
        z=top[t,1]+(e-top[t,1])*abs(u)/w[t]
        return np.r_[p[t]+n[t]*u,z+above]
    def edge(j,sign,d,h):
        return np.r_[p[j]+n[j]*(w[j]+d)*sign,top[j,0 if sign<0 else 2]+h]
    def lining(a,b,k,width=.11):
        p0=deck(a,k-width*.5,.017)
        q0=deck(a,k+width*.5,.017)
        p1=deck(b,k-width*.5,.017)
        q1=deck(b,k+width*.5,.017)
        trim.face(3,stripe,[p0,p1,q1,q0],normal=(0,0,1))
    for j in range(len(rows)-1):
        e=j+1
        for sign in (-1,1):
            style=8
            tint=seal
            q=[deck(j,0),deck(e,0),deck(e,sign*w[e]),deck(j,sign*w[j])]
            beam=[(0,s[j]/5.8),(0,s[e]/5.8),(sign*w[e]/5.8,s[e]/5.8),(sign*w[j]/5.8,s[j]/5.8)]
            m.face(style,tint,q,uv=beam,normal=(0,0,1))
            if wall and 3.52<s[j]<s[-1]-4.16:
                lining(j,e,(w[j]-.33)*sign)
            if wall:
                lip=[(0.,0.),(.088,-.018),(.246,.011),(.275,.178),(.548,.14)]
                post=.426
            else:
                lip=[(0.,0.),(.136,-.014),(.347,.037),(.633,-.037)]
                post=.566
            ahead=[edge(j,sign,x,h*hl[j]) for x,h in lip]
            behind=[edge(e,sign,x,h*hl[e]) for x,h in lip]
            for index in range(len(lip)-1):
                color=(rim,damp,light,rim)[index]
                m.face(0,color,[ahead[index],ahead[index+1],behind[index+1],behind[index]],normal=(0,0,1))
            # Both retaining walls continue down to real ground, including
            # the sea-facing battered toe. Stop at the shore, not at Z=0.
            bottom=[]
            for k in (j,e):
                h=rows[k,9 if sign<0 else 10]
                z=min(h-.314,top[k,1]-.417)
                if coast:z=max(-3.4,z)
                if family=='ramp':z=top[k,0 if sign<0 else 2]-.82
                d=0. if family=='ramp' else lip[-1][0]+(.06 if coast else .183)*max(1.,top[k,1]-z)
                bottom.append(np.r_[p[k]+n[k]*sign*d,z])
            outward=np.r_[sign*n[j],0.]
            m.face(0,damp,[ahead[-1],bottom[0],bottom[1],behind[-1]],normal=outward)
            if wall and (hl[j]>.33 or hl[e]>.33):
                # Posts fixed on both sides of the raised kerb carry the
                # formed crash beam. Flatten the runouts at the junction.
                start=edge(j,sign,post,.63*hl[j]+.15)
                end=edge(e,sign,post,.63*hl[e]+.15)
                m.beam(20,iron,start,end,.094,.247,outward)
                if coast:trim.beam(20,iron,start+(0,0,.217),end+(0,0,.217),.06,.063,outward)
                if (j%2==0 or j+2==len(rows)) and hl[j]>.33:
                    foot=edge(j,sign,post,.093)
                    m.beam(20,iron,foot,start+(0,0,.245 if coast else .068),.102,.092,outward)
                    trim.box(20,damp,foot+(0,0,.083),(.221,.187,.204),omit=(-3,))
                    if j%8==0:
                        trim.box(3,(.931,.573,.122),start+(0,0,.148),(.094,.093,.083))
                if coast and family!='ramp' and j%4==1 and j<len(rows)-2:
                    # Pressure relief at the wall joint and reinforcing rib.
                    cap=edge(j,sign,.588,.088)
                    foot=bottom[0]+outward*.049
                    trim.beam(0,light,cap,foot,.235,.176,outward)
        if wall and j%3==0 and 4.22<s[j]<s[-1]-4.16:lining(j,e,0.,.123)
        if family=='ramp':
            # Prestressed approach spans over deep water. Pier caps sit
            # below the beams, not upright through the carriageway.
            a,b=deck(j,-w[j],-.78),deck(j,w[j],-.78)
            u,v=deck(e,-w[e],-.78),deck(e,w[e],-.78)
            m.face(0,damp,[a,b,v,u],normal=(0,0,-1))
            for band in (-.82,-.41,0.,.41,.82):
                trim.beam(0,rim,deck(j,w[j]*band,-.93),deck(e,w[e]*band,-.93),.311,.468,np.r_[n[j],0.])
            if j%7==4 and rows[j,6]-rows[j,8]>1.56:
                axis=np.r_[n[j],0.]
                anchor=deck(j,0.,-1.53)
                m.beam(0,light,anchor-4.41*axis,anchor+4.41*axis,.978,.795,(axis[1],-axis[0],0))
                for side in (-1,1):
                    start=anchor+axis*(side*2.796)
                    base=np.r_[start[:2],min(start[2]-.515,float(height(pack.h,start[None,:2]+origin[:2])[0])-.68)]
                    m.beam(0,rim,start,base,1.1,1.24,axis)
    if coast:
        # Seal the exposed end of the approach casting where it ties into
        # the suspended deck. This cap is below the running surface.
        for k in (0,len(rows)-1):
            a,b=deck(k,-w[k]),deck(k,w[k])
            m.face(0,rim,[a,b,b-(0,0,.534),a-(0,0,.534)])
    for mesh,part,kind in ((m,'foundation',10),(trim,'surface',14)):
        if not mesh.parts:continue
        code=('approach',key,part)
        pack.register(code,mesh)
        pack.put(code,'approach_'+family,transform(origin),kind,solid=kind==10)
