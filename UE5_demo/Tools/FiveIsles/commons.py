"""Detailed land between the built plots. Generated after the footways."""
from pathlib import Path
import math,sys,csv,traceback
import numpy as np
from collections import Counter
from parcels import Plans,island_plots
from districts import DIST
from neighbourhoods import QUARTERS
from clearings import Registry,Clearing
from greenbelt import Nursery,load_floor,tend
from atlas import store
from waysides import shelter
from parks import path
from uplands import harvest,mountain_rescue,orchard,timber_yard,punt_school,rock_training
from nightwatch import star_walk,snow_range,cape,switchyard,shelter_coast,observation,aurora
from lowfields import PLAIN
from canalside import CITY
from tradewinds import REEF
from urbanlots import street_survey,exports

SQUARES={
    **PLAIN,**CITY,**REEF,
    15:harvest,16:mountain_rescue,17:orchard,18:timber_yard,19:punt_school,
    20:rock_training,21:star_walk,22:snow_range,
    58:cape,59:switchyard,60:shelter_coast,63:observation,64:aurora,
}

def panels(inputs):
    used=set()
    for pack in inputs:
        for file in pack.glob('Signs_*.tsv'):
            for r in file.read_text().splitlines():used.add(int(r.split('\t')[0]))
    slots=sorted(set(range(512))-used)
    assert len(slots)>=len(WAITING)+len(SQUARES)
    return iter(slots[::-1])

WAITING={15,16,19,21,22,24,25,26,28,31,32,33,35,36,38,39,40,41,42,44,45,49,50,53,56,60,62,64}
def seedblocks(a,seed):
    # A pair of rectangular roadside works and a more compact wayside.
    result=[]
    for ix,(w,d) in enumerate(((35.,26.),(24.,15.),(17.,8.),(11.6,5.77))):
        if ix==3 and a.k not in WAITING:
            result.append(None);continue
        shape=a.best(w,d,seed,a.strips)
        if shape:a.take(shape)
        result.append(shape)
    return result

def terrain(world,walks,plots,dest,proof,inputs):
    dest.mkdir(exist_ok=True,parents=True);proof.mkdir(exist_ok=True,parents=True)
    reg=Registry(world,walks)
    signs=panels(inputs)
    nursery=Nursery(741617)
    nursery.planted.extend(reg.planted)
    plants=load_floor(world)
    q=Plans(dest,proof,'Waysides')
    # The map also keeps positional numbers for older destinations.
    # Append this group after the original address blocks, never interleave it.
    places=Plans(dest,proof,'ZPromenades')
    failures=[]
    with (proof/'parkland.tsv').open('w') as book,(dest/'Courts.tsv').open('w') as contour, \
         (proof/'houses.tsv').open('w') as branches:
        for k in QUARTERS:
            seed=np.random.default_rng(53*k+129)
            a=Clearing(plots,k,reg)
            p=island_plots(q,k)
            anchors=seedblocks(a,seed)
            here=anchors[-1]
            if here:
                shelter(p,here,next(signs))
                print('shelter',k,*np.round(a.origin+here.xy,3),here.axis,here.width,here.depth,
                      round(here.gap,3),sep='\t',file=contour)
            if k in SQUARES:
                plot=anchors[0]
                assert plot is not None,k
                code=680000+k*10
                panel=next(signs)
                local=plot.frame(p)
                path(local,plot)
                try:
                    SQUARES[k](local,plot,nursery,panel)
                except Exception:
                    traceback.print_exc()
                    failures.append(k)
                    continue
                _,title,subtitle,*_=q.signs[panel]
                places.sites(code,k,'landmark',title,local.at(.0,1.02,.043),
                    math.degrees(local.a)+90.,DIST[k].street+' '+subtitle)
                local.test('court'+str(k),.0,1.02,.043)
                print('yard',k,*np.round(a.origin+plot.xy,3),plot.axis,plot.width,
                    plot.depth,round(plot.gap,3),sep='\t',file=contour)
            # The branch survey reuses exactly the occupied mask after
            # siting the stops and yards. Reserve walls, service lanes and
            # entrances before scattering trees, grass or fallen boughs.
            exports(branches,k,street_survey(a))
            planted=tend(p,a,nursery,plants)
            print(k,DIST[k].name,*(int(bool(t)) for t in anchors),*planted,sep='\t',file=book,flush=True)
            print(k,DIST[k].name,*(int(bool(t)) for t in anchors),*planted)
    if failures:raise RuntimeError(f'Invalid courts {failures}')
    q.end()
    places.end()
    nursery.save(dest,proof)
    store(dest/'Forest.bin',plants.tobytes())

if __name__=='__main__':
    m=list(map(Path,sys.argv[1:]))
    terrain(*m[:5],m[5:])

