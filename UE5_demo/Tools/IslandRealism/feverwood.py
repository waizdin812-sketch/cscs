"""A disused sanatorium up the old fire road. The hillside has a buried
bedrock floor. A second, walkable mantle spans the irregular excavations,
leaving one physical opening into the original basement staircase.
"""
from gardencourt import *
from region import sat,smooth
from causeways import coast_noise
from acoustics import post as sound
from stagwood import plant,radial,bough,DEAD,BARK,PITH,CHAR,WET
from math import ceil
import decay

WOOD=(488.,1848.,29.1)
MINERAL=(.251,.237,.21)
PEAT=(.087,.076,.055)
ALGAE=(.074,.122,.081)
STALE=(.191,.261,.246)
MORTAR=(.392,.412,.367)
RUST=(.231,.083,.033)
BLEACH=(.721,.721,.633)
INKED=(.141,.207,.205)
STRIPE=(.479,.232,.113)
# Centreline runs from the existing public road to the break in the fence.
TRACK=[(.0,-158.,3.739),(-1.983,-141.,2.881),(6.193,-126.,1.893),(9.214,-112.,.633),
       (-1.471,-91.,.34),(-8.324,-84.,.11),(-8.844,-67.,.134),(-1.,-54.,.022),
       (.0,-43.,.0),(.0,-32.,.0),(.0,-19.,.0)]
PLANE=.122
ENTRANCE=-18.
def survey(p):return Local(p,WOOD,pi)

def road(y):
    a,b,h=np.asarray(TRACK).T
    return np.interp(y,b,a),np.interp(y,b,h)

def grade(p):
    s=survey(p)
    h,xy,u,v=window(s,(-150.,150.,-166.,156.))
    a,n=coast_noise(h.shape,841606,(39.,16.,7.,3.81))
    roadx,roadz=road(v)
    delta=np.abs(u-roadx)
    shoulder=delta+.427*np.sin(v*.62)+.113*n
    dist=pad(u,v,-46.,46.,-44.,50.,3.)
    # The road winds between the slopes. Maintain the old road surface at
    # the mouth and diffuse the grading over the sides of the ravine.
    near=np.maximum(shoulder-3.612,-158.-v)
    d=pad(u,v,-32.,32.,-24.,19.,3.)
    garden=smooth((d-.947)/13.634)
    cut=smooth((v+158.)/7.88)
    width=np.maximum(.0,1.-smooth((near-1.7)/25.))
    edge=1.-smooth((dist-8.)/44.)
    rough=(.86*a+.241*n+.211*np.sin(v*.483)+.124*np.cos(u*.64))*garden
    rough*=smooth((shoulder-2.41)/5.137)
    target=WOOD[2]+roadz+rough
    h+=(target-h)*np.maximum(width,edge)*cut
    h+=.097*n*garden*smooth((v+156.)/17.)*(1.-smooth((np.hypot(u,v)-98.)/29.))
    i,j=np.moveaxis(((xy+1024)//2).astype(int),-1,0)
    natural=p.orig[j,i]
    cap_h=natural+.01*np.rint((h-natural)*100.)
    buried=(np.abs(u)<=46.)&(v>=-44.)&(v<=50.)
    h[buried]=WOOD[2]-15.37+.31*a[buried]+.173*n[buried]
    # One-metre costs describe the outside path only. Inhabitants have no
    # automatic way into the underground wards or through the outer walls.
    iy,ix=np.mgrid[-161:141,-140:140]
    pos=np.stack((ix,iy),-1)+.5
    world=s.origin[:2]+pos@s.rot
    i,j=np.moveaxis((world+1024).astype(int),-1,0)
    xmid,_=road(iy)
    dry=(p.roof[j,i]==0)&(p.road[j,i]<55)
    keep=dry&((np.hypot(ix,iy)<137.)|((iy<-97)&(abs(ix-xmid)<17.)))
    p.clear[j[keep],i[keep]]=1
    yard=keep&(np.abs(ix)<51)&(iy>-51)&(iy<55)
    p.nav[j[yard],i[yard]]=4
    path=keep&(iy<=-18)&(abs(ix-xmid)<1.76)
    p.nav[j[path],i[path]]=2
    print('infirmary pit',int(buried.sum()),'surface',round(float(cap_h.min()),2),round(float(cap_h.max()),2),
        'path',int(path.sum()),'entrance',round(float(height(p.h,np.array([s.xy(0,-158)]))[0]),2))
    return s,u,v,cap_h-WOOD[2],a,n

def mantle(s,x,y,h,a,n):
    # All triangles follow the same grid diagonal as the original heightfield.
    # Duplicate neither the gap for the staircase nor the collision outside
    # the excavation. Beyond it the organic soil is a thin render-only layer.
    step=10
    mid,_=road(y)
    track=np.maximum.reduce((np.abs(x-mid)-2.217-.273*n-.317*np.cos(y*.739),y+18.,-155.6-y))
    radius=np.hypot(x,y)
    edge=radius-115.-6.81*a-2.76*n
    # Clip each visible shoulder against the varying width of the track.
    # The solid heightfield below remains a single, watertight surface.
    def clip(points,dist):
        if max(dist)<=0.:return points
        if min(dist)>=0.:return []
        poly=[]
        for j,d in enumerate(dist):
            prior=dist[j-1]
            if prior*d<0.:
                poly.append(points[j-1]+(points[j]-points[j-1])*(prior/(prior-d)))
            if d<=0.:poly.append(points[j])
        return poly
    for k in range(0,len(y)-1,step):
        for j in range(0,x.shape[1]-1,step):
            if np.hypot(x[k,j],y[k,j])>178.:continue
            x0,y0=x[k,j]-10.,y[k,j]-10.
            t=s.sub(x0,y0)
            g,b=Mesh(),Mesh()
            for v in range(k,min(k+step,len(y)-1)):
                for u in range(j,min(j+step,x.shape[1]-1)):
                    xx,yy=x[v,u]-1.,y[v,u]-1.
                    if abs(xx)<2. and -4.<yy<4.:continue
                    if hypot(xx,yy)>144. and not(yy<-131. and abs(xx)<13.):continue
                    covered=abs(xx)<48. and -46.<yy<52.
                    shade=1.+a[v,u]*.26+n[v,u]*.196
                    idx=((v,u),(v,u+1),(v+1,u+1),(v+1,u))
                    points=np.array([(x[q,r]-x0,y[q,r]-y0,h[q,r])for q,r in idx])
                    if not covered:points[:,2]+=.024
                    ink=tint(PEAT if a[v,u]<.24 else ALGAE,shade)
                    for tri in ([0,1,3],[3,1,2]):
                        q=points[tri]
                        poly=q if covered else clip(q,[edge[idx[o]] for o in tri])
                        if len(poly)>=3:(g if covered else b).face(36,ink,poly,normal=(.0,.0,1.))
                        gravel=clip(q+(.0,.0,.018),[track[idx[o]] for o in tri])
                        if len(gravel)>=3:b.face(56,tint(MINERAL,shade),gravel,normal=(.0,.0,1.))
            t.put(g,10,True);t.put(b,11)
    trace(s,'oldward_approach',[(xx,yy,zz+.061) for xx,yy,zz in TRACK])
    s.scene.stats['oldward_cover_m2']=96*98-32

@lru_cache(maxsize=8)
def windfall(k):
    rng=np.random.default_rng(533837+k)
    g,b=Mesh(),Mesh()
    u=rng.uniform
    reach=u(1.46,3.693)
    # Splinters and layered fans of bracken, close to the ground.
    p=np.array([-.273,.0,.102])
    for j in range(4):
        prev=p
        p=p+radial(u(-.41,.31),reach*.23,u(-.086,.11))
        bough(g,CHAR,[prev,p],[.141-.021*j,.119-.021*j],6,j)
        q=p+radial(j*2.412,u(.29,.646),u(.11,.463))
        bough(g,BARK,[p,q],[.049,.017],5,k)
    for i in range(4):
        base=radial(u(.0,6.28),u(.17,.672),-.098)
        for j in range(7):
            a=j*2.399+i
            scale=u(.71,1.227)
            tip=base+radial(a,.41,.28)*scale
            mid=base+radial(a,.22,.32)*scale
            side=radial(a+pi*.5,u(.027,.052))
            c=tint(ALGAE if j%3 else BARK,u(.47,1.21))
            b.face(59,c,[base,mid-side,tip,mid+side])
            for z in range(4):
                q=base+(mid-base)*(.41+.19*z)
                f=side*(2.97-.47*z)
                b.face(59,c,[q,q-f+radial(a,.107,.021),q+radial(a,.074,.041),q+f+radial(a,.088,.03)])
    return g,b

def deadwood(s,x,y,h):
    p=s.scene
    rng=np.random.default_rng(937582)
    xs,ys=rng.uniform([-128.,-153.],[128.,128.],(4390,2)).T
    from scipy.ndimage import map_coordinates
    z=map_coordinates(h,[(y[0,0]-ys)*.5,(x[0,0]-xs)*.5],order=1)
    a=pad(xs,ys,-30.,30.,-23.,19.,1.)
    r=np.hypot(xs,ys)
    offset=abs(xs-road(ys)[0])
    sel=(a>1.78)&((r<128.)|((ys<-86)&(offset<12.7)))&(z>-24.)
    group=(xs*.119+ys*.076)
    space=3.95+1.315*np.sin(group)+.601*np.cos(ys*.27-xs*.097)
    sweep=(offset>3.46)|(ys>19.)
    stack=[]
    for j in np.flatnonzero(sel&sweep):
        x0,y0,z0=xs[j],ys[j],z[j]
        if -39.<y0<-34. and abs(x0)<21.:continue
        if stack and np.min(np.linalg.norm(np.array(stack)-(x0,y0),axis=1))<space[j]:continue
        stack.append((x0,y0))
        plant(s.sub(x0,y0,z0-.149,rng.uniform(.0,6.28)),int(rng.integers(0,10)),False)
        if len(stack)>=806:break
    for j in np.flatnonzero(sel&((offset>2.97)|(ys>19.))&((r<121.)|((ys<-88.)&(offset<8.6))))[:1501]:
        t=s.sub(xs[j],ys[j],z[j]-.063,j*2.3997)
        g,b=windfall(j%8)
        t.put(g,1);t.put(b,3)
    for k,(x0,y0,z0) in enumerate([(-9.,-109.,1.),(11.,-78.,.1),(-18.,-44.,.0),(23.,-33.,0.),(32.,9.,.0),(-26.,27.,.0)]):
        sound(s,'Rustle',x0,y0,z0+3.,38.,.195,6.,pitch=.582+.024*k)
    for x0,y0,z0 in ((8.,-111.,.814),(-9.,-67.,.4),(14.,-42.,.3),(-32.,10.,.2)):
        sound(s,'Trestle',x0,y0,z0,34.,.226,2.,gap=(34.,91.),pitch=.61)

def gate(s):
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        for j in range(6):
            x=(2.764+j*3.439)*side
            cap(g,1,MINERAL,x,.0,-.337,.563,.466,3.861 if not j else 2.47+.371*sin(x*.836))
            if not j:
                cap(b,0,STALE,x,.0,3.5,.862,.657,.172)
                box(b,9,RUST,x,-.333,2.913,.241,.19,.342)
            if j and j!=3:
                for k in range(18):
                    a=x-side*(.138+k*.173)
                    h=1.892+.261*cos(k*.65+j)+.163*sin(j*12.)
                    if j==4:h*=.6
                    b.beam(9,RUST,(a,.0,-.382),(a+.154*sin(k),.111*cos(k+j),h),.028,.037)
                for z in (.433,1.36):
                    b.beam(9,CHAR,(x,.0,z),(x-3.48*side,-.03,z-.281),.056,.082)
                box(g,32,BLACK,x-1.714*side,.0,.781,3.41,.144,2.136)
                footprint(s,x-1.714*side,.0,3.41,.71,0)
        cap(g,9,RUST,side*2.763,.0,3.681,.247,.274,.529)
        u=s.sub(2.53*side,-.13,.0,side*(.823 if side==1 else .51))
        c=Mesh()
        for j in range(12):
            xx=-j*.147*side
            c.beam(9,CHAR,(xx,0.,.172),(xx,0.,2.486-j*.061),.064,.059)
        for z in (.532,2.203):
            c.beam(9,RUST,(.0,.0,z),(-1.694*side,.0,z-.397),.078,.097)
        c.beam(9,CHAR,(-1.673*side,.0,.242),(.0,.0,2.261),.044,.068)
        u.put(c,10,True)
    g.beam(9,RUST,(-2.731,.0,3.802),(2.743,.0,3.782),.204,.122)
    named(s.sub(0.,-.218,3.878,-.011),'松 岭 疗 养 院',5.061,1.085,'#233735',
          '#c1bda5',second='SONGLING    /    SANATORIUM',material=9,frame=RUST)
    named(s.sub(2.78,-.334,1.67),'封 闭',.794,.492,'#631f17',second='CLOSED',material=9)
    for a in (-1,1):
        b.beam(9,CHAR,(a*1.73,-.326,4.653),(a*1.57,-.42,4.119),.041,.057)
    for j in range(11):
        x=-2.29+.417*j
        b.beam(9,tint(RUST,.61+.28*sin(j)),(x,-.295,4.461),(x+.048,-.296,4.398-.171*abs(sin(j*1.71))),.027,.011)
    s.put(g,10,True);s.put(b,1)
    sound(s,'Tin',-2.34,.0,2.914,32.,.243,3.,gap=(17.,49.),pitch=.679)

def approach(p):
    s,x,y,h,a,n=grade(p)
    mantle(s,x,y,h,a,n)
    deadwood(s,x,y,h)
    gate(s.sub(.0,-36.))
    g=Mesh()
    for a in (-1,1):
        cap(g,4,CHAR,2.977+a*.983,-151.54,1.56,.143,.148,3.894)
    s.put(g,11)
    named(s.sub(2.977,-151.619,4.871,-.151),'松岭疗养院',2.383,.786,'#2e382f',
        second='SANATORIUM    140 m',material=9,frame=RUST)
    p.destination('雾锁死林 · 松岭疗养院',s,.0,-36.,.112)
