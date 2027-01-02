"""Catch drains and exposed beds in the red arch cutting, facing the port."""
from math import pi,atan2,sin,cos
import numpy as np
from forms import Shape,srgb,tone
from outcrops import Outcrop
from parcels import Plot

SHELL=srgb('b8aa95')
COBBLE=srgb('857864')
IRON=srgb('343d41')
WET=srgb('554e48')
LEAF=srgb('966449')

def interval(s,r):
    # Closest edge of the uphill or downhill walk, with extra room for
    # the two stairs and the footings of the cantilevered end platforms.
    return r.edge+(9.31 if abs(s)<5.9 else 4.92 if -28.4<s<6.8 else 2.59)

def cutting(plot,r,centre,info,plants):
    rng=np.random.default_rng(183749)
    rockbank={}
    logs=[]
    clumps=[]
    def place(s,across,side):
        loc=r.at(s)
        n=r.cross(s)*side
        loc[:2]+=n*across
        loc[2]=info.ground(loc[:2])
        return loc,atan2(-n[0],n[1])
    def ground(s,across,side):
        return place(s,across,side)[0][2]
    def stone(s,across,side,style,size,depth,stretch,delta):
        kind=style,rng.integers(0,6).item()
        if kind not in rockbank:rockbank[kind]=Outcrop(*kind)
        piece=rockbank[kind]
        point,angle=place(s,across,side)
        turn=angle+delta
        x,y,z=point
        # Offset of the most exposed point of the rock relative to the
        # surveyed walk. Keep the approach unobstructed on both sides.
        apron=interval(s-centre,r)
        bound=across-apron
        if bound<1.:return False
        def limit(q):
            a,b=q[:,:2].T/piece.cut.run
            return np.min(sin(delta)*a+cos(delta)*b*depth)
        toe=min(limit(v) for v,h in piece.shells)
        size=min(size,(bound-.16)/max(.1,-toe))
        if size<1.13:return False
        def bury(corners):
            u,v,w=corners.transpose(2,0,1)
            xx=x+size*(cos(turn)*u-sin(turn)*v*depth)
            yy=y+size*(sin(turn)*u+cos(turn)*v*depth)
            return info.ground(np.stack([xx,yy],axis=-1))-w*(stretch*size)
        root=min(z-size*rng.uniform(.107,.184),bury(piece.feet).max(axis=1).min()-.214,
                 bury(piece.toes).max(axis=1).min()+size*.123)
        if z-root>piece.summit*stretch*size*.848:return False
        tint=rng.uniform(.846,1.171)
        piece.put(plot.b,(x,y,root),turn,size,depth,stretch,(1.03*tint,tint,tint*.959),
                  'land' if size>4.371 else 'spur')
        logs.append((s,across,side,size,depth))
        return True

    # The road climbed through separate seams. Keep the skyline in the
    # middle of the cut and leave the eastern overlook open to the sea.
    beds=[(-1.,-70.,-24.,23.6,7.2,'slab'),(-1.,-46.,11.,32.7,9.7,'gneiss'),
          (-1.,4.,38.,23.4,6.2,'spur'),(-1.,53.,85.,21.7,5.6,'slab'),
          (1.,-61.,-39.,25.3,5.4,'dike'),(1.,-23.,20.,30.4,8.5,'spur'),
          (1.,24.,57.,22.8,6.3,'gneiss'),(1.,72.,91.,25.1,7.32,'spur')]
    for side,begin,end,base,scale,form in beds:
        s0=begin
        strike=rng.uniform(-.164,.164)
        while s0<end:
            size=scale*rng.uniform(.624,1.156)
            across=base+(s0-begin)*strike+rng.uniform(-1.7,2.2)
            s=centre+s0
            stone(s,across,side,form,size,rng.uniform(.639,.895),rng.uniform(1.2,1.63),strike)
            if rng.random()>.29:
                stone(s+size*.593,across-size*.417,side,'slab',size*.613,.739,1.16,strike-.146)
            s0+=size*rng.uniform(.891,1.543)

    # Low catch walls stop runoff at the bottom of the cutting.
    # Most of the gaps are intentionally unlined. Each run steps with
    # the grade, with open ends, weep holes, and an iron grate at its foot.
    for side,begin,qty,offset in [(-1.,-66.,9,12.45),(-1.,-35.,5,13.73),
                                (-1.,13.,7,13.313),(1.,-46.,9,13.427),
                                (1.,-10.,5,18.643),(1.,21.,12,12.487),
                                (1.,63.,7,13.99)]:
        for j in range(qty):
            s=centre+begin+2.458*j
            base,angle=place(s,offset,side)
            post=Plot(plot.plans,36,base,angle)
            dry=Shape()
            layers=min(4,2+min(j,qty-j-1))
            for deck in range(layers):
                z=-.48+.455*deck
                x=(deck%2)*.23-.115
                y=deck*.078
                dry.block(81,COBBLE,0.,y,z,2.475,.649,.471)
                for a,b in ((-1.229,x),(x,1.229)):
                    dry.block(81,tone(SHELL,rng.uniform(.641,.911)),(a+b)*.5,y-.298,z,
                              b-a-.028,.185,.432)
            cap=.455*layers-.653
            dry.block(81,SHELL,0.,y,cap,2.47,.941,.139)
            dry.block(84,COBBLE,0.,y+.678,cap-.224,2.477,.871,.346)
            dry.block(84,LEAF,0.,y+.723,cap-.041,2.481,.561,.079)
            for k in range(4):
                plants.pins(post,k*.596-.891,y+.732,(16,22,19,23,16,14,20)[(j+k)%7],
                            rng.uniform(.398,.692),cap-.029,rng.uniform(.514,.87))
            if layers>2:
                for x in (-.746,.747):
                    dry.pole(-91,IRON,(x,-.221,.412),(x,-.448,.362),.065,n=8)
                    dry.pole(-91,WET,(x,-.448,.362),(x,-.46,.359),.047,n=8)
                dry.block(81,COBBLE,.0,-.619,-.239,2.492,.549,.664)
                dry.block(91,IRON,.0,-.626,.1,2.448,.425,.032)
                for x in np.linspace(-1.146,1.146,23):
                    dry.block(-91,COBBLE,x,-.626,.123,.042,.441,.036)
            post.put(dry)
    # Separate groves from the rock face. Undergrowth follows the ground
    # triangle under each root, including the deep side of the switchback.
    for side in (-1.,1.):
        for j in range(52):
            rel=rng.uniform(-72.,82.)
            station=centre+rel
            off=rng.uniform(13.317,35.355)
            near=interval(rel,r)
            if off<near+1.63 or abs(rel)<7. or (abs(rel)<28. and off<19.32):continue
            if any(n==side and abs(station-k)<sz*.97 and abs(off-a)<sz*d*.85 for k,a,n,sz,d in logs):continue
            if any(n==side and (station-k)**2+(off-a)**2<6. for k,a,n in clumps):continue
            clumps.append((station,off,side))
            for k in range(int(rng.integers(4,10))):
                across=off+rng.uniform(-1.2,1.97)
                s=station+rng.uniform(-2.16,2.16)
                if across<=near+1. or (11.81<across<15.32 and abs(s-centre)<67.):continue
                point,yaw=place(s,across,side)
                foot=Plot(plot.plans,36,point,yaw)
                plant=(14,14,14,16,20,22,23,19)[rng.integers(8)]
                if k==0 and across>17.22 and abs(s-centre)>12.8:
                    slope=abs(ground(s,across+.84,side)-ground(s,across-.84,side))
                    if slope<1.327:plant=(4,11,15,12)[rng.integers(4)]
                scale=rng.uniform(.55,.91) if plant<14 or plant==15 else rng.uniform(.565,1.233)
                plants.pins(foot,.0,.0,plant,scale,-.138 if plant<16 else -.056,scale*rng.uniform(.83,1.27))
    print('road cut',len(logs),'stone clusters',len(clumps),'pockets',len(plants.planted),'plants')

