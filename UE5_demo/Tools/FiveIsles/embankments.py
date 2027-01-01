"""Earthworks and walk-in openings for the inter-town courts.

Keep every main road's alignment and elevation. Fit the banks to its deck.
The sockets under an uphill lot and the footings of a downhill lookout
are different. In particular, don't fill a ravine up to the deck surface.
"""
from pathlib import Path
import math, shutil, sys, struct
import numpy as np
import cv2
from scipy.spatial import cKDTree

from atlas import store,Batch
from scree import packed
from land import Terrain,COUNT,ORIGIN,PITCH,sample_world
from roadbook import Survey
from laybys import controls,read_sites,region,reserve,road_margin,clear,reserve_site
from routes import arterials,ports

def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def mouth(site,road,x):
    """Cross section on the actual tessellated shoulder, in lot axes."""
    x=np.asarray(x)
    s=site.chain+site.side*x
    n=np.stack([np.interp(s,road.s,column) for column in road.axes.T],axis=-1)
    lip=.12 if road.kind=='trail' else .263
    q=road.at(s)+n*site.side*(site.edge-lip)
    p=(q[...,:2]-[site.x,site.y])@site.axes.T
    return np.stack((p[...,0],p[...,1],q[...,2]+(.047 if road.kind=='trail' else .091)),axis=-1)

def grade(sites,info,out):
    guard=reserve(info)
    protected=guard.copy()
    margin=road_margin(info)
    surface=info.h.copy()
    # Work from the original samples for every cut. Adjacent falloffs
    # are blended by influence, not by the iteration order of the roads.
    strength=np.zeros(COUNT,'f')
    with (out/'grading.tsv').open('w') as stream:
        for lot in sites:
            road=info.links[lot.link]
            assert clear(lot,info,guard,margin),lot.slug
            reserve_site(lot,guard)
            roi,x,y=region(lot,21.)
            r,e=controls(lot,x,y)
            original=info.h[roi]
            pad=lot.pad
            target=np.minimum(original,pad-.64) if lot.elevated else np.full_like(x,pad)
            # The ground below the approach stays below its sloping slab.
            # Only lower the verge where there is not enough headroom.
            contact=mouth(lot,road,np.clip(x,-lot.lane,lot.lane))
            t=np.clip((y-contact[...,1])/(lot.start-contact[...,1]),0.,1.)
            ramp=contact[...,2]*(1.-t)+lot.doorbase*t
            bed=np.minimum(ramp-.423-.663*(1.-t),pad-.023)
            socket=(e<6.1)&(y<lot.start-.03)
            target=np.where(socket,np.minimum(target,bed),target)
            width=np.clip(6.+np.abs(target-original)*.977,7.,15.1)
            w=1.-ease((r-5.654)/width)
            # Never raise soil under a driveway. It may sit over a gully.
            target=np.where(socket&(r>5.654),np.minimum(original,target),target)
            w=np.where(socket,np.maximum(w,1.-ease((e-4.075)/2.)),w)
            fixed=(protected[roi]!=0)|(info.road[roi]!=0)|(margin[roi]<5.779)
            w[fixed]=0.
            sel=(w>strength[roi])&(w>0.)
            z=original+w*(target-original)
            surface[roi][sel]=z[sel]
            strength[roi][sel]=w[sel]
            diff=(target-original)[r<=5.647]
            print(lot.slug,lot.use,round(float(diff.min()),2),round(float(diff.max()),2),
                  round(float(abs(diff).mean()),3),int(sel.sum()),file=stream,sep='\t')
    surface=np.rint(surface*50.).astype('<i2')
    changed=surface!=np.rint(info.h*50.).astype('<i2')
    assert not np.any(changed&((protected!=0)|(margin<5.779)|(info.road!=0)))
    assert np.min(surface[changed])>0
    print('earthworks',len(sites),'vertices',int(changed.sum()),'road offset min',margin[changed].min(),flush=True)
    from cuttings import match
    surface=match(info,protected,surface,out)
    changed=surface!=np.rint(info.h*50.).astype('<i2')
    raw=info.raw.copy()
    raw[:,:,:2]=surface.view('u1').reshape(*COUNT,2)
    z=surface.astype('f')*.02
    gy,gx=np.gradient(z*.25)
    grade=np.hypot(gx,gy)
    # The old passages, roads and water keep their flags. Use the same
    # cut-off as the land bake on newly excavated rock and new lay-bys.
    mask=changed&(info.cost!=1)&(info.cost!=2)&(info.road==0)
    cost=raw[:,:,3]
    cost[mask]=np.where((grade[mask]<.67)&(z[mask]>.42),4,0)
    # Feather rock seams on the steep dirt faces. Limit the colour
    # change to cut and fill so the old slopes keep their survey.
    slope=changed&(grade>.55)
    raw[:,:,2][slope]=np.where(info.region[slope]==4,98,103)
    hue=raw[:,:,4:7]
    hue[slope]=np.minimum(255,np.rint(hue[slope]*.435+np.array([41,36,32])*.565)).astype('u1')
    assert not np.any(raw[~changed]!=info.raw[~changed])
    kept=info.h.copy()
    kept[changed]=z[changed]
    return raw,kept,changed,grade

def open_gates(source,dest,roads,sites,out):
    """Keep posts/caps on the path, opening the rope on the chosen bank.
    For the mainland end of the viaduct, identify the exact six-metre
    rail coupled to the survey and verify its source model before lifting.
    Do not touch any other steel, lamp, deck section or seaward rail.
    """
    from roads import buffer
    family=Batch()
    family.define(buffer('E',True))
    assert len(family.meshes)==1
    targets=[]
    for lot in sites:
        if lot.link not in ('whaletip','viaduct'):continue
        road=roads[lot.link]
        if lot.link=='viaduct' and not 2500.<road.at(lot.chain-3.)[0]<3718.:continue
        s=lot.chain-3.
        j=max(0,int(np.searchsorted(road.s,s,side='right'))-1)
        p=road.at(s)+road.axes[j]*(road.edge-.12)*lot.side+[.0,.0,.071]
        targets.append((p,lot))
    raw=packed(source)
    models,pages=struct.unpack_from('<ii',raw)
    offset=8
    viaduct_id=None
    for idx in range(models):
        start=offset
        nv,nf=struct.unpack_from('<ii',raw,offset)
        offset+=8+44*nv+4*nf
        if offset-start==len(family.meshes[0]) and raw[start:offset]==family.meshes[0]:
            viaduct_id=idx
    assert viaduct_id is not None
    buf=bytearray(raw[:offset])
    matches=[]
    if targets:tree=cKDTree(np.array([p for p,_ in targets]))
    for _ in range(pages):
        k,x,y,flag,n=struct.unpack_from('<5i',raw,offset)
        offset+=20
        part=raw[offset:offset+88*n]
        offset+=len(part)
        if k==10 and targets:
            entries=np.frombuffer(part,dtype='V88')
            rows=np.frombuffer(part,'<f4').reshape(n,22)
            rope=(rows.view('<i4')[:,1]==96)&(rows[:,2]<0)
            rail=(rows.view('<i4')[:,1]==91)&(rows.view('<i4')[:,0]==viaduct_id)
            ids=np.flatnonzero(rope|rail)
            dist,pick=tree.query(rows[ids][:,[9,17,13]])
            drop=ids[dist<.3]
            if len(drop):
                for index,match in zip(drop,pick[dist<.3]):
                    assert rail[index]==(targets[match][1].link=='viaduct')
                matches.extend(pick[dist<.3].tolist())
                part=np.delete(entries,drop).tobytes()
                n-=len(drop)
        assert n>0
        buf.extend(struct.pack('<5i',k,x,y,flag,n))
        buf.extend(part)
    assert offset==len(raw) and sorted(matches)==list(range(len(targets)))
    print('deck gates',len(matches),'of',len(targets))
    with (out/'gates.tsv').open('w') as f:
        for i,(p,lot) in enumerate(targets):
            print(lot.slug,*np.round(p,3),int(i in matches),file=f,sep='\t')
    assert len(buf)==len(raw)-88*len(matches)
    store(dest,buf)

def build(base,world,core,selection,dest,out):
    cv2.setNumThreads(2)
    info=Survey(world,base/'fields.npz')
    baseline=base/'Isles'
    assert (baseline/'Terrain.rdg').read_bytes()==(world/'Terrain.rdg').read_bytes()
    dest.mkdir(exist_ok=False)
    for path in baseline.iterdir():
        if path.name not in ('Roads.rdg','Terrain.rdg','Outer.png','World.png'):
            shutil.copyfile(path,dest/path.name)
    sites=read_sites(selection/'turnouts.json')
    raw,z,changed,slope=grade(sites,info,out)
    store(dest/'Terrain.rdg',raw.tobytes())
    open_gates(baseline/'Roads.rdg',dest/'Roads.rdg',info.links,sites,out)
    # Regenerate both relief layers from the same revised heights.
    source=np.load(core)
    fields=dict(np.load(base/'fields.npz'))
    for key,data in (('h',z),('top',z),('slope',slope),('cost',raw[:,:,3]),
                     ('mat',raw[:,:,2]),('rgb',raw[:,:,4:7])):
        fields[key][changed]=data[changed]
    np.savez(dest.parent/'fields.npz',**fields)
    land=Terrain.__new__(Terrain)
    land.__dict__.update(fields)
    land.core=np.full(COUNT,-30.,'f')
    land.core[1024:2049,1024:2049]=source['h'][::2,::2]
    land.roads=arterials()+ports()
    land.draw(dest,out)
    from relief import draw
    draw(fields,source,dest,out)
    print('cost',np.sum(info.cost!=raw[:,:,3]),'wet',np.sum(changed&(info.wet>0.)))
    with (out/'sockets.tsv').open('w') as f:
        for lot in sites:
            w,d=lot.size
            x,y=np.meshgrid(np.linspace(-w*.5,w*.5,25),np.linspace(lot.start,lot.start+d,21))
            xy=np.stack([x,y],axis=-1)@lot.axes+[lot.x,lot.y]
            under=sample_world(z,xy[:,:,0],xy[:,:,1])-lot.doorbase
            assert under.max()<-.042,(lot.slug,under.max())
            assert lot.elevated or under.min()>-.592,(lot.slug,under.min())
            print(lot.slug,round(under.min(),3),round(under.max(),3),file=f,sep='\t')

if __name__=='__main__':build(*map(Path,sys.argv[1:]))
