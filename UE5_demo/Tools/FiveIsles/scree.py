"""Select in-situ rock exposures using the final, assembled lot survey.

Installed paths, slopes and walkability stay byte-identical. Mask whole
cells, then keep the measured horizontal radius of every stone clear of
the nearest road, stream, building and centre-island boundary.
"""
import csv
from pathlib import Path
from math import atan2,sin,cos,pi,degrees,hypot,floor
import sys,zlib,struct
from collections import Counter,defaultdict
import numpy as np
import cv2
from atlas import Batch
from land import ORIGIN,EDGE,PITCH,sample_world,pixel
from districts import DIST
from northarc import AXIS as RUNWAY,ORIGIN as AXLE
from routes import HAMLETS,DOCKS
from outcrops import CUTS,Outcrop

def packed(p):
    b=p.read_bytes()
    kind,n,crc=struct.unpack_from('<iiI',b)
    raw=zlib.decompress(b[12:])
    assert kind==18305 and n==len(raw) and crc==zlib.crc32(raw)
    return raw

def field(seed,gap):
    count=int(EDGE*PITCH/gap)
    return cv2.resize(seed.standard_normal((count,count),dtype='f'),(EDGE,EDGE),interpolation=cv2.INTER_CUBIC)

def protection(world,terrain,data):
    grade=data['slope']
    lots=np.frombuffer(packed(world/'Lots.bin'),'u1').reshape(EDGE,EDGE)
    protected=(terrain[:,:,2]==0)|(terrain[:,:,3]!=0)|(lots!=255)|(grade<.665)|(data['wet']>.044)
    edge=ORIGIN+PITCH*np.arange(EDGE,dtype='f')
    x=edge[None,:];y=edge[:,None]
    protected|=(x>=-1045.)&(x<=3093.)&(y>=-1045.)&(y<=3093.)
    u=(x-AXLE[0])*cos(RUNWAY)+(y-AXLE[1])*sin(RUNWAY)
    v=(y-AXLE[1])*cos(RUNWAY)-(x-AXLE[0])*sin(RUNWAY)
    protected|=(abs(u)<1720.)&(v> -169.)&(v<331.)
    del u,v
    def apron(point,r):
        cv2.circle(protected.view('u1'),tuple(pixel(point[:2])),int(r/PITCH+.93),1,-1)
    for _,a,b,_ in HAMLETS.values():apron((a,b),64.)
    for p in DOCKS.values():apron(p,46.)
    with (world/'Directory.tsv').open() as f:
        for row in csv.reader(f,delimiter='\t'):
            if row[0]=='site':apron(tuple(map(float,row[5:7])),18.)
            if row[0]=='step':apron(tuple(map(float,row[2:4])),14.)
    roads=cv2.distanceTransform((data['road']==0).astype('u1'),cv2.DIST_L2,5)*PITCH
    protected|=(roads<10.)|(data['h']<.871)|(terrain[:,:,7]<15)
    # Each square is represented by its central vertex. A full half
    # diagonal of padding is removed before offsets and rock extents.
    margin=cv2.distanceTransform((~protected).astype('u1'),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)*PITCH-2.962
    return margin,roads

def place(fields,world,dest,out):
    cv2.setNumThreads(2)
    dest.mkdir(exist_ok=True,parents=True)
    out.mkdir(exist_ok=True,parents=True)
    seed=np.random.default_rng(830416)
    data=np.load(fields)
    bank=Batch()
    raw=packed(world/'Terrain.rdg')
    terrain=np.frombuffer(raw,'u1').reshape((EDGE,EDGE,8))
    h=terrain[:,:,:2].copy().view('<i2').reshape(EDGE,EDGE).astype('f')*.02
    assert np.array_equal(terrain[:,:,3],data['cost'])
    assert np.max(np.abs(h-data['h']))<.011
    grade=data['slope']
    ward=terrain[:,:,7]
    province=data['region']
    dy,dx=np.gradient(h,PITCH)
    margin,roads=protection(world,terrain,data)
    # Expose outcrops in broken ribbons, with stretches of unbroken turf
    # and scree. Avoid even spacing or the same peak profile on every rim.
    mineral=field(seed,207.)
    quartz=field(seed,71.)
    datum=field(seed,35.)
    target=quartz*.421+mineral*.27+datum*.271+np.minimum(.658,(grade-.671)*.68)
    # Follow the tilted planes of the watershed. A cut in the hillside
    # exposes a long seam and then fades, leaving an interval of grass.
    axis=ORIGIN+np.arange(EDGE,dtype='f')*PITCH
    band=h+.192*axis[None,:]+.111*axis[:,None]+4.17*quartz+9.37*mineral
    joint=np.sin(.162*band+.263*datum)+.281*np.sin(.31*band+quartz)
    candidates=(margin>3.04)&(target>-.212)&(joint>-.23)
    pebbles=(margin>.427)&(roads<162.)&(target>-.314)
    print('fully protected vertices',np.sum(margin<0.),'remaining',np.sum(margin>=0.),
          'spurs',np.sum(candidates),'chips',np.sum(pebbles),flush=True)
    samples=defaultdict(list)
    tally=Counter()
    prototypes={}
    placed=np.zeros_like(h,dtype='u1')
    contents=[]
    least=1e5
    # The most massive exposures take precedence. A lower row of
    # irregular stones at the toe breaks the simple vertical profile.
    for large,mask in ((True,candidates),(False,pebbles)):
        js,is_=np.nonzero(mask)
        available=margin[js,is_]
        if large:
            # Scattered centres on the large empty faces. The cross-slope
            # width is bounded again with the measured profile below.
            roll=seed.random(len(js))
            rank=target[js,is_]+.034*np.minimum(available,21)+.55*roll
            choice=np.nonzero(roll<np.clip(.347+target[js,is_]*.17,.157,.655))[0]
            ids=choice[np.argsort(-rank[choice],kind='stable')][:97000]
        else:
            choice=np.nonzero(seed.random(len(js))<.163)[0]
            ids=seed.permutation(choice)[:23171]
        for ix in ids:
            j=int(js[ix]);i=int(is_[ix])
            if placed[j,i]>(0 if large else 1):continue
            country=int(province[j,i])
            sl=float(grade[j,i]);m=float(mineral[j,i]);q=float(quartz[j,i])
            local=int(ward[j,i])
            if not large:
                form='scoria' if country==4 else 'scree'
            elif country==4:
                form='basalt' if m+q>-.15 else 'billow'
            elif country in (2,3):
                form='slab' if q<.77 else 'spur'
            elif country==1:
                form='dike' if sl>1.45 and m>.21 else 'gneiss' if q<-.21 or m<-.37 else 'spur'
            else:continue
            num=int(seed.integers(0,17 if large else 9))
            key=form,num
            if key not in prototypes:prototypes[key]=Outcrop(form,num)
            mineral_form=prototypes[key]
            available=float(margin[j,i])
            shift=min(2.037 if large else 1.537,.317*available)
            offx,offy=seed.uniform(-shift,shift,2)
            available-=hypot(offx,offy)
            spread=seed.uniform(.81,1.06)
            tall=seed.uniform(.58,1.13) if large else seed.uniform(.561,.946)
            size_limit=available/mineral_form.outside/max(1.,spread)
            scale=min(1.,max(.0,sl-.713))
            r=min(size_limit,seed.uniform(5.718,12.63+scale*4.511) if large else seed.uniform(.213,.981))
            if r<(2.341 if large else .188):continue
            gap=available-r*mineral_form.outside*max(1.,spread)
            least=min(least,gap)
            assert gap> -1.e-6,(local,i,j,r,gap)
            x=ORIGIN+i*PITCH+offx;y=ORIGIN+j*PITCH+offy
            z=sample_world(h,x,y).item()
            if z<.48:continue
            direction=atan2(dy[j,i]+.111,dx[j,i]+.192)-pi*.5
            theta=direction+seed.uniform(-.246,.246) if large else seed.uniform(0.,pi*2.)
            weight=(1.041 if country==1 else .984 if country==4 else 1.08)*seed.uniform(.818,1.153)
            red=np.clip(.083*q,-.097,.146)
            colour=(weight*(1.+red),weight,weight*(1.-red))
            foot=z-seed.uniform(.097,.255)*r
            # Project all four corners of every wedge into the actual
            # triangulation, not the interpolated surface normal. Reject
            # a profile if it needs to stand on elongated roots.
            def below(a):
                u,v,w=a.transpose(2,0,1)
                px=x+r*(cos(theta)*u-sin(theta)*v*spread)
                py=y+r*(sin(theta)*u+cos(theta)*v*spread)
                return sample_world(h,px,py)-w*(tall*r)
            toes=below(mineral_form.toes)
            heels=below(mineral_form.feet)
            foot=min(foot,heels.max(axis=1).min()-.114,toes.max(axis=1).min()+r*.166)
            if z-foot>mineral_form.summit*tall*r*.842:continue
            assert (heels.max(axis=1)>foot+.11).all()
            kind=('land' if r>=3.109 else 'spur') if large else 'loose'
            mineral_form.put(bank,(x,y,foot),theta,r,spread,tall,colour,kind)
            tally[country,form,kind]+=1
            top=foot+r*mineral_form.summit*tall
            if large:
                mark=max(1,int(r*.724/PITCH))
                cv2.circle(placed,(i,j),mark,1,-1)
                cv2.circle(placed,(i,j),max(0,mark//2),2,-1)
                samples[local].append((x,y,z,top,r,direction,float(roads[j,i])))
            contents.append((local,form,kind,num,x,y,z,foot,top,r,spread,tall,theta,gap,roads[j,i]))
        print(large,tally,len(bank.pages),flush=True)
    assert contents
    assert sum(bank.items.values())<330000
    bank.write(dest/'Orogeny.rdg')
    with (out/'exposures.tsv').open('w') as f:
        print('ward','type','range','n','east','south','surface','root','summit','radius','depth','stretch','yaw','margin','road',file=f,sep='\t')
        for row in contents:print(*row[:4],*np.round(row[4:],4),file=f,sep='\t')
    print('least residual',least,'wards',[(k,len(v)) for k,v in sorted(samples.items())])
    # Cameras are picked on actual accessible ground. Keep them clear of
    # roofs and point them back to the exposed face of one candidate.
    with (out/'Cuts.views').open('w') as f:
        for k in sorted(samples):
            ranked=sorted(samples[k],key=lambda row:row[6]-row[4]*4.)
            taken=[]
            for x,y,z,high,r,phi,road in ranked:
                if any(hypot(x-m,y-n)<66. for m,n in taken):continue
                if len(taken)>=2:break
                for dist in (r*1.53+4.1,r*2.+7.,r*3.+13.,r*3.55+24.):
                    u=x+dist*sin(phi);v=y-dist*cos(phi)
                    i,j=pixel((u,v))
                    if i<2 or j<2 or i>=EDGE-2 or j>=EDGE-2:continue
                    if grade[j,i]>.443 or terrain[j,i,3]==0:continue
                    level=float(sample_world(h,u,v))+.214
                    if level<.417:continue
                    aim=degrees(atan2(z+.626*(high-z)-level-1.61,dist))
                    n=len(taken)
                    if n==0:
                        level+=max(8.64,r*1.163)
                        aim=degrees(atan2(z+.49*(high-z)-level-1.61,dist))
                    print('cut'+str(k)+'p'+str(n),round(u,3),round(v,3),-round(level,3),
                          round(degrees(phi)+90.,4),round(min(41.,aim),3),12.82 if n==0 else 15.63,0,sep='\t',file=f)
                    taken.append((x,y))
                    break

if __name__=='__main__':place(*map(Path,sys.argv[1:]))

