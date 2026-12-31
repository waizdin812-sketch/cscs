"""Distinct western shelf and eastern volcanic arc of the southern province.
World axes, metre heights and wetness use the common 4 m field. Island masks
are independent of the elevated roads and from all of the 160 art packages.
"""
import cv2
import numpy as np
from tidelands import cells,smooth,relief
from districts import DIST
from routes import follow

# Separate shore surveys. Shelf widths and erosion profiles change by coast.
WEST={
48:[(-2824,3996),(-2512,3752),(-2144,3788),(-1844,3528),(-1480,3592),(-1128,3892),
    (-1160,4096),(-862,4264),(-944,4636),(-1232,4760),(-1556,4544),(-1724,4800),
    (-2044,4696),(-2180,4484),(-2536,4548),(-2824,4372),(-2524,4008)],
49:[(-4884,3992),(-4620,3588),(-4276,3548),(-3992,3256),(-3484,3324),(-3224,3652),
    (-3524,3892),(-3284,4080),(-3052,4156),(-2928,4524),(-3304,4744),(-3612,4668),
    (-3808,5012),(-4212,5156),(-4484,4924),(-4416,4548),(-4740,4500),(-4852,4368),
    (-4636,4144)],
50:[(-4688,5520),(-4352,5384),(-4172,5532),(-3852,5268),(-3672,5176),(-3212,5268),
    (-3076,5476),(-2776,5648),(-2664,5988),(-2756,6264),(-3072,6324),(-3232,6708),
    (-3528,6960),(-3940,6860),(-3988,6616),(-4408,6604),(-4680,6316),(-4528,5936)],
51:[(-2400,5160),(-2104,5028),(-1728,5192),(-1456,4944),(-1228,4928),(-964,5160),
    (-1052,5424),(-644,5620),(-432,5972),(-724,6260),(-1108,6140),(-1328,6452),
    (-1176,6788),(-1492,6912),(-1948,6640),(-2208,6640),(-2448,6276),(-2316,5952),
    (-2532,5668)]}
EAST={
52:[(3140,4600),(3500,4312),(3656,3956),(4132,3712),(4636,4116),(4584,4488),
    (4804,4656),(4580,4968),(4248,4976),(4032,5448),(3648,5428),(3532,5124),
    (3256,5256),(2936,5032),(3008,4756)],
53:[(4248,3528),(4476,3144),(4908,3240),(5264,3064),(5696,3300),(6124,3064),
    (6448,3280),(6784,3368),(6916,3712),(6500,3816),(6452,4024),(6072,4288),
    (5828,4072),(5596,4356),(5016,4488),(4904,4216),(5012,3912),(4536,3868)],
54:[(4948,4636),(5440,4568),(5632,4724),(5956,4516),(6428,4292),(6884,4600),
    (6752,5028),(6948,5376),(6720,5692),(6812,6096),(6400,6196),(6104,6664),
    (5680,6552),(5784,6128),(5316,5988),(5112,5480),(4748,5208)],
55:[(2988,5760),(3296,5460),(3588,5688),(3932,5600),(4376,5284),(4744,5468),
    (4956,5828),(4704,6088),(5080,6404),(4864,6784),(4412,6924),(4172,6716),
    (3872,6936),(3416,6788),(3324,6460),(2892,6476),(2788,6080)]}

# Off-lying natural cays. The three low sandbars inside the lagoon have no
# fixed road. A keel-width passage remains to the open sea at either end.
CAYS=[
 (48,-2648,3500,124,60,6),(48,-1744,3296,248,65,3.7),(48,-1276,3460,92,62,8.2),
 (49,-4516,3124,184,118,23),(49,-3184,3548,65,103,14),
 (50,-3276,5720,62,48,4),(50,-4032,5752,63,39,3.3),(50,-3112,6116,44,88,4.2),
 (51,-2580,6552,58,109,16),(51,-420,6536,172,93,11),(51,-88,6408,89,51,5),
 (52,3376,4056,82,104,12),(52,4140,3548,88,81,53),
 (53,6644,3972,147,66,31),(53,6860,4176,65,85,21),
 (54,6564,6596,212,108,63),(54,6864,6344,53,137,37),(54,5564,6776,82,104,18),
 (55,5336,6340,82,126,17),(55,2936,6816,161,72,6),(55,3140,6668,87,41,7)]

def outline(points,x,y,noise,amp):
    polygon=np.rint((np.array(points)-[x[0,0],y[0,0]])*.25).astype('i')
    shape=np.zeros(x.shape,'u1')
    cv2.fillPoly(shape,[polygon],1)
    bank=4.*(cv2.distanceTransform(shape,cv2.DIST_L2,5)-cv2.distanceTransform(1-shape,cv2.DIST_L2,5))
    return bank+amp*(noise(157)*23.+noise(72)*14.+noise(21)*6.+noise(11)*2.)

def geography(ward,x,y,field,noise):
    a=noise(247);b=noise(101);c=noise(39);d=noise(17)
    shelf=field*.064+.45+d*.16
    def dome(u,v,r,s):
        return np.exp(-(((x-u)/r)**2+((y-v)/s)**2))
    if ward==48:
        # A double sand spit, a salt marsh and the sheltered fishing beach.
        field=np.minimum(field,(np.hypot((x+2216)/348.,(y-3932)/128.)-1.)*133.-c*12.)
        field=np.minimum(field,np.hypot(x+2440,(y-3792)*.40)-74.-c*18.)
        plateau=4.2+2.*a+1.8*b+.52*c+12*dome(-1612,3948,287,168)
        shelf=field*.044+.38+d*.16
    elif ward==49:
        crest=54.*dome(-4196,3832,510,372)+25.*dome(-3940,4736,246,410)
        plateau=18.+crest+11.*a+6.2*b+1.8*c
        shelf=field*.145+1.2+d*.36
    elif ward==50:
        # Ring with a breached north wall, small reef heads and a dry town
        # protected by a peninsula on the southern side of the inner sea.
        outer=np.hypot((x+3740.)/908.,(y-5932.)/653.)
        pool=np.hypot((x+3740.)/686.,(y-5844.)/396.)
        lagoon=(pool-1.)*420.-b*34.-c*15.
        spur=224.-np.hypot(x+3688.-.08*(y-6100),np.maximum(0.,6032.-y)*.84)+b*19.+c*11.
        neck=np.maximum(np.abs(x+3972+np.sin(y*.012)*31.)-116.,y-5812.)
        field=np.minimum(field,np.maximum(lagoon,spur))
        field=np.minimum(field,neck)
        plateau=7.+27.*np.maximum(0.,outer-1.1)+4.*a+1.1*b+.72*c
        shelf=field*.081+.68+d*.18
    elif ward==51:
        plateau=12.+9.*a+5.*b+1.2*c+48*dome(-1880,6212,352,337)
    elif ward==52:
        plateau=21.+65*dome(4148,4356,304,480)+15.*a+6.*b+2.*c
        shelf=field*.246+.9+d*.33
    elif ward==53:
        from whaleback import carve
        return carve(x,y,noise)
    elif ward==54:
        # An off-centre breached summit ring with several radial gullies.
        radial=np.hypot((x-6280.)*1.1,y-5160.)
        polar=np.arctan2(y-5160.,x-6280.)
        distance=radial+28.*b+17.*np.sin(7.*polar)
        cone=214.*np.exp(-((distance-151.)/349.)**2)
        pit=np.maximum(0.,137.-distance)*1.04
        dome_folds=11.*np.cos(7.*polar+distance*.006+b)+5.*np.cos(16.*polar+distance*.009+c*.36)
        plateau=30.+13.*a+6.*b+2.1*c+cone-pit+dome_folds*smooth(distance/194.)*(cone/225.)
        plateau-=127.*dome(6448,5220,235,106)
        plateau=plateau*smooth(radial/97.)+106.*(1.-smooth(radial/97.))
        shelf=field*.277+.9+d*.38
    else:
        field=np.minimum(field,(np.hypot((x-4436)/327.,(y-6392)/168.)-1.)*172.+b*28.+c*19.)
        field=np.minimum(field,np.maximum(6436.-y,abs(x-4328.+95.*np.sin((y-6304.)*.008))-65.))
        plateau=5.2+4.*a+1.6*b+1.05*c+29.*dome(3496,6300,212,271)
        shelf=field*.038+.31+d*.075
    steep=ward in (52,53,54)
    z=shelf+smooth(field/(204 if steep else 138))*(np.maximum(2.,plateau+d*.38)-shelf)
    depth=field*(.31 if steep else .105)+d*.27
    return np.where(field>0,z,np.clip(depth,-30.,0.))

def shoulders(t,hamlets):
    for number,shape in [*WEST.items(),*EAST.items()]:
        w=DIST[number]
        p=np.asarray(shape)
        lo=p.min(axis=0)-244
        hi=p.max(axis=0)+244
        rect=np.clip([*lo,*hi],-5116,7168)
        r,x,y=cells(t,rect)
        noise=relief(4628+1051*number,x)
        field=outline(shape,x,y,noise,.93 if number!=54 else 1.33)
        heights=geography(number,x,y,field,noise)
        # Scarps slope down to a buildable urban terrace below one hundred
        # metres. Keep high summits remote from the waterfront market.
        shore=np.hypot(np.maximum(np.abs(x-w.x)-135.,0.),np.maximum(np.abs(y-w.y)-127.,0.))
        level=smooth(shore/(72 if number==53 else 216 if w.z>35 else 108))
        if number==53:
            beach=np.maximum(0.,np.hypot(x-w.x,y-w.y)-163.)
            level=smooth((beach*.72+shore*.28)/(50.+14.*noise(44).clip(-1.,1.)))
        heights=w.z+(heights-w.z)*level
        own=heights>t.h[r]
        t.h[r][own]=heights[own]
        t.wet[r][own]=0.
        t.region[r][own]=4
        t.ward[r][own]=number
    for number,u,v,rx,ry,z in CAYS:
        r,x,y=cells(t,(u-rx-80,v-ry-80,u+rx+80,v+ry+80))
        rng=relief(9637+u*2+v,x)
        d=1.-np.hypot((x-u+.2*(y-v))/rx,(y-v)/ry)+.10*rng(41)+.032*rng(12)
        h=(d*.85+d*d*.15)*z+rng(16)*.34
        h=np.where(d<0,np.maximum(-30.,d*18.),h)
        own=h>t.h[r]
        t.h[r][own]=h[own]
        t.region[r][own]=4
        t.ward[r][own]=number
    # Restore affected terraces after depositing the two land links and before
    # cutting the slipways. The small village is clear of the coast road.
    sites=[(w.x,w.y,w.z,125,118) for w in DIST.values() if 41<=w.key<=47]
    sites+=[(x,y,z,61,53) for _,(k,x,y,z) in hamlets.items() if k>=41]
    for x0,y0,z,a,b in sites:
        r,x,y=cells(t,(x0-a-100,y0-b-100,x0+a+100,y0+b+100))
        d=np.hypot(np.maximum(0.,np.abs(x-x0)-a),np.maximum(0.,np.abs(y-y0)-b))
        weight=smooth(d/96.)
        t.h[r]=z+(t.h[r]-z)*weight
        t.wet[r][d<=6.]=0.
    # Capture the original bathymetry. A route crossing open water will get
    # real spans and pilings, never a ribbon of raised seabed.
    t.before_chain=t.h[2128:,:].copy()

def reopen(t):
    r=np.s_[2128:,:]
    old=t.before_chain
    del t.before_chain
    belt=np.zeros_like(old,dtype='u1')
    for route in t.roads:
        if route.kind in ('chain','trail'):
            pts=np.rint((route.sample(1.5)[:,:2]+5120.)/4.).astype('i')
            cv2.polylines(belt,[pts-[0,2128]],False,1,120)
    taper=smooth((old-.57)/3.65)*(belt>0)+(belt==0)
    t.h[r]=old+(t.h[r]-old)*taper
