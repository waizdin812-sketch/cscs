"""Landing transitions at the old city limits, in map metres.

Asphalt, wearing course, curb returns and markings share the surveyed
wheel profile. A through lane must reach the older road before it ends.
"""
from math import atan2,ceil
from pathlib import Path
from functools import lru_cache
import struct
import cv2,numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
from motorgraph import chain,unit,cross,heading,sample,eased
from forms import Shape,srgb,WHITE,GREY,MIST,CREAM,DARK,BRASS
from atlas import Batch,store
from roads import band,cap,bollard,streetlight,ASPHALT,ROADSTONE,SAFETY,STEEL
from scree import packed
from parcels import Plot,Plans

# The old south-west street stopped at a drop in the grass. Meet the
# back gate of the wholesale pier at its own level, in the service aisle
# between sheds. At the eastern avenue the first lamp sits in the
# crossing until it is moved onto the outer shoulder below.
TIES={
 # Keep the derelict convoy, cableway and old service road on the south
 # of the public carriageway. Stay outside the lookout's foundations.
 'crest':(26,3.95,.85,[
         (-397.,140.4,51.065),(-404.6,140.84,51.259),(-414.5,141.12,51.983),
         (-422.,140.1,52.418),(-435.,138.86,52.752),(-448.,139.72,53.40),
         (-464.,141.,55.09),(-477.,139.23,56.662),(-491.,134.2,58.355),
         (-505.,129.28,59.87),(-518.,127.17,60.625),(-531.7,129.14,60.04),
         (-545.,133.57,58.704),(-553.5,136.52,57.67),(-565.4,140.7,56.205),
         (-577.,143.1,54.84),(-592.,149.4,52.968),(-607.,157.,51.30),
         (-620.,164.3,50.386),(-633.,172.6,50.716),(-649.,181.68,51.15),
         (-659.4,185.97,51.20),(-674.52,190.83,51.071)]),
 # Long return around the ravine rather than a straight line down its
 # 38 m escarpment. Both ends meet existing paved streets.
 'pass':(26,3.91,.88,[
         (-216.25,291.4,49.206),(-216.,299.,49.129),(-215.,314.,48.251),
         (-211.,324.,48.42),(-194.,338.,50.512),(-177.,346.,50.977),
         (-171.7,352.7,50.747),(-165.,369.,48.924),(-149.,391.,45.595),
         (-127.,401.,42.643),(-99.,399.,39.326),(-81.,390.,36.945),
         (-72.,370.,34.15),(-77.,351.,31.21),(-87.,337.,28.491),
         (-101.2,331.2,26.074),(-107.5,323.5,24.447),(-105.9,315.,22.98),
         (-98.,308.2,21.283),(-89.,304.2,19.78),(-80.,300.,18.21),
         # Let the existing parking aisle continue below the last rail.
         (-74.,295.8,16.981),(-71.,293.32,16.506)]),
 # Continue through the gap between the original village parking
 # rows. The outward lane must also clear the second, angled space.
 'stone':(15,3.584,.498,[
         (-61.027,-539.62,6.108),(-64.227,-544.19,6.242),(-68.5485,-547.06,6.438),
         (-73.4,-547.97,6.827),(-80.22,-548.9308,7.156),(-86.16,-551.16,7.345),
         (-90.75,-555.26,7.503),(-93.2,-562.3,7.759),(-93.33,-565.96,7.931),
         (-93.47,-570.4,8.083)]),
 'oyster':(41,3.93,.78,[
         (-729.8,2771.22,8.24),(-733.48,2779.77,8.414),(-737.16,2787.7,8.377),
         (-741.26,2795.72,7.916),(-746.52,2807.5,6.177),(-749.54,2817.5,4.734),
         (-751.19,2825.53,3.928),(-751.63,2832.,3.846),(-751.71,2839.11,3.739)]),
 'basalt':(44,3.49,.27,[
         (2359.71,2468.76,14.016),(2355.92,2471.64,13.921),(2351.52,2477.32,13.717),
         (2345.54,2484.51,13.508),(2339.,2491.15,13.989),(2335.39,2495.75,14.032),
         (2333.35,2500.46,13.802),(2332.16,2506.,13.706)])}

# The diagonal harbour road continues beyond this fork on the low side.
# Survey stations, centre height and transverse fall. Fade into the original
# two surfaces before the two streets cross again. A vertical skirt here
# would close the existing lane even where both roads are flush.
# Heights at the surveyed cross-sections of the split. Both diagonals
# share the outer wheel track from chainage 23 m to 35 m.
SOUTH_FORK=[
    (0.,14.016,0.),(7.,13.814,0.),(12.,13.727,.004),
    (15.252474,13.602373,0.010595),(16.054339,13.572258,0.0144),
    (16.855496,13.544742,0.01895),(17.656081,13.530045,0.027172),
    (18.456222,13.515347,0.035395),(19.256034,13.507905,0.043617),
    (20.055625,13.500462,0.05184),(20.85509,13.501711,0.057572),
    (21.654519,13.506817,0.062199),(22.454016,13.511923,0.066825),
    (23.253691,13.523145,0.067855),(24.053618,13.542266,0.064237),
    (24.853848,13.561387,0.06062),(25.654414,13.580509,0.057002),
    (26.455341,13.59963,0.053385),(27.256654,13.636664,0.044635),
    (28.058391,13.673698,0.035885),(28.860608,13.710731,0.027135),
    (29.663389,13.789373,0.039972),(30.466855,13.872683,0.050851),
    (31.271089,13.945278,0.051369),(32.075563,13.987244,0.03872),
    (32.879585,14.02621,0.027971),(33.682681,14.049883,0.020994),
    (34.484643,14.073557,0.014016),(35.285584,14.09723,0.007039),
    (36.08599,14.059744,0.004225),
    (36.3,14.049,.004),(39.,13.907,.003),(47.4,13.706,.0)]

# Fan of cross sections at the junction of the old harbour road and
# the high approach. First column is chainage. Remaining columns are
# heights in metres at the offsets below, measured out from the edge.
# The inner edge stays welded to SOUTH_FORK, even at a tile seam.
QUAY_SPAN=(0.,.72,1.39,2.06,2.83,3.69,4.69,5.78,6.87)
QUAY_SHOULDER=np.array([
    (21.6545, 13.25095, 13.21485, 13.18775, 13.17463, 13.15998, 13.14666, 13.13299, 13.11932),
    (22.454, 13.25434, 13.23167, 13.209, 13.19196, 13.17294, 13.15267, 13.13099, 13.10932),
    (23.2537, 13.26673, 13.2485, 13.23026, 13.2093, 13.18589, 13.15867, 13.129, 13.09933),
    (24.0536, 13.29481, 13.27316, 13.25151, 13.22663, 13.19884, 13.16467, 13.12743, 13.09018),
    (24.8538, 13.32289, 13.29783, 13.27277, 13.24397, 13.2118, 13.17439, 13.13362, 13.09285),
    (25.6544, 13.35403, 13.3284, 13.30276, 13.26966, 13.2327, 13.18971, 13.14285, 13.09551),
    (26.4553, 13.39136, 13.37094, 13.34011, 13.30138, 13.25813, 13.20783, 13.15301, 13.09818),
    (27.2567, 13.44655, 13.41461, 13.37746, 13.3331, 13.28356, 13.22595, 13.16316, 13.1006),
    (28.0584, 13.50175, 13.45828, 13.41481, 13.36485, 13.30905, 13.24417, 13.17332, 13.10246),
    (28.8606, 13.55054, 13.50195, 13.45335, 13.39751, 13.33514, 13.26261, 13.18347, 13.10433),
    (29.6634, 13.59933, 13.54562, 13.4919, 13.43017, 13.36123, 13.28106, 13.19362, 13.10619),
    (30.4669, 13.64812, 13.58929, 13.53045, 13.46283, 13.38731, 13.2995, 13.20378, 13.10806),
    (31.2711, 13.69691, 13.63296, 13.569, 13.4955, 13.4134, 13.31794, 13.21394, 13.10993),
    (32.0756, 13.73677, 13.6706, 13.60442, 13.52836, 13.43618, 13.32899, 13.21216, 13.09533),
    (32.8796, 13.77663, 13.70823, 13.63983, 13.56122, 13.45881, 13.33972, 13.20992, 13.08012),
    (33.6827, 13.8392, 13.74782, 13.6656, 13.57111, 13.46336, 13.33807, 13.2015, 13.06492),
    (34.4846, 13.90176, 13.78741, 13.68225, 13.581, 13.46791, 13.33641, 13.19308, 13.04975),
    (35.2856, 13.92722, 13.79188, 13.69715, 13.59088, 13.4722, 13.33419, 13.18376, 13.03334),
    (36.086, 13.91301, 13.79636, 13.70535, 13.60077, 13.476, 13.33093, 13.17279, 13.01466),
    (36.8868, 13.89881, 13.80083, 13.71235, 13.61066, 13.47981, 13.32766, 13.16182, 12.99598),
    (37.6886, 13.8607, 13.76962, 13.67854, 13.57386, 13.44686, 13.29919, 13.13823, 12.97727),
    (38.4914, 13.82259, 13.73476, 13.64278, 13.53707, 13.41228, 13.26717, 13.1066, 12.94278),
    (39.2951, 13.78986, 13.6999, 13.60702, 13.50027, 13.37769, 13.23515, 13.07496, 12.89827),
    (40.0992, 13.75882, 13.66504, 13.57126, 13.46348, 13.34311, 13.20314, 13.05057, 12.898),
    (40.9032, 13.72881, 13.63148, 13.53415, 13.42229, 13.29736, 13.15435, 13.02617, 12.898),
    (41.7063, 13.6996, 13.59832, 13.49704, 13.38064, 13.25064, 13.10556, 13.00178, 12.898),
    (42.5081, 13.67798, 13.57824, 13.45993, 13.32396, 13.1721, 13.05677, 12.96894, 12.898),
    (43.3091, 13.6731, 13.55816, 13.42282, 13.26728, 13.09356, 13.00799, 12.93611, 12.898),
])

class Patch:
    def __init__(self,name,ward,w,shoulder,knots):
        self.name=name
        self.ward=ward
        self.width=w
        self.gutter=shoulder
        xyz=np.array(knots,float)
        run=chain(xyz)
        k=np.linspace(0.,run[-1],int(ceil(run[-1]/.804))+1)
        xy=CubicSpline(run,xyz[:,:2],axis=0,bc_type='natural')(k)
        z=PchipInterpolator(run,xyz[:,2])(k)
        self.points=np.c_[xy,z]
        self.right,self.stations=cap(self.points,0)
        if self.name=='basalt':
            at,level,fall=np.asarray(SOUTH_FORK).T
            self.points[:,2]=PchipInterpolator(at,level)(self.stations)
            self.right[:,2]=PchipInterpolator(at,fall)(self.stations)
        self.kd=cKDTree(xy)
    def where(self,xy):
        close,index=self.kd.query(xy)
        stride=np.diff(self.points,axis=0)
        at=[]
        gap=[]
        for shift in [-1,0]:
            i=np.clip(index+shift,0,len(stride)-1)
            v=stride[i]
            d=xy-self.points[i,:2]
            fraction=np.clip(np.sum(d*v[:,:2],axis=1)/np.sum(v[:,:2]**2,axis=1),0.,1.)
            pos=self.points[i]+v*fraction[:,None]
            gap.append(np.linalg.norm(xy-pos[:,:2],axis=1))
            if self.name=='basalt':
                side=self.right[i]+(self.right[i+1]-self.right[i])*fraction[:,None]
                pos[:,2]+=np.sum((xy-pos[:,:2])*side[:,:2],axis=1)*side[:,2]
            at.append(pos[:,2])
        return np.minimum(*gap),np.where(gap[0]<gap[1],at[0],at[1])
    def height(self,xy,ground):
        d,z=self.where(xy)
        return np.where(d<self.width-.075,np.maximum(z,ground),ground)
    def surface(self,plans,clear):
        w=self.width;edge=w+self.gutter
        t=self.stations
        p=self.points
        n=self.right
        # Populate the centre vegetation mask, leaving the opposite side
        # of the street and existing back gardens untouched.
        polygon=np.r_[p+n*(edge+.894),(p-n*(edge+.894))[::-1]]
        cv2.fillPoly(clear,[np.round(polygon[:,:2]+1023.5).astype('i')],1)
        exposed=self.name in ('oyster','pass','crest')
        for a in range(0,len(t)-1,49):
            b=min(a+49,len(t)-1)
            block=slice(a,b+1)
            origin=p[(a+b)//2]
            rel=(p[block]-origin).copy()
            if a:rel[0]+=(rel[0]-rel[1])*.022
            if b<len(t)-1:rel[-1]+=(rel[-1]-rel[-2])*.022
            model=Shape()
            proxy=Shape()
            def layer(m,material,color,x,y,z,q,up=(0.,0.,1.)):
                band(m,material,color,rel,n[block],t[block],x,y,z,q,up)
            layer(model,106,ASPHALT,-w,0.,w,0.)
            layer(proxy,106,ASPHALT,-edge,.017,edge,.017)
            target=Plot(plans,self.ward,origin)
            for sign in (-1,1):
                x=w*sign;y=edge*sign
                depth=1.1 if exposed else .618
                layer(model,81,ROADSTONE,x,-.01,y,-.069)
                if self.name!='basalt':
                    layer(model,81,GREY,y,-.066,y,-depth,n[(a+b)//2]*sign)
                if exposed:
                    layer(proxy,81,GREY,y,.016,y,-.95,n[(a+b)//2]*sign)
                    layer(model,-120,WHITE,x-.36*sign,.012,x-.252*sign,.012)
            if exposed:layer(model,81,GREY,-edge,-1.1,edge,-1.1,(0.,0.,-1.))
            for j in range(a,b):
                if t[j]<7. or t[-1]-t[j]<6.:continue
                if self.name=='basalt' and not 22.2<t[j]<34.5:continue
                if j%9<5:model.strut(-120,SAFETY,p[j]-origin+[0,0,.017],p[j+1]-origin+[0,0,.017],.119,.018)
            if self.name=='basalt':
                self.lower_fork(model,proxy,rel,n[block],t[block],origin[2])
            target.put(model)
            target.put(proxy,k=11,flag=1,hard=False)
        if exposed:self.furniture(plans)
        if self.name in ('pass','crest'):self.viaduct(plans)

    def lower_fork(self,model,proxy,centre,axis,t,origin_z):
        """Join both wheel tracks across the staggered, banked fork."""
        pick=(t>=21.6)&(t<43.5)
        if np.count_nonzero(pick)<2:return
        s=t[pick]
        side=-axis[pick].copy()
        inside=centre[pick]+side*self.width
        side[:,2]=0.
        a=inside
        for j,distance in enumerate(QUAY_SPAN[1:],1):
            b=inside+side*distance
            b[:,2]=np.interp(s,QUAY_SHOULDER[:,0],QUAY_SHOULDER[:,j])-origin_z
            # Keep the worn asphalt continuous under both lines of
            # traffic. Only the drainage margin is paved in stone.
            mat,shade=(106,ASPHALT) if distance<5. else (81,ROADSTONE)
            span=distance-QUAY_SPAN[j-1]
            direction=(b-a)/span
            band(model,mat,shade,a,direction,s,.0,.0,span,.0)
            band(proxy,mat,shade,a,direction,s,.0,.017,span,.017)
            a=b

    def viaduct(self,plans):
        # Hammerhead bearings on two battered concrete shafts. The footing
        # depth includes a buried toe on the falling side of the ravine.
        t=self.stations
        for at in np.arange(11.,t[-1]-5.,13.1):
            i=min(len(t)-1,int(np.searchsorted(t,at)))
            pivot=self.points[i]
            right=self.right[i]
            length=7.1
            if self.name=='pass' and 62.<at<315.:length=26.4
            m=Shape()
            m.block(81,ROADSTONE,0.,0.,-1.495,1.46,8.72,.83)
            m.block(91,STEEL,0.,0.,-1.132,1.38,8.38,.177)
            for sign in (-1,1):
                m.block(81,GREY,0.,sign*1.957,-length*.5-1.,1.244,1.494,length)
                m.strut(81,ROADSTONE,[0.,sign*1.95,-3.784],[0.,sign*3.78,-1.67],1.102,1.065)
                m.block(81,ROADSTONE,0.,sign*1.957,-2.02,1.372,1.688,.46)
            site=Plot(plans,self.ward,pivot,atan2(-right[0],right[1]))
            site.put(m)
            site.put(m,k=11,flag=1,hard=False)

    def furniture(self,plans):
        # Steel parapet with an edge beam on the raised portions, not
        # across the town or market entrances.
        t=self.stations
        for side in (-1,1):
            start=16. if self.name=='oyster' else 9.
            length=14. if self.name=='oyster' else 11.
            stations=np.linspace(start,t[-1]-length,ceil((t[-1]-length-start)/3.85)+1)
            posts=sample(self.points+self.right*((self.width+self.gutter-.162)*side),t,stations)
            for a,b in zip(posts,posts[1:]):
                m=Shape()
                v=b-a
                m.block(91,STEEL,0.,0.,.296,.156,.13,1.298)
                m.block(-120,SAFETY,0.,0.,.886,.18,.164,.11)
                for h in [.47,.68]:
                    m.strut(91,MIST,[0.,0.,h],v+[.0,.0,h],.124,.13)
                m.strut(81,GREY,[0.,0.,-.24],v+[.0,.0,-.24],.49,.52)
                Plot(plans,self.ward,a).put(m)

@lru_cache(None)
def patch(name):
    return Patch(name,*TIES[name])

def landing_z(grid,xy,surface):
    if grid in ('west','hill'):
        strip=patch('crest' if grid=='west' else 'pass')
        dist,z=strip.where(xy)
        return np.where(dist<strip.width-.05,z,surface)
    for key,regions in [('G2B',['basalt']),('oyster',['oyster']),('stone',['stone'])]:
        if key!=grid:continue
        for name in regions:surface=patch(name).height(xy,surface)
    return surface

def roadside(r,station,side,margin=.12):
    at=max(0,int(np.searchsorted(r.s,station,side='right'))-1)
    return r.at(station)+r.axes[at]*(r.edge-margin)*side+[0.,0.,.071]

def fork_returns(raw,models,road,table,used):
    """End the pavement at the outside of the fork.

    The first road section used to continue both sidewalks (including
    their vertical faces and paint) across the diagonal through lane.
    Keep the first two stations as a dropped, tapered start. The authored
    strip stores metres along the road in U, even on the 1.34 m overlap.
    """
    anchor=road.coords[6]
    moved=set()
    for record in table:
        base=record[[9,17,13]]
        if np.linalg.norm(base-anchor)>.12:continue
        model,mat=record.view('<i4')[:2]
        if mat not in (81,82,120):continue
        if not np.allclose(record[6:18].reshape(3,4)[:,:3],np.eye(3)):continue
        start,nv=models[model]
        v=np.frombuffer(raw,'<f4',11*nv,start).reshape(nv,11)
        # The paint mesh also contains struts for the centre dashes.
        # Apply changes to band vertices only.
        if nv<48:continue
        expected=np.repeat(road.s[:12],2)
        for k in range(0,96 if mat==81 else 48,24):
            band=v[k:k+24]
            assert len(band)==24 and np.allclose(band[:,9],expected,atol=.008)
            a,b=band[2:4][:,[0,2,1]]+base
            d=road.axes[1]
            offsets=np.array([a-road.coords[1],b-road.coords[1]])
            lateral=offsets@d
            assert np.all((abs(lateral)>road.half-.41)&(abs(lateral)<road.edge+.02))
            # The two sides of the fork are oblique. A symmetrical cut
            # would remove the western wheel support of the old harbour
            # road. Keep that return flush at its original second station.
            stations=(3.34,road.s[1]) if lateral.mean()>0. else (5.872,7.382)
            for j,s in enumerate(stations):
                span=0 if s<=road.s[1] else 1
                u=(s-road.s[span])/(road.s[span+1]-road.s[span])
                axis=road.axes[span]*(1.-u)+road.axes[span+1]*u
                shift=offsets[:,2].copy()
                if not j and mat!=120:shift-=.081
                edge=road.at(s)+axis*lateral[:,None]-base
                edge[:,2]+=shift
                band[j*2:j*2+2,:3]=edge[:,[0,2,1]]
                band[j*2:j*2+2,9]=s
        assert model not in used
        used.add(model)
        moved.add(int(mat))
    return moved

def relocate(path,links,proof):
    # Preserve all components of the lamp, including its illuminated
    # head. Do not erase an entire scenery page to clear one kerb return.
    row=Batch()
    objects=[]
    for name,distance,style in [('west',17.,'marker'),('basalt',21.,'marker'),
                                ('viaduct',14.,'marker'),('viaduct',23.,'light')]:
        r=links[name]
        side=r.coast
        form=bollard(side) if style=='marker' else streetlight(side)
        for mesh,material in row.family(name+'_'+style,lambda:form):
            for direction in (-1,1):
                source=roadside(r,0.,direction)
                target=roadside(r,distance,direction,.36 if style=='light' else .218)
                turn=heading(cross(r.cross(0.)))-heading(cross(r.cross(distance)))
                objects.append((name+'_'+style,direction,mesh,material,source,target,-turn))
    raw=bytearray(packed(path))
    count,pages=struct.unpack_from('<ii',raw)
    offset=8
    match={}
    mesh_data=[]
    uses=np.zeros(count,int)
    returns=set()
    moved=set()
    for key in range(count):
        start=offset
        nv,nt=struct.unpack_from('<ii',raw,offset)
        mesh_data.append((offset+8,nv))
        offset+=8+nv*44+nt*4
        for index,part in enumerate(row.meshes):
            if offset-start==len(part) and raw[start:offset]==part:
                match[index]=key
    expected=set(range(len(objects)))
    with (proof/'poles.tsv').open('w') as f:
        for i in range(pages):
            kind,u,v,page,n=struct.unpack_from('<5i',raw,offset)
            offset+=20
            rows=np.frombuffer(raw,'<f4',count=22*n,offset=offset).reshape(n,22)
            bits=rows.view('<i4')
            offset+=88*n
            np.add.at(uses,bits[:,0],1)
            if kind!=10:continue
            if abs(u-2334)<120 and abs(v-2494)<120:
                moved.update(fork_returns(raw,mesh_data,links['basalt'],rows,returns))
            for j in sorted(expected):
                label,way,mesh,material,source,dest,spin=objects[j]
                candidates=np.flatnonzero(bits[:,0]==match[mesh])
                if not len(candidates):continue
                gap=np.linalg.norm(rows[candidates][:,[9,17,13]]-source,axis=1)
                for k in candidates[gap<.03]:
                    record=rows[k]
                    expected.remove(j)
                    # Rotate the two horizontal rows of the stored affine
                    # transform. The mesh data has Y up, the map Z up.
                    c,s=np.cos(np.radians(spin)),np.sin(np.radians(spin))
                    hx=record[6:9].copy();hy=record[14:17].copy()
                    record[6:9]=c*hx-s*hy
                    record[14:17]=c*hy+s*hx
                    record[[9,17,13]]=dest
                    print(label,way,material,*source.round(4),*dest.round(4),sep='\t',file=f)
    assert offset==len(raw)
    assert moved=={81,82,120} and all(uses[k]==1 for k in returns),moved
    assert not expected,[(objects[k][0],objects[k][1],objects[k][3]) for k in sorted(expected)]
    store(path,raw)

def harbour_fill(path,proof):
    """Keep the south-east approach embankment under the old junction.

    At the split both meshes had a grass surface. The 4 m fill cut
    across the 2 m asphalt on the east branch. Cap only the new cells
    against the city survey, retaining the old road and walkable verge.
    Heights in metres, X from 2332 to 2344 inclusive, Y along the quay.
    """
    levels=np.asarray([
        [14.220,14.037,13.495,13.249], # 2488
        [14.004,13.660,13.300,13.207],
        [13.782,13.554,13.248,13.201],
        [13.716,13.332,13.201,12.945],
        [13.491,13.172,12.945,12.945],
        [13.400,13.074,12.945,12.946],
        [13.019,13.034,12.924,13.880],
        [12.824,12.972,13.686,14.976]]) # 2516
    raw=bytearray(packed(path))
    cells=np.frombuffer(raw,'u1').reshape(3073,3073,8)
    i,j=(2332+5120)//4,(2488+5120)//4
    subset=cells[j:j+len(levels),i:i+levels.shape[1],:]
    h=subset[:,:,:2].view('<i2')[:,:,0]
    changed=np.minimum(h,np.floor((levels-.216)*50.).astype('<i2'))
    edits=np.argwhere(changed<h)
    if not len(edits):return
    assert np.all(subset[:,:,2][changed<h]==102)
    assert np.max(h-changed)<=34
    with (proof/'harbour.tsv').open('w') as f:
        for v,u in edits:
            print(2332+u*4,2488+v*4,h[v,u]/50.,changed[v,u]/50.,levels[v,u],sep='\t',file=f)
    h[:]=changed
    store(path,raw)

def retail_forecourt(plans):
    """Join the two parking rows to the lowered walk on their north edge.

    The old concrete tongues ran down to bare soil and left half a metre
    before the high paving. The new apron laps the ends and meets the
    lowered kerb, leaving the stall markings and wheel stops in place.
    """
    for centre,count in ((2228.5,15),(2310.5,6)):
        for index in range(count):
            site=Plot(plans,31,[centre+index*4.,836.1,7.45])
            start=-2. if index else -1.75
            end=2. if index+1<count else 1.75
            a=Shape()
            # A shallow fall from the tiled walk, with flush cast-iron
            # grates in alternate joints. Never put a lip in the tyre path.
            def corner(u,v):
                return (u,v,.0104*v)
            apron=srgb(('b6ae9e','aca697','b0a99a')[index%3])
            depth=2.584
            a.face(81,apron,[corner(start,0),corner(end,0),corner(end,depth),corner(start,depth)])
            a.face(81,ROADSTONE,[corner(start,0),(start,0,-.206),(end,0,-.206),corner(end,0)])
            for side in (start,end):
                if abs(side)>1.8:continue
                a.face(81,ROADSTONE,[corner(side,0),corner(side,depth),(side,depth,-.206),(side,0,-.206)],
                       normal=(np.sign(side),0,0))
            if index:
                a.strut(-81,GREY,(start,0,.003),(start,depth,.03),.023,.004)
                if index%2:
                    a.block(-91,DARK,start,1.739,.02,.344,.739,.013)
                    for j in range(10):
                        a.block(-91,STEEL,start,1.425+j*.07,.028,.312,.028,.011)
            site.put(a)

def ramp_parking(plans,mask):
    """Pave the relocated bays outside the parapet at both bridgeheads.

    Local Y points out towards the through street. The first and last
    strips fall back to the old grade. The middle strip carries the
    wheel loads and the worn stall paint, clear of both guard beams.
    """
    # The original gravel stalls are meshes, each with its own collision.
    # Retire their centre samples where the S1 lanes replaced the stalls.
    # The remaining mask follows the paved shoulders below.
    for x,y in ((1436.968,206.937),(1438.867,202.949),
                (2369.335,108.325),(2373.204,108.979),(2376.868,109.62),(2381.31,111.01)):
        cv2.circle(mask,(int(x)+1024,int(y)+1024),2,1,-1)
    for centre,yaw,count,width,slope,back,front in (
            ((2376.84,109.81,8.934),11.31,4,3.082,.0137,-.153,-.204),
            ((1433.32,213.72,8.381),-61.39,1,3.58,-.019,.239,-.174),
            ((1438.86,197.88,7.963),-68.96,1,3.42,-.023,.207,-.174)):
        site=Plot(plans,31,centre,np.deg2rad(yaw))
        a=Shape()
        # A crossfall keeps water off the footway. At the western
        # entrance the access road climbs towards the visitor parking.
        rise=.025 if back>0. else -.004
        reach=width*count*.5+.123
        ends=[-3.52,-2.65,2.41]
        levels=[front,-2.65*rise,2.41*rise]
        widths=[reach]*3
        if back>.22:
            # On the high side the old shoulder rises sooner on the
            # left. Ease the grade before the grass reaches the paint.
            ends[2:]=[1.58,2.41]
            levels[2:]=[1.58*rise,.123]
            widths.append(reach)
        if back>0.:
            # Both shoulders of the west approach rise above the bay.
            # Flare the turning apron towards the road. Its last strip
            # sinks into the existing paved shoulder past the grass.
            ends.extend([3.78,4.94,6.13,6.92])
            levels.extend([.274 if back>.22 else .174,back+.034,back+.022,back-.041])
            widths.extend([reach+.12,reach+.46,reach+.81,reach+.96])
        else:
            ends.append(4.9)
            levels.append(back)
            widths.append(reach)
        left=[(-w,y) for w,y in zip(widths,ends)]
        right=list(zip(widths,ends))
        rim=np.array([site.at(x,y)[:2] for x,y in left+right[::-1]])
        cv2.fillPoly(mask,[np.round(rim+1023.5).astype('i')],1)
        def point(x,y,h=0.):
            return (x,y,x*slope+np.interp(y,ends,levels)+h)
        shade=srgb('908d83')
        for lo,hi,start,end in zip(ends,ends[1:],widths,widths[1:]):
            a.face(81,shade,[point(-start,lo),point(start,lo),
                             point(end,hi),point(-end,hi)])
            for edge in (-1.,1.):
                x0,x1=edge*start,edge*end
                a.face(81,ROADSTONE,[point(x0,lo),point(x1,hi),
                                      point(x1,hi,-.35),point(x0,lo,-.35)],
                       normal=(edge,0,0))
        for y,radius in ((ends[0],widths[0]),(ends[-1],widths[-1])):
            a.face(81,ROADSTONE,[point(-radius,y),point(radius,y),
                                  point(radius,y,-.35),point(-radius,y,-.35)],
                   normal=(0,np.sign(y),0))
        for j in range(count+1):
            x=(j-count*.5)*width
            for low,high in ((-2.558,-1.51),(-1.465,1.082),(1.145,2.35)):
                # Paint follows the apron, including the change of grade.
                cuts=[low]+[step for step in ends if low<step<high]+[high]
                for begin,end in zip(cuts,cuts[1:]):
                    a.strut(-120,WHITE,point(x,begin,.005),point(x,end,.005),.078,.006)
            for direction in (-1.,1.):
                if 0<=j+.5*direction<=count:
                    a.strut(-120,WHITE,point(x,-2.544,.005),
                            point(x+.478*direction,-2.544,.005),.073,.006)
            if j%2==0:
                inset=x+(.33 if j<count else -.33)
                # Flush grate and inset joint, no invisible tyre stops.
                a.strut(-91,DARK,point(inset-.264,-2.364,.005),
                        point(inset+.264,-2.364,.005),.21,.009)
                for u in np.linspace(inset-.244,inset+.244,10):
                    a.strut(-91,STEEL,point(u,-2.465,.011),point(u,-2.265,.011),.021,.006)
        site.put(a)

def bridge_plates(plans):
    """Seal the skew joints between a square bridge and its curved ramps.

    The surveyed road ends have up to 22 cm of daylight in one wheel
    track. Both traffic directions retain their original deck height
    and both abutments retain the old towers, rails and road numbers.
    """
    for x,length in ((982.,.264),(1166.,.658)):
        joint=Plot(plans,15,np.array([x,-69.,4.27]))
        a=Shape()
        a.block(91,STEEL,0.,0.,-.069,length,8.27,.154)
        for y in (-3.28,-2.06,-.84,.84,2.06,3.28):
            for sign in (-1,1):
                a.drum(-91,GREY,sign*(length*.5-.058),y,.01,.031,.008,6)
        a.block(-91,DARK,0.,0.,.01,.04,8.247,.008)
        joint.put(a)
    # A much narrower longitudinal seam on the elevated city ramp is
    # on the dividing line between two prefabricated deck sections.
    # Keep the wearing strip under the painted line and the guardbeam.
    p0=np.array([2311.96851,382.77118,19.27242])
    p1=np.array([2313.93457,400.98538,19.27242])
    joint=Plot(plans,31,(p0+p1)*.5)
    a=Shape()
    a.strut(106,ASPHALT,p0-joint.p-[0,0,.038],p1-joint.p-[0,0,.038],.218,.09)
    joint.put(a)

def city_carriageways(mask,proof):
    """Keep the original winding strips clear of the later brush layers.

    The city traffic grid follows the wheels, with gaps along the kerb
    and between diverging lanes. Use the actual paving triangles instead.
    Only the ground-level Roadbed pages in Union are relevant. In
    particular this leaves vegetation under the elevated decks alone.
    """
    from inventory import load
    from atlas import DATA
    _,models,pages=load(DATA/'Union')
    with (proof/'carriageways.tsv').open('w',encoding='utf-8') as out:
        for page,(kind,x,y,records) in enumerate(pages):
            if kind!=5:continue
            for index,row in enumerate(records):
                model,finish=row[:2].view('<i4')
                if finish!=28 or model<0 or row[2]<=0.:continue
                vertices,faces=models[model]
                placement=row[6:].reshape(4,4)[[0,2]]
                xy=vertices[:,:3]@placement[:,:3].T+placement[:,3]
                cells=np.rint(xy+1023.5).astype(np.int32)
                for triangle in cells[faces]:
                    cv2.fillConvexPoly(mask,triangle,1)
                print(page,index,model,x,y,len(faces),file=out,sep='\t')

def surfaces(dest,proof):
    from roadbook import arms
    links=arms(dest)
    harbour_fill(dest/'Terrain.rdg',proof)
    relocate(dest/'Roads.rdg',links,proof)
    old=packed(dest/'Clearance.bin')
    mask=np.unpackbits(np.frombuffer(old,'u1'),bitorder='little').reshape(4096,4096)
    city_carriageways(mask,proof)
    contents=Plans(dest,proof,'ZZLandings')
    for name in TIES:patch(name).surface(contents,mask)
    bridge_plates(contents)
    retail_forecourt(contents)
    ramp_parking(contents,mask)
    contents.end()
    from bridgeworks import restore
    restore(dest,proof)
    store(dest/'Clearance.bin',np.packbits(mask,bitorder='little').tobytes())

