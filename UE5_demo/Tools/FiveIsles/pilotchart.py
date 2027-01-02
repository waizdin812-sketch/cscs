"""Close approach charts for the wrist map and for the M key.

Each 512 m tile is in the original camera datum. Work from the installed
surface, accepted plot and front ledgers, and the measured road sections.
Pack the small PNGs so entering a harbour opens one file, not a directory.
The central 8 x 8 sheets keep their own survey and are never resampled.
"""
import sys,math,struct,zlib,csv
from pathlib import Path
from collections import defaultdict
import cv2
import numpy as np
from districts import DIST
from land import ORIGIN,PITCH
from routes import DOCKS,arterials,ports
from wardplots import loadplan
from flights import RISE
from northarc import airxy,AXIS
import airside
from atlas import frame
from walklinks import SETTS,BOARD,END

EDGE=24
SPAN=512
BAND=4
FIRST=-ORIGIN//SPAN-2
assert (FIRST,ORIGIN)==(8,-5120)
MAGIC=0x314D3549
def decode(name):return zlib.decompress(name.read_bytes()[12:])
def ink(hexcode):
    a=bytes.fromhex(hexcode)
    return (*a[2::-1],255)
FAR=ink('132838')
SURF=ink('214253')
BASE=ink('2d4b45')
SAND=ink('655a4a')
HIGHLAND=ink('546269')
FEN=ink('36514b')
BEACH=ink('786e59')
ROCK=ink('494e56')
SNOW=ink('819397')
BANK=ink('47565a')
ROAD=ink('62717d')
LINE=ink('b8c5c9')
DIVIDE=ink('e3bc72')
TRAIL=ink('967d5b')
ALLEY=ink('74878b')
PORT=ink('817467')
BORDER=ink('354b52')
LIGHT=ink('cfdae1')
TUNNEL=ink('8ec4ca')
ENTRANCE=ink('f4d390')
GARDEN=ink('264237')

def bounds(xy,extra):
    a=np.floor((xy.min(0)-extra-ORIGIN)/SPAN).astype('i').clip(0,EDGE-1)
    b=np.floor((xy.max(0)+extra-ORIGIN)/SPAN).astype('i').clip(0,EDGE-1)
    for y in range(a[1],b[1]+1):
        for x in range(a[0],b[0]+1):yield y*EDGE+x

def vec(theta):
    return np.array(((math.cos(theta),math.sin(theta)),(-math.sin(theta),math.cos(theta))))

def rectangle(xy,a,width,depth):
    return np.array([[-.5,0.],[.5,0.],[.5,1.],[-.5,1.]])*[width,depth]@vec(a)+xy

def houses(floors,out,streetbook=None):
    # Front-edge centre is not the centre of the house. Use the exterior
    # surface including the two exterior walls, excluding plot clearance.
    indexed={}
    with floors.open() as f:
        next(f)
        for row in csv.reader(f,delimiter='\t'):
            number=int(row[0]);level=int(row[9])
            if number not in indexed:
                assert level==0,(number,level)
                point=np.array(row[3:5],float)
                yaw,w,d=map(float,row[6:9])
                assert 4.5<w<89 and 4.5<d<89
                indexed[number]=[rectangle(point,yaw,w,d),1]
            else:indexed[number][1]=max(indexed[number][1],level+1)
    # Operational airfield buildings have their own spans and are absent
    # from the register of ordinary residential and commercial floors.
    def airhall(number,centre,angle,width,depth,height):
        front=np.asarray(centre)+np.array([0.,-depth*.5])@vec(angle)
        assert number not in indexed
        indexed[number]=[rectangle(front,angle,width,depth),height/RISE]
    for j,u in enumerate(airside.HANGARS):
        airhall(9652+j,airxy(u,263.),AXIS,*airside.dimensions(j<2))
    airhall(9658,airxy(*airside.TOWER),AXIS,7.36,8.98,RISE*10)
    for j,(x,y,yaw,w,d,h) in enumerate(airside.HALLS):
        airhall(9660+j,np.array(DIST[65].point[:2])+[x,y],yaw,w,d,h)
    # New lanes have a separate, per-address ledger. Their yaw is
    # recorded in degrees, unlike the ordinary per-storey ledger.
    if streetbook:
        with (streetbook/'fronts.tsv').open() as stream:
            for row in csv.DictReader(stream,delimiter='\t'):
                n=int(row['code'])
                xy=np.array([row['east'],row['south']],float)
                yaw=math.radians(float(row['yaw']))
                corners=rectangle(xy,yaw,float(row['width']),float(row['depth']))
                tiers=int(row['floors'])
                if n in indexed:
                    assert np.max(np.abs(indexed[n][0]-corners))<.031 and indexed[n][1]==tiers,n
                indexed[n]=[corners,tiers]
    # Centimetres and winding agree with Lanwan/Relief/Blocks.bin.
    with (out/'Fronts.bin').open('wb') as stream:
        stream.write(struct.pack('<ii',MAGIC,len(indexed)))
        for number,(q,count) in sorted(indexed.items()):
            xy=np.rint(q*100).astype('<i4')
            assert np.max(np.abs(xy))<717000
            stream.write(struct.pack('<ii',number,round(count*RISE+.38)))
            stream.write(xy.tobytes())
    return indexed

class Surface:
    def __init__(self,folder):
        raw=np.frombuffer(decode(folder/'Terrain.rdg'),'u1').reshape(3073,3073,8)
        self.mat=raw[:,:,2].copy()
        self.k=raw[:,:,7].copy()
        self.z=raw[:,:,:2].copy().view('<i2')[:,:,0].astype('f')*.02
        self.banks=np.array([FAR]*256,'f')
        for i,c in ((98,ROCK),(100,HIGHLAND),(101,BEACH),(102,BASE),(103,ROCK),(104,FEN),(105,SAND)):
            self.banks[i]=c
        self.z[self.mat==0]=-21.
        self.tones=self.banks[self.mat].copy()
        self.tones[(self.z>275.)&(self.mat==103)]=SNOW
        q=np.clip(self.z,-3.,400.)
        y,x=np.gradient(q/PITCH)
        self.shade=np.rint(36.*(x+y)/np.sqrt(1.+x*x+y*y)).astype('i2')
        self.layers=defaultdict(list)
        self.detailed=set()
    def line(self,order,points,stroke,width=0.,local=False):
        xy=np.asarray(points,float)
        assert xy.ndim==2 and xy.shape[1]==2
        for key in bounds(xy,width+4):
            self.layers[key].append((order,xy,stroke,width))
            if local:self.detailed.add(key)
    def fill(self,key,origin):
        scale=2 if key in self.detailed else 1
        n=SPAN*scale
        u=(key%EDGE)*128;v=(key//EDGE)*128
        centre=FIRST<=key//EDGE<FIRST+8 and FIRST<=key%EDGE<FIRST+8
        def sample(img,mode=cv2.INTER_LINEAR):
            patch=img[v:v+129,u:u+129]
            # Border samples are shared. Half a pixel places the outside
            # edges at the positions used to clip the rotating HUD quad.
            a=np.zeros((2,3),'f')
            a[0,0]=a[1,1]=1./(scale*PITCH)
            a[:,2]=.5/(scale*PITCH)
            return cv2.warpAffine(patch,a,(n,n),flags=mode|cv2.WARP_INVERSE_MAP)
        z=sample(self.z)
        mat=sample(self.mat,cv2.INTER_NEAREST)
        beach=(z>.0)&(z<1.64)
        sea=z<.0
        base=sample(self.tones)
        base[beach]=SAND
        base[sea]=FAR
        base[(z>-.78)&sea]=SURF
        shade=sample(self.shade)
        delta=np.clip(shade,-25,25).astype('i2')
        # Tiny contour accents are broken over the ocean and flat streets.
        tiers=(np.remainder(z,10.)<.26)&(np.abs(shade)>4)
        delta[tiers]-=9
        delta[sea]=0
        base[:,:,:3]+=delta[:,:,None]
        if centre:
            # Only paint newly raised land over the legacy sheet.
            base[:,:,3]=np.where((mat>0)&(z>.14),255.,0.)
        img=base.clip(0,255).astype('u1')
        for _,xy,col,width in sorted(self.layers.get(key,()),key=lambda p:p[0]):
            px=np.rint((xy-origin)*scale-.5).astype('i')
            if width<=0:cv2.fillPoly(img,[px],col,lineType=cv2.LINE_AA)
            else:cv2.polylines(img,[px],False,col,max(1,round(scale*width)),lineType=cv2.LINE_AA)
        if centre and img[:,:,3].max()==0:return None
        return img
    def roads(self,folder):
        # Keep previously untouched centre tiles transparent. Only the
        # pavement and shoulders built by tieins cross that older survey.
        if (folder/'Highways.bin').is_file():
            from tieins import TIES,patch
            for approach in TIES:
                deck=patch(approach)
                half=deck.width
                xy=deck.points[:,:2]
                for i in range(0,len(xy)-1,48):
                    part=xy[i:i+49]
                    self.line(30,part,BORDER,2.*(half+deck.gutter)+1.11,True)
                    self.line(31,part,LINE,2.*half+.721)
                    self.line(32,part,ROAD,2.*half-.437)
                if approach in ('crest','pass'):
                    for j in range(0,len(xy)-1,22):self.line(33,xy[j:j+12],DIVIDE,.425)
        strips=defaultdict(list)
        types={q.name:q.kind for q in arterials()+ports()}
        with (folder/'Roads.tsv').open() as f:
            for row in csv.reader(f,delimiter='\t'):
                strips[row[0]].append(list(map(float,row[1:])))
        for name,p in strips.items():
            pts=np.array(p)
            width=float(p[0][-1]);kind=types[name]
            if kind=='tube':
                for j in range(0,len(pts)-1,4):
                    self.line(33,pts[j:j+3,:2],TUNNEL,2.5)
                for end in (pts[:5],pts[-5:]):self.line(34,end[:,:2],ROAD,width)
                continue
            # Do not put the bounding box of a mountain pass in every tile.
            for j in range(0,len(pts)-1,23):
                chain=pts[j:j+24,:2]
                self.line(30,chain,BORDER,width+2.77)
                self.line(31,chain,LINE,width+.791)
                self.line(32,chain,ROAD if width>5.85 else TRAIL,width-.592)
            for j in range(0,len(pts)-1,3):
                if width>6.04:self.line(33,pts[j:j+2,:2],DIVIDE,.48)
        for name,(x,y,_,deg) in DOCKS.items():
            vehicle=name in ('southwest','coconut')
            length,breadth=(37.,19.) if vehicle else (24.,10.)
            angle=math.radians(deg)-math.pi*.5
            quay=np.array([x,y])
            self.line(34,rectangle(quay,angle,breadth,length),PORT,local=True)
            if vehicle:self.line(35,rectangle(quay,angle,9.2,length),ROAD)
            for sign in (-1,1):
                rim=np.array([[sign*(breadth*.5-.47),.39],[sign*(breadth*.5-.47),length-.63]])
                self.line(35,rim@vec(angle)+quay,LINE,.437)
            self.dot(36,(x,y),4.29,PORT)
            self.dot(37,(x,y),2.75,ENTRANCE)
        # A taxiway parallels the runway. Ground markings are in the
        # flight-line frame, including both separate helicopter circles.
        self.line(23,rectangle(airxy(-78.,96.),AXIS,950.,240.),ALLEY,local=True)
        self.line(24,rectangle(airxy(.0,79.5),AXIS,1630.,17.),ROAD)
        self.line(25,[airxy(-815.,88.),airxy(815.,88.)],DIVIDE,.82)
        for x in airside.EXITS:
            self.line(24,rectangle(airxy(x,22.5),AXIS,17.,65.),ROAD)
            self.line(25,[airxy(x,22.5),airxy(x,88.)],DIVIDE,.82)
        for x,y in airside.HELIPADS:
            self.dot(26,airxy(x,y),23.33,BORDER)
            angles=np.arange(41)*math.pi/20
            self.line(27,[airxy(x+17.64*math.cos(a),y+17.64*math.sin(a)) for a in angles],LINE,1.06)
            for s in (-1,1):
                u=x+5.64*s
                self.line(28,[airxy(u,y-8.1),airxy(u,y+8.1)],DIVIDE,1.89)
            self.line(28,[airxy(x-5.64,y),airxy(x+5.64,y)],DIVIDE,1.97)
        marks=np.array([airxy(-840,0),airxy(840,0)])
        self.line(31,marks,BORDER,47.4,True)
        self.line(32,marks,ROAD,45.7)
        for i in range(-800,801,60):self.line(33,[airxy(i,0),airxy(i+31,0)],LIGHT,1.3)
        for i in (-1,1):
            self.line(33,[airxy(-821,i*21.1),airxy(821,i*21.1)],LIGHT,.86)
            for j in range(-5,6):
                self.line(33,[airxy(i*792,j*3.6),airxy(i*826,j*3.6)],LIGHT,1.63)
    def dot(self,num,pos,r,c):
        dirs=np.arange(10)*math.pi*.2
        self.line(num,np.column_stack((np.cos(dirs),np.sin(dirs)))*r+pos,c)

    def laybys(self,selection,buildings):
        # The ground belongs to the landscape survey. Narrow access
        # drives and front walks are visible on the close approach tiles.
        from caravan import lots
        from verges import app_width
        total=0
        for site in lots(selection):
            lot=site.lot
            origin=lot.xy(.0,lot.start)
            u=lot.axes[1]
            w,d=lot.size
            top=PORT if lot.elevated or site.coast in ('W','S') else ROAD
            self.line(18,rectangle(origin,lot.yaw,w,d),BANK,local=True)
            self.line(19,rectangle(origin+.4*u,lot.yaw,w-.8,d-.8),top)
            throat=np.array([lot.xy(.0,lot.edge-.36),origin+.336*u])
            width=app_width(lot)*2.
            self.line(20,throat,BORDER,width+.75)
            self.line(21,throat,PORT if lot.elevated else ALLEY,width)
            for house in site.doors:
                actual=buildings[house.key][0]
                expected=house.box()@lot.axes+origin
                # Each measured corner must agree irrespective of winding.
                diff=expected[:,None,:]-actual[None,:,:]
                assert np.linalg.norm(diff,axis=2).min(axis=1).max()<.033,house.key
                points=np.array([(.0,.0),*site.approach(house),house.at(house.entry,-.14)])
                self.line(23,points@lot.axes+origin,LINE,1.187)
                total+=1
        print('approach paths',total)

    def stops(self,folder):
        # Open galleries and pavilions don't have an indoor floor to
        # select. Trace their accessible decks and the path to the kerb.
        from headlands import PLAN
        from coasthouses import PITCHES
        from roadbook import arms,read_rows
        sites={int(row[1]):row for row in read_rows(folder/'Directory.tsv') if row[0]=='site'}
        stops=tuple(q for q in PLAN+PITCHES if q.address in sites)
        if not stops:return
        links=arms(folder)
        for q in stops:
            row=sites[q.address]
            assert row[4]==q.title
            r=links[q.key]
            along=r.cross(q.chain)*q.side
            a=math.atan2(-along[0],along[1])
            start=r.at(q.chain)[:2]+along*r.edge
            first=start+along*q.ramp
            self.line(19,rectangle(first,a,q.width+.4,q.depth+.4),BORDER,local=True)
            self.line(20,rectangle(first+along*.37,a,q.width-.55,q.depth-.65),
                      PORT if q.piled else ALLEY)
            self.line(21,[start-.154*along,first+along*.43],LINE,5.196)
            point=np.asarray(row[5:7],float)
            offset=vec(a)@(point-first)
            assert abs(offset[0])<q.width*.5 and .0<=offset[1]<q.depth,(q,offset)
            self.line(22,[first,first+along*1.173,point],LIGHT,1.032)
            self.dot(40,point,1.76,ENTRANCE)
        from walkspan import NUMBER,NAME,STREET,ENTRY,WIDTH,section
        if NUMBER in sites:
            pin,theta,reach=section(links[STREET])
            u,v=vec(theta)
            row=sites[NUMBER]
            assert row[4]==NAME
            spot=np.asarray(row[5:7],float)
            assert np.linalg.norm(spot-(pin[:2]+(reach+3.758)*u-1.464*v))<.05
            for side in (-1.,1.):
                base=pin[:2]+side*u*reach
                ledge=base+side*u*3.89
                self.line(36,rectangle(ledge-3.02*v,theta,5.04,6.04),PORT,local=True)
                walk=[base-v*ENTRY-u*(side*2.399),base-v*ENTRY,base,ledge]
                self.line(37,walk,BORDER,WIDTH+.533)
                self.line(38,walk,LIGHT,WIDTH)
            self.line(37,[pin[:2]-reach*u,pin[:2]+reach*u],BORDER,4.441)
            self.line(38,[pin[:2]-reach*u,pin[:2]+reach*u],LIGHT,3.562)
            self.dot(40,spot,1.391,ENTRANCE)
        print('public stops',len(stops)+int(NUMBER in sites))

    def branches(self,park,streetbook,houses):
        from urbanlots import sections
        if park:
            for line in (park/'Courts.tsv').read_text().splitlines():
                kind,num,x,y,axis,width,depth,gap=line.split()
                xy=np.array([x,y],float)
                a=int(axis)*math.pi*.5
                u=vec(a)[1]
                w,d=float(width),float(depth)
                self.line(21,rectangle(xy,a,w,d),BANK,local=True)
                self.line(22,rectangle(xy+u*.61,a,w-1.22,d-1.22),
                          PORT if DIST[int(num)].coast in ('S','W') else ROAD)
                self.line(24,[xy-u*float(gap),xy+.631*u],ALLEY,2.99)
                if kind=='shelter':
                    self.line(35,rectangle(xy+u*(d*.5-1.65),a,7.13,3.3),BORDER)
        if not streetbook:return
        if park:assert (park/'houses.tsv').read_bytes()==(streetbook/'houses.tsv').read_bytes()
        total=0
        for k,lanes in sections(streetbook/'houses.tsv').items():
            origin=np.array(DIST[k].point[:2])
            serial=0
            for lane in lanes:
                t=lane.base()
                front=t.xy+origin
                a=t.yaw
                self.line(22,rectangle(front,a,t.width,t.depth),ALLEY,local=True)
                self.line(23,rectangle(front,a,t.width-.63,t.depth),ROAD)
                for lot in lane.addresses:
                    number=610000+k*100+serial
                    serial+=1
                    total+=1
                    edge=origin+t.local(lot.face*lane.half,lot.front)
                    q,tiers=houses[number]
                    sill=(q[0]+q[1])*.5
                    length=np.linalg.norm(sill-edge)
                    assert abs((sill-edge)@vec(a)[1])<.002 and lane.verge<length<lane.verge+2.,number
                    yaw=a-lot.face*math.pi*.5
                    self.line(20,rectangle(edge,yaw,lot.span-.118,lot.depth+lane.verge),BANK)
                    self.line(24,rectangle(edge,yaw,3.459 if lot.kind in ('row','lodge','terrace') else lot.span-.188,
                                           length),ALLEY)
        # Mark the steel edge beams and the walking line on the upper
        # deck. The underlying footway remains visible and routable.
        sky=streetbook/'skywalks.tsv'
        if sky.is_file():
            for item in sky.read_text().splitlines():
                left,right,span,*coordinates=item.split('\t')
                a,b=np.asarray(coordinates,float).reshape(2,3)
                assert a[2]>6. and abs(a[2]-b[2])<.003
                for ref,threshold in ((left,a),(right,b)):
                    chain=houses[int(ref)][0]
                    assert np.linalg.norm(threshold[:2]-(chain[0]+chain[1])*.5)<.013
                middle=(a[0]+b[0])*.5
                for side in (-1.,1.):
                    x=middle+float(span)*side
                    self.line(39,[(x,a[1]),(x,b[1])],BORDER,1.1,local=True)
                    self.line(40,[(x,a[1]),(x,b[1])],LINE,.414,local=True)
                run=np.linspace(a[:2],b[:2],13)
                for j in range(0,12,2):self.line(40,run[j:j+2],ENTRANCE,.633,local=True)
        print('lane addresses',total)
    def towns(self,plans,buildings,folder):
        for ward in range(15,66):
            w=DIST[ward]
            origin=np.array(w.point[:2])
            half={'N':4.4,'S':4.3,'E':7.,'W':4.25}[w.coast]
            for n in range(2):
                basis=vec(n*math.pi*.5)
                start=origin+np.array([0.,-120.])@basis
                self.line(23,rectangle(start,n*math.pi*.5,2*half+6.13,240.),ALLEY,local=True)
                self.line(27,rectangle(start,n*math.pi*.5,2*half,240.),ROAD)
                for side in (-1,1):
                    for j in range(12):
                        x=(j-5.5)*half*.133
                        self.line(29,np.array([[side*(half+2.02),x],[side*(half+4.11),x]])@basis+origin,LINE,.3)
                    for j in range(12):
                        x=half+9+j*8
                        self.line(29,np.array([[side*x,.0],[side*(x+3.5),.0]])@basis+origin,DIVIDE,.46)
                    for s in (-1.,1.):
                        y=s*(half-.13)
                        self.line(28,np.array([[side*(half+1.),y],[side*119.5,y]])@basis+origin,LINE,.34)
            if ward==65:
                self.line(24,rectangle(origin+[0.,-135.6],.0,9.62,21.2),ROAD)
                for sign in (-1.,1.):
                    self.line(31,np.array([[sign*14.,108.],[sign*110.,108.]])+origin,BORDER,1.5)
                continue
            if ward in SETTS or ward==41:
                line,end,east=(BOARD,END,True) if ward==41 else SETTS[ward]
                path=np.array([[half+2.86,line],[end,line]])
                if not east:path=path[:,::-1]
                self.line(22,path+origin,PORT if ward in (41,20) else ALLEY,2.77 if ward==41 else 2.173)
            lots,streets=loadplan(plans,ward)
            for street in streets:
                base=origin+[street.x,street.y]
                edge=np.array([0.,street.length])@vec(street.axis*math.pi*.5)
                self.line(22,[base,base+edge],ALLEY,street.size)
            for parcel in lots:
                base=origin+[parcel.x,parcel.y];a=parcel.axis*math.pi*.5
                start=base+np.array([0.,-parcel.reach])@vec(a)
                self.line(19,rectangle(start,a,parcel.width+.55,parcel.depth+parcel.reach+parcel.garden),BANK)
                self.line(21,[start,base],ALLEY,2.738)
        for number,(q,tier) in buildings.items():
            self.line(38,q,BORDER,local=True)
        for line in (folder/'Directory.tsv').read_text().splitlines():
            row=line.split('\t')
            if row[0]!='site' or int(row[1]) not in buildings:continue
            x,y=map(float,row[5:7])
            a=math.radians(float(row[8]))
            u=np.array([math.cos(a),math.sin(a)])
            v=np.array([-u[1],u[0]])
            self.line(41,np.array([x,y])+[u*1.031-v*.889,-.699*u,u*1.031+.889*v],ENTRANCE)
        data=decode(folder/'Gardens.bin')
        n=struct.unpack_from('<i',data,4)[0]
        for i in range(n):
            k,x,y,z,rot,width,height=struct.unpack_from('<i6f',data,8+i*28)
            if k>=16:continue
            radius=min(1.73,.31*width+.38)
            self.dot(40,(x,y),radius,GARDEN)
            self.dot(41,(x-.135,y-.156),radius*.786,FEN)
    def save(self,dest,proof):
        counts=[]
        # Individual files are below the project's publication size limit.
        for band in range(EDGE//BAND):
            part=dest/f'Seaway{band}.bin'
            offsets=[]
            with part.open('wb') as f:
                f.write(struct.pack('<ii',MAGIC,band))
                f.write(bytes(12*EDGE*BAND))
                for index in range(EDGE*BAND):
                    key=band*EDGE*BAND+index
                    j,i=divmod(key,EDGE)
                    tile=self.fill(key,np.array([i,j])*SPAN+ORIGIN)
                    if tile is None:
                        offsets.append((0,0,0))
                        continue
                    if key in (11*24+19,5*24+13,18*24+10,2*24+21):
                        cv2.imwrite(str(proof/f'{key}.png'),tile)
                    if tile[:,:,3].min()==255:tile=tile[:,:,:3]
                    ok,buf=cv2.imencode('.png',tile,[cv2.IMWRITE_PNG_COMPRESSION,3])
                    assert ok and len(buf)<3800000
                    offsets.append((f.tell(),len(buf),zlib.crc32(buf)))
                    f.write(buf.tobytes())
                    counts.append((key,i,j,tile.shape[0],len(buf)))
                f.seek(8)
                for off in offsets:f.write(struct.pack('<iiI',*off))
            print(part.name,part.stat().st_size,flush=True)
            assert part.stat().st_size<50000000
            data=part.read_bytes()
            assert struct.unpack_from('<ii',data)==(MAGIC,band)
            for i,(p,n,c) in enumerate(offsets):
                assert (p,n,c)==struct.unpack_from('<iiI',data,8+12*i)
                if not n:continue
                t=data[p:p+n]
                assert len(t)==n and zlib.crc32(t)==c
                assert cv2.imdecode(np.frombuffer(t,'u1'),-1).shape[0] in (512,1024)
        with (proof/'tiles.tsv').open('w') as f:
            for row in counts:print(*row,sep='\t',file=f)
        print('tiles',len(counts),'high',len(self.detailed),'bytes',sum(row[-1] for row in counts))
        assert len(counts)>=EDGE*EDGE-64

def build(folder,plans,floors,target,review,park=None,streetbook=None,selection=None):
    cv2.setNumThreads(2)
    target.mkdir(exist_ok=True,parents=True);review.mkdir(exist_ok=True,parents=True)
    blocks=houses(floors,target,streetbook)
    print('buildings',len(blocks))
    s=Surface(folder)
    s.roads(folder)
    s.towns(plans,blocks,folder)
    s.branches(park,streetbook,blocks)
    if selection:
        s.laybys(selection,blocks)
        s.stops(folder)
    s.save(target,review)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))

