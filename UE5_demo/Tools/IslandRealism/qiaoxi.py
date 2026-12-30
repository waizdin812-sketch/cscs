"""The west end of Qiaoxi's existing patrol street.

The legacy watch house at (702,4) shared its bays with both the police
station and the diner. The replacement apron narrows into the lane
between the patrol shops and the M1 pedestrian link. Keep the original
door indices and the police-car turning loop.
"""
from region import Local,Mesh,pi
from publicworks import measured_path,footprint,sound,walk,spot,TALK,box,tube,named,border,BRUSH,RAIL
import numpy as np
import yards

CEMENT=(.476,.446,.394)
YELLOW=(.711,.542,.147)
SLATE=(.095,.111,.099)
BOLLARD=(.632,.117,.061)

def apron(s):
    p=s.scene
    g,d=Mesh(),Mesh()
    # +X is north across the two bays. -Y is the direction of departure.
    # There is no Tide_R road here. Tie into the newer borough kerb at
    # x=670.5. A 0.8 m lip goes under the existing asphalt at the turn.
    profile=[(8.1,-8.19,8.24,.008),(9.6,-7.55,8.303,.007),
             (11.24,-5.83,8.415,.0),(13.6,-1.93,8.498,-.013),
             (15.8,.43,8.498,-.023),(18.392,.465,8.498,-.034)]
    def point(row,t):
        y,a,b,z=row
        return a+(b-a)*t,-y,z
    for k,(fir,sec) in enumerate(zip(profile,profile[1:])):
        left,right=point(fir,0.),point(fir,1.)
        l2,r2=point(sec,0.),point(sec,1.)
        g.face(8,yards.ASPHALT,[left,l2,r2,right],normal=(0,0,1))
        for sign,(a,b) in enumerate(((left,l2),(right,r2))):
            g.beam(0,CEMENT,a,b,.224,.134,(1,0,0))
            if k<4:
                o=np.array([(-1 if sign else 1)*.399,.0,.009])
                d.beam(59,YELLOW,a+o,b+o,.123,.009,(1,0,0))
        # Reserve navigation only on the actual bellmouth. Leave the
        # platform and both kerbs at the M1 stop completely untouched.
        n=int(np.ceil((sec[0]-fir[0])*2.))
        for j in range(n):
            y,a,b,z=np.asarray(fir)+(np.asarray(sec)-fir)*((j+.5)/n)
            footprint(s,.5*(a+b),-y,b-a-.293,.991,1,0,1)
    footprint(s,.0,-12.76,19.43,11.52,None,None,1)
    # Trench drain at the concrete/asphalt joint and a keep-clear hatching
    # in line with the open bay. Both are below the front axle clearance.
    box(d,68,SLATE,.0,-7.872,.006,15.046,.249,.012)
    for j in range(124):
        box(d,68,BRUSH,-7.471+.121*j,-7.877,.016,.034,.274,.017)
    for j in range(9):
        x=2.673+j*.569
        d.beam(59,YELLOW,(x,-6.237,.011),(x+.407,-7.289,.011),.109,.013,(1,0,0))
    s.put(g,10,True);s.put(d,1)
    sign=s.sub(-6.983,-11.265,.0,-.723)
    g=Mesh()
    tube(g,68,BRUSH,(.0,.0,-.421),(.0,.0,2.571),.052,9)
    for j in range(3):
        tube(g,69,BOLLARD,(0,0,.1+j*.283),(0,0,.247+j*.283),.055,9)
    sign.put(g,10,True)
    named(sign.sub(.0,-.094,2.278),'消防通道   禁止停车',2.209,.511,'#922c20',style='frame')
    border(s.sub(-8.374,-13.591,.0,-.82),4.383,1.514,413,glow=False)
    p.stats['access_roads']+=1
    p.stats['access_metres']+=10

def street(p):
    # Borough survey uses the same metres as the island. Re-use each door
    # centre to check that the old fire-house removal cleared the thresholds.
    from plots import Blocks
    homes=Blocks(p.data/'Lanwan/PoliceRoads.bin')
    fixed=0
    for plot in homes.plots:
        if plot.district!=4:continue
        t=Local(p,plot.p,plot.angle)
        assert plot.door in (2310,2336,2337,2338)
        measured_path(t,'guild_qiaoxi'+str(plot.door)+'_in',
                      [(.0,-5.46,-.048),(.0,-4.151,.025),(.0,-2.071,.061)],True)
        fixed+=1
    assert fixed==4
    _,s=p.sites[28]
    measured_path(s,'guild_qiaoxi_road',[(4.41,-28.372,-.046),(4.278,-16.711,-.021),
                  (2.859,-13.239,-.008),(.0,-9.553,.02),(.0,-.512,.016),(.0,2.731,.092)],True)
    measured_path(s,'guild_qiaoxi_engine',[(4.416,-25.642,-.041),(4.372,-16.618,-.019),
                  (5.377,-11.592,.015),(5.377,-3.441,.02),(5.377,2.035,.093)],True)
    # Behind the shops, separate the private yard from the street. Keep
    # the east side free of planting where the original patrol road turns.
    verge=Local(p,(697.96,-1.103,6.073),0.)
    for j,x in enumerate((-16.43,-4.812,7.317,18.637)):
        border(verge.sub(x,.0),8.721+.391*(j%3),1.034,391+j,glow=False)
    sound(verge,'Rustle',-.017,.041,2.418,22.,.136,pitch=.913)
    p.stats['qiaoxi_doors']=fixed
