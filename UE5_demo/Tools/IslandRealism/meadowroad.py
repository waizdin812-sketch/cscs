"""Route Fangcao Road outside the apartment and cycle shop, in metres."""
import numpy as np
from scipy.spatial import cKDTree
from region import rot,smooth
import cv2

# Relative to the centre of the original pair of hinges at address 154.
AXES=rot(7.373981621218119)
PIVOT=np.array([380.7582834,603.6536238])
OLD=np.array([(9,-32),(10,-21),(8,6),(6,22),(4,27)])@AXES+PIVOT
ROAD=[(5.6,-47,-8.69),(10.2,-39,-7.71),(22,-30,-6.13),
      (34,-22,-4.54),(40.8,-10,-3.04),(41,5,-1.39),(37.8,17,-.15),
      (28,24.6,.28),(15,26.3,.56),(5.8,29,.88),(-.1,37,1.04)]
WIDTH=9.6

def erase(lane):
    # Do this after protecting live roads. Otherwise the shared tie-ins
    # preserve two short stubs of the abandoned lane under the grass.
    mask=np.zeros(lane.shape,'u1')
    cv2.polylines(mask,[np.int32(OLD+1024)],False,255,16)
    lane*=1.-cv2.GaussianBlur(mask,(7,7),1.05)/255.

def build(s):
    import causeways,motorway,sealink,yards
    from wildpaths import bounds
    from porttown import trace
    p=s.scene
    assert np.linalg.norm(s.origin[:2]-PIVOT)<.01 and np.allclose(s.rot,AXES)
    retire(p)
    win,world=bounds(OLD,12.)
    dist=cKDTree(np.vstack([np.linspace(a,b,64) for a,b in zip(OLD,OLD[1:])])).query(world)[0]
    old=dist<8.
    p.nav[win][old&(p.nav[win]==255)&(p.cost[win]==1)]=4
    p.clear[win][old]=1

    controls=np.array([s.sub(*q).origin for q in ROAD])
    rr,t,station=motorway.road_samples(controls,.16)
    x,y=s.local(rr[:,:2]).T
    # Include the full width of both sidewalks and the projecting racks.
    for label,rect in [('repair',(-8,8,-5,15)),('flats',(7,26,-9,13))]:
        gap=causeways.pad(x,y,*rect).min()-WIDTH*.5
        assert gap>3.,(label,gap)
        print('Fangcao clearance',label,round(float(gap),2),'m')
    h,world,u,v=causeways.window(s,(-2,42,-47,38),16)
    d,j=cKDTree(rr[:,:2]).query(world)
    end=np.minimum(station[j],station[-1]-station[j])
    weight=(1.-smooth((d-6.6)/7.8))*smooth((end+2.)/7.)
    # Keep the nearby residents' approach paths level on the courtyard side.
    weight*=smooth(causeways.pad(u,v,-8,31,-16,15)/3.)
    h+=weight*(rr[j,2]-.19-h)
    sealink.bridge(s,'guild_meadow_lane',ROAD,WIDTH,False,False,0.,False,True)
    path,axis,along=motorway.road_samples(controls,2.561)
    for side in (-1,1):
        for role,offset,z in [('walk',3.55,.119),('lane',1.45,.02)]:
            xy=s.local(path[:,:2]+motorway.left(axis)*offset*side)
            pts=np.c_[xy,path[:,2]+z-s.origin[2]][::side]
            trace(s,'guild_meadow_%s_%d'%(role,side),pts)

    # A level pedestrian court follows the existing apartment path. Keep
    # the flower beds, the cycle stands and their approach clear.
    yards.jointed(s,10.,-12.,22.,3.2,52,yards.PAVEMENT,-.061,1.6)
    yards.jointed(s,.74,-7.49,2.43,5.86,52,yards.PAVEMENT,-.056,1.5)
    yards.jointed(s,16.9,-16.01,5.6,4.83,52,yards.PAVEMENT,-.052,1.6)
    trace(s,'guild_meadow_court',[(.74,-5.,-.04),(.74,-12.,-.04),(17.,-12.,-.04),(17.,-17.,-.04)])

def retire(p):
    """Only remove measured sidewalk sections and their drain grates.
    Fabric numbers change with the street layout. Match by the installed
    mesh and transform, then write that survey's own slot and finish.
    """
    import union
    from mesh import place
    refs={}
    for page,j,model,finish in [
            (23403,0,14792,0),(23403,1,14793,7),
            (23410,0,14790,0),(23410,1,14791,7),
            (23410,2,14794,0),(23410,3,14795,7),
            *((22307,j,12411,20) for j in range(7,12))]:
        kind,_,_,rows=p.pages[page]
        r=rows[j]
        assert tuple(r[:2].view('<i4'))==(model,finish)
        verts=place(r,p.models[model][0][:,[0,2,1]])
        assert (abs((verts[:,:2]-PIVOT)@AXES.T)<[16,33]).all()
        refs.setdefault((kind,finish,len(verts)),[]).append(verts)
        p.revisions[1].append((page,j,model,finish))
    for variant,layout in ((2,'Survey'),(4,'Classic')):
        _,models,pages,_,base=union.scene(p.data,layout)
        count=0
        for i,(k,_,_,rows) in enumerate(pages):
            if k not in (1,10):continue
            ids,mats=rows[:,:2].view('<i4').T
            near=(abs(rows[:,[9,17]]-PIVOT)<49).all(1)
            for j in np.flatnonzero(near&(ids>=base)):
                model,finish=int(ids[j]),int(mats[j])
                v=models[model][0]
                choices=refs.get((k,finish,len(v)))
                if not choices:continue
                pts=place(rows[j],v[:,[0,2,1]])
                if any(np.max(abs(pts-q))<.015 for q in choices):
                    p.revisions[variant].append((i,int(j),model,finish))
                    count+=1
        print('Fangcao retired',layout,count)
        del models,pages
