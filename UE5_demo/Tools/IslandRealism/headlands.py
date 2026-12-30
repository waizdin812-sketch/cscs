"""Corrections at the perimeter of the original neighbourhoods.

Navigation uses 1 m cells whose centres are at half metres. The door
catalogue, living arrangements and existing collision remain authoritative.
"""
from wildpaths import *

# Exhaustive standing-capsule tests with the original doors on both sides
# of each grid line. These cells hit a mullion, timber, a low step against
# a wall, or utility equipment. Leave each unobstructed neighbour usable.
CORNERS=(
  (2129,659),(2104,946),(2097,927),(2459,705),(2452,686),(2452,685),
  (2378,564),(2216,1246),(2214,1226),(1942,399),(2449,1077),(1765,178),
  (1764,178),(1815,44),(29,1820),(29,1821),(-792,-741),(599,-112),
  (1742,2055),(1742,2056))

# World metre cells from the standing capsule sweep after the last
# storefront pass. Include every obstructed candidate closer to the
# address than the first clear landing, including ties in grid order.
STORE_THRESHOLDS = {
    117: ((-639,2592),(-640,2592)), 118: ((-652,2599),),
    120: ((-669,2625),), 121: ((-667,2655),(-667,2656)),
    124: ((-634,2685),), 125: ((-604,2683),(-603,2683)),
    128: ((-574,2650),), 129: ((-576,2620),(-576,2619)),
    133: ((2022,913),), 134: ((-280,805),(-279,806)), 135: ((815,2000),),
    156: ((-5,71),(-6,71),(-4,71)), 157: ((-20,69),(-19,69)),
    158: ((-35,67),(-34,67),(-36,67)), 160: ((-64,64),(-64,63)),
    161: ((-1,25),(-1,26)), 163: ((-30,22),(-31,22),(-29,22)),
    164: ((-45,20),(-46,20)), 165: ((-60,18),(-61,18),(-59,18)),
    167: ((-201,-52),(-202,-52),(-200,-52)), 168: ((-216,-54),(-215,-54)),
    169: ((-231,-56),(-230,-56),(-232,-56)), 171: ((-260,-59),(-260,-60)),
    177: ((585,1576),(585,1575)), 178: ((-351,624),(-351,623)),
    182: ((422,-505),), 183: ((419,-533),(419,-532),(419,-534)),
}

def clear_thresholds(p):
    # Aprons write walkable paving over the original door survey.
    # Apply the measured exclusions after all pavement has been laid.
    for cells in STORE_THRESHOLDS.values():
        for x,y in cells:
            p.nav[y+1024,x+1024]=0
    p.stats['store_threshold_cells']=sum(map(len,STORE_THRESHOLDS.values()))

def landing(s,tag,out=-4.91,inside=1.96,zext=-.054,zint=.0):
    # Stand clear of the inward arc while unlatching the door. This is
    # inside the 2.35 m reach of the player and beyond the handle swing.
    measured_path(s,'guild_'+tag+'_in',[(out,.74,zext+.023),(-.55,.74,zext+.025),
             (.0,.74,.024),(.58,.74,zint+.025),(inside,.74,zint+.024)],True)

def doors(p):
    for x,y in CORNERS:
        p.nav[y+1024,x+1024]=0
    # Service aprons share the same map pin in both layouts. Move the
    # three affected pins within their own forecourts to the surveyed
    # clear standing positions. Keep the ordinal and all labels intact.
    for key,title,x,y,z in ((2494,'驻地 · 车辆保障',-792.5,-740.5,15.65),
                            (2564,'桥西光伏电站',599.5,-110.5,6.933),
                            (2569,'南风渡通信基站',1741.5,2055.5,7.123)):
        name,a,b,_=p.destinations[key-2410]
        assert name==title and hypot(x-a,y-b)<1.12,(key,name,a,b)
        p.destinations[key-2410]=(name,x,y,z)
    s=Local(p,(2236.,946.74,7.5),pi)
    # Harbour Centre: a narrow glazed alley runs along the eastern wall.
    # The old building keepout had closed the full width of the alley.
    c=np.array([[2238.,954.98],[2238.,945.81],[2236.791,946.01]])
    q=np.vstack([np.linspace(a,b,48) for a,b in zip(c,c[1:])])
    mark(p,q,1.067)
    measured_path(s,'guild_harbourcourt',[(-2.,-8.24,.0),(-2.,.74,.0),(-.96,.74,.0)],True)
    landing(s,'harbour',-2.04,1.96,-.025,-.025)
    # A nave is a separate room. Select the cell on the external paving
    # and keep the hinged door operable rather than routing through it.
    for key,x,y,z in ((155,-14.24782,48.06717,4.8627),(166,-210.24782,-74.93283,9.81139)):
        s=Local(p,(x,y,z),-172.552*pi/180)
        q=np.array([s.xy(t,.74) for t in np.arange(-4.82,-.742,.124)])
        mark(p,q,.893)
        landing(s,'square%d'%key)
    for key,x,y,z in ((149,-264.20612,1436.15857,159.24355),(151,-509.20612,1037.15857,3.10)):
        s=Local(p,(x,y,z),158.801*pi/180.)
        q=np.array([s.xy(t,.74) for t in np.arange(-7.354,-1.231,.126)])
        mark(p,q,.883)
        landing(s,'log%d'%key,-5.46,1.96,.011)
    p.stats['blocked_threshold_cells']=len(CORNERS)
