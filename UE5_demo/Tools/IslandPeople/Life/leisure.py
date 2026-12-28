"""Index unstaffed gaming desks and lunch counters on the installed island.
Pass IslandFabric's compiled folder, RidgeData and the staging Citizens folder.
The source computer posts are the same transforms the room kits use for seats.
"""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import math,sys,csv,ast,struct,zlib
import numpy as np
from plots import Blocks
import counters,suites
from mesh import axes
from pack import Pack
from floorplans import floors

def rows(f):
    with f.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream,delimiter='\t'))
def angle(p):return math.atan2(p[1],p[0])
def turn(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
def lcd(room,seat,facing):
    """Pair this seat with an actual rendered LCD. The twin stand has two,
    and the borough kit mirrors the desk. Use its closest readable face."""
    faces=np.asarray(room.close.parts[39][0]).reshape(-1,4,11)
    targets=[]
    for q in faces:
        v=q[:,[0,2,1]]
        centre=v.mean(axis=0)
        forward=-q[0,[3,5,4]]
        off=centre-seat
        w=np.linalg.norm(v[0,:2]-v[2,:2])
        h=np.ptp(v[:,2])
        if forward@facing<.87 or not 1.0<off[2]<1.24:continue
        if not .4<w<.65 or not .25<h<.4:continue
        d=np.linalg.norm(off[:2]-.763*facing[:2])
        targets.append((d,centre,forward,w,h))
    assert targets,('No LCD',seat,facing)
    d,c,n,w,h=min(targets,key=lambda x:x[0])
    assert d<.41,(d,c,seat,facing)
    return c,n,w,h

def bake(base,data,out):
    with (data/'Lanwan/Doors.tsv').open(encoding='utf-8-sig') as stream:
        doors={int(d):np.array(x,float) for d,name,*x in csv.reader(stream,delimiter='\t')}
    result=[]
    def add(door,game,at,look,panel=None):
        assert abs(at[2]-doors[door][2])<.17
        assert np.linalg.norm(at-doors[door])<26.
        for k,_,other,_,_ in result:
            if k==door: assert np.linalg.norm(other-at)>.95,(k,other,at)
        result.append((door,game,at,math.degrees(angle(look)),panel))
    # In a police precinct the two permanent operators already own chairs
    # listed in Borough. Leave every such position alone.
    datafile=zlib.decompress((base/'Borough.rdg').read_bytes()[4:])
    version,crc,plots,posts,_,_=struct.unpack_from('<iI4i',datafile)
    borough=Blocks(data/'Lanwan/PoliceRoads.bin')
    assert version==13242 and crc==borough.crc
    occupied={}
    for k in range(posts):
        rating=struct.unpack_from('<3i7f',datafile,24+plots*4+k*40)
        if rating[1] in (2,4):occupied.setdefault(rating[0],[]).append(np.array(rating[3:6])/100.)
    for plot in borough.plots:
        if plot.kind!='net':continue
        door=plot.door
        # FLanwan::LoadPoliceRoads addresses the pavement outside the shop.
        doors[door]=plot.at(0.,-5.50,0.)
        claimed=occupied[door]
        taken=0
        room=counters.fit(plot.kind,plot.urban)
        for job,_,point,facing in room.posts:
            seat=plot.at(*point)
            if min(np.linalg.norm(seat-v) for v in claimed)<.15:
                taken+=1
                continue
            if job in ('mouse','type','drawing'):
                c,n,w,h=lcd(room,point,facing)
                add(door,1,seat,plot.rot@facing,(plot.at(*c),plot.rot@n,w,h))
        assert taken==len(claimed)
    @lru_cache(maxsize=None)
    def kit(key):return suites.make(key)
    # A mirrored department has a negative determinant. A rotation from the
    # front hinge alone can put an entire bank of desks on the opposite side.
    structure=Pack(data,out)
    datum={(f.door,f.level):axes(f.pose) for f in floors(structure)}
    for item in rows(base/'rooms.tsv'):
        door=int(item['door'])
        if item['level']!='1' or door not in doors:continue
        net=item['use']=='screens' and item['shell']=='pavilion'
        food=item['use']=='food' and item['shell']=='core'
        if not net and not food:continue
        centre=np.array([float(item[k]) for k in 'xyz'])
        hinge=np.array([-.74,-12. if net else -7.,0.])
        matrix=datum[door,1]
        assert np.linalg.norm(matrix[:,3]-centre)<.001
        centre=matrix[:,3]
        placement=matrix[:,:3]
        print('frame',door,matrix.round(5).tolist())
        assert np.linalg.norm(centre+placement@hinge-doors[door])<.092
        for label,x,y,yaw in ast.literal_eval(item['modules']):
            origin=centre+placement@np.array([x,y,0])
            if food and label=='food' and x<0.:
                # On the open end of the counter, clear of the rope barrier.
                add(door,0,origin+placement@np.array([1.02,-1.986,0.013]),placement[:,1])
            if net and label in ('desk','engineering','pods','pair'):
                r=placement@turn(yaw)
                for job,_,p,face in kit(label).posts:
                    if job in ('type','mouse','drawing'):
                        c,n,w,h=lcd(kit(label),p,face)
                        add(door,1,origin+r@p,r@face,(origin+r@c,r@n,w,h))
    out.mkdir(exist_ok=True,parents=True)
    print('customers',len(result),'desks',Counter(d for d,g,_,_,_ in result if g),'food',sum(1-g for _,g,_,_,_ in result))
    with (out/'CustomerSpots.bin').open('wb') as f:
        f.write(struct.pack('<2i',13808,len(result)))
        for door,game,point,heading,panel in result:
            print(door,game,*np.round(point*100.,1),round(heading,2))
            screen=[0.]*6
            if panel:
                c,n,w,h=panel
                screen=[*(c*100.),math.degrees(angle(n)),w*100.,h*100.]
                print(' screen',*(round(x,2) for x in screen))
            f.write(struct.pack('<2i13f',door,game,*(doors[door]*100.),*(point*100.),heading,*screen))
if __name__=='__main__':bake(*map(Path,sys.argv[1:]))
