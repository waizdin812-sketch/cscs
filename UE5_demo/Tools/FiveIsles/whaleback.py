"""Jingji is a submerged ridge that barely breaks the sea.
Use a centre line and a radius profile so a change in shore roughness cannot
close an S-bend. Main-road and hiking stations follow the same survey.
"""
import numpy as np

# (x east, y south, ordinary half-width) in metres. The observation station
# occupies the single wider shoulder at 5348,3756. Both tips taper to skerries.
SPINE=[
 (4236,3316,19),(4312,3284,49),(4460,3292,87),(4620,3420,76),
 (4692,3616,59),(4784,3772,88),(4944,3856,104),(5092,3812,91),
 (5212,3756,122),(5348,3756,165),(5348,3596,96),
 (5372,3416,79),(5524,3256,61),(5692,3212,113),(5832,3268,89),
 (5936,3468,64),(5984,3712,104),(6136,3892,76),(6324,3972,87),
 (6528,3916,68),(6648,3736,91),(6684,3500,52),(6764,3328,101),
 (6904,3252,48),(7040,3272,18)]
# On a planar chart the west road leaves the cross street to the left, the
# eastern road crosses the saddle to the north. Neither cuts across the bay.
APPROACH=[(3812,4384,35),(4152,4236,31),(4432,4104,24),
          (4672,3896,28),(4784,3772,30),(4944,3856,35),(5092,3812,38)]
RIDGE=[(5372,3416,36),(5524,3256,29),(5692,3212,39),(5832,3268,46),
       (5936,3468,37),(5984,3712,25),(6136,3892,29),(6324,3972,37),
       (6384,4164,32),(6188,4452,31),(6100,4776,36),(5912,5204,55)]
TRAIL=[(6324,3972,37),(6528,3916,26),(6648,3736,21),(6684,3500,14),
       (6764,3328,21),(6904,3252,12),(7008,3260,5.7)]

def carve(x,y,noise):
    from tidelands import distances,smooth
    d,r=distances(SPINE,x,y)
    brow=d/r
    grit=noise(55)*6.4+noise(23)*3.6+noise(10)*1.8
    edge=r-d+grit
    # Folded sandstone ribs on the seaward side, lighter sand in the bights.
    ridge=28.+16.*np.sin(x*.017+y*.008)+13.*noise(102)+5.*noise(39)
    ridge=np.clip(ridge,11.,68.)*np.clip(r/80.,.18,1.15)
    blend=smooth((edge-4.)/(r*.68))
    scarps=edge*.138+noise(22)*.28
    dry=scarps+(ridge*(1.-.23*brow)+noise(13)*.64-scarps)*blend
    return np.where(edge<0,np.maximum(-30.,edge*.391),np.maximum(dry,.05))
