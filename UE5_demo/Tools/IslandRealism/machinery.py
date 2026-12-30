"""Shared hinged parts. The untransformed template is stored once per island.
Coordinates and units must match the 16009–16012 reader in IslandRegion.inl.
"""
from math import degrees
from region import Local

AXLE,WIND,SLEW,NOD,CUPS,GRAZE,PECK,HOUR,MINUTE,FERRIS,CABIN=range(11)

def spin(site,model,factory,rpm,motion=AXLE,scale=1.,reach=400.,phase=0.):
    p=site.scene
    assert 17<=model<=39 and AXLE<=motion<=CABIN
    if motion in (HOUR,MINUTE):assert model==32+(motion-HOUR) and rpm==0 and phase==0
    elif motion in (FERRIS,CABIN):
        assert rpm==0 and reach==817 and scale==1 and phase%30==0
        if motion==FERRIS:assert model==34 and phase==0
        else:assert 35<=model<=38 and 0<=phase<360
    elif model==39:assert motion==SLEW
    else:assert model<=31
    if motion==GRAZE:assert 22<=model<=27 and reach==422
    if motion==PECK:assert 28<=model<=31 and reach==169
    assert abs(rpm)<=500 and .05<=scale<=8 and 10<=reach<=2000
    if not hasattr(p,'rotors'):p.rotors=[]
    if not any(row[0]==model for row in p.rotors):
        assert (80,model,0,0) not in p.groups
        Local(p,(0.,0.,0.),0.).put(factory(),80+model)
    heading=lambda a:round(a*100)%36000
    p.rotors.append((model,motion,*(round(v*100)for v in site.origin),heading(degrees(site.angle)),
                     round(rpm*1000),round(scale*1000),round(reach),heading(phase)))
    p.stats['moving_parts']+=1
