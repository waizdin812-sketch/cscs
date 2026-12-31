"""Tidal cuts, sandy headlands and the volcanic east rim of Yueting.
The two approaches are made of ordinary terrain. They contain no deck, sea
level override, invisible collider or fast-travel trigger. The channels are
cut AFTER street grading so a road embankment cannot close either mouth.
"""
import numpy as np
import cv2
from scipy.spatial import cKDTree
from routes import follow
from districts import DIST

# Four sea channels meet at three-way tidal races. Half widths are surveyed at
# mean tide. Coordinates are shared by the chart, wet banks and packet boats.
SOUNDS=[
 ('青椰水道',[(712,3160,64),(702,3604,77),(628,3844,58),(576,4036,76),(556,4240,54),(644,4416,61)]),
 ('鱼旗门',[(-940,4512,68),(-468,4456,70),(-196,4480,52),(68,4448,76),(354,4512,54),
     (507,4536,66),(644,4416,61),(904,4356,84),(1176,4252,54),(1476,4308,77),(1836,4256,57)]),
 ('珠汊',[(507,4536,66),(406,4776,53),(348,4952,43),(384,5140,62),(312,5376,53),
     (40,5472,46),(-304,5584,82),(-692,5648,75)]),
 ('南帆海峡',[(312,5376,53),(544,5332,65),(860,5340,42),(1160,5212,82),(1400,5256,57),(1620,5144,65)]),
 ('灯塔长汐',[(2376,3612,82),(2100,3872,97),(1880,4056,70),(1836,4256,57),(1716,4452,52),
     (1580,4652,63),(1492,4876,57),(1620,5144,65),(1416,5440,40),(1384,5640,59),
     (1500,5912,63),(1444,6140,72),(1344,6636,70)])]

HEADLANDS={
    'oyster':[(-912,2812,79),(-948,2936,132),(-1000,3120,167),(-914,3320,223),
        (-716,3516,156),(-520,3648,154),(-296,3792,221),(-160,3952,208),(132,4016,220)],
    'basalt':[(2336,2700,119),(2376,2844,176),(2452,3056,226),(2348,3232,170),
        (2084,3392,201),(1916,3560,158),(1632,3672,202),(1484,3864,156)]}

def cells(t,rect):
    x0,y0,x1,y1=(np.asarray(rect)+5120)//4
    r=np.s_[y0:y1,x0:x1]
    j,i=np.mgrid[y0:y1,x0:x1].astype('f')
    return r,i*4.-5120.,j*4.-5120.

def smooth(t):
    f=np.clip(t,0.,1.)
    return f*f*(3.-f*2.)

def distances(poly,x,y):
    # Nearest station and continuously varying deposit width. Sample every
    # 1.3m so no 4m terrain point sees a step in the beach profile.
    points=follow(poly,1.3)
    tree=cKDTree(points[:,:2])
    d,k=tree.query(np.stack((x,y),axis=-1),distance_upper_bound=522.,workers=4)
    return np.minimum(d,524.).astype('f'),points[np.minimum(k,len(points)-1),2].astype('f')

def relief(seed,x):
    rng=np.random.default_rng(seed)
    def noise(scale):
        h,w=x.shape
        return cv2.resize(rng.standard_normal((max(2,round(h*4/scale)),max(2,round(w*4/scale))),dtype='f'),
                          (w,h),interpolation=cv2.INTER_CUBIC)
    return noise

def raise_necks(t):
    for i,(key,rect,ward) in enumerate((('oyster',(-1536,2544,448,4384),41),
                                        ('basalt',(988,2412,3000,4268),44))):
        r,x,y=cells(t,rect)
        noise=relief(4419+i*69,x)
        d,radius=distances(HEADLANDS[key],x,y)
        field=radius-d+23.*noise(127)+9.*noise(48)+2.4*noise(14)
        # Follow the west wharf wall, curving out to keep the old fishing
        # pier, rail platform and the two ferry tracks in open water.
        if key=='oyster':
            harbour=np.interp(y,[2770.,3100.,3220.,3440.,3576.,3680.,3880.],
                              [-824.,-824.,-758.,-496.,-228.,45.,336.])
            edge=np.minimum(y-2828+5*noise(39),harbour-x)
            field=np.minimum(field,np.maximum(edge,np.minimum(33.-np.abs(y-2868),-739.-x)))
            # The outer beach rolls into a ridge of dune grass above a
            # shallow backwater, leaving a second line beside the carriageway.
            humps=5.7+2.9*noise(97)+1.04*noise(23)+.38*noise(11)
            humps+=11.*np.exp(-((x+1060)/114.)**2-((y-3212)/192.)**2)
            humps+=15.*np.exp(-((x+360)/224.)**2-((y-3904)/87.)**2)
            bench=.14+field*.066+noise(22)*.25
            plain=np.maximum(3.7,humps)
            dry=bench+smooth(field/87.)*(plain-bench)
            level=np.where(field<0.,np.maximum(-30.,field*.177),dry)
            # Low quays have a level dry apron, no second road deck.
            lip=np.maximum(np.abs(y-2867.)-14.,np.abs(x+851.)-37.)
            level+=smooth((28.-lip)/28.)*(3.36-level)
        else:
            # Eroded volcanic promontory. The crest and sheltered beach
            # run on opposite sides of the road and remain independently walkable.
            field=np.minimum(field,y-2572.-22.*noise(106))
            crags=7.+15.*(1.-np.abs(noise(128)))+6.*noise(62)+1.86*noise(18)
            crags+=52.*np.exp(-((x-2532)/126.)**2-((y-3072)/154.)**2)
            crags+=33.*np.exp(-((x-2024)/218.)**2-((y-3516)/90.)**2)
            shelf=.8+field*.128+.35*noise(20)
            cliff=np.where(x>2350,.48,.19)
            level=np.where(field<0,np.maximum(-30.,field*cliff),
                           shelf+smooth(field/116.)*(np.maximum(6.,crags)-shelf))
            level=np.minimum(level,7.+np.maximum(y-2760.,0.)*.26)
        # Lower the new layer out of sight below the old survey. All
        # visible stretches have terrain underneath even after road removal.
        old=t.core[r]
        level=np.minimum(level,np.where(old>1.2,old-.36,level))
        own=level>t.h[r]
        t.h[r][own]=level[own]
        mask=own&(level>-20.)
        t.region[r][mask]=4
        t.ward[r][mask]=ward
        t.wet[r][mask]=0.

def tidal_channels(t):
    r,x,y=cells(t,(-1080,3220,3064,6800))
    noise=relief(7260,x)
    bank=np.full_like(x,1000.)
    for name,p in SOUNDS:
        d,radius=distances(p,x,y)
        bank=np.minimum(bank,d-radius)
    bank+=noise(92)*12.4+noise(32)*5.3+noise(10.)*1.26
    # Deep outside bends, two-step littoral shelves, eroded cobble on
    # the eastern ridge and coral sand in the inner lagoons.
    seam=noise(59)
    bank=np.maximum(bank,-67.)
    gentle=smooth((1596.-x)/280.)
    lip=bank*(.183-.113*gentle)+noise(28)*.19
    bottom=np.maximum(-21.,bank*(.39+.068*seam))
    top=t.h[r]
    u=smooth(bank/(64.+36.*gentle))
    natural=np.where(bank<0,bottom,lip+(top-lip)*u)
    t.h[r]=np.minimum(top,natural)
    # All water in a strait is real ocean at z=0. Never stack a river mesh
    # over an inlet or leave an elevated lake wall at the estuary.
    t.wet[r][bank<22.]=0.
    t.wet[r][t.h[r]<.05]=0.
    # Assign the landward sections by connectivity, rather than Voronoi
    # distance across a water channel. The two joined shoulders end north
    # of this crop. Ignore small off-shore rocks with no permanent address.
    _,comp=cv2.connectedComponents((t.h[r]>.17).astype('u1'))
    id_of=lambda x0,y0:comp[(y0-3220)//4,(x0+1080)//4]
    ids=[]
    for address in (41,42,43,44,45,46):
        w=DIST[address]
        label=id_of(w.x,w.y)
        assert label>0 and label not in ids,(address,label,ids)
        ids.append(label)
        active=(comp==label)&(t.region[r]==4)
        area=int(np.count_nonzero(active))*16
        print('tidal land',address,w.name,label,area)
        if address==46:
            assert label==id_of(DIST[47].x,DIST[47].y),'the sea separated the ridge path'
            if_notice=(y>5488.)|((y>5312.)&(x<2028.))
            t.ward[r][active]=np.where(if_notice[active],47,46)
        else:t.ward[r][active]=address
    # These small sites are deliberately left outside the arterial earthworks.
    assert id_of(1916,5588)==ids[5] and id_of(900,4672)==ids[2] and id_of(148,5204)==ids[1]
