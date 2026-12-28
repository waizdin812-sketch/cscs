"""Reconcile old objects that are actually live with the rebuilt scenery.
Report separately by original delivery layer, physical ward and asset family.
This is a worklist, never a judgement of realism based on vertex counts.
"""
import csv,sys,hashlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'IslandFabric'))
from inventory import load,entries,unpack
from mesh import axes

def composition(path,models,pages):
    """Resolve source slots independently. Added mesh IDs are local to each bake."""
    r=unpack(path)
    version,n,p,a,b,c,_=r.ints(7)
    if version not in (8132,8133) or n!=len(models) or p!=len(pages):
        raise ValueError(('incompatible Fabric base',path,version,n,p))
    added=[r.model() for _ in range(a)]
    changes={}
    for _ in range(b):
        old,new,v,f=r.ints(4)
        if not (0<=old<n and n<=new<n+a and v==len(models[old][0]) and f==models[old][1].size):
            raise ValueError(('incompatible replacement',path,old,new))
        verts,faces=added[new-n]
        digest=hashlib.sha256(verts)
        digest.update(faces)
        changes[old]=digest.digest()
    retired=set()
    for page,slot,ix in r.array(c,3,'<i4'):
        if pages[page][3].view('<i4')[slot,0]!=ix:
            raise ValueError(('mismatched placement',path,page,slot,ix))
        retired.add((page,slot))
    return version,changes,retired

def audit(game,bundle,wards,out):
    def read(name):
        with (bundle/(name+'.tsv')).open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp,delimiter='\t'))
    def emit(name,h,rows):
        with (out/(name+'.tsv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,delimiter='\t')
            w.writerow(h.split());w.writerows(rows)
    with wards.open(encoding='utf-8-sig') as fp:z=list(csv.DictReader(fp,delimiter='\t'))
    centres=cKDTree(np.array([[v['X'],v['Y']] for v in z],float))
    district=[q['辖区'] for q in z]
    def region(x,y):return district[int(centres.query([float(x),float(y)])[1])]
    def location(q):return region(q['x'],q['y'])
    _,models,pages=load(game/'Union')
    current,installed,hidden=composition(game/'Union/Fabric.rdg',models,pages)
    version,rebuilt,cleared=composition(bundle/'Fabric.rdg',models,pages)
    print('installed',current,'candidate',version)
    areas=Counter()
    endpoints={}
    medians={}
    quads={}
    positions=defaultdict(list)
    for ix,(v,tri) in enumerate(models):
        if not len(v):continue
        pts=v[:,[0,2,1]]
        medians[ix]=.5*(pts.min(0)+pts.max(0))
        # Fraction of total area on axis-aligned planes. Paired with extent
        # and density of physical placements, to help spot leftover kit.
        xyz=pts[tri]
        ns=np.abs(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]))
        mass=np.linalg.norm(ns,axis=1)
        s=mass.sum()
        isax=ns.max(1)>=mass*.99995
        quads[ix]=(np.ptp(pts,0),mass[isax].sum()/max(1e-8,s),float(s*.5),len(np.unique(pts,axis=0)))
    compare=defaultdict(list)
    for i,j,k,ix,m,row in entries(pages):
        key=(k,m,ix)
        if ix not in quads:continue
        g=axes(row)
        pos=g[:,:3]@medians[ix]+g[:,3]
        before='已撤下' if (i,j) in hidden else '替换件' if ix in installed else '原件'
        after='已撤下' if (i,j) in cleared else '替换件' if ix in rebuilt else '原件'
        change='沿用'
        if before!=after:change='切换'
        elif after=='替换件' and installed[ix]!=rebuilt[ix]:change='替换件更新'
        compare[k,m,ix,before,after,change].append(pos)
        if (i,j) in cleared:continue
        # The reported world bounds and the first sample must be the
        # same instance, including rotation and non-uniform scale.
        if key not in endpoints:endpoints[key]=np.abs(g[:,:3])@quads[ix][0]
        positions[key].append(pos)
    changes=[]
    totals=Counter()
    for key,pp in compare.items():
        points=np.asarray(pp)
        by,first,counts=np.unique(centres.query(points[:,:2])[1],return_index=True,return_counts=True)
        for zone,i,num in zip(by,first,counts):
            changes.append([district[zone],*key,int(num),*np.round(points[i],2)])
            totals[key[3:]]+=int(num)
    emit('正式与候选源实例',f'就近辖区 层 材质 原网格 正式{current} 候选{version} 处理 实例数 样本X Y Z',sorted(changes))
    print('source placements',totals)
    print('stock',len(positions),'authored layer replacements',len(rebuilt),'retired records',len(cleared))
    pre=defaultdict(Counter)
    review=[]
    for key,pp in positions.items():
        k,m,ix=key;points=np.asarray(pp)
        by,counts=np.unique(centres.query(points[:,:2])[1],return_counts=True)
        scope={district[i]:num for i,num in zip(by,counts)}
        dna,rect,area,unique=quads[ix]
        raw=ix not in rebuilt
        if raw:areas[k,m]+=len(points)
        detail='已替换' if not raw else '直角为主' if rect>.985 else '混合表面'
        for zone,num in scope.items():
            pre[zone][detail]+=num
        review.append([*key,detail,len(points),round(float(area),2),round(float(rect),3),unique,
                      *np.round(dna,3),*np.round(endpoints[key],2),*np.round(points[0],2),'、'.join(scope)])
    review.sort(key=lambda x:(x[3]!='直角为主',-x[4],x[0],x[1]))
    emit('源网格保留与变更','层 材质 原网格 形体来源 实例数 表面积 轴向占比 位置数 局部宽 深 高 世界包围宽 深 高 样本X Y Z 分区',review)
    print('retained layer and material',areas.most_common(85))
    old=defaultdict(Counter);districts=defaultdict(Counter);styles=defaultdict(Counter)
    for q in read('instances'):
        name=location(q)
        districts[name][q['family']]+=1
    for q in read('streets'):
        districts[location(q)]['警务街区·'+q['asset']]+=1
    for q in read('rooms'):
        t=old[location(q)]
        t['楼层']+=1
        t['无新布置']+=int(q['placement_count'])==0
        t['原门牌']+=int(q['level'])==1
        t['撤下旧家具组']+=int(q['replaced_records'])
        styles[location(q)][q['use']]+=1
    for q in read('tenants'):old[location(q)]['公寓']+=1
    for q in read('parcels'):old[location(q)]['村镇建筑']+=1
    for q in read('boroughs'):old[location(q)]['警务扩建']+=1
    for q in read('roster'):old[location(q)]['办公室岗位']+=1
    for q in read('villages'):old[region(q['横坐标（米）'],q['纵坐标（米）'])]['村镇']+=1
    if (bundle/'sites.tsv').exists():
        for q in read('sites'):old[location(q)]['新地标']+=1
        for q in read('placements'):districts[location(q)]['地标·'+q['district']]+=1
    for tag,table in [('功能',styles),('共用组件',districts),('基础场景对照',pre),('建筑和室内',old)]:
        keys=sorted(set().union(*(v.keys() for v in table.values())))
        rows=[[name,*[table[name][s] for s in keys]] for name in district]
        rows+=[['合计',*[sum(q) for q in list(zip(*rows))[1:]]]]
        emit(tag,'就近辖区 '+' '.join(k.replace(' ','_') for k in keys),rows)
        if table==old:print(keys,rows[-1])
    print('Physical location by nearest station, regardless of legacy district labels. Retention is per source model before any supplementary components.')
if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
