"""Soft crossed plumes, drifting above the cooling towers and thermal pools."""
from interchange import *

def jet(s,h,width,opacity,drift=0.,wind=0.,speed=.5,count=4,far=False):
    g=Mesh()
    for j in range(count):
        a=j*pi/count
        phases=j*1.551
        dx,dy=cos(a),sin(a)
        def point(t,u):
            r=(u-.5)*width*(.752+1.717*t if far else .94+.777*t)
            x=r*dx+t*t*drift+.061*width*t*cos(phases+4.*t)
            y=r*dy+t*t*wind+.074*width*t*sin(phases+5.7*t)
            return (x,y,t*h)
        for k in range(8):
            a0=k/8.;b0=a0+.125
            g.face(74,(opacity,speed+.03*sin(j),.5),
                [point(a0,.0),point(a0,1.),point(b0,1.),point(b0,.0)],
                [(0.,a0),(1.,a0),(1.,b0),(.0,b0)])
    s.put(g,0 if far else 1)
    s.scene.stats['steam_jets']+=1

def power(p):
    from southpass import PLANT
    root=Local(p,PLANT,.0)
    for j in range(2):
        site=root.sub(-79.53,7.471+j*67.822,72.31)
        jet(site,76.61+j*8.712,36.67,.228,31.418,-9.131,.257,6,True)
        for k in range(3):
            t=k*2.09+.751*j
            jet(site.sub(7.81*cos(t),7.81*sin(t),1.,t),40.146+7.17*cos(t),15.214,.237,
                11.37*cos(t)-3.614*sin(t),-11.37*sin(t)-3.614*cos(t),.388,3,True)

def froth(s,width,length,speed=.586,amount=.823,throw=.0):
    # Keep the spray parameter measured in blade passes. A raised
    # parabola drops back into the top surface within a metre.
    g=Mesh()
    uvs=[(.0,.0),(1.,.0),(1.,1.),(.0,1.)]
    g.face(74,(amount,speed,.754),[((u-.5)*width,(v-.29)*length,.009)for u,v in uvs],uvs)
    if throw:
        for i in range(3):
            def curve(u,v):
                x=(u-.5)*width*(.369+.287*v)+.113*(i-1)+.041*sin(v*3.+i)
                y=v*(.87+.334*i)-.152+.083*cos(i+4.*u)
                z=(4.*v*(1.-v))*throw*(.899-.179*i)-.038
                return (x,y,z)
            for j in range(9):
                points=[(u,(v+j)/9.) for u,v in uvs]
                g.face(74,(amount,speed,1.),[curve(*p)for p in points],points)
    s.put(g,1)
    s.scene.stats['agitation_patches']+=1
