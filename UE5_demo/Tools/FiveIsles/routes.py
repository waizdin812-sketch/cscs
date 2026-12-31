"""Hand-plotted routes between district centres. Every point contains a
survey height. Branches approach the same streets at compatible grades.
"""
from districts import DIST
from dataclasses import dataclass
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator

@dataclass
class Route:
    name:str
    side:str
    points:np.ndarray
    width:float
    kind:str
    def sample(self,pitch=3.8):
        v=follow(self.points,pitch)
        if self.kind=='tube':
            # 5 m clear internal headroom. Roof below the wave trough for
            # the central part of the channel. Cosine-eased, 9.4% approaches.
            along=np.r_[0.,np.linalg.norm(np.diff(v[:,:2],axis=0),axis=1).cumsum()]
            base=-14.8
            z=np.full(len(v),base)
            for delta,top in [(along,v[0,2]),(along[-1]-along,v[-1,2])]:
                run=top-base
                t=np.clip((delta-144.)/(run/.085),0.,1.)
                f=.093
                t=np.where(t<f,t*t/(2*f),np.where(t>1-f,1.-f-(1.-t)**2/(2*f),t-f*.5))/(1-f)
                z+=run*(1-t)
            v[:,2]=z
        if self.name in ('16_18','19_17','19_21','21_22','18_22','24_23'):
            along=np.r_[0.,np.linalg.norm(np.diff(v[:,:2],axis=0),axis=1).cumsum()]
            shoulder=113.
            q=np.clip((along-shoulder)/(along[-1]-2*shoulder),0.,1.)
            ramp=.085
            q=np.where(q<ramp,q*q/(2*ramp),np.where(q>1-ramp,
                (1-ramp)-(1-q)**2/(2*ramp),q-ramp*.5))/(1.-ramp)
            v[:,2]=v[0,2]+(v[-1,2]-v[0,2])*q
        return v

def follow(v,step):
    v=np.asarray(v,float)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[:,:2],axis=0),axis=1))]
    knots=np.linspace(0,s[-1],max(2,round(s[-1]/step)+1))
    if len(v)>2:
        xy=CubicSpline(s,v[:,:2],bc_type='natural',axis=0)(knots)
    else:
        xy=np.stack([np.interp(knots,s,col) for col in v[:,:2].T],axis=1)
    return np.c_[xy,PchipInterpolator(s,v[:,2])(knots)]

def street_points(a,b,*via):
    # Tangents are perpendicular to the street faces. Grading starts
    # outside the square. Use the long axis on the last mile of a fork.
    p,q=DIST[a],DIST[b]
    def lead(w,other):
        x,y,z=w.point
        dx,dy=other[0]-x,other[1]-y
        u,v=(np.sign(dx),0) if abs(dx)>=abs(dy) else (0,np.sign(dy))
        return [w.point,(x+92*u,y+92*v,z),(x+160*u,y+160*v,z)]
    return [*lead(p,via[0] if via else q.point),*via,*lead(q,via[-1] if via else p.point)[::-1]]

# Flat sites preserve the surrounding slope. The settlement and ruin at
# the same mine have their own road and distinct boundaries.
HAMLETS={
    '断轨镇':(20,2032,-2744,98),'七号矿井':(20,2124,-3088,128),
    '黑松寨':(18,-604,-3232,172),'白碱埠':(30,-3448,2160,4.8),
    '苇舟部落':(29,-2212,1736,3.6),'灰脊驿站':(25,-1744,-600,65),
    '银湾台':(36,5212,12,37),'桥荫里':(40,5144,1752,9),
    '零号冷库':(39,5508,2540,9),'岚叶部落':(47,2132,5640,76),
    '潮脚棚户区':(43,900,4672,12),'潮心湾':(31,4096,744,9),
    '短桨市集':(42,148,5204,9)}

# Approach axes are reserved in the plot plan, including the flat turning
# head at the far end. Never lower the pass to street level across a village.
FEEDERS=(
    ('cutoff','断轨镇','63_20',(2032,-2476),(0,-1),5.8,[(2056,-2628,96.)]),
    ('adit','七号矿井','cutoff',(2032,-2784),(0,-1),4.8,[(1940,-2874,108.),(1976,-2956,116.),(2104,-2968,124.)]),
    ('logyard','黑松寨','18_22',(-344,-3356),(-1,0),4.4,[(-462,-3296,168.)]),
    ('salt','白碱埠','27_30',(-3452,2020),(0,1),4.8,[]),
    ('reed','苇舟部落','30_29',(-2212,1632),(0,1),3.5,[]),
    ('ridge','灰脊驿站','25_24',(-2004,-360),(0,-1),6.6,[(-1828,-360,54.),(-1752,-449,60.)]),
    ('silver','银湾台','36_37',(5440,-190),(-1,0),6.9,[(5384,-102,24.),(5344,-10,31.)]),
    ('arches','桥荫里','40_34',(5144,1576),(0,1),5.5,[]),
    ('ice','零号冷库','34_39',(5472,2252),(0,1),6.6,[(5516,2408,9.)]),
    ('leaf','岚叶部落','46_47',(1888,5640),(1,0),3.8,[(2008,5656,71.)]),
    ('tideline','潮脚棚户区','42_43',(900,4808),(0,-1),4.6,[]),
    ('exchange','潮心湾','31_32',(4096,910),(0,-1),7.2,[]),
    ('paddle','短桨市集','42_45',(6,5274),(1,0),4.3,[(62,5232,8.)]))

def connect(lines):
    for key,place,parent,anchor,axis,width,via in FEEDERS:
        ward,x,y,z=HAMLETS[place]
        route=next(r for r in lines if r.name==parent)
        p=route.sample(.6)
        start=p[np.argmin(np.linalg.norm(p[:,:2]-anchor,axis=1))].copy()
        if key=='ridge':start=np.array([DIST[ward].x,DIST[ward].y,DIST[ward].z])
        start[2]+=.016
        porches=[(x+axis[0]*k,y+axis[1]*k,z) for k in (-49.,0.,43.)]
        lines.append(Route(key,DIST[ward].coast,np.array([start,*via,*porches]),width,'spur'))

def arterials():
    lines=[]
    def line(name,side,v,width=8.,kind='road'):
        lines.append(Route(name,side,np.asarray(v,float),width,kind))
    def join(a,b,*extra,width=8.,kind='road'):
        line(str(a)+'_'+str(b),DIST[a].coast,street_points(a,b,*extra),width,kind)
    line('stone','N',[(-104,-552,7.10),(-96,-557,7.34),(-94,-575,8.35),(-100,-606,9.36),
        (-100,-651,10.65),(-71,-738,13.86),(-41,-880,18.53),(-74,-997,21.),
        (-24,-1112,26.5),(60,-1225,33.2),(80,-1352,39),(80,-1440,39),(80,-1512,39)],8.4)
    join(15,16,(-268,-1636,48),(-399,-1851,65),(-527,-1950,78))
    join(15,17,(468,-1684,46),(632,-1892,53),(677,-2056,58))
    join(16,18,(-636,-2676,110),(-527,-2820,127),(-300,-2772,135))
    join(18,19,(93,-3056,136),(490,-3215,127),(831,-3015,118))
    join(19,17,(1140,-2580,105),(1112,-2468,91),(925,-2340,71))
    join(17,20,(1416,-2132,67),(1604,-2412,86))
    join(19,20,(1556,-2860,106),(1644,-2532,96))
    join(19,21,(904,-3300,138),(1032,-3484,151),(1380,-3348,182))
    join(21,22,(1148,-3728,215),(961,-4004,238),(677,-4116,259))
    join(18,22,(-343,-3356,164),(-142,-3592,188),(165,-3488,214),(304,-3708,254),width=6.5)
    line('west','W',[(-696,240,51.07),(-708,240,51.07),(-728,240,50.48),(-844,225,45.78),
        (-976,214,40.93),(-1092,275,34.3),(-1272,418,24.),(-1392,471,17.3),(-1504,480,14),
        (-1582,480,14),(-1664,480,14)],8.5)
    join(26,25,(-1712,139,23),(-1916,-44,43))
    join(25,24,(-2372,-274,49),(-2600,76,37))
    join(24,23,(-2948,-219,48),(-3112,-508,57))
    join(23,27,(-3624,-116,45),(-3828,206,28))
    join(27,24,(-3336,493,21),(-3124,216,28))
    join(24,28,(-2852,580,21),(-2732,793,15))
    join(28,26,(-2380,1028,11),(-2096,768,13),(-1980,513,14))
    join(28,30,(-2864,1488,8),(-3164,1696,6))
    join(30,29,(-2796,1900,5),(-2460,1660,5))
    join(29,26,(-2016,1280,8),(-1780,1052,10),(-1680,832,13))
    join(27,30,(-3776,1016,15),(-3640,1440,9),(-3576,1880,6))
    line('viaduct','E',[(2354,876,7.40),(2362,876,7.79),(2374,876,7.64),(2410,876,6.45),
          (2477,875,5.38),(2552,875,5.42),(2624,882,7.2),(2744,890,12.7),(2792,890,14.8),(2936,890,23.),(3032,890,26.1),(3328,890,26.1),
          (3430,890,21.2),(3584,902,12.6),(3728,912,7),(3816,912,7),(3896,912,7)],13.6,'bridge')
    join(31,32,(4356,888,10),width=14.)
    join(32,33,(5208,808,23),width=12.)
    join(33,34,(5600,1056,19),(5776,1128,17))
    join(31,35,(4016,505,9),(4160,386,8),width=12.)
    join(35,36,(4628,-176,9))
    join(36,37,(5504,-152,19),(5720,62,23))
    join(37,33,(5880,512,28),(5780,732,26))
    join(36,32,(4944,136,25),(4812,518,18),width=12.)
    join(31,38,(3960,1312,9),(4104,1688,6),(4276,1832,6),width=10.)
    join(38,39,(4732,2296,6),(4960,2352,7),width=12.)
    join(32,40,(4836,1196,13),(4944,1304,11))
    join(40,39,(5048,2020,9),(5208,2100,8))
    join(40,34,(5392,1516,9))
    join(34,39,(5776,1864,10),(5444,2316,8))
    line('s8','S',[(1102,2894,67.91),(1104,2912,68.55),(1121,2934,70.06),(1128,2962,68.43),
        (1108,2992,65),(1056,3003,60.8),(949,2992,53.1),(852,2988,45.2),
        (812,3010,42.4),(852,3035,39.5),(974,3034,30.5),(1052,3041,24.3),
        (1092,3062,21.4),(1072,3090,19.2),(974,3096,11.7),(902,3104,5.67),(868,3108,3.55)],5.7,'s8')
    # Two independent terrestrial approaches bend into the northwest and
    # northeast headlands. Their angles avoid the freight apron and the
    # existing marine terminal. The sea below the island bridges is cut last.
    line('oyster','S',[(-808,2867,3.71),(-827,2867,3.71),(-866,2867,4.21),
        (-932,2888,6.2),(-975,3012,8.63),(-975,3148,9.76),(-933,3292,8.1),
        (-749,3456,10.3),(-501,3656,12.04),(-285,3772,10.72),(-152,3952,9.5),
        (12,4016,7.42),(128,4016,7),(196,4016,7),DIST[41].point],8.4,'land')
    line('basalt','S',[(2334,2494,13.99),(2330,2514,13.56),(2315,2540,12.1),
        (2301,2573,10.72),(2295,2617,8.61),(2308,2652,8.18),(2335,2694,8.84),
        (2352,2722,14.42),(2356,2764,15.63),(2417,2824,12.13),(2472,2940,19.63),(2428,3068,28.72),
        (2380,3200,32.36),(2188,3260,21.3),(2024,3416,24.82),(1900,3544,17.04),
        (1672,3592,12.2),(1512,3660,11.6),(1460,3808,9),(1460,3876,9),DIST[44].point],7.8,'land')
    join(41,42,(64,4380,10),(-21,4572,9))
    join(41,44,(775,3960,8),(1152,3992,9))
    line('inland','S',[(775,3960,8),(777,4092,12),(785,4464,18),(787,4738,17),(787,4828,17)])
    join(44,43,(1440,4408,12),(1116,4492,19))
    join(42,43,(480,4892,14),(787,4828,17))
    join(42,45,(60,5372,8),(252,5636,9))
    join(43,45,(1020,5256,12),(784,5520,9))
    join(43,46,(1664,4840,18))
    join(46,44,(2120,4448,16),(1720,4056,11))
    join(45,47,(1192,5932,32),(1496,6032,58))
    join(46,47,(2208,5244,22),(1960,5468,47),(1864,5708,67))
    # West and east both close on the original circuit. Each of the eight
    # new island centres has two independent exits, including the outer rims.
    join(42,48,(-664,4876,11),(-1172,4528,16),(-1444,4248,12),kind='chain')
    join(48,49,(-2224,4216,11),(-2832,4384,17),(-3440,4192,20),kind='chain')
    join(49,50,(-3912,4704,23),(-3736,5088,18),(-3576,5448,15),(-3684,5708,12),kind='chain')
    join(50,51,(-3276,6064,13),(-2840,5796,19),(-2472,5844,17),(-2024,5896,14),kind='chain')
    join(51,45,(-980,5812,15),(-560,5972,18),(-144,5992,16),(392,5804,11),kind='chain')
    join(48,51,(-1864,4624,13),(-1728,5088,13),(-1524,5440,12),kind='chain')
    line('baygate','S',[(2208,5244,22),(2456,5256,18),(2792,5136,19),(3228,4996,25),
         (3496,4824,27),(3648,4828,23),(3716,4828,23),DIST[52].point],8.4,'chain')
    from whaleback import APPROACH,RIDGE,TRAIL
    join(52,53,*APPROACH,width=7.4,kind='chain')
    join(53,54,*RIDGE,width=7.4,kind='chain')
    line('whaletip','S',TRAIL,2.42,'trail')
    join(54,55,(5480,5576,45),(5064,5832,29),(4784,6164,23),(4260,6212,16),kind='chain')
    join(55,47,(3540,6196,17),(3060,6300,31),(2664,6108,40),(2188,5940,69),kind='chain')
    join(52,55,(3824,5260,23),(4108,5568,24),(3964,5892,11),kind='chain')
    # Five small skerries between the western plateau and the northern ridge.
    join(23,56,(-3468,-929,55),(-3320,-1332,27),width=7.6,kind='span')
    join(56,57,(-3744,-1792,18),(-4112,-2024,19),(-4216,-2412,17),width=7.6,kind='span')
    join(57,58,(-4124,-3208,23),(-3796,-3536,17),(-3744,-3848,18),kind='span')
    join(58,59,(-3364,-4084,0),(-3148,-3856,0),(-2836,-3520,0),kind='tube')
    join(59,60,(-2348,-3056,24),(-2004,-2852,24),(-1756,-2564,31),kind='span')
    join(60,16,(-1248,-2212,46),(-908,-2264,73),kind='span')
    join(56,60,(-2912,-1784,18),(-2516,-1928,23),(-2088,-2164,31),width=7.4,kind='span')
    # The eastern coast has its own public chain. No link of any road type
    # crosses from the supply wharf to the separate air-station island.
    join(36,61,(5064,-676,14),(5080,-1072,21),(5028,-1316,19),kind='span')
    join(61,62,(5420,-1676,22),(5844,-1864,17),(6052,-2108,15),kind='span')
    join(61,63,(4656,-1696,0),(4424,-2088,0),(4268,-2544,0),kind='tube')
    join(63,20,(3516,-2660,33),(3048,-2504,47),(2700,-2476,61),(2260,-2476,88),kind='span')
    join(63,64,(3884,-3060,29),(3596,-3328,37),(3428,-3604,44),width=7.6,kind='span')
    connect(lines)
    return lines

# Dedicated aprons, each with an independent boarding queue and service line.
# Local forward points out towards the channel, away from the terminal.
DOCKS={
    'southwest':(-668,2920,3.55,90),'s8':(868,3108,3.55,90),
    'coconut':(288,3704,3.55,-90),'north_east':(2654,86,3.54,0),
    'lights':(3840,52,3.55,180),'repair':(4284,2364,3.55,90),
    'reef':(2500,4788,3.55,0),'grit':(6052,-2996,3.55,-90),'falcon':(6068,-3468,3.55,90)}
def ports():
    roads=[]
    for k,d in [(41,'coconut'),(35,'lights'),(38,'repair'),(46,'reef'),(62,'grit'),(65,'falcon')]:
        w=DIST[k]
        end=np.array(DOCKS[d][:3])
        p=np.array(w.point)
        lead=p+(end-p)*.48;lead[2]=p[2]
        roads.append(Route(d,w.coast,np.array([p,lead,end]),8.,'pier'))
    return roads

