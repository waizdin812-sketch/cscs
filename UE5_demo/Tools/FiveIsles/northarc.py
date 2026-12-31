"""The northern skerries. No coast is grown by a road over water.
Two submerged galleries occupy the dashed part of the highway. The base
on Falcon Sound has an independent land mask and a marine approach only.
"""
import numpy as np
from scipy.spatial import cKDTree
import cv2
from districts import DIST
from tidelands import cells,smooth,relief
from outerarc import outline
from routes import DOCKS

# No common radial island template. Each surveyed outline has a distinct
# long axis, negative space and sediment pattern. Polygon order is coastal
# walking order, including the sides of fissures and the inside of the spits.
SHELVES={
# Goose feather: swept, forked barrier with two tidal inlets on the lee side.
56:[(-4912,-1464),(-4784,-1516),(-4716,-1652),(-4392,-1784),(-4084,-1744),
    (-3804,-1852),(-3572,-2000),(-3372,-2016),(-3056,-1908),(-2888,-1776),
    (-2728,-1564),(-2620,-1512),(-2636,-1440),(-2764,-1452),(-2920,-1556),
    (-3076,-1636),(-2952,-1512),(-2956,-1412),(-2764,-1316),(-2680,-1172),
    (-2496,-1196),(-2560,-1112),(-2768,-1112),(-2968,-1276),(-3104,-1288),
    (-3088,-1392),(-3212,-1524),(-3396,-1516),(-3612,-1640),(-3652,-1736),
    (-3896,-1648),(-4100,-1512),(-4232,-1536),(-4176,-1608),(-4356,-1644),
    (-4532,-1600),(-4628,-1472),(-4892,-1404)],
# The small oyster rock, a narrow triangular shelf with a broken sill.
57:[(-4384,-3052),(-4284,-2968),(-4108,-2904),(-4068,-2748),(-4004,-2716),
    (-4116,-2652),(-4180,-2556),(-4264,-2624),(-4408,-2700),(-4316,-2736),(-4328,-2868)],
# Dusk: a large glacial headland. Deep fingers cut west from the navigable
# sound, a long narrow fjord through the north and a stepped southern coast.
58:[(-4988,-4340),(-4888,-4576),(-4748,-4644),(-4696,-4816),(-4516,-4844),
    (-4384,-4956),(-4112,-4976),(-4004,-4916),(-4176,-4772),(-4224,-4588),
    (-4068,-4724),(-3900,-4804),(-3752,-4940),(-3444,-4884),(-3216,-4972),
    (-2880,-4944),(-2672,-4796),(-3120,-4784),(-3292,-4660),(-3680,-4632),
    (-3904,-4508),(-3500,-4552),(-3344,-4460),(-2996,-4540),(-2804,-4428),
    (-3068,-4328),(-3320,-4288),(-3200,-4160),(-3348,-4104),(-3244,-3992),
    (-3440,-3800),(-3540,-3612),(-3460,-3508),(-3600,-3276),(-3760,-3332),
    (-3912,-3496),(-3832,-3624),(-4000,-3712),(-4172,-3588),(-4572,-3544),
    (-4736,-3340),(-4748,-3536),(-4560,-3712),(-4280,-3772),(-4084,-3980),
    (-4364,-3900),(-4656,-3740),(-4872,-3820),(-4948,-4076),(-4672,-4148),
    (-4536,-4340),(-4288,-4352),(-4144,-4424),(-4660,-4400),(-4792,-4256)],
# Anvil: a curving scarp wrapped around a long sound. The works sit near
# the hinge. A split, rock-ribbed hook protects the northern roadstead.
59:[(-2780,-3216),(-2680,-3656),(-2540,-3940),(-2320,-4128),(-2124,-4176),
    (-2028,-4280),(-1692,-4068),(-1792,-3976),(-1756,-3912),(-1872,-3784),
    (-1824,-3980),(-2056,-4008),(-2212,-3872),(-2372,-3800),(-2436,-3608),
    (-2188,-3696),(-2112,-3504),(-2176,-3408),(-2116,-3324),(-2292,-3340),(-2412,-3208),(-2360,-3040),(-2052,-2916),
    (-2216,-2872),(-2464,-2928),(-2580,-3076),(-2648,-3336)],
# Otter bay: a broken volcanic rim, high on the east and open to the west.
60:[(-2396,-2064),(-2412,-2280),(-2284,-2484),(-1984,-2652),(-1792,-2692),
    (-1552,-2616),(-1420,-2452),(-1312,-2328),(-1352,-1960),(-1448,-1772),
    (-1652,-1612),(-1896,-1480),(-2252,-1552),(-2356,-1708),(-2292,-1860),
    (-2208,-1752),(-2036,-1712),(-1852,-1820),(-1772,-1912),(-1792,-2036),
    (-1900,-2112),(-1804,-2348),(-1968,-2496),(-2156,-2384),(-2284,-2180)],
# Bell: a recurved shoal, almost all of it on the lee of the western cape.
61:[(4520,-1876),(4792,-1824),(4952,-1888),(5072,-1832),(5316,-1760),
    (5484,-1824),(5420,-1660),(5280,-1612),(5224,-1452),(5004,-1464),
    (4776,-1324),(4812,-1432),(4900,-1532),(4840,-1692),(4696,-1752),(4436,-1796)],
# Grit: an eastern barrier curls back on itself. The pier is on the
# northern shore and the interior salt basin opens through the southwest.
62:[(5372,-2440),(5472,-2720),(5656,-2912),(6032,-3004),(6204,-3000),
    (6468,-2860),(6656,-2976),(6964,-2692),(6992,-2300),(6908,-1944),
    (6968,-1704),(6776,-1468),(6672,-1352),(6656,-1220),(6484,-1124),
    (6168,-1156),(5924,-1352),(5788,-1680),(5792,-1956),(5864,-2076),
    (5860,-1700),(6080,-1480),(6304,-1488),(6548,-1732),(6500,-1856),
    (6296,-1952),(6124,-1836),(6040,-1620),(5984,-1812),(6100,-2124),
    (6416,-2180),(6604,-2088),(6708,-2208),(6620,-2420),(6276,-2532),
    (6220,-2300),(6052,-2188),(5852,-2260),(5756,-2460),(5856,-2692),
    (5668,-2656),(5512,-2460)],
# Eider: a bird's bill. The exposed shelf dips into a chain of low ledges.
63:[(2960,-2272),(3116,-2524),(3456,-2628),(3740,-2848),(3988,-2896),
    (4144,-2932),(4128,-2780),(4296,-2652),(4272,-2484),(4448,-2424),(4616,-2456),
    (4820,-2376),(4928,-2448),(4892,-2344),(4628,-2272),(4456,-2316),
    (4196,-2296),(4000,-2484),(3816,-2468),(3664,-2636),(3428,-2512),
    (3156,-2412)],
# Star tower: the northern ridge runs above three south-facing sea cuts.
# The western tongue reaches well out past the high camp.
64:[(1948,-4752),(2232,-4932),(2532,-4844),(2672,-4952),(3092,-4852),
    (3400,-4684),(3624,-4728),(3908,-4540),(4156,-4508),(4292,-4128),
    (4192,-3948),(4292,-3592),(4192,-3292),(3992,-3112),(4044,-3448),
    (3944,-3616),(3916,-4000),(3796,-4128),(3816,-3488),(3628,-3176),
    (3696,-3604),(3536,-3736),(3272,-3724),(3136,-3536),(3144,-3288),
    (2924,-3140),(2876,-3368),(2740,-3468),(2772,-3724),(3036,-4064),
    (3012,-4236),(2800,-4140),(2524,-3804),(2208,-3792),(2480,-3996),
    (2568,-4200),(2712,-4448),(2436,-4492),(2296,-4372),(2072,-4420),
    (2364,-4620),(2152,-4692)],
65:[(4548,-4120),(4856,-4232),(5068,-4392),(5400,-4532),(5584,-4448),
    (5840,-4560),(5952,-4712),(6296,-4848),(6444,-4712),(6736,-4816),
    (6924,-4696),(7036,-4448),(6792,-4364),(6696,-4180),(6496,-4132),
    (6516,-4240),(6344,-4276),(6324,-3852),(6256,-3620),(6152,-3504),(5984,-3488),
    (5792,-3772),(5620,-3792),(5548,-4012),(5232,-3892),(5012,-3868),
    (4828,-3932),(4672,-3880)]}

# Shelf fragments are groups of angled ridges, crumbling teeth or sand
# bars. All measurements are independent of the size of their parent island.
CAYS=[
(56,-4604,-1188,178,41,11,-.33),(56,-4164,-1284,40,22,4,.48),(56,-3864,-1344,98,38,7,.22),
(56,-4728,-2056,262,112,47,-.42),(56,-2828,-2128,76,27,12,-.48),(56,-3656,-2256,47,20,9,-1.24),
(57,-4420,-2448,100,63,19,.85),(57,-4636,-2560,39,17,23,.7),(57,-4772,-2952,127,35,33,-.76),
(57,-3604,-2792,329,142,54,-.43),(57,-3116,-2992,60,58,12,-.46),
(58,-4868,-4896,72,54,31,-.89),(58,-4872,-3212,39,15,26,1.13),
(59,-2468,-4760,46,17,22,.23),(59,-2264,-4500,154,57,27,-.32),(59,-1504,-4012,72,31,44,1.21),
(59,-1540,-3472,416,133,93,-.85),(59,-2016,-3308,159,39,40,.25),
(60,-1472,-1392,68,30,10,-.11),(60,-1184,-1640,46,17,12,.83),(60,-2616,-2588,112,27,16,.13),
(61,3648,-1576,378,108,38,.67),(61,4120,-1436,36,21,10,.09),(61,4416,-1192,122,37,15,-.23),
(61,5124,-2164,160,63,14,.47),(61,5412,-2060,49,22,17,-.23),(62,5728,-1420,62,27,10,.01),
(62,6948,-1428,80,27,22,-1.24),(62,6692,-3200,136,47,14,-.23),(63,4904,-3092,262,92,48,-1.09),
(63,5308,-3128,61,25,27,-.82),(63,4508,-2848,67,37,17,-.75),(63,3700,-2100,69,21,23,.64),
(64,2500,-3388,74,49,19,-.8),(64,2456,-3148,44,26,17,.23),(64,3496,-3508,39,25,13,-.77),
(64,4388,-3376,63,38,19,.08),(64,4524,-4716,135,30,32,-1.14),(65,6848,-3864,193,62,18,.62),
(65,7012,-4100,44,25,12,-1.18),(65,4612,-3624,115,42,21,-.44)]

# Local runway coordinates. +u along the runway, +v towards the apron.
AXIS=-.18
ORIGIN=np.array((5696.,-4292.))
def airxy(u,v):
    return (ORIGIN[0]+u*np.cos(AXIS)-v*np.sin(AXIS),
            ORIGIN[1]+v*np.cos(AXIS)+u*np.sin(AXIS))

def sculpt(t):
    for number,coast in SHELVES.items():
        ward=DIST[number]
        points=np.array(coast)
        r,x,y=cells(t,np.clip([*(points.min(axis=0)-196),*(points.max(axis=0)+196)],-5116,7164))
        noise=relief(6603+number*451,x)
        d=outline(coast,x,y,noise,{56:.42,57:.37,58:1.1,59:.54,60:.5,61:.32,62:.68,63:.43,64:.91,65:.68}[number])
        a=noise(157);b=noise(68);c=noise(21)
        def hill(xc,yc,rx,ry):
            return np.exp(-((x-xc)/rx)**2-((y-yc)/ry)**2)
        # Different ridgelines rather than rescaling one island silhouette.
        peak={56:(-3192,-2016,316,123,24),57:(-4380,-2936,234,246,43),
              58:(-4076,-4408,252,252,107),59:(-2212,-3524,196,379,79),
              60:(-1708,-2488,194,243,43),61:(5112,-1808,234,185,21),
              62:(6464,-2616,267,303,54),63:(3804,-2808,282,157,54),
              64:(3192,-4072,338,337,143),65:(5612,-4464,193,76,31)}[number]
        z=ward.z*.72+(8 if ward.coast=='N' else 4.5)*a+3.3*b+.96*c+peak[4]*hill(*peak[:4])
        if number==58:
            z+=180*hill(-3948,-4420,463,269)+122*hill(-4528,-4548,318,292)
            d=np.minimum(d,np.hypot((x+4508)*.79,y+4600)-62.+b*20+c*7)
        if number==64:
            z+=282*hill(3064,-4520,401,273)+120*hill(3756,-4240,271,212)
            # A line of erratic north-facing teeth above a lower glacial trough.
            d-=17.+a*7.5
            z+=136.*hill(3012,-4380,293,173)-81.*hill(3248,-4312,202,94)
            z+=c*4.3+b*14.1
        if number==62:z+=19*hill(6260,-2236,176,207)
        if number==56:
            d=np.minimum(d,np.hypot((x+3636)*.56,y+1800)-44.+b*9)
        if number==62:
            d=np.minimum(d,np.hypot((x-6800)*1.35,(y+2548)*.56)-96.+c*7)
        if number==60:z+=35.*hill(-1552,-2344,214,178)
        slope=.172 if ward.coast=='N' else .081
        if number in (58,64):slope=.99 if number==64 else .53
        if number in (57,61):slope=.113
        h=np.where(d<0,np.maximum(-30.,d*.331),np.minimum(d*slope+.57+c*.16,np.maximum(2.1+.61*b,z)))
        # The small landing villages only occupy the space they actually
        # need. Smooth the shoulders along a lee-side contour instead of
        # imprinting the same square platform onto the ten coastlines.
        angle=np.arctan2(y-ward.y,x-ward.x)
        site=np.hypot(x-ward.x,y-ward.y)
        reserve={56:128,57:105,58:142,59:116,60:136,61:121,62:140,63:124,64:132,65:169}[number]
        run={56:122,57:72,58:242,59:96,60:156,61:91,62:147,63:108,64:245,65:132}[number]
        rise=12.*np.sin(angle*3+number)+6.*a+9.*np.cos(angle*2.-number)
        reach=reserve+np.maximum(0.,rise)
        fade=smooth((site-reach)/np.maximum(46.,run+rise*1.57))
        h=np.where(h<ward.z,h+(ward.z-h)*(1.-fade)*smooth((d+33.)/58.),ward.z+(h-ward.z)*fade)
        pad=reserve-6.
        h=ward.z+(h-ward.z)*smooth((site-pad)/48.)
        if number==65:
            u=(x-ORIGIN[0])*np.cos(AXIS)+(y-ORIGIN[1])*np.sin(AXIS)
            v=(y-ORIGIN[1])*np.cos(AXIS)-(x-ORIGIN[0])*np.sin(AXIS)
            pavement=np.maximum(np.abs(u)-906.,np.abs(v-27.)-107.)
            apron=np.maximum(np.abs(u+78.)-491.,np.abs(v-183.)-152.)
            ramp=np.maximum(np.abs(u-344.)-137.,np.abs(v-343.)-68.)
            deck=np.minimum(np.minimum(pavement,apron),ramp)
            h=11.+(h-11.)*smooth(deck/65.)
            # Blend into a sheltered point above the naval landing.
            point=np.hypot(x-6068.,(y+3748.)*.81)
            h=np.maximum(h,np.clip((204.-point+8*b)*.24,-26.,9.5))
        if number in (62,65):
            u,v,z,angle=DOCKS['grit' if number==62 else 'falcon']
            ahead=(y-v)*np.sign(angle)
            berth=np.maximum(np.abs(x-u)-32.,np.abs(ahead+41.)-48.)
            h=3.211+(h-3.211)*smooth(berth/48.)
            h=np.minimum(h,3.34+np.maximum(-ahead,0.)*.14-np.maximum(ahead,0.)*.41)
            if number==65:
                _,labels=cv2.connectedComponents((h>.42).astype('u1'),connectivity=8)
                main=labels[np.argmin(np.abs(y[:,0]-ward.y)),np.argmin(np.abs(x[0]-ward.x))]
                h[(labels>0)&(labels!=main)]=-2.4
        own=h>t.h[r]
        t.h[r][own]=h[own];t.wet[r][own]=0.
        t.ward[r][own]=number
        t.region[r][own]='NWES'.index(ward.coast)+1
    for j,(ward,u,v,rx,ry,z,tilt) in enumerate(CAYS):
        length=max(rx,ry)*2+66
        r,x,y=cells(t,np.clip((u-length,v-length,u+length,v+length),-5116,7164))
        noise=relief(1201+j*441,x)
        left=(x-u)*np.cos(tilt)+(y-v)*np.sin(tilt)
        vert=(y-v)*np.cos(tilt)-(x-u)*np.sin(tilt)
        from skerries import erode
        k=erode(left/rx,vert/ry,noise,j)
        h=np.where(k>0,k*z*(.98+.22*noise(47)),np.maximum(-30.,k*15.))
        own=h>t.h[r]
        t.h[r][own]=h[own];t.wet[r][own]=0.
        t.ward[r][own]=ward;t.region[r][own]='NWES'.index(DIST[ward].coast)+1
    t.before_north=t.h[:1280].copy()

def spans(t):
    # Span crossings retain the whole tidal channel below each structure.
    # The two undersea roads are separate assemblies with a watertight lining.
    old=t.before_north
    belt=np.zeros_like(old,dtype='u1')
    for route in t.roads:
        if route.kind=='span':
            pts=np.rint((route.sample(1.5)[:,:2]+5120.)/4.).astype('i')
            cv2.polylines(belt,[pts],False,1,123)
    f=np.where(belt>0,smooth((old-.61)/3.65),1.)
    t.h[:len(old)]=old+(t.h[:len(old)]-old)*f
    del t.before_north
    for route in t.roads:
        if route.kind!='tube':continue
        q=route.sample(1.35)
        r,x,y=cells(t,[*np.floor(q[:,:2].min(axis=0)-61).astype(int),*np.ceil(q[:,:2].max(axis=0)+61).astype(int)])
        d,j=cKDTree(q[:,:2]).query(np.stack((x,y),axis=-1),workers=3)
        side=np.maximum(0,d-10.5)
        h=np.minimum(t.h[r],q[j,2]-.56+.55*side)
        pocket=d<np.clip((t.h[r]-q[j,2])*1.4,11.,44.)
        t.h[r]=np.where(pocket,h,t.h[r])

