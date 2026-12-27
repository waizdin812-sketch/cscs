"""Undo a handful of built-in fittings baked with the structural meshes."""
from mesh import Mesh,axes
from inventory import entries
import numpy as np

arcade=(3272,3274)
def overheads(p):
    # The luminous coves and steel ceiling beams in the internet café share
    # their original sections with pairs of outward-facing display boxes,
    # benches and stools. The lower triangles must leave with the old seats.
    for i in arcade:
        v,t=p.models[i]
        assert len(v)==24*{3272:194,3274:568}[i]
        z=v[t,1]
        top=(z>2.65).all(1)
        assert np.array_equal(top,(z>2.65).any(1)) and 0<sum(top)<len(t)
        assert z[~top].max()<1.85 and z[top].min()>3.
        selected,indices=np.unique(t[top].ravel(),return_inverse=True)
        p.replace(i,v[selected],indices.reshape(-1,3).astype('<u4'))

def relay(p,units):
    # One compound, two roof heights. Both old sets of rods started at z=12,
    # leaving one in mid-air and the other across the turn of the stair.
    # Recover the two datums from the real roof slabs, keeping the antenna tips.
    stations=[f for f in units if '岬角雷达站' in p.names[f.door-1] and f.block=='core']
    bases={f.door:f for f in sorted(stations,key=lambda f:f.level)}
    [(i,m,r)]=[(i,m,r) for _,_,k,i,m,r in entries(p.pages) if k==10 and i==3750]
    original=p.models[i][0]
    assert len(original)==192 and m==20 and len(bases)==2
    basis=axes(r)
    g=Mesh()
    steel=(.353,.396,.426)
    shoe=(.202,.222,.253)
    for deck in bases.values():
        pos=deck.world((0.,2.,3.8))
        x,y,z=np.linalg.solve(basis[:,:3],pos-basis[:,3])
        assert abs(abs(x)-16)<.012 and abs(y-11)<.012 and 11.37<z<19.02
        # A weatherproofed plinth below each shoe. Laced triangular legs tie
        # into the central pole at staggered levels and meet at the old head.
        pole=(x,y,30.)
        g.beam(m,steel,(x,y,z+.16),pole,.162,.162)
        for dx,dy in [(0.,0.),(-1.34,-.923),(1.34,-.923),(0.,1.679)]:
            foot=(x+dx,y+dy,z+.18)
            g.box(m,shoe,(foot[0],foot[1],z+.077),(.532,.502,.174))
            g.box(m,steel,foot,(.39,.362,.044))
            if dx==dy==0:continue
            g.beam(m,steel,foot,pole,.104,.114)
            for a,b in zip((0.,.268,.541,.781),(.268,.541,.781,1.)):
                u=np.array(foot)*(1-a)+np.array(pole)*a
                v=np.array(foot)*(1-b)+np.array(pole)*b
                joint=(x,y,(u[2]+v[2])*.5)
                g.beam(m,steel,u,joint,.056,.056)
                if b<1:g.beam(m,steel,joint,v,.056,.056)
        g.box(m,shoe,(x,y,29.81),(.275,.275,.145))
    [(material,v,t)]=list(g.arrays())
    assert material==m
    p.replace(i,v,t)
