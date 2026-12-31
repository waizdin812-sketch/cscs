"""One continuous shaded elevation and sea chart for the whole 12,288 m square.
The legacy centre remains sampled from its installed, corrected heightfield.
Do not infer low relief from whether a cell is part of a new terrain page.
"""
import sys
from pathlib import Path
import numpy as np
import cv2

from districts import WARDS
from routes import arterials,ports

def draw(fields,center,folder,proof):
    h=fields['top']
    z=h.copy()
    old=np.zeros_like(h)
    old.fill(-30.)
    old[1024:2049,1024:2049]=center['h'][::2,::2]
    z=np.maximum(z,old)
    assert z.shape==(3073,3073)
    inside=(z>.2)&(fields['wet']<.1)
    def illumination(s,slope):
        smooth=cv2.GaussianBlur(z,(0,0),s)
        y,x=np.gradient(smooth*.25)
        x*=slope;y*=slope
        dot=(.71+.57*x+.42*y)/np.sqrt(1.+x*x+y*y)
        return (dot-.71)
    light=np.clip(1.+illumination(1.23,2.)*.46+illumination(4.7,2.8)*.51+illumination(17.,3.)*.39,.43,1.36)
    surface=np.zeros((*h.shape,3),'u1')
    for k,p in enumerate([[223.,149,109,111,142,172,197,244],[201.,170,151,148,140,155,181,245],
                          [151.,128,103,102,101,131,171,248]]):
        surface[:,:,k]=np.clip(np.interp(z,[.4,4.,14.,46.,90.,166.,224.,305.],p)*light,0,255).astype('u1')
    salt=cv2.distanceTransform((1-inside.astype('u1')),cv2.DIST_L2,3)*4.
    depth=np.exp(-salt/121.)
    contour=1.+.039*np.cos(salt*.18)*np.exp(-salt/128.)
    for k,(lo,hi) in enumerate([(24.,65.),(52.,112.),(69.,128.)]):
        surface[:,:,k]=np.where(inside,surface[:,:,k],(lo+(hi-lo)*depth)*contour).astype('u1')
    surface[fields['wet']>.1]=(71,137,158)
    # Retain the measured centre road/deck pixels at this scale. Small
    # bridges and elevated runways need not have land directly underneath.
    g=center['grid'].reshape(1024,4,1024,4)
    roads=np.sum(g==1,axis=(1,3))
    decks=np.sum(g==2,axis=(1,3))
    core=surface[1024:2048,1024:2048]
    core[(decks>=9)&(roads<4)]=[156,158,133]
    core[roads>=4]=[244,210,140]
    for r in arterials()+ports():
        p=np.rint((r.sample(3.)[:,:2]+5120.)/4.).astype('i')
        if r.kind=='tube':
            road_level=r.sample(3.)[:,2]
            for i in range(len(p)-1):
                if road_level[i]<9. and i%10>5:continue
                cv2.line(surface,tuple(p[i]),tuple(p[i+1]),(182,229,230) if road_level[i]<9. else (245,214,158),2,cv2.LINE_AA)
        else:
            cv2.polylines(surface,[p],False,(109,87,70),4,cv2.LINE_AA)
            cv2.polylines(surface,[p],False,(245,214,158),2,cv2.LINE_AA)
    # Military terminal, parallel taxiway and the two runway thresholds.
    from northarc import airxy
    def airbox(u,v,w,d,c):
        points=np.rint((np.array([airxy(u+i*w*.5,v+j*d*.5) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))])+5120.)/4.).astype('i')
        cv2.fillConvexPoly(surface,points,c,lineType=cv2.LINE_AA)
    airbox(-78,188,950,168,(141,148,131))
    airbox(0,88,1630,17,(238,208,156))
    for u in (-812,-450,0,430,812):airbox(u,54,17,116,(238,208,156))
    airbox(0,0,1680,46,(80,92,99))
    for u in range(-801,815,57):airbox(u,0,32,6,(239,228,184))
    for u in (-821,821):airbox(u,0,20,40,(245,216,159))
    for w in WARDS:
        u,v=np.rint((np.asarray([w.x,w.y])+5120.)*.25).astype('i')
        for a,b in [(30,0),(0,30)]:
            cv2.line(surface,(u-a,v-b),(u+a,v+b),(246,219,165),2,cv2.LINE_AA)
    folder.mkdir(exist_ok=True,parents=True);proof.mkdir(exist_ok=True,parents=True)
    assert cv2.imwrite(str(folder/'World.png'),surface[:,:,::-1])
    preview=cv2.resize(surface,(1536,1536),interpolation=cv2.INTER_AREA)
    for w in WARDS:
        u,v=np.rint((np.asarray([w.x,w.y])+5120.)/8.).astype('i')
        cv2.circle(preview,(u,v),11,(25,31,42),-1,cv2.LINE_AA)
        cv2.putText(preview,str(w.key),(u-7,v+4),0,.38,(250,238,206),1,cv2.LINE_AA)
    assert cv2.imwrite(str(proof/'atlas.png'),preview[:,:,::-1])
    for name,part in [('centre',np.s_[1024:2049,1024:2049]),('north',np.s_[:1024,1024:2049]),('east',np.s_[1024:2049,2049:]),
                   ('south',np.s_[2049:,1024:2049]),('west',np.s_[1024:2049,:1024])]:
        print(name,'elevation',z[part].min(),z[part].max(),'light spread',light[part][inside[part]].std())
        assert light[part][inside[part]].std()>.047
    assert cv2.imwrite(str(proof/'centre.png'),core[:,:,::-1])
if __name__=='__main__':
    a,b,c,d=map(Path,sys.argv[1:])
    draw(np.load(a/'fields.npz'),np.load(b),c,d)
