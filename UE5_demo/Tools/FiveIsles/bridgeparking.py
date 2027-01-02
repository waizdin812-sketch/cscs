"""Repair short city parking manoeuvres displaced by the viaduct.

Keep the old roster byte-for-byte. Load these geometry records only
against the matching survey, with the same resident, bay, address, door,
work rota and drive indices. Recompute each clock from its real path.
"""
from dataclasses import dataclass
from pathlib import Path
import io,struct,zlib
import numpy as np
from atlas import DATA,store
from motorgraph import unit,chain,heading,eased

@dataclass(frozen=True)
class Space:
    door:int
    centre:tuple
    target:tuple
    join:tuple
    walk:tuple
    run:float=13.

# The first occupied space at the eastern end was bisected by the new
# parapet. Redistribute the same three cars within the existing gravel
# row. Keep the last bay and the poles at both ends of the row clear.
_EAST={
    1978:Space(10439,(2369.335,108.325),(2372.32,108.93,8.858),
        (2383.5,105.5),((2371.75,105.45,8.706),)),
    1979:Space(10441,(2373.204,108.979),(2375.30,109.40,8.901),
        (2383.5,105.5),((2374.29,105.5,8.67),)),
    4180:Space(10441,(2376.868,109.62),(2378.32,109.96,8.944),
        (2383.5,105.5),((2377.43,105.5,8.701),))}
# At the west ramp the original employee parking was directly underneath
# the two entrance lanes. Move each space outwards to the corresponding
# shoulder, with a walk around the end of the rail to the original house.
_OUTER=Space(10253,(1436.968,206.937),(1433.32,213.72,8.34),
             (1433.5,195.5),((1435.38,216.62,8.585),(1437.7,215.36,8.64),
                             (1442.72,214.79,8.534),(1447.8,205.25,8.26),
                             (1445.36,199.38,8.118),(1444.21,196.46,7.988),
                             (1442.22,195.85,7.882),(1439.31,194.86,7.84),
                             (1436.48,194.53,7.817)),10.6)
_INNER=Space(10253,(1438.867,202.949),(1438.86,197.88,7.95),
             (1435.5,197.5),((1435.65,198.38,7.852),),11.)
def spaces(survey):
    return {3822:_INNER,5061:_OUTER} if survey else {5044:_OUTER,**_EAST}

def driver_side(point,angle):
    site=np.array(point)
    theta=np.deg2rad(angle)
    ahead=np.array((np.cos(theta),np.sin(theta),0.))
    return site+.282*ahead+1.53*np.array((ahead[1],-ahead[0],0.))

def manoeuvre(original,translation,space,arrival):
    """Ease a private reverse and turn back into the unmodified city lane.

    Travel is measured from the bay, including the initial reverse.
    Preserve the halt for the gear change and the signal flags. Gradually
    rejoin the original street, correcting heading and time by distance.
    """
    run=space.run
    d=original[::-1] if arrival else original
    p=d[:,:3]
    s=chain(p)
    extension=max(21.,np.linalg.norm(translation[:2])*4.63)
    weight=eased((run+extension-s)/extension)
    assert weight[-1]==0.
    moved=p+weight[:,None]*translation
    if arrival and space is _OUTER:
        # Hold the northbound lane past the projecting corner of the
        # old footway. Turn off only when clear of the kerb, retaining
        # the direction and stopping point of the final straight.
        lead=eased((s-run)/(24.-run))
        trail=eased((run+extension-s)/(run+extension-28.))
        moved[:,0]+=2.56*lead*trail
    result=d.copy()
    result[:,:3]=moved
    delta=np.gradient(moved,axis=0)
    source=np.gradient(p,axis=0)
    turn=(heading(delta)-heading(source)+180.)%360.-180.
    ramp=(s>run-.01)&(s<run+extension+1.3)
    result[ramp,4]+=turn[ramp]
    ratio=np.diff(chain(moved))/np.maximum(1.e-7,np.diff(s))
    dt=abs(np.diff(d[:,3]))
    # The reversal includes the time spent at a complete standstill.
    ratio=np.where(np.diff(s)<.04,1.,ratio)
    if np.max(np.abs(turn[ramp]))>27. or ratio.min()<.46 or ratio.max()>1.55:
        raise ValueError(('approach',p[0],turn[ramp],ratio.min(),ratio.max()))
    result=result[::-1].copy() if arrival else result
    durations=dt*ratio
    result[:,3]=np.r_[0.,np.cumsum(durations[::-1] if arrival else durations)]
    assert np.all(np.diff(result[:,3])>0.) and result[-1,3]<3200.
    return result

def rebuild(data,survey,output,audit,expected=None):
    network='Survey' if survey else 'Union'
    archive=(data/network/'Services.rdg').read_bytes()
    checksum=zlib.crc32(archive)
    if expected is not None and checksum!=expected:
        raise ValueError(('roster changed since the route survey',network))
    raw=zlib.decompress(archive[4:])
    version,stops,links,_=struct.unpack_from('<4i',raw)
    assert version==13254
    at=36+struct.unpack_from('<i',raw,32)[0]*4
    file=io.BytesIO()
    def write(fmt,*args):file.write(struct.pack('<'+fmt,*args))
    def xyz(v):file.write(np.asarray(v,dtype='<f4').tobytes())
    changed={}
    entries=0
    sites=spaces(survey)
    for i in range(stops):
        door,bay,n,x,y,z,angle,ent,landing,level,detail=struct.unpack_from('<3i4f4i',raw,at)
        walk=np.frombuffer(raw,'<f4',3*n,at+44).reshape(-1,3).astype(float)*.01
        at+=44+12*n
        if bay not in sites:continue
        change=sites[bay]
        origin=np.array([x,y,z])*.01
        assert np.linalg.norm(origin[:2]-change.centre)<.04 and door==change.door
        start=np.array(change.target)
        candidates=np.flatnonzero(np.linalg.norm(walk[:,:2]-change.join,axis=1)<.03)
        if not len(candidates):raise ValueError((bay,change.join,walk))
        entry=candidates[0]
        assert entry<ent and (landing<0 or entry<=landing)
        path=np.vstack((driver_side(start,angle),*change.walk,walk[entry:]))
        adjust=len(path)-len(walk)
        assert np.all(np.diff(chain(path))>.01)
        write('6i',i,door,bay,len(path),ent+adjust,landing+adjust if landing>=0 else -1)
        xyz(np.r_[start*100.,angle])
        xyz(path*100.)
        changed[i]=start-origin,change
        if audit:audit.stop(network,i,change,angle,path,ent+adjust)
    assert len(changed)==len(sites)
    for i in range(links):
        a,b,n=struct.unpack_from('<3i',raw,at)
        at+=12
        if a in changed or b in changed:
            assert (a in changed)!=(b in changed)
            seq=np.frombuffer(raw,'<f4',n*8,at).reshape(n,8).astype(float)
            seq[:,:3]*=.01
            index=b if b in changed else a
            translation,space=changed[index]
            shift=manoeuvre(seq,translation,space,index==b)
            assert len(shift)==n
            if audit:audit.street(network,i,index,seq,shift,index==b)
            shift[:,:3]*=100.
            write('4i',i,a,b,n)
            xyz(shift)
            entries+=1
        at+=32*n
    header=struct.pack('<iIii',18301,checksum,len(changed),entries)
    assert len(changed)*2<=entries<=96 and file.tell()<4*1024*1024-16
    store(output/('BaysSurvey.bin' if survey else 'Bays.bin'),header+file.getvalue())

def publish(destination,audit=None):
    for survey in (False,True):rebuild(DATA,survey,destination,audit)

