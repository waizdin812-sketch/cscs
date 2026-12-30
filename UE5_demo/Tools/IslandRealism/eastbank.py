"""A small working peninsula beside the old kiln ruins.

Preserve the original haunted site and its ground. Start the new
access from the same road, west of the kiln wall. The two launch
ways open onto the southern shore of the headland.
"""
from publicworks import *
from causeways import coast_noise

def bench(p):
    s=frame(p,'slip')
    h,xy,u,v=window(s,(-112.,111.,-162.,113.),6.)
    old=np.hypot(xy[:,:,0]-2834.,xy[:,:,1]-692.)
    before=h.copy()
    spur,grit=coast_noise(v.shape,162841,(39.,21.,8.,3.1))
    forms=[(-46.,45.,-42.,39.,6.),(-43.,10.,-6.,47.,4.),(-12.,13.,6.,49.,4.),
           (24.,43.,-7.,44.,5.),(-62.,-32.,-24.,16.,14.),(38.,54.,4.,28.,8.)]
    shore=np.minimum.reduce([pad(u,v,*r)for r in forms])
    variation=smooth((shore-1.)/8.63)
    length=np.clip(38.+13.*spur+4.761*grit,19.641,56.561)
    shelf=1.-smooth((shore-1.726)/length)
    keep=smooth((old-24.)/9.21)
    keep*=1.-smooth(cv2.GaussianBlur(np.float32((sample(p.road,xy)>51)|(sample(p.clear,xy)>0)),(0,0),1.)*1.61)
    z=s.origin[2]-.081+variation*(.631*spur+1.283*grit+.211*np.sin(u*.43+v*.38))
    h+=keep*shelf*(z-h)
    # A modest fill under both verges prevents a hollow at the turn from
    # the island road. Existing sand and rock ledges stay below the works.
    way=-hypot(LOTS['slip'][1]-LOTS['slip'][4],LOTS['slip'][2]-LOTS['slip'][5])
    blend=keep*(1.-smooth((np.abs(u)-7.521)/10.42))*smooth((v-way)/13.)*(1.-smooth((v+52.)/11.))
    base=height(p.h,s.xy(.0,way)[None,:])[0]
    deck=base+(s.origin[2]-.134-base)*smooth((v-way)/(-44.-way))
    h+=blend*(deck-h)
    assert abs(h[old<=24.]-before[old<=24.]).max()<.0001
    p.stats['shipyard_shore_m2']=4*int(np.count_nonzero((before<=.17)&(h>.17)))
    p.stats['kiln_protected_points']=int((old<=24.).sum())
    p.stats['shipyard_access_m']=round(-way-39.)
    footprint(s,.0,.0,91.641,86.178,4,0,1)
    print('new yard',s.origin,s.angle,'approach',way,'kiln',s.local([2834.,692.]),'old pad',p.stats['kiln_protected_points'])

def headland(s):
    p=s.scene
    rng=np.random.default_rng(166120)
    # Salt-tolerant scrub on the bank. Avoid the two working slipways.
    for a in (-1,1):
        for j in range(12):
            x=a*rng.uniform(45.217,53.721)
            y=rng.uniform(-39.431,31.612)
            z=height(p.h,s.xy(x,y)[None,:])[0]-s.origin[2]
            if z<-2.13:continue
            tree(s,x,y,j,4.791+rng.uniform(.0,3.),False,z+.017)
        for v in (-85.,-61.):
            x=a*7.916
            z=height(p.h,s.xy(x,v)[None,:])[0]-s.origin[2]
            yards.post(s.sub(x,v,z),'船厂   ↑' if a>0 else '窑址   ↗','SHIPYARD' if a>0 else 'OLD KILNS','#194533'if a>0 else '#744330')
    for x,y in ((-37.,-44.),(32.,-44.),(-54.,18.),(46.,34.)):
        sound(s,'Rustle',x,y,1.39,32.,.171,4.,pitch=rng.uniform(.87,1.123))
