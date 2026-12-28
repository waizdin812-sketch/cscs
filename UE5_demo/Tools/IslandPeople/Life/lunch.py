"""Shared standing meal for the three civilian rigs. All distances in cm."""
from pathlib import Path
import numpy as np
from math import pi,sin,cos
import struct,sys
from restmotion import RestBody,blank,smooth,bump,blend,vecblend,V
from skeleton import apply,attach,pivots,parents,norm

def roll(t):
    return 1.-.24*smooth(t,.214,.269)-.27*smooth(t,.495,.554)-.49*smooth(t,.788,.858)

def bite(actor,t):
    q=blank()
    taste=chew=0.
    for k in (.206,.491,.78):
        taste+=bump(t,k-.119,k-.014,k+.024,k+.118)
        chew+=bump(t,k+.016,k+.074,k+.14,k+.209)*(.65+.35*sin(95*t))
    wave=sin(2*pi*t)
    actor.torso(q,V(2.3*wave,-1.,actor.p[0,2]-2.6),2+9*taste+wave,-3.-6.*wave,4-8*wave,
                -17.-14.*taste+12.*chew-3*wave,1.7*wave)
    actor.heels(q)
    face=apply(q[2],actor.p[2])+q[2,:,:3]@V(.2,10,2.8)
    size=roll(t)
    target=vecblend(V(2.+2*wave,28,actor.p[0,2]+29+4*cos(4*pi*t)),
                    face+V(0,2.1+3.8*size,-1.4),taste)
    for s in (-1,1):
        # Hold from below and close the grip as the roll gets smaller.
        wrist=target+V((6.2+3.9*size)*s,3.1,-6.6)
        if s<0:wrist+=V(-1.2,0,-.92)
        actor.arm(q,s,wrist,V(-s*.77,-.29,.54),.31,38.+11*(1-size),V(.59*s,.22,-1.))
    return q,target

def bake(source,output):
    output.mkdir(exist_ok=True,parents=True)
    people=pivots(source)
    count=276
    frames=np.zeros((count,4,64,3,4),'<f4')
    for m,p in enumerate(people[:3]):
        actor=RestBody(p,m)
        anchors=[]
        for k in range(count):
            t=min(1.,max(0.,(k-19)/248.))
            q,crumb=bite(actor,t)
            entry=smooth(k,0,19)
            drop=smooth(t,.861,1.)
            q=blend(actor.rest(k/30.),q,entry*(1-drop))
            for j,parent in parents().items():
                attach(q,j,q[j,:,:3],p[j],apply(q[parent],p[j]))
                assert norm(apply(q[j],p[j])-apply(q[parent],p[j]))<1e-4
            # One shared palette also carries the attachment. Neither a
            # per-frame bone search nor a separate pickup actor is needed.
            q[62,:,3]=vecblend((9,12,95),crumb,entry)
            q[63,:,3]=(85.,roll(t)*smooth(k,11,19),0)
            frames[k,m]=q
            anchors.append([apply(q[j],p[j]) for j in (0,2,5,11,8,14,35,51)])
        delta=np.linalg.norm(np.diff(anchors,axis=0),axis=-1).max(axis=0)
        print('lunch',m,'greatest joint step',delta.round(2),flush=True)
        assert delta.max()<22. and np.isfinite(frames[:,m]).all()
    with (output/'EatBread.bin').open('wb') as f:
        f.write(struct.pack('<3i',13806,count,4))
        f.write(frames.tobytes())

if __name__=='__main__':bake(*map(Path,sys.argv[1:]))
