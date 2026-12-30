"""The two entrances at the west ledge and the retaining wall below them.

Road and building both keep their width. Distribute the measured change in
floor elevation over short stair flights, with room to rest on each landing.
"""
from waterworks import *
from region import sample,height,smooth
import motorway
from scipy.spatial import cKDTree

SLATE=(.326,.348,.327)
SILL=(.519,.508,.47)
RAILING=(.089,.139,.13)
MOSS=(.22,.248,.169)
STAIR=(.35,.303,.256)
WORLD=(0.,0.,0.)

def clear_walks(p):
    # Both walks were exported together with the common base neighbourhood.
    # They go over the cliff following the former 60-degree asphalt grade.
    for page,slot,xy in ((7326,9,(-78.39,937.19)),(10399,0,(-57.24,948.97))):
        kind,x,y,rows=p.pages[page]
        r=rows[slot]
        idx,m=r[:2].view('<i4')
        assert kind==10 and m==7 and np.linalg.norm(r[[9,17]]-xy)<.04 and idx<p.base
        for t in (1,2,4):p.revisions[t].append((page,slot,idx,m))

def post(s,k):
    g=Mesh();b=Mesh()
    box(g,0,SLATE,.0,.0,.273,.371,.371,.582)
    box(g,0,SILL,.0,.0,.582,.384,.384,.056)
    tube(g,68,RAILING,(0,0,.48),(0,0,2.47),.063,9,.046)
    tube(b,68,PEWTER,(0,0,2.26),(0,0,2.39),.119,7)
    tube(b,67,(.863,.633,.293),(0,0,2.386),(0,0,2.733),.142,8,.205)
    for i in range(4):
        a=i*pi*.5
        tube(b,68,RAILING,(.141*cos(a),.141*sin(a),2.395),(.206*cos(a),.206*sin(a),2.734),.014,6)
    tube(g,68,RAILING,(0,0,2.717),(0,0,2.776),.237,8,.239)
    tube(b,68,BRUSH,(0,0,2.776),(0,0,2.931),.241,8,.047)
    s.put(g,11);s.put(b,1)

def handrail(g,b,x1,x2,y,z1,z2):
    count=max(1,ceil((x2-x1)/1.48))
    for x,z in zip(np.linspace(x1,x2,count+1),np.linspace(z1,z2,count+1)):
        tube(g,68,RAILING,(x,y,z-.241),(x,y,z+.94),.038,7)
        tube(b,68,PEWTER,(x,y,z-.175),(x,y,z+.065),.071,7)
    g.beam(68,RAILING,(x1,y,z1+.873),(x2,y,z2+.873),.079,.135)
    for h,r in ((.198,.026),(.474,.024),(.953,.047)):
        tube(b,68,BRUSH if h>.9 else RAILING,(x1,y,z1+h),(x2,y,z2+h),r,7)
    for q in np.arange(.176,x2-x1,.1663):
        z=z1+(z2-z1)*q/(x2-x1)
        tube(b,68,RAILING,(x1+q,y,z+.18),(x1+q,y,z+.844),.012,5)


def stair(s,tag,end,floors,count,landing,road,side):
    p=s.scene
    target=s.local(end[:2])
    length=np.linalg.norm(target)
    s=s.sub(.0,.0,.0,atan2(target[1],target[0]))
    width=2.639
    half=width*.5
    pitch=length/floors
    run=pitch-landing
    strip=run/count
    delta=(end[2]-s.origin[2])/floors
    assert strip>.279 and .098<-delta/count<.18,(tag,strip,delta/count)
    pos=np.arange(floors+1)*pitch
    x0=np.sort(np.r_[pos,pos[:-1]+landing*.5,pos[1:]-landing*.5])
    z0=np.repeat(np.arange(floors+1)*delta,3)[1:-1]
    h,xy,u,v=window(s,(-2.,length+4.,-8.,8.))
    offset=np.interp(u,x0,z0)
    target=s.origin[2]+offset
    # Where the stone flight crosses low ground its rear beam rests
    # on separate piers. Where it meets high ground, excavate the bank.
    weight=(1.-smooth((abs(v)-2.946)/3.173))*smooth((u+4.)/3.)*smooth((length+4.-u)/3.)
    weight[sample(p.roof,xy)>0]=0.
    start=1.-smooth((u-1.912)/3.)
    finish=1.-smooth((length-u-2.132)/6.)
    fill=np.maximum(start,finish)
    top=target-.531+fill*.437
    new=np.minimum(h,top)+np.maximum(0.,top-h)*fill
    h+=weight*(new-h)
    g=Mesh();b=Mesh();a=Mesh()
    rng=np.random.default_rng(336+floors)
    line=[(.0,.0,.023)]
    for i in range(floors+1):
        mid=i*pitch
        z=i*delta
        lim=landing*.5
        # The smooth tread underneath is used by the player capsule.
        # Stone nosings are individually modelled above that ramp.
        start=mid-lim
        stop=mid+lim
        box(g,0,SILL,mid,.0,z-.133,landing+.018,width,.266)
        for k in range(4):
            box(b,7,STAIR if k%2 else SLATE,mid,-half+(k+.5)*width*.25,z+.017,landing-.016,width*.25-.012,.042)
        for sign in (-1,1):
            if i not in (0,floors):handrail(g,b,start,stop,sign*(half-.059),z,z)
        if i not in (0,floors):
            elevation=float(height(p.h,[s.xy(mid,0.)])[0])-s.origin[2]
            heel=min(z-.477,elevation-.814)
            box(a,0,SLATE,mid,.0,z-.424,.789,width+.143,.421)
            if z-heel>1.36:
                for sign in (-1,1):
                    off=sign*(half-.479)
                    tube(a,0,SLATE,(mid,off,heel-1.114),(mid,off,z-.368),.299,8,.268)
                    box(a,0,SILL,mid,off,heel+.312,.93,.93,1.178)
                    tube(b,68,PEWTER,(mid,off,z-.941),(mid,off,z-.802),.313,9)
            if i%2:
                post(s.sub(mid,side*(half+.135),z),i)
                box(g,0,SLATE,mid,side*(half+.135),z-.147,.665,.65,.389)
        if i==floors:break
        toe=mid+pitch-lim
        g.face(0,SLATE,[(stop,-half,z),(toe,-half,z+delta),(toe,half,z+delta),(stop,half,z)],normal=(-delta,0.,run))
        for sign in (-1,1):
            r=sign*(half-.059)
            handrail(g,b,stop,toe,r,z,z+delta)
            a.beam(0,SLATE,(stop,r,z-.181),(toe,r,z+delta-.181),.234,.575)
            a.beam(68,BRUSH,(stop,r,z+.109),(toe,r,z+delta+.109),.156,.041)
        a.beam(0,GRANITE,(stop,.0,z-.336),(toe,.0,z+delta-.336),width-.171,.267)
        for j in range(count):
            xx=stop+(j+.5)*strip
            zz=z+j*delta/count+.021
            tint=tuple(np.array(STAIR if j%5 else SLATE)*rng.uniform(.865,1.08))
            box(b,7,tint,xx,.0,zz-.162,strip+.007,width-.122,.323)
            if j in (0,count-1):
                box(b,59,HONEY,xx+strip*.269,.0,zz+.003,.052,width-.286,.014)
            else:
                for t in (.182,.339):
                    box(b,68,PEWTER,xx+t*strip,.0,zz+.004,.021,width-.486,.013)
        line.extend([(stop,.0,z+.013),(toe,.0,z+delta+.013)])
    line.append((length,.0,delta*floors+.012))
    s.put(g,10,True);s.put(a,11);s.put(b,1)
    # Keep diagonal walk cells clear even at the ends of a run.
    footprint(s,length*.5,.0,length+1.16,width+2.91,0,0,1)
    footprint(s,length*.5,.0,length+1.22,width-.285,2,0,1)
    last=s.sub(length,.0,delta*floors)
    if road is None:
        # Another flight starts across a separately modelled switchback.
        # No terrain ramp here, the landing matches this final tread.
        measured_path(s,'G2_ledge_'+tag,line,True)
        p.stats['west_ledge_steps']+=floors*count
        return last
    dx,dy=last.local(road)
    d=hypot(dx,dy)
    angle=atan2(dy,dx)
    lane=last.sub(.0,.0,.0,angle)
    h,points,u,v=window(lane,(-2.,d+1.,-5.,5.))
    v0=float(height(p.h,[road])[0])
    top=last.origin[2]+np.clip(u/d,.0,1.)*(v0-last.origin[2])-.043
    weight=(1.-smooth((abs(v)-1.84)/2.71))*smooth((u+2.)/1.91)*smooth((d+.12-u)/2.558)
    h+=weight*(top-h)
    footprint(lane,d*.5,.0,d+1.73,2.027,2,0,1)
    for pr in np.linspace(.4,1.,7):
        pos=lane.xy(d*pr,.0)
        line.append((*s.local(pos),float(height(p.h,[pos])[0])-s.origin[2]+.017))
    measured_path(s,'G2_ledge_'+tag,line,True)
    p.stats['west_ledge_steps']+=floors*count
    return last

def ledge(p):
    clear_walks(p)
    s=Local(p,(-57.882,949.109,71.258),.0)
    t=Local(p,(-78.393,937.187,71.258),.0)
    stair(s,'front',(-30.26,1000.45,49.926),9,14,1.744,(-22.2,1000.18),-1)
    stair(t,'back',(-81.864,905.62,61.31),5,12,1.879,(-81.375,898.5),1)
    # The entrance faces east with a slight offset towards the ridge.
    for site,turn,breadth in ((s,-.159,6.515),(t,-1.73,3.49)):
        apron=site.sub(0.,0.,0.,turn)
        g=Mesh()
        box(g,0,SLATE,-breadth*.5,.0,-.22,breadth+.081,2.373,.397)
        for j in range(4):
            box(g,52,SILL,-breadth*.5,(j-1.5)*.588,-.051,breadth+.086,.579,.137)
        apron.put(g,10,True)
        footprint(apron,-breadth*.5,.0,breadth+1.626,2.75,2,0,1)

def breastwork(p,axis):
    """Stone-faced buttresses, drain and W-beam on the cliff section.
    Avoid placing a barrier between the two stairs and the carriageway."""
    xy=axis[::-1]
    k=np.arange(2,len(xy),3)
    line=xy[k]
    tangent=np.gradient(line,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    n=motorway.left(tangent)
    z=height(p.h,line)
    bank=height(p.h,line+10.62*n)-z
    shape=height(p.h,line-10.48*n)-z
    top=np.clip(.63+.545*bank,.511,6.4)
    def v(i,d,h):return np.r_[line[i]+n[i]*d,z[i]+h]
    for i in range(len(k)-1):
        if line[i,1]<910. or line[i,1]>981.:continue
        t=Local(p,(*line[i],z[i]),atan2(*tangent[i,::-1]))
        q=i+1
        m=Mesh();g=Mesh();b=Mesh()
        def at(j,d,h):return v(j,d,h)-t.origin
        def chord(mesh,mat,c,start,end,w,h):
            mesh.beam(mat,c,start,end,w,h,(*n[i],.0))
        # Lane edge with a sloped open runnel and a cast-in scupper.
        for d in (-4.655,4.655):
            chord(b,59,SILL,at(i,d,.022),at(q,d,.022),.134,.013)
        chord(g,0,SILL,at(i,5.767,.074),at(q,5.767,.074),.358,.267)
        chord(b,68,PEWTER,at(i,5.426,.044),at(q,5.426,.044),.262,.039)
        if i%2==0:
            for j in range(9):
                x=.041+j*.078
                chord(b,68,RAILING,at(i,5.426,.066)+np.r_[x*tangent[i],.0],
                      at(i,5.426,.066)+np.r_[(x+.036)*tangent[i],.0],.265,.027)
        if bank[i]>.38 or bank[q]>.38:
            def face(j,r,h):return at(j,6.211+r+.127*h,h)
            g.face(0,SLATE,[face(i,.0,-.242),face(q,.0,-.242),face(q,.0,top[q]),face(i,.0,top[i])],
                normal=(*-n[i],.128))
            m.face(0,GRANITE,[face(i,.0,top[i]),face(q,.0,top[q]),face(q,1.776,top[q]),face(i,1.776,top[i])],normal=(0,0,1))
            chord(m,0,SILL,face(i,.044,top[i]),face(q,.044,top[q]),.566,.24)
            for r in (.614,1.96,3.676,5.322):
                if min(top[q],top[i])<r+.403:continue
                chord(b,0,GRANITE,face(i,-.006,r),face(q,-.006,r),.019,.043)
            for h in (.431,2.167,4.493):
                if top[i]<h+.52:continue
                d1=.65*tangent[i];d2=.54*tangent[i]
                tube(m,68,PEWTER,face(i,-.045,h)+np.r_[d1,.0],face(i,-.313,h-.113)+np.r_[d2,.0],.097,9)
                tube(b,68,COAL,face(i,-.314,h-.114)+np.r_[d2,.0],face(i,-.322,h-.117)+np.r_[d2,.0],.079,9)
            if i%2==1 and top[i]>1.:
                m.beam(0,GRANITE,face(i,-.251,.063),face(i,-.077,top[i]-.085),.57,.512,(*tangent[i],.0))
                m.box(0,SILL,face(i,-.126,.424),(.819,.833,.686))
            if i in (14,21,27):
                m.box(69,WARNING,face(i,-.159,.859),(.232,.153,.314))
        if shape[i]<-.943 or line[i,1]<959.:
            chord(g,0,SLATE,at(i,-5.662,.113),at(q,-5.662,.113),.289,.347)
            chord(g,68,BRUSH,at(i,-5.673,.763),at(q,-5.673,.763),.182,.301)
            for h in (.663,.839):
                chord(b,68,ALLOY,at(i,-5.557,h),at(q,-5.557,h),.094,.061)
            m.box(68,PEWTER,at(i,-5.714,.48),(.174,.175,1.373))
            m.box(69,WARNING,at(i,-5.668,1.019),(.151,.224,.13))
        loc=Local(p,t.origin,0.)
        loc.put(m,11);loc.put(g,10,True);loc.put(b,1)
