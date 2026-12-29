"""Northwest base. All positions are relative to original address 2380.
The public approach curves between the houses at Shi-Jing bay. The gate
is 134 metres before the duty office and has two independent foot lanes.
"""
from interchange import *
import causeways,sealink,yards,wirework
from wirework import OLIVE,MOSS,ZINC_GRAY,SIGNAL
from porttown import trace

APPROACH=[(0.,-142.21,.065),(0.,-147.12,.085),(-4.61,-157.282,.106),
    (-22.551,-166.991,.103),(-65.117,-168.793,.215),(-129.496,-169.417,.29),
    (-177.872,-174.69,.361),(-224.392,-185.848,.84),(-269.012,-198.224,.572),
    (-325.683,-213.506,.026),(-379.816,-220.162,-.628),(-422.137,-220.861,-1.45),
    (-491.72,-223.551,-4.636),(-537.863,-228.743,-6.863),(-576.135,-229.662,-8.306),
    (-595.429,-229.681,-8.592),(-602.824,-229.667,-8.684),
    (-608.009,-229.641,-8.934),(-612.453,-229.628,-9.156)]
PERIMETER=[(-9.317,-135.788),(-202.,-135.788),(-223.781,-116.8),(-226.614,-87.),
    (-226.614,148.),(-207.56,173.918),(-127.,176.924),(168.19,176.924),(204.227,167.592),
    (218.748,148.363),(218.748,-109.),(197.298,-135.788),(9.317,-135.788)]

def entrance(s):
    wirework.run(s,PERIMETER,True)
    # The original gate posts remain at x = +/-8 and y = -102 to -98.
    g,d=Mesh(),Mesh()
    for a in (-1,1):
        t=s.sub(a*5.18,-134.619,.091,pi if a<0 else 0.)
        wirework.booth(t,True)
        wirework.reader(s.sub(a*3.389,-131.536,.093),a<0,True)
        for yy in (-136.98,-131.712):
            for x in (3.518,6.74):
                cap(g,0,STONE,a*x,yy,-.389,.552,.621,.948)
                cap(g,68,MOSS,a*x,yy,.532,.311,.428,4.964)
                for j in range(5):
                    cap(d,69,COAL if j%2 else AMBER,a*x,yy,.139+j*.133,.577,.644,.124)
        for x in (4.577,7.871):
            cap(g,68,OLIVE,x*a,-134.16,5.557,.274,7.632,.298)
        # Gate wings are folded clear against the outer piers.
        cap(g,1,STONE,a*9.463,-135.819,-.471,.83,1.05,4.92)
        cap(g,0,ZINC_GRAY,a*9.463,-135.819,4.42,1.032,1.263,.27)
        for j in range(8):
            y=-135.788+.477*j
            cap(d,68,OLIVE,8.914*a,y,.243,.083,.089,2.767)
        for z in (.261,1.421,2.929):
            box(g,68,MOSS,8.914*a,-134.129,z,.152,3.67,.13)
        tube(d,66,SIGNAL,(a*8.671,-137.29,6.316),(a*8.671,-137.29,6.63),.126,9)
        for k in (-1,1):
            y=-134.361+k*1.423
            box(d,67,GLINT,a*2.34,y,5.212,1.993,.627,.093)
        spot(s,a*7.641,-129.098,-81. if a>0 else -115.,11 if a>0 else 12,.121,ALL)
        spot(s,a*3.612,-104.552,-73. if a>0 else -100.,12 if a>0 else 11,.118,ALL)
        walk(s,a*10.296,-126.682,a*10.16,-111.99,.111,11 if a<0 else 12,ALL)
        y=-140.344
        for x in (3.771,5.731,6.81,8.836):
            tube(g,68,IRON,(a*x,y,.053),(a*x,y,.946),.115,10)
            for z in (.35,.779):tube(d,69,AMBER,(a*x,y,z),(a*x,y,z+.093),.118,10)
    cap(g,55,MOSS,0.,-134.423,5.295,19.573,7.342,.722)
    cap(g,68,BRUSH,0.,-134.423,5.981,19.782,7.448,.164)
    for v in (-138.13,-130.79):
        box(d,69,OLIVE,.0,v,5.616,19.676,.082,.51)
    for a in (-1,1):
        y=-134.179+4.227*a
        b=Mesh()
        # Stop markings stay outside the pedestrian channel.
        for x in (-1.78,1.78):
            patchtop(b,59,MILK,x,y,.105,2.497,.384)
        s.put(b,1)
    s.put(g,10,True);s.put(d,1)
    named(s.sub(0.,-138.263,5.937),'西 北 驻 地      /      01  号 哨',14.2,1.346,'#233629',
          second='NORTHWEST  GARRISON    •    MAIN GATE',material=68,back=True,kind=11)
    for a in (-1,1):
        named(s.sub(a*7.941,-137.381,3.719),'人行通道',1.86,.556,'#2a4538',material=68,kind=1)
        yards.post(s.sub(a*13.676,-137.085,.121),'来访登记    /    请出示证件','VISITOR  CONTROL')
    s.scene.stats['guarded_gate_lanes']+=4

def ground(p):
    s=retire(p,0)
    causeways.fort(p)
    # Through movement to the old gate. Provide two separate shoulders.
    path=sealink.bridge(s,'base_road',APPROACH,span=14.561,join=True)
    yards.jointed(s,0.,-124.241,35.114,37.712,60,yards.CONCRETE,.057,4.71)
    yards.jointed(s,0.,-61.726,22.315,96.63,60,yards.CONCRETE,.071,4.741)
    yards.jointed(s,0.,-9.937,66.61,20.77,52,yards.PAVEMENT,.072,2.421)
    yards.lane(s.sub(.0,-79.219,0.,pi*.5),122.662,6.617,.09,True,True,AMBER,
        [(-54.4,6.7),(-19.711,5.811),(16.341,5.781),(54.,6.415)])
    yards.crossing(s.sub(0.,-25.27,0.,pi*.5),6.416,3.927,.107)
    for j in range(7):
        for a in (-1,1):
            lamp(s.sub(9.786*a,-94.617+j*12.627,.086,pi*.5 if a<0 else -pi*.5),1,1.24)
    entrance(s)
    trace(s,'base_front',[(0.,-139.018,.081),(0.,-100.,.111),(0.,-41.41,.102),(0.,-4.78,.095),(0.,.0,.072)])
    for a in (-1,1):
        trace(s,'base_guards'+str(a),[(a*5.981,-142.213,.098),(a*7.957,-141.216,.096),
            (a*7.957,-127.838,.098),(a*5.628,-119.163,.092),(a*5.628,-22.114,.085),(.0,-16.867,.105)])
        footprint(s,5.193*a,-134.183,4.13,6.22,0)
        footprint(s,8.97*a,-134.183,.662,4.416,0)
    yards.post(s.sub(-9.638,-143.797,.059),'西北驻地   01   ↑','值勤楼   /   来访通道')
    return s
