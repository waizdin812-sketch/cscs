"""Synthesize tileable material samples. RGB stores reflectance variation, relief and roughness."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
import sys
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(132)
n=1024
y,x=np.mgrid[0:n,0:n]/n
def field(s,t=None):
    a=gaussian_filter(rng.standard_normal((n,n)),(s,t or s),mode='wrap')
    return a/a.std()
def pack(name,albedo,height,rough):
    Image.fromarray(np.uint8(np.clip(np.dstack((albedo,height,rough))*255,0,255))).save(out/('LW_'+name+'.png'))
def chips(count,lo,hi):
    # Project a distribution of aggregate sizes into a bed. Larger stones lie below the fines.
    import cv2
    cv2.setNumThreads(1)
    a=np.zeros((n,n),'f')
    for u,v,r in zip(rng.integers(n,size=count),rng.integers(n,size=count),rng.uniform(lo,hi,count)):
        c=rng.uniform(-1,1)
        angle=rng.integers(180)
        for i in [u]+([u+n] if u<hi else [u-n] if u>n-hi else []):
            for j in [v]+([v+n] if v<hi else [v-n] if v>n-hi else []):
                cv2.ellipse(a,(int(i),int(j)),(int(r),max(1,int(r*.63))),int(angle),0,360,c,-1)
    return gaussian_filter(a,.61,mode='wrap')
# 2.8 m quarter-sawn boards, 38 cm across. Latewood and open pores run along the fibres.
warp=field(24,84)*.004+field(6,112)*.0016
radial=(y+warp)*72+.38*np.sin(6.283185*x+field(60,68)*.32)
bands=(.5+.5*np.cos(radial*2*np.pi))**5
pores=np.maximum(field(.7,4)-1,0)*(.3+bands)
rays=field(1.3,31)
pack('Grain',.55-.19*bands+.043*rays-.088*pores+.046*field(18,79),.51-.08*bands+.035*rays-.19*pores,.44+.07*bands+.075*pores-.03*rays)
# 90 cm cast concrete. Air pockets cut the cement paste, not the exposed stones.
grit=chips(12300,1,6)
holes=np.maximum(-chips(1400,1,5)-.27,0)*(abs(grit)<.13)
paste=field(2)*.027+field(23)*.029+field(1,48)*.012
pack('Cast',.51+paste+grit*.11-holes*.46,.53+paste*.59+grit*.16-holes*.72,.71+paste-grit*.13+holes*.27)
# Fired clay with small inclusions and drag striations from extrusion.
clay=field(3,8)*.052+field(1,12)*.023
sand=chips(26000,1,3)
pack('Clay',.5+clay+.13*sand,.51+clay*.6+.2*sand,.73+clay*.5-.05*sand)
# 1.6 m wearing course with exposed coarse aggregate, aggregate fines and bitumen.
rock=chips(48000,1,5)
binder=field(2,9)*.019
fines=field(.54)*.055
pack('Road',.49+.32*rock+fines+binder,.49+.4*rock+fines*1.3,.68+abs(rock)*.18+fines-binder)
# Powder coat and moulded shell samples.
skin=field(1.75)*.027+field(.5)*.014
pack('Enamel',.5+skin*.37,.5+skin,.345+skin*1.36)
pebble=field(1.1)
pack('Shell',.5+pebble*.02,.51+pebble*.048,.52+pebble*.05)
# Lime render with trowelled patches, sand and open pores.
lime=field(4,18)*.018+field(35,28)*.026
pack('Render',.5+lime+sand*.08,.5+lime*.44+sand*.16,.805+lime-.04*sand)
# 180 mm heavy furnishing weave, 124 warp ends and 112 picks. Alternate
# over/under crossings bend each yarn, with long fibres following the tow.
warp=x*124+field(44,4)*.022
weft=y*112+field(4,62)*.027
crossing=np.cos(np.pi*warp)*np.cos(np.pi*weft)
strength=np.clip(.5+crossing*1.87,0,1)
wx=np.maximum(.0,np.cos(np.pi*2*warp)*.485+.5)**.64
wy=np.maximum(.0,np.cos(np.pi*2*weft)*.48+.5)**.59
fibres=strength*field(8,.43)+(1.-strength)*field(.43,11)
raised=np.maximum(wx*(.48+.52*strength),wy*(1.-.52*strength))
pack('Flax',.447+raised*.089+fibres*.039+field(22)*.013,
     .246+raised*.453+fibres*.028,.887-.093*raised+fibres*.033)
# Weathered tuff. Bedding, open vesicles, hard inclusions and eroded matrix
# have separate scales. The colour of each cut stone is supplied by the mesh.
band=field(16,131)*.06+field(3,81)*.023
qy=y+field(45,170)*.028+field(9,49)*.003
bedded=map_coordinates(band,[qy*n,x*n],order=1,mode='grid-wrap')
holes=np.maximum(-chips(7206,1,10)-.22,0.)
lapilli=chips(9900,1,7)
grain=field(.72)*.036
pack('Tuff',.533+grain+bedded-.38*holes+lapilli*.151,
     .524+grain+bedded*.83-.578*holes+lapilli*.101,.74+grain-.44*bedded+holes*.173-.074*lapilli)
# Cohesive clay loam. Raised gravel sheds water, the compressed soil between
# pieces holds moisture. Use only for exposed earth in banks and mounds.
clods=field(6.5)*.62+field(23)*.38
pebbles=chips(17047,1,8)
fines=field(.65)*.049+field(2.7)*.042
soil=np.tanh(clods*.88)*.154
pack('Loam',.48+soil*.7+pebbles*.174+fines,
     .49+soil+np.maximum(pebbles,0)*.304+fines*.99,.76+soil*.62-.065*pebbles+fines*.46)

# Solution-dyed nylon loops on a 0.52 m sample. Pile is combed into rows
# 3.25 mm apart, with a shallower cut through the return of each loop.
comb=x*160.+.047*field(26,8)+.019*field(3,2)
tuft=y*127.+.177*np.sin(np.pi*2*comb)+.077*field(4)
arch=np.sqrt(.5+.5*np.sin(comb*2*np.pi))*(.86+.14*np.cos(tuft*2*np.pi))
streaks=.048*field(34,.78)+.043*field(3,.61)+.028*field(.61)
pack('Pile',.394+arch*.16+streaks,.215+arch*.503+streaks,.821+streaks*.65-.04*arch)

# Pressed mineral fibre. Narrow fissures and drilled acoustic pores in a
# 600 mm tile are independent of the much wider T profile and field joint.
openings=chips(15830,1,4)
holes=np.maximum(.0,-openings-.066)
dry=field(.63,.84)*.022+field(8.,1.3)*.014
pack('Fibre',.522+dry-.53*holes,.53+.92*dry-.69*holes,.851+.048*holes+dry)

# Cut mineral fragments suspended in terrazzo, ground flat after curing.
# Angular chips span 1.8 to 15 mm in a 0.83 m sample. The infill is softer
# than the aggregate, particularly along the pits left by polishing.
def terrazzo():
    import cv2
    a=np.zeros((n,n),'f')
    for count,lo,hi in ((19000,.9,2.45),(3721,2.47,5.5),(876,5.5,9.2)):
        for i in range(count):
            origin=rng.integers(n,size=2)
            angle=rng.uniform(0.,np.pi)
            axes=rng.uniform(lo,hi,2)
            t=np.arange(6)*np.pi/3+angle
            points=np.c_[np.cos(t),np.sin(t)]*axes*rng.uniform(.64,1.2,(6,1))
            poly=cv2.convexHull(np.rint(origin+points).astype('i4'))
            tone=rng.choice([-.89,-.63,.36,.64,.98])
            for u in (0,n if origin[0]<hi*1.5 else -n if origin[0]>n-hi*1.5 else 0):
                for v in (0,n if origin[1]<hi*1.5 else -n if origin[1]>n-hi*1.5 else 0):
                    if not u and not v:continue
                    cv2.fillConvexPoly(a,poly+np.array([u,v],'i4'),float(tone))
            cv2.fillConvexPoly(a,poly,float(tone))
    stones=gaussian_filter(a,.55,mode='wrap')
    loss=np.maximum(.0,-chips(769,1,3)-.54)
    fill=field(42,22)*.013+field(1.6)*.016
    pack('Mosaic',.523+stones*.368+fill-.33*loss,
         .501+abs(stones)*.078+.71*fill-.451*loss,
         .374-abs(stones)*.083+1.21*fill+loss*.28)
terrazzo()
