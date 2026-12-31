"""Author the island forest as a family of original, rooted FBX meshes.
Run with bpy. Tree parts retain real metre dimensions at every LOD.
The low crowns are orthographic views of the local high-detail branches.
"""
from pathlib import Path
import sys
import random
import math
import json
from math import cos,sin,pi
from functools import lru_cache
import numpy as np
from PIL import Image
import cv2
import bpy

OUT=Path(sys.argv[1])
OUT.mkdir(exist_ok=True,parents=True)
Z=np.array([0.,0.,1.])
def V(a):return np.array([cos(a),sin(a),0.])
def unit(v):return v/max(np.linalg.norm(v),1.e-9)
def perpendicular(v):
    return unit(np.cross(v,Z if abs(unit(v)[2])<.95 else V(.73)))
NAMES='Spruce Larch Birch Willow Holm Pear Poplar Plane Mangrove Palm Banyan Bay Pine Banana Heath Copper'.split()
TRUNKS=(.316,.259,.176,.324,.399,.171,.221,.338,.195,.178,.506,.216,.328,.113,.061,.22)
# Distance from initial soil level to the leader. Roots extend below zero.
HEIGHTS=(18.7,14.4,10.93,8.32,11.85,5.93,17.02,12.47,5.62,10.87,16.07,8.44,11.65,3.63,1.63,8.72)
def Atlas(slot,uv,texture):
    if texture=='Crown':return uv
    x,y=uv
    if texture=='Furrow':cols,rows=2,2
    else:cols,rows=4,(2 if texture=='Tussock' else 4)
    return ((slot%cols+.005+.99*x)/cols,(slot//cols+.005+.99*y)/rows)
class Plant:
    def __init__(self,k,detail):
        self.k=k
        self.detail=detail
        self.v=[];self.uv=[];self.f=[];self.slot=[]
        self.labels=[]
        self.wood=1 if k==2 else 2 if k in (9,13) else 3 if k in (7,8,10,11) else 0
        # Stochastic structure and surface subdivision have independent
        # sequences to keep every trunk and first fork fixed across LODs.
        self.r=random.Random(73978+8907*k).uniform
        self.twig=random.Random(15274+8971*k).uniform
    def add(self,p,uv,texture,slot):
        if texture not in self.labels:self.labels.append(texture)
        x=len(self.v)
        self.f.append(tuple(range(x,x+len(p))))
        self.v.extend(p)
        self.slot.append(self.labels.index(texture))
        self.uv.extend(Atlas(slot,t,texture) for t in uv)
    def stem(self,path,radii,sides=7):
        side=perpendicular(path[1]-path[0])
        last=None
        for i,(p,r) in enumerate(zip(path,radii)):
            d=unit(path[min(len(path)-1,i+1)]-path[max(i-1,0)])
            across=unit(np.cross(d,side))
            side=unit(np.cross(across,d))
            ring=[p+(side*cos(j*2*pi/sides)+across*sin(j*2*pi/sides))*r*(1+.067*cos(5.33*j+knot(p))) for j in range(sides)]
            if i:
                for j in range(sides):
                    a=j/sides;b=(j+1)/sides
                    h=(j+1)%sides
                    self.add([last[j],last[h],ring[h],ring[j]],[(a,1.),(b,1.),(b,0.),(a,0.)],'Furrow',self.wood)
            last=ring
    def sheet(self,path,width,roll=0.,slot=None,material='Coppice'):
        # Most of the veins follow the growth axis, with the rachis lifted
        # from the lamina. Willow trailers turn downwards. Their side vector
        # is transported through the bend instead of flipping at the tip.
        side=perpendicular(path[1]-path[0])
        side=side*cos(roll)+unit(np.cross(side,path[1]-path[0]))*sin(roll)
        for i,p in enumerate(path):
            direction=unit(path[min(i+1,len(path)-1)]-path[max(i-1,0)])
            side=unit(side-direction*np.dot(direction,side))
            v=i/(len(path)-1)
            a=p-side*width*.5;b=p+side*width*.5
            if i:self.add([c,d,b,a],[(0.,1.-prev),(1.,1.-prev),(1.,1.-v),(0.,1.-v)],material,self.k if slot is None else slot)
            c,d,prev=a,b,v
    def spray(self,p,direction,width,roll=0.,bend=.12):
        q=p+direction
        if self.detail==0:
            mid=p+direction*.53+Z*bend
            self.sheet((p,mid,q),width,roll)
        else:self.sheet((p,q),width,roll)
    def foot(self,path,sizes):
        self.stem(path,sizes,10 if self.detail==0 else 5)
        if self.detail!=0:return
        r=self.twig
        for j in range(7):
            d=V(j*2.415)
            reach=sizes[1]*r(2.33,4.89)
            root=path[1]+Z*sizes[1]*r(.23,1.97)
            self.stem([root,d*reach*.48+Z*r(.05,.21),d*reach-Z*.29],[sizes[1]*.64,sizes[1]*.34,.046],5)
    def cone(self,h,radius):
        k=self.k;r=self.r;t=self.twig
        lean=V(r(0,5.4))*h*(.126 if k==12 else .031)
        def centre(z):return lean*(z/h)**2+Z*z
        levels=[-.83,.08,.11*h,.24*h,.42*h,.57*h,.71*h,.91*h,h]
        self.foot([centre(z) for z in levels],[radius*w for w in [1.48,1.33,1.04,.89,.71,.52,.41,.21,.046]])
        steps=21 if k==0 else 17 if k==1 else 10
        rise=.184 if k==0 else .287 if k==1 else .497
        for j in range(steps):
            u=j/steps
            z=(rise+(.966-rise)*u)*h
            span=(3.71 if k==0 else 2.76 if k==1 else 4.92)*(.19+.89*(1-u)**(1.1 if k!=12 else .48))
            for i in range(6 if k!=12 else 5):
                direction=j*1.682+i*1.06+r(-.42,.36)
                dep=V(direction)
                length=span*r(.712,1.082)
                delta=Z*r(-.337,.025) if k==0 else Z*r(-.107,.14) if k==1 else Z*r(.151,.45)
                p=centre(z+r(-.26,.31))
                elbow=p+length*(dep*.62+delta*.87)
                tip=p+length*(dep+delta+Z*.078)
                if self.detail==0:
                    self.stem((p,elbow,tip),[length*.025,length*.014,.006],4)
                    for s in (-1.,1.):
                        for n in range(4):
                            start=p+(elbow-p)*(.14+n*.297)
                            vector=(V(direction+s*t(.438,.98))+delta-Z*.126)*length*(.53-n*.046)
                            self.spray(start,vector,np.linalg.norm(vector)*.727,t(-.83,.87),length*.031)
                    self.spray(elbow-(elbow-p)*.31,(tip-elbow)*2.28,length*.61,t(-.44,.44))
                    self.spray(elbow-Z*.091,(tip-elbow)*1.58,length*.437,1.053)
                elif (j%2==0 or u>.82):
                    self.spray(p,1.28*(tip-p),length*1.26,t(-.439,.531))
                    if i%2==0:self.spray(p,1.1*(tip-p)+Z*.47,length*.895,1.19)
        for j in range(8):
            self.spray(centre(.94*h),V(j*2.4)*.561+1.35*Z,.82,j)
    def tropical(self,h,radius):
        k=self.k
        offset=V(2.61)*(.072 if k==13 else 1.61)
        levels=[-.581,.017,.056*h,.2*h,.37*h,.53*h,.746*h,.92*h,h]
        self.foot([offset*sin(z/h*1.728)+Z*z for z in levels],[radius*t for t in [1.6,1.46,1.186,1.,.933,.939,.837,.84,1.27]])
        centre=offset*sin(1.728)+Z*h
        r=self.r
        count=27 if k==9 else 16
        for j in range(count):
            u=j/count
            a=j*2.419
            length=r(4.65,6.) if k==9 else r(2.22,3.16)
            rise=(1.-u)*1.23-.14
            sag=.39+u*.246
            reach=r(.71,.97)*math.sqrt(1.09-(.76-u)*(.76-u))
            start=centre-Z*(.101+.67*u)
            def rib(t):return start+length*(V(a)*reach*t+Z*(rise*t-sag*t*t))+V(a+1.571)*sin(pi*t)*.19
            if self.detail==0:
                self.stem([rib(t) for t in [0.,.269,.673,.97]],[.059,.041,.024,.007],4)
            if not self.detail or j%4:
                n=7 if self.detail==0 else 3
                self.sheet([rib(i/n) for i in range(n+1)],1.83 if k==9 else .968,.37*sin(j*72.))
                if not self.detail and k==9:
                    for i in range(1,17):
                        t=i/19
                        one=1.-.44*t
                        side=V(a+(1 if i%2 else -1)*1.1)
                        self.spray(rib(t),(.861*side-.62*Z)*one,.199,i*.92,.16)
            if k==9 and self.detail==0 and j<9:
                b=centre-Z*.54+V(a)*.222
                self.stem((b,b-Z*.129,b-Z*.29),[.061,.119,.046],6)
def knot(p):return p[2]*4.2


def deciduous(g,h,radius):
    r=g.r;t=g.twig
    k=g.k
    wind=V(r(0.,pi*2.))*h*r(.043,.164)
    canopy={2:.286,3:.567,4:.454,5:.47,6:.143,7:.409,8:.67,10:.448,11:.35,14:.73,15:.438}[k]
    count=16 if k==6 else 9 if k in (8,5,14) else 13
    lowest=.16 if k in (6,14) else .43 if k in (8,10) else .313
    def centre(z):
        v=z/h
        return Z*z+wind*(v*v+.109*sin(v*pi*2))
    # Trees on the southern islands have a prop root skirt or buttresses.
    lev=[-.48,.07,.173*h,.31*h,.454*h,.652*h,.817*h,.946*h]
    g.foot([centre(z) for z in lev],[radius*f for f in [1.63,1.34,1.07,.857,.69,.491,.31,.063]])
    if k in (8,10) and g.detail==0:
        for j in range(17):
            d=V(2.41*j)
            start=centre(t(1.2,3.3))
            reach=t(.8,2.91)
            tip=d*reach
            if k==8:
                g.stem((start,d*.72*reach+Z*1.251,tip+.43*Z,tip-Z*1.04),[.14,.091,.068,.047],5)
                g.stem((d*.72*reach+.86*Z,d*.82*reach+V(3*j)*.64-Z*.74),[.053,.037],4)
            else:
                g.stem((start,d*reach*.32+.571*Z,tip*.88-Z*.31),[.16,.221,.059],5)
    for i in range(count):
        u=i/count
        a=2.411*i+r(-.39,.42)
        d=V(a)
        z=(lowest+(.83-lowest)*u)*h+r(-.023,.021)*h
        reach=h*canopy*(.91+.17*sin(5.71*u)-.355*u**3)*r(.69,.984)
        lift=h*r(.11,.265)*(1.-.37*u)
        x=centre(z)
        hand=V(a+pi*.5)
        elbow=x+d*reach*.32+hand*r(-.84,.84)*canopy+Z*lift*.72
        end=x+d*reach+Z*lift
        if k==3:end-=Z*.487
        if k==6:end+=Z*h*.097
        sz=.56*radius*(1.-.52*u)
        g.stem((x,elbow,end),[sz,sz*.537,sz*.067],6 if not g.detail else 3)
        if not g.detail and k==10 and i<8:
            b=.15*elbow+.85*end
            reachground=b-Z*(b[2]+.51)
            g.stem((b,b*.71+reachground*.29+hand*.093,reachground),[.052,.041,.073],4)
            for j in range(4):
                root=b+V(j*2.31)*t(.259,1.03)
                g.stem((b,root-Z*t(.31,1.67),root-Z*t(2.21,4.53)),[.031,.019,.008],4)
        for m in range(5 if not g.detail else 2):
            v=m/(5 if not g.detail else 2)
            start=elbow+(end-elbow)*v
            side=(-1)**m
            leaf_radius=h*(.135 if k in [6,2] else .195 if k in [7,4,10] else .225)
            p=start+leaf_radius*(V(a+side*t(.36,1.53))*t(.489,.89)+Z*t(.329,1.01))
            if k==3 and m:p-=.58*Z
            if k==14:p-=.07*Z
            if g.detail==0:
                g.stem((start,p),[sz*.385,sz*.079],3)
                for b in range(11):
                    v=t(.257,1.)
                    root=(1.-v)*start+v*p
                    direction=V(a+2.41*b)*t(.272,.644)+Z*t(-.263,.593)
                    if k==3:
                        direction*=.88
                        direction-=Z*t(.57,1.38)
                    if k==6:direction+=Z*.31
                    g.spray(root,direction*leaf_radius,leaf_radius*t(.421,.84),t(-1.39,1.46),.083*h*.1)
            else:
                for b in range(2):
                    vec=(p-start)*1.39+Z*leaf_radius*(.252-b*.41) if k!=3 else (p-start)*1.77-Z*1.49
                    g.spray(start,vec,leaf_radius*1.633,(.092 if b else 1.1)+t(-.42,.31))
    for j in range(15 if not g.detail else 5):
        start=centre(.838*h)
        g.spray(start,(V(j*2.41)*canopy*.422+Z*t(.093,.254))*h,h*.251,t(-1.31,1.36))

def herbs(g,k):
    r=g.r
    for i in range(15 if k in [0,1,2,4] else 9):
        a=2.4*i
        h=[.52,1.44,1.76,.58,.742,.355,.451,.371][k]
        p=V(a)*r(.11,.431)-Z*.086
        d=(Z*r(.712,1.145)+V(a)*r(.019,.352))*h
        if k==3:d=Z*r(.31,.62)+V(a)*r(.398,.81)
        g.sheet([p,p+d*.61+Z*(.172 if k==3 else .031),p+d],h*r(.53,.987),r(-1.41,1.39),k,'Tussock')

def make(k,lod):
    g=Plant(k,lod)
    if k<16:
        if k in [0,1,12]:g.cone(HEIGHTS[k],TRUNKS[k])
        elif k in [9,13]:g.tropical(HEIGHTS[k],TRUNKS[k])
        else:deciduous(g,HEIGHTS[k],TRUNKS[k])
    else:herbs(g,k-16)
    return g

def export(g,key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=bpy.data.meshes.new(key)
    v=np.asarray(g.v)
    assert np.all(np.isfinite(v)) and np.all(np.isfinite(g.uv))
    m.from_pydata(v.tolist(),[],g.f)
    m.update()
    uv=m.uv_layers.new(name='Branch')
    # Blender uses bottom-left texture coordinates.
    assert len(g.uv)==len(uv.data)
    for loop,(s,t) in zip(uv.data,g.uv):loop.uv=(s,1.-t)
    for s in g.labels:m.materials.append(bpy.data.materials.new('Silva'+s))
    for p,index in zip(m.polygons,g.slot):
        p.material_index=index
        p.use_smooth=False
    obj=bpy.data.objects.new(key,m)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=str(OUT/(key+'.fbx')),use_selection=True,object_types={'MESH'},
        bake_anim=False,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,add_leaf_bones=False,
        mesh_smooth_type='FACE',use_tspace=False)
    height=v[:,2].max()-v[:,2].min()
    print('BRANCH183',key,len(g.f),g.labels,round(height,3))
    return dict(key=key,slots=g.labels,triangles=sum(len(f)-2 for f in g.f),height=float(height))

@lru_cache(maxsize=3)
def read_map(label):
    suffix='C' if label=='Furrow' else 'A'
    buf=np.array(Image.open(OUT/f'T_Wild_Isles{label}_{suffix}.png').convert('RGBA'),dtype='f4')
    buf[:,:,3]/=255.
    buf[:,:,:3]*=buf[:,:,3:4]
    return buf

def projection(g,ax,ay,dim):
    # Orthographic splats in depth order. The two orthogonal silhouettes and
    # top view retain the broken crown and reproduce the high LOD's extent.
    v=np.asarray(g.v)
    uv=np.array(g.uv)
    d=np.cross(ax,ay)
    depth=v@d
    a=v@ax;b=v@ay
    limits=(a.min(),a.max(),b.max(),b.min())
    nc=dim-12
    pixels=np.column_stack(((a-a.min())*(nc/np.ptp(a))+6,(b.max()-b)*(nc/np.ptp(b))+6))
    plate=np.zeros((dim,dim,4),'f4')
    for n in np.argsort(depth[[f[0] for f in g.f]]):
        idx=list(g.f[n])
        label=g.labels[g.slot[n]]
        px=pixels[idx].astype('f4')
        x,y,w,h=cv2.boundingRect(px)
        if w==1 and h==1:continue
        tile=read_map(label)
        coords=(uv[idx]*tile.shape[0]).astype('f4')
        if abs(cv2.contourArea(coords))<1.e-6:continue
        # The vertices project into a convex quadrilateral. Restrict the
        # remap to the branch UVs, with an AA edge mask on the trunk.
        p=px-(x,y)
        mat=cv2.getPerspectiveTransform(p.astype('f4'),coords)
        grid=cv2.warpPerspective(tile,mat,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        mask=np.zeros((h,w),'u1')
        cv2.fillConvexPoly(mask,np.rint(p*16).astype('i4'),255,lineType=cv2.LINE_AA,shift=4)
        grid*=mask[:,:,None]*(1./255.)
        plate[y:y+h,x:x+w]*=(1.-grid[:,:,3:])
        plate[y:y+h,x:x+w]+=grid
    alpha=plate[:,:,3]
    c=plate[:,:,:3]/np.maximum(.002,alpha[:,:,None])
    c*=(1.12-.413*np.linspace(0.,1.,dim)[:,None,None])
    if abs(d[2])>.9:c*=1.12
    from scipy.ndimage import distance_transform_edt
    a,b=distance_transform_edt(alpha<.43,return_distances=False,return_indices=True)
    plate[:,:,:3]=c[a,b]
    plate[:,:,3]=np.minimum(255.,alpha*286.)
    return Image.fromarray(np.clip(plate,0,255).astype('u1')),limits

def cook():
    sheet=Image.new('RGBA',(4096,4096))
    rows=[]
    for k in range(24):
        fine=make(k,0)
        key='SM_Isle'+('Herb%d'%(k-16) if k>=16 else NAMES[k])
        row=dict(index=k,full=export(fine,key))
        if k<16:
            row['mid']=export(make(k,1),key+'Hill')
            far=Plant(k,2)
            for j,(ax,ay) in enumerate([(V(0.),Z),(V(pi*.5),Z),(V(0.),V(pi*.5))]):
                slot=k*3+j
                x,y=slot%8,slot//8
                image,(left,right,top,bottom)=projection(fine,ax,ay,512)
                sheet.paste(image,(x*512,y*512))
                origin=Z*(HEIGHTS[k]*.731 if j==2 else 0.)
                corners=[(left,bottom),(right,bottom),(right,top),(left,top)]
                far.add([origin+ax*i+ay*b for i,b in corners],
                    [((x+a)/8,(y+b)/8) for a,b in ((.012,.988),(.988,.988),(.988,.012),(.012,.012))],'Crown',0)
            row['far']=export(far,key+'Ridge')
        rows.append(row)
    sheet.crop((0,0,4096,3072)).resize((1638,1229),Image.Resampling.LANCZOS).save(OUT/'projections.png')
    sheet.save(OUT/'T_Wild_IslesCrown_A.png',compress_level=2)
    (OUT/'groves.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':cook()

