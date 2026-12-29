"""Passenger buildings on five old survey datums, in metres.

The entrance stays at the original post. Right is local +X, walking into
the building is +Y, and the pavement at the existing door is Z=0.
"""
from citywork import *
from visitors import spot,walk,park,ALL,DAILY,RETAIL,SEATED,CHAT,TALK
from terminal import seats,suitcase,TEAL,CLAY,FLAX,INK,NAVY,PANEL,TIME
from shopfit import till,indoor
from math import hypot

COAL=(.035,.045,.052)
MIST=(.574,.616,.607)
CIDER=(.867,.351,.066)
LIMESTONE=(.614,.569,.477)
ROSE=(.407,.161,.088)
NAVAL=(.039,.117,.151)
WEATHER=(.275,.288,.261)
CERAMIC=(.741,.686,.592)
AMBER=(.935,.596,.162)
GLINT=(.993,.918,.727)
CORAL=(.665,.122,.053)

def retire(p,j):
    """Remove the superseded shell, props and lamp posts. Keep the apron,
    piles, approach bridges, M1 entrances, rails and the active ferry.
    These batches mix districts and include nonlocal faces, so require
    all three vertices to be inside an explicitly surveyed work area.
    """
    title,s=p.sites[j]
    total=0
    for k,(slot,v,f) in enumerate(p.legacy[:11]):
        if k in (2,3,8) or not len(f):continue
        coords=v[:,:3]*.01
        x,y=s.local(coords[:,:2]).T
        z=coords[:,2]-s.origin[2]
        if j==2:
            inside=(abs(x)<141.)&(y>-30.9)&(y<132.)&(z>-.11)
        elif j==3:
            hall=(abs(x)<41.8)&(y>-33.)&(y<69.)&(z>-.103)
            platform=(x>41.2)&(x<62.3)&(y>-68.)&(y<103.)&(z>-.63)
            inside=hall|platform
        elif j in (4,5):
            inside=(abs(x)<104.6)&(y>-18.98)&(y<26.98)&(z>-.18)
        elif j==0:
            inside=(abs(x)<165.1)&(y>-113.4)&(y<137.4)&(z>-.115)
        else:raise ValueError(j)
        # A ground cap remains underneath each rebuilt passage.
        cut=inside[f].all(1)
        if k==0:cut&=(z[f].max(1)>.03)
        if k==6 and j==3:cut&=(z[f].max(1)>-.602)
        total+=int(cut.sum())
        if not cut.any():continue
        if k in p.removals:
            cut|=np.unpackbits(np.frombuffer(p.removals[k],dtype='u1'),bitorder='little')[:len(f)].astype(bool)
        p.removals[k]=np.packbits(cut,bitorder='little').tobytes()
    assert total>1500,(title,total)
    p.stats['replaced.'+title]=total
    return s

def tint(p,k):return tuple(v*k for v in p)
def strip(g,m,c,x1,y1,x2,y2,width,z):
    u,v=x2-x1,y2-y1
    k=.5*width/hypot(u,v)
    a,b=v*k,-u*k
    g.face(m,c,[(x1+a,y1+b,z),(x2+a,y2+b,z),(x2-a,y2-b,z),(x1-a,y1-b,z)],normal=(0,0,1))

def patchtop(g,m,c,x,y,z,w,d):
    a,b=w*.5,d*.5
    g.face(m,c,[(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)],normal=(0,0,1))

def rail(g,a,b,z,h=.938,c=BRUSH):
    n=max(1,round(hypot(b[0]-a[0],b[1]-a[1])/1.71))
    for i in range(n+1):
        x,y=np.array(a)+(np.array(b)-a)*i/n
        cap(g,68,c,x,y,z,.053,.053,h)
        cap(g,68,IRON,x,y,z,.126,.126,.049)
    for i in (1,.62,.32):
        tube(g,68,c,(*a,z+i*h),(*b,z+i*h),.037 if i==1 else .019,6)

def floor(s,x,y,w,d,mat=22,tone=CERAMIC,pitch=2.1,band=TEAL,z=.037):
    """A structural slab with perimeter joints, individually stained
    insets and tile breaks, lit separately from the exterior pavement."""
    g,b=Mesh(),Mesh()
    cap(g,mat,tint(tone,.81),x,y,z-.13,w,d,.13)
    nx,ny=max(1,round(w/pitch)),max(1,round(d/pitch))
    u,v=w/nx,d/ny
    for i in range(nx):
        for j in range(ny):
            h=sin(i*12.409+j*.998)
            off=sin(i*.287+j*.33)
            k=.98+.047*h+.034*off
            q=i in (0,nx-1)or j in (0,ny-1)
            a=x-w*.5+(i+.5)*u
            r=y-d*.5+(j+.5)*v
            patchtop(b,mat,tint(tone,k*(.826 if q else 1.)),a,r,z+.004,u-.012,v-.012)
    if band:
        for sign in (-1,1):
            for v0 in (.0,.213):
                patchtop(b,69,band,x,y+sign*(d*.5-v-v0),z+.008,w-2*u,v0*.36+.021)
                patchtop(b,69,band,x+sign*(w*.5-u-v0),y,z+.008,v0*.36+.021,d-2*v)
    s.put(g,10,True);s.put(b,1)
    footprint(s,x,y,w,d,2,1,1)

def lightwell(s,span,drop=.47):
    g,b=Mesh(),Mesh()
    box(g,68,COAL,0.,0.,0.,span,.19,.092)
    # Each physical fitting can illuminate its immediate surroundings.
    box(g,67,GLINT,0.,0.,-.061,span-.096,.149,.049)
    for sign in (-1,1):
        cap(b,68,IRON,sign*span*.382,0.,.03,.018,.018,drop)
        box(b,68,BRUSH,sign*(span*.5+.007),0.,0.,.025,.21,.108)
    s.put(g,1);s.put(b,3)

def glazing(s,w,h,base=.241,lead=NAVAL,step=1.731,plinth=0,rows=True):
    g,b=Mesh(),Mesh()
    n=max(1,round(w/step))
    cap(g,70,GLASS,0,0,base,w,.052,h-base)
    if base>0.:cap(g,plinth,STONE,0,0,0,w,.264,base)
    for j,x in enumerate(np.linspace(-w*.5,w*.5,n+1)):
        cap(g,68,lead,x,0.,0.,.094 if j%3 else .137,.26,h)
        box(b,68,BRUSH,x,-.136,h*.5,.028,.017,h-.15)
        for z in (.31,2.419,h-.177):
            box(b,68,ZINC,x,.133,z,.093,.056,.104)
    for z in (base+.066,h*.577,h-.107):
        box(g,68,lead,0.,0.,z,w,.161,.111)
    if rows and base<1.3:
        for z in (1.319,1.42):box(b,69,MILK,0.,-.031,z,w,.008,.027)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0.,0.,w,.282,0)

def portal(s,w,lead=TEAL):
    """Overlapping pocket doors held open at the main transfer route."""
    g,b=Mesh(),Mesh()
    box(g,69,lead,0.,0.,3.171,w,.455,.327)
    box(b,68,BRUSH,0.,-.242,3.11,w-.13,.046,.137)
    box(b,68,COAL,0.,-.273,3.03,.241,.094,.072)
    for side in (-1,1):
        x=side*(w*.5-.487)
        cap(g,70,GLASS,x,0.,.02,.937,.076,3.)
        for xx in (-.472,.472):cap(g,68,lead,x+xx,.0,0,.062,.105,3.085)
        for z in (.151,1.284,2.868):box(g,68,lead,x,0,z,.957,.091,.121)
        box(b,69,GOLD,x,0,1.459,.916,.096,.039)
        tube(b,68,BRUSH,(x-side*.319,-.116,.871),(x-side*.319,-.116,1.21),.024,7)
    for i in range(18):
        patchtop(b,8,COAL,0,-1.601+i*.135,.056,w-1.317,.125)
    s.put(g,10,True);s.put(b,3)

def screen(s,size,title,info,ground=NAVY):
    x,y=.5*size,size*.249
    g=Mesh()
    box(g,69,COAL,0,0,0,size+.089,.111,y*2+.081)
    s.scene.atlas.label(g,title,(0.,-.062,y*.395),size,y*1.16,ground,'#f7edbd',style='plain')
    s.scene.atlas.label(g,info,(0.,-.062,-y*.57),size,y*.767,ground,'#8ecbcc',style='plain')
    box(g,67,LAMP,-x+.04,-.063,-y-.014,.035,.011,.012)
    s.put(g,1)

def hanging(s,title,width,depth,second='',bg=NAVY,back=None):
    b=Mesh()
    for a in (-1,1):
        cap(b,68,COAL,a*.407*width,0.,.306,.026,.026,depth-.303)
    s.put(b,1)
    named(s,title,width,.807,bg,second=second,style='transit',material=68,back=back is None)
    if back:named(s.sub(0,.126,0,pi),back,width,.807,bg,style='transit',material=68)

def barrier(s,length,belts=True):
    g=Mesh()
    n=max(1,round(length/1.84))
    for i in range(n+1):
        x=length*(i/n-.5)
        tube(g,68,COAL,(x,0,.012),(x,0,.062),.172,10,.118)
        tube(g,68,BRUSH,(x,0,.041),(x,0,1.),.031,7)
        tube(g,69,COAL,(x,0,.902),(x,0,1.016),.057,8)
    if belts:box(g,69,PLUM,0.,0.,.933,length,.022,.069)
    s.put(g,1)

def floorarrow(g,x,y,z,heading,c=MILK,length=2.38):
    direction=np.array([cos(heading),sin(heading),0])
    side=np.array([-sin(heading),cos(heading),0])
    def v(u,r):return np.array([x,y,z])+length*(u*direction+r*side)
    g.face(59,c,[v(-.5,-.042),v(.18,-.042),v(.18,.042),v(-.5,.042)],normal=(0,0,1))
    g.face(59,c,[v(.18,-.147),v(.5,0.),v(.18,.147)],normal=(0,0,1))

def stairlights(s,intervals):
    g=Mesh()
    for x,y in intervals:
        tube(g,68,BRUSH,(x,y,.051),(x,y,.671),.067,8)
        tube(g,66,LAMP,(x,y,.671),(x,y,.878),.068,8)
        tube(g,68,COAL,(x,y,.878),(x,y,.912),.07,8)
    s.put(g,1)
