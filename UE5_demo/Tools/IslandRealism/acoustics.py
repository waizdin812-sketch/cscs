"""Local ambient sources, feet in metres. Share the survey CRC with the street data."""
import struct
import numpy as np
from region import Local,crc
from school import SITES
from southpass import TOWN,PLANT,CAMP,PINES,HAMLET,OLD
from math import pi

CLIPS=('Croak IronDoor Seep Duct Hawser Pool Quay Derrick Pierhorn Turbine Regional Bus Rubber Rustle Basin Steam '
       'Market Trays Clinic Classbell Generator Timber Trestle Metro Platform Chiller Pass Tin Village Pulse '
       'Washday Grocer Counting Spray Barnyard Bovine Aerator Forebay Liftpump Welding Joiner Grinder Rotor '
       'Porcelain Relay Mill Pierbell Turboprop Cloudseat Tarmac Practice Courtyard Workshop Toll Gondola Funfair').split()
# Each node stores inner and outer radii, a linear gain and an optional
# range of quiet times. Indoor and outdoor acoustics are mixed at runtime.
def post(site,clip,x,y,z,r,gain,near=4.,hours=(0,24),gap=(0.,0.),pitch=1.):
    p=site.scene
    if not hasattr(p,'ambient'):p.ambient=[]
    v=site.sub(x,y,z).origin
    assert .0<=near<r<=285. and 0<gain<=1.41 and .56<pitch<1.49
    assert 0<=hours[0]<hours[1]<=24 and .0<=gap[0]<=gap[1]<=300.
    p.ambient.append((CLIPS.index(clip),*hours,*v,near,r,gain,pitch,*gap))

def populate(p):
    def source(origin):
        return Local(p,origin,.0)
    for i,(title,s)in enumerate(p.sites):
        if i==1 or i in SITES:
            if i==1:
                centre=(.0,9.7);dine=(27.35,-17.)
            else:
                l,r,y,t,*_=SITES[i]
                w=18.54 if i in (12,15)else 13.52
                centre=(.0,t-19.)
                dine=(l+5.121 if i in (12,18)else r-5.121,t-14.58-.5*w)
            post(s,'Classbell',*centre,5.21,69.,.381,5.,(7,18),(65.,141.))
            post(s,'Trays',*dine,1.78,21.,.398,4.,(6,19))
        elif any(k in title for k in ('急救','诊所','卫生院','卫生站','养老')):
            post(s,'Clinic',.0,4.,1.63,22.,.206,4.,(7,23))
        elif i>=6:
            post(s,'Chiller',4.,6.,3.24,17.,.139,3.)
    base=p.sites[0][1]
    post(base,'Generator',-3.618,-130.,1.478,52.,.261)
    post(base,'Timber',-.53,-16.,1.43,42.,.142,12.,(6,22))
    ap=p.sites[2][1]
    post(ap,'Turbine',-41.,58.,6.1,195.,.481,22.)
    post(ap,'Turbine',51.,80.,5.38,208.,.41,24.,pitch=.937)
    post(ap,'Platform',.0,15.11,3.42,83.,.287,12.,(5,24))
    post(ap,'Chiller',-53.677,8.418,1.327,27.,.326)
    rail=p.sites[3][1]
    post(rail,'Regional',.0,41.684,2.49,119.,.388,17.)
    post(rail,'Platform',.0,11.511,3.127,37.,.219,8.,(5,24))
    for j in (4,5):
        s=p.sites[j][1];d=-1 if j==4 else 1
        post(s,'Quay',.0,-17.271,1.531,138.,.376,14.)
        post(s,'Hawser',d*11.833,-19.243,.743,47.,.341,2.,gap=(18.,49.))
        post(s,'Pierhorn',-d*29.327,-27.484,6.612,232.,.483,21.,gap=(47.,116.),pitch=1.037 if j==4 else .888)
        post(s,'Market',d*82.,3.217,1.785,45.,.433,9.,(5,19))
        post(s,'Chiller',d*116.,7.617,1.746,37.,.396,5.)
        post(s,'Derrick',-d*102.,-8.116,6.117,97.,.529,12.,(5,23))
        post(s,'Platform',-.84,9.431,2.367,34.,.257,6.,(6,23))
    for name,x,y,z in p.destinations:
        t=source((x,y,z))
        for word,clip,r,gain,day in [('市场','Market',43.,.267,(5,21)),('步行街西','Market',38.,.146,(7,22)),
              ('急诊','Clinic',46.,.351,(0,24)),('车辆保障','Generator',45.,.364,(0,24)),
              ('飞行勤务','Turbine',68.,.197,(6,20)),('机务库','Turbine',88.,.249,(6,21)),
              ('接驳','Bus',39.,.222,(5,23)),('警务','Chiller',17.,.178,(0,24)),
              ('食堂','Trays',17.,.227,(6,20)),('饭店','Trays',22.,.369,(7,22)),
              ('港街','Village',59.,.227,(6,23)),('大道','Rubber',42.,.222,(5,24)),
              ('商场','Market',39.,.212,(8,22)),('商廊','Village',27.,.173,(8,22)),
              ('美术馆','Rustle',62.,.162,(0,24))]:
            if word in name:
                post(t,clip,.0,.0,1.821,r,gain,5.,day)
                break
    town=source(TOWN);power=source(PLANT);camp=source(CAMP)
    post(town,'Village',.0,-4.73,2.,112.,.207,42.,(5,22))
    post(town,'Market',37.,65.,1.461,46.,.423,13.,(5,20))
    post(town,'Trays',-58.,16.,1.461,19.,.31,6.,(6,22))
    post(town,'Clinic',19.,-16.,2.32,18.,.243,4.,(7,21))
    for v in (PINES,HAMLET):
        post(source(v),'Village',1.,.0,2.,71.,.238,10.,(6,21))
        post(source(v),'Rustle',19.,23.,2.641,69.,.245,9.)
    for point in p.harbour_paths['ridge_s8_0'].reshape(-1,3)[::37]:
        post(source(point),'Pass',.0,.0,3.61,107.,.281,32.)
    post(power,'Turbine',54.,-1.,2.013,103.,.422,24.,pitch=.78)
    post(power,'Generator',-79.,32.,4.213,144.,.417,34.,pitch=.731)
    post(power,'Chiller',-79.,-72.,3.51,49.,.358)
    post(power,'Trays',65.,-72.,1.74,21.,.328,5.,(6,21))
    post(camp,'Generator',-43.,-35.,1.18,98.,.472,9.)
    post(camp,'Timber',20.,2.,1.862,57.,.247,9.)
    post(source(OLD),'Pass',.0,.0,2.,119.,.312,67.,pitch=.77)
    post(source(OLD),'Tin',-10.,6.,3.854,86.,.424,17.,gap=(15.,46.))
    post(source(OLD),'Tin',45.,-17.,2.617,47.,.343,8.,gap=(26.,49.),pitch=.783)
    p.stats['sound_locations']=len(p.ambient)

def save(p,check):
    encoded=bytearray(struct.pack('<iII',16001,check,len(p.ambient)))
    for item in p.ambient:encoded+=struct.pack('<3i9f',*item)
    (p.out/'Ambience.rdg').write_bytes(struct.pack('<I',crc(encoded))+encoded)
    with (p.out.parent/'Ambience.tsv').open('w',encoding='utf8')as f:
        for j,row in enumerate(p.ambient):
            print(j,CLIPS[row[0]],*np.round(row[1:],4),sep='\t',file=f)
