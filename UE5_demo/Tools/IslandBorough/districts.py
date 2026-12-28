"""Build a streaming presentation layer for the installed patrol network.

The source file owns every door number, route, building origin, sign, address
and duty role. Do not re-route emergency traffic or renumber saved residents.
The runtime accepts this file only for that exact revision of PoliceRoads.
"""
from plots import *
from inventory import load
from mesh import transform
from sites import height
from pack import Pack
from collections import Counter,defaultdict
from functools import partial
import csv,json,hashlib
import civic,counters,streets
from workplaces import jobs

class Borough:
    model=Pack.model
    register=Pack.register
    put=Pack.put
    def __init__(self,data,out):
        self.src=data/'Lanwan/PoliceRoads.bin'
        self.table=Blocks(self.src)
        self.out=out
        self.models=[]
        self.shape_ids={}
        self.cache={}
        self.added=[]
        self.bins=defaultdict(list)
        self.names={}
        self.posts={}
        self.records=[]
        self.leaves=[]
        self.staff=[]
        self.parked={}
        self.heights=[]
        self.h,_,_=load(data/'Union')
    def record(self,family,pos,source):
        self.records.append((self.current,family,str(source),*np.round(pos,4)))
    def add(self,label,make,family,origin,angle,green=False,civil=False):
        basis=transform(origin,angle)
        if label not in self.posts:
            room=make()
            self.posts[label]=room.posts
            for l,g in [('base',room.fixed),('near',room.close)]:
                if g.parts:self.register((label,l),g)
        base=14 if green else 10 if civil else 18
        detail=14 if civil else 15 if green else 17
        for key,kind in [('base',base),('near',detail)]:
            if (label,key) not in self.cache:continue
            self.put((label,key),family if key=='base' else 'detail_'+family,basis,kind=kind,solid=(kind in (10,18)))
        return self.posts[label]
    def hinge(self,site):
        style='security' if site.role==4 else 'wood' if site.kind=='flat' else 'shop'
        recess=.459 if site.role==4 else .319 if site.kind=='flat' else .229
        key=('door',style)
        if key not in self.cache:self.register(key,civic.leaf(style).fixed)
        anchor=site.at(-.74,-3.6+recess)
        yaw=radians(site.yaw)
        # The game uses the first record for the actor, and the remaining
        # records as a local-space moving mesh. Keep the PMC non-colliding.
        part=self.cache[key]
        head=struct.pack('<ii20f',part[0][0],20,-1.,1.,1.,1.,*transform(anchor,yaw))
        rows=[head]+[struct.pack('<ii20f',idx,m,-1.,1.,1.,1.,*transform((0.,0.,0.))) for idx,m in part]
        self.leaves.append((12,int(round(anchor[0])),int(round(anchor[1])),rows))
        self.record('entrance_leaf',anchor,style)
        return anchor
    def actor(self,door,kind,job,anchor,angle,end=None):
        # 0 parked patrol car, 1 live guard, 2 clerk, 3 shopper, 4 seated visitor.
        if end is None:end=anchor
        self.staff.append((door,kind,job,*np.round(anchor*100,3),float(angle),*np.round(end*100,3)))
    def headquarters(self):
        # Reconstruct the public-side entrance datum from the original tower.
        # The first police station entry is the hinge, not the building centre.
        door,name,anchor,_=self.table.districts[0]
        assert door==44
        self.current=door
        a=-.04
        tangent=np.array([-np.sin(a),np.cos(a),0.])
        outward=np.array([np.cos(a),np.sin(a),0.])
        centre=anchor-.74*tangent
        for s in [-1,1]:
            at=centre+outward*1.368+s*tangent*4.388
            streets.verge(self.add,at,a+np.pi/2,3.682,None,s)
        self.actor(44,1,-1,centre+outward*1.263-tangent*1.968,np.rad2deg(a)+13.)
    def build(self):
        self.headquarters()
        for plot in self.table.plots:
            if plot.role==4:
                bay=self.table.parking(plot,lambda p:height(self.h,p))
                assert bay[2]>1.35 and bay[3]<.347,(plot.door,bay)
                self.parked[plot.district]=bay
        table=[]
        for plot in self.table.plots:
            self.current=plot.door
            peers=[q for q in self.table.plots if q.district==plot.district]
            plot.ends=[s for s in (-1,1) if all(np.linalg.norm(q.p[:2]-plot.at(s*12)[:2])>.5 for q in peers)]
            label=plot.kind
            commercial=label in ('shop','kitchen','garage','bar','cinema','arcade','net')
            hand=1 if np.sin(plot.angle)>.51 else -1
            form=hand if label in ('station','flat') else 1
            self.add(('shell',label,plot.urban),partial(civic.shell,label,plot.urban),'street_shell',plot.p,plot.angle,civil=True)
            poses=self.add(('room',label,plot.urban,form),partial(counters.fit,label,plot.urban,form),
                           'interior_'+label,plot.p,plot.angle)
            # The control strip is kept independently of the rendering system.
            bay=self.parked.get(plot.district)
            z=streets.road(self.add,plot,self.h,bay)
            hinge=self.hinge(plot)
            if plot.role==4:
                x,d=bay[:2]
                self.actor(plot.door,0,-1,plot.at(x,-d,z(x,d)),plot.yaw+(90 if x<0 else -90))
                x=-1.717 if hand==1 else 1.717
                if plot.door==2311:x=1.321
                self.actor(plot.door,1,-1,plot.at(x,-4.519,z(x,4.519)+.012),plot.yaw-13*np.sign(x))
            if label in ('station','post','net'):
                for i,(job,_,pos,view) in enumerate(poses):
                    look=plot.rot@view
                    if label=='net' and i not in (0,4):continue
                    self.actor(plot.door,2 if plot.role==4 else 4,jobs.index(job),
                               plot.at(*pos),np.rad2deg(np.arctan2(look[1],look[0])))
            if commercial and label in ('shop','kitchen','bar','net'):
                y=5.519
                self.actor(plot.door,3,-1,plot.at(-3.826,-y,z(-3.826,y)),plot.yaw+90,
                           plot.at(3.911,-y,z(3.911,y)))
            # Retain the exact collision/roof envelope descriptor for the
            # navigation overlay even though the facade uses recessed windows.
            self.heights.append(round(plot.height*100))
            table.append((plot.door,plot.district,plot.name,label,plot.role,*np.round(plot.p,5),plot.yaw,
                          *np.round(hinge,5),form))
        with (self.out/'boroughs.tsv').open('w',encoding='utf-8-sig') as fp:
            w=csv.writer(fp,delimiter='\t')
            w.writerow(('door','district','name','type','role','x','y','z','yaw','hinge_x','hinge_y','hinge_z','side'))
            w.writerows(table)
        with (self.out/'streets.tsv').open('w',encoding='utf-8-sig') as fp:
            w=csv.writer(fp,delimiter='\t')
            w.writerow(('door','asset','module','x','y','z'))
            w.writerows(self.records)
        with (self.out/'duty.tsv').open('w',encoding='utf-8-sig') as fp:
            w=csv.writer(fp,delimiter='\t')
            w.writerow(('door','role','job','x_cm','y_cm','z_cm','yaw','to_x','to_y','to_z'))
            w.writerows(self.staff)
        info=dict(source=hashlib.sha256(self.src.read_bytes()).hexdigest(),
                  routes=len(self.table.routes),lots=len(table),doors=len(self.leaves),
                  activity=Counter(k[1] for k in self.staff),placements=Counter(p[1] for p in self.records),
                  parking={k:list(map(float,v)) for k,v in self.parked.items()})
        (self.out/'streets.json').write_text(json.dumps(info,ensure_ascii=False,indent=1))
    def write(self):
        pages=[(k,x,y,rows) for (k,x,y,z),rows in sorted(self.bins.items())]+self.leaves
        buf=bytearray(struct.pack('<iI4i',13242,self.table.crc,len(self.heights),len(self.staff),len(self.added),len(pages)))
        for h in self.heights:buf.extend(struct.pack('<i',h))
        for row in self.staff:buf.extend(struct.pack('<iii7f',*row))
        for i,(v,idx) in enumerate(self.added):
            assert np.isfinite(v).all() and idx.min()>=0 and idx.max()<len(v)
            a,b,c=v[idx,:3].transpose(1,0,2)
            keep=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-8
            assert keep.all(),(i,np.flatnonzero(~keep)[:4])
            buf.extend(struct.pack('<ii',len(v),idx.size))
            buf.extend(v.astype('<f4').tobytes())
            buf.extend(idx.astype('<i4').tobytes())
        for k,x,y,rows in pages:
            assert k in (10,12,14,15,17,18) and len(rows)>0
            for row in rows:
                i,m=struct.unpack_from('<ii',row)
                assert 0<=i<len(self.added) and 0<=m<=45 and m not in (31,32)
            buf.extend(struct.pack('<4i',k,x,y,len(rows)))
            buf.extend(b''.join(rows))
        packed=struct.pack('<i',len(buf))+zlib.compress(buf,6)
        print('borough layer',len(self.added),'meshes',len(pages),'pages',
              len(self.staff),'duty posts',len(buf),'raw',len(packed),'compressed')
        assert len(buf)<32*1024*1024 and len(packed)<12000000
        assert zlib.crc32(self.src.read_bytes())==self.table.crc
        (self.out/'Borough.rdg').write_bytes(packed)

if __name__=='__main__':
    data,out=map(Path,sys.argv[1:3])
    districts=Borough(data,out)
    districts.build()
    districts.write()
