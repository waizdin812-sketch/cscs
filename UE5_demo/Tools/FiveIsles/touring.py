"""Long-distance bodies on the resident fleet's steering and door rig.

The hold-downs, luggage, ventilation, access steps, driving position and
glass line follow each body. The ordinary city fleet remains usable.
Coordinates are metres, forward X and right Y. Write both detail ranges.
"""
from pathlib import Path
from math import pi,sin,cos
import csv,sys,struct,zlib
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'IslandTraffic'))
from fleet import (Design,shell,paint,cab,seam,silver,tube,stamped,rib,
                   ivory,amber,red,black,rubber,polygon)
import coachtrim

# Seat base lift above a saloon floor, maximum occupied height, wheel
# survey and body stations. Keep the same hinge X as the transfer rig.
MODELS=(
    (5.,1.54,Design('Saloon',2.335,2.426,.921,1.437,-1.456,.349,.958,1.517,1.121,.301,-1.041,-1.966)),
    (8.,1.99,Design('Estate',2.291,2.501,.927,1.414,-1.471,.36,.984,1.592,1.109,.342,-1.853,-2.261)),
    (17.,2.126,Design('Panel',2.181,2.656,.977,1.429,-1.586,.368,1.025,1.977,1.26,.579,-2.406,-2.534,2)),
    (6.,1.75,Design('Taxi',2.315,2.38,.918,1.384,-1.408,.343,.967,1.572,1.125,.341,-1.181,-1.876)),
    (3.5,1.563,Design('Hatch',2.036,2.143,.889,1.301,-1.279,.326,.954,1.516,1.046,.305,-1.359,-1.845)),
    (23.,1.858,Design('Pickup',2.384,2.741,.999,1.497,-1.701,.393,1.122,1.826,1.186,.5,-.684,-.791,2)),
    (22.,2.58,Design('Chiller',2.247,2.715,.99,1.439,-1.582,.379,1.096,1.936,1.182,.671,-.647,-.745,2)),
    (16.,2.098,Design('Shuttle',2.226,2.576,.957,1.414,-1.462,.371,1.049,1.914,1.234,.588,-2.034,-2.32))
)
CHROME=(.364,.413,.417)
COPPER=(.512,.211,.046)
GOLD=(.894,.61,.137)
SALT=(.442,.463,.421)
PLUME=(.063,.092,.131)
MOSS=(.055,.147,.118)
BLUE=(.047,.164,.268)
SALMON=(.569,.146,.059)
GLAZE=(.107,.112,.136)
CREAM=(.664,.608,.476)
SIGNAL=(.724,.185,.044)

def cabin(g,s,lift):
    # Seats, rim and hands share this offset. A pair of risers closes
    # each gap to the floor. The door and its outside handle stay fixed.
    z=lift*.01
    base=.241 if s.shape in ('Chiller','Pickup') else .17
    if z>.105:
        g.box(9,cab,(.072,0.,base+.183+z*.44),(1.124,1.534,z*.89))
        for d in (-1,1):
            g.box(9,seam,(.082,d*.778,base+.164+z*.42),(.968,.037,z))
    for row in ([0.,-.956] if s.doors==4 else [0.]):
        for side in (-1,1):
            y=side*.395
            for e in (-1,1):
                g.box(9,rubber,(row+.11,y+e*.154,.362+z*.49),(.388,.042,z+.061))
                # Inboard trim seam and belted head restraint.
                tube(g,9,GLAZE,(row-.054,y+e*.197,.521+z),(row-.122,y+e*.197,.997+z),.014,5)
            g.box(9,GLAZE,(row-.117,y,1.167+z),(.012,.206,.108))
    # The four driver rigs reach 46-57 cm at the wrist and 58-72 cm at
    # the fingertips, 15 cm each side of the driver's axis. Leave room
    # between the top of the rim and the shortest raked windscreen.
    x,y,h=.605,-.38,.932+z
    top=s.shoulder-.022
    g.box(9,cab,((.748+s.screen)*.5,0.,top-.144),(s.screen-.748,1.538,.288))
    g.box(9,rubber,(.765,y,top-.028),(.093,.386,.142))
    g.box(9,seam,(.716,y,top-.045),(.012,.331,.099))
    tube(g,9,seam,(.813,y,h-.147),(x,y,h),.047,9)
    def rim(a):return (x-.041*sin(a),y+.163*cos(a),h+.158*sin(a))
    for j in range(24):
        tube(g,9,rubber,rim(j*pi/12),rim((j+1)*pi/12),.016,7)
    g.box(9,PLUME,(x,y,h),(.069,.131,.092))
    g.box(9,silver,(x-.035,y,h),(.006,.037,.016))
    for e in (-1,1):
        tube(g,9,cab,(x,y+e*.054,h),(x+.009,y+e*.158,h-.033),.021,6)
        tube(g,9,black,(.691,y,h-.063),(.669,y+e*.135,h-.028),.007,6)
        g.box(9,rubber,(.669,y+e*.141,h-.028),(.018,.035,.016))
    tube(g,9,black,(x,y,h-.034),rim(-pi*.5),.016,5)
    # Sloping transmission tunnel connects the centre stack to the floor.
    g.box(9,cab,(.578,0.,.469+z),(.371,.212,.241))
    g.box(9,PLUME,(.709,0.,.689+z),(.128,.228,.38))
    g.box(9,rubber,(.666,0.,.838+z),(.063,.239,.147))
    g.box(9,BLUE,(.633,0.,.843+z),(.008,.206,.115))
    for j in range(3):
        g.box(9,CREAM,(.628,.047,.867+z-j*.022),(.006,.061,.009))
    tube(g,9,seam,(.193,0.,.525+z),(.151,0.,.683+z),.017,7)
    g.box(9,cab,(.151,0.,.694+z),(.056,.053,.056))
    # Rear view mirror mounted inside the windscreen frame.
    tube(g,9,black,(s.header,0.,s.top-.05),(s.header-.046,0.,s.top-.169),.012,5)
    g.box(9,seam,(s.header-.041,0.,s.top-.179),(.039,.214,.081))
    g.box(9,silver,(s.header-.062,0.,s.top-.179),(.007,.186,.064))
    for side in (-1,1):
        y=side*.399
        g.box(9,rib,(s.header-.174,y,s.top-.114),(.159,.394,.023))
    for i,x in enumerate([.03,.464]):
        # Wiper rests on the lower outside face of the curved glass.
        yy=-.51+.754*i
        a=np.array([s.screen-.013,yy-.177,s.shoulder+.009])
        b=np.array([s.screen-.044,yy+.216,s.shoulder+.056])
        tube(g,9,black,a,b,.011,5)
        tube(g,9,cab,b-[0.,.25,.0],b+[0.,.224,.0],.014,5)

def racks(g,s,low):
    roof=s.top
    for x in (-1.401,-.264):
        for side in (-1,1):g.box(9,seam,(x,side*.616,roof+.047),(.136,.092,.144))
        g.box(9,CHROME,(x,0.,roof+.115),(.063,1.502,.041))
    # An oyster-shaped cargo pod with a flattened rear and rounded nose.
    shell=[(-1.764,.332,.162,.232),(-1.636,.417,.134,.311),
           (-1.192,.448,.132,.361),(-.494,.431,.135,.316),
           (-.089,.381,.144,.249),(.061,.318,.158,.187)]
    stamped(g,9,PLUME,[(x,w,roof+lo,roof+hi) for x,w,lo,hi in shell])
    if not low:
        for d in (-1,1):
            for (x,w,a,b),(y,v,c,e) in zip(shell,shell[1:]):
                tube(g,9,CHROME,(x,w*d,roof+.4*a+.6*b),(y,v*d,roof+.4*c+.6*e),.011,5)
        g.box(9,red,(-1.768,0.,roof+.205),(.012,.193,.025))

def line_crew(g,s,low):
    # A service van with strapped extension ladder on three saddles.
    z=s.top
    for xx in (-2.061,-1.,.08):
        for d in (-1,1):
            g.box(9,cab,(xx,.671*d,z+.002),(.114,.087,.091))
        g.box(9,rib,(xx,0.,z+.046),(.072,1.521,.052))
    for d in (-1,1):
        g.box(9,CHROME,(-.928,.214*d-.273,z+.099),(2.327,.036,.06))
        g.box(9,MOSS,(-1.474,.899*d,1.287),(1.548,.063,.265))
        g.box(9,CREAM,(-1.462,.925*d,1.184),(1.51,.039,.029))
    for xx in np.arange(-1.988,.168,.274):
        g.box(9,SALT,(xx,-.273,z+.101),(.031,.406,.027))
    if not low:
        for xx in (-1.925,-.159):
            g.box(9,SIGNAL,(xx,-.273,z+.132),(.069,.541,.017))
            for d in (-1,1):
                tube(g,9,SIGNAL,(xx,-.273+.259*d,z+.135),(xx,-.273+.284*d,z+.026),.016,5)
        for d in (-1,1):
            for xx in (-1.856,-1.697,-1.538):
                tube(g,9,CREAM,(xx,.938*d,1.256),(xx+.128,.932*d,1.399),.023,6)

def crate_truck(g,s,low):
    # Folded canvas, hooped headboard and tie hooks. Preserve the open
    # load bed and the actual crates, with a clear rear window.
    z=s.shoulder
    for d in (-1,1):
        yy=d*.827
        tube(g,9,PLUME,(-.886,yy,z),(-.877,yy,s.top-.081),.04,7)
        tube(g,9,PLUME,(-1.284,yy,z),(-.891,yy,s.top-.154),.029,6)
        g.box(9,black,(.0,d*.922,.254),(1.648,.159,.094))
        g.box(9,rib,(.0,d*.943,.303),(1.595,.121,.019))
        if not low:
            for j in range(4):
                g.box(9,cab,(-1.023-j*.467,d*.955,z-.089),(.107,.034,.044))
            for j in range(6):g.box(9,rib,(.641-.24*j,d*.968,.323),(.016,.087,.016))
    for dz in (-.07,-.224,-.367):
        tube(g,9,PLUME,(-.877,-.834,s.top+dz),(-.877,.834,s.top+dz),.035,7)
    tube(g,9,MOSS,(-.982,-.841,1.194),(-.982,.841,1.194),.102,12)
    for d in (-1,1):tube(g,9,cab,(-.982,d*.6,1.194),(-.982,d*.638,1.194),.109,12)
    if low:g.box(9,MOSS,(-1.536,.0,.904),(1.34,1.386,.37))

def reefer(g,s,low):
    # Insulated corner protection, lateral ribs and refrigeration fascia.
    for d in (-1,1):
        g.box(9,BLUE,(-1.74,.958*d,1.503),(1.841,.024,.244))
        g.box(9,SALT,(-1.747,.974*d,1.631),(1.854,.02,.031))
        g.box(9,amber,(-2.576,.971*d,2.403),(.067,.027,.049))
        if low:continue
        for x in (-2.602,-.875):g.box(9,CHROME,(x,d*.964,1.686),(.071,.036,1.57))
        for j in range(5):g.box(9,SALT,(-1.744,d*.957,1.799+j*.133),(1.635,.018,.022))
        g.box(9,seam,(-1.651,.963*d,1.045),(.341,.028,.149))
        for j in range(3):
            g.box(9,rib,(-1.747+j*.093,.982*d,1.045),(.037,.014,.117))
    # Three snowflake spokes on each insulated side panel.
    for d in (-1,1):
        for j in range(3):
            v=.1*np.array([cos(j*pi/3.),.0,sin(j*pi/3.)])
            mid=np.array([-1.927,.976*d,1.504])
            tube(g,9,ivory,mid+v,mid-v,.009,5)


def shuttle(g,s,low):
    z=s.top
    # Air conditioning in a low pod, vents face the rear of the minibus.
    stamped(g,9,CREAM,[(-1.688,.446,z-.014,z+.154),(-1.607,.48,z-.016,z+.177),
                       (-.998,.474,z-.014,z+.157),(-.907,.434,z-.016,z+.066)])
    for xx in (-1.71,-.883):
        g.box(9,black,(xx,0.,z+.035),(.063,1.248,.057))
    for d in (-1,1):
        g.box(9,SALMON,(-1.349,.94*d,.899),(1.451,.052,.056))
        g.box(9,CREAM,(-1.356,.94*d,.839),(1.502,.052,.032))
        g.box(9,cab,(.0,d*.896,.18),(1.689,.202,.075))
        if low:continue
        for x in (-1.955,-1.267):
            tube(g,9,rib,(x,d*.866,1.034),(x+.063,d*.795,z-.072),.019,7)
        for x in (-1.135,-1.725,-1.804):
            g.box(9,PLUME,(x,.774*d,1.436),(.046,.024,.649))
    if not low:
        for j in range(4):g.box(9,PLUME,(-1.692,0.,z+.039+j*.029),(.019,.768,.013))
        g.box(9,cab,(-1.606,0.,.711),(.437,1.395,.211))
        for d in (-1,1):
            g.box(9,GLAZE,(-1.821,d*.364,1.091),(.147,.552,.651))
            g.box(9,seam,(-1.854,d*.364,1.476),(.104,.227,.144))
    g.box(9,red,(-2.049,0.,z-.091),(.048,.432,.024))

def rear_trim(g,s,low):
    if s.shape=='Hatch':
        # Short overhanging spoiler, wing ends and centre stop light.
        y=s.track*.718
        g.box(9,PLUME,(s.back-.047,0.,s.top-.036),(.247,2*y,.062))
        for side in (-1,1):
            g.box(9,paint,(s.back+.014,y*side,s.top-.038),(.324,.051,.096))
        g.box(9,red,(s.back-.174,0.,s.top-.032),(.012,.289,.025))
        for idx in range(3):
            g.box(9,cab,(-s.tail-.016,idx*.14-.14,.254),(.131,.034,.096))
    elif s.shape=='Saloon':
        stamped(g,9,paint,[(-s.tail-.009,.68,s.shoulder-.044,s.shoulder+.036),
                           (-s.tail+.096,.761,s.shoulder-.015,s.shoulder+.042),
                           (-s.tail+.183,.734,s.shoulder,s.shoulder+.059)])
        g.box(9,red,(-s.tail-.009,0.,s.shoulder-.018),(.024,.47,.017))
    if not low:
        for d in (-1,1):
            x=-s.tail-.008
            tube(g,9,CHROME,(x+.198,d*.619,.227),(x,d*.619,.227),.049,10)
            tube(g,9,black,(x-.001,d*.619,.227),(x-.008,d*.619,.227),.041,10)
        for k in range(6):
            a=.138+.101*k
            # Follow the interpolated glass, rather than spanning the
            # rear wiper across the upright tailgate on the estate.
            v=(s.deck-.001)*(1.-a)+(s.back-.001)*a
            h=(s.shoulder+.024)*(1.-a)+(s.top-.077)*a
            tube(g,9,rib,(v,-.63,h),(v,.63,h),.003,4)
    if s.shape=='Taxi':
        for k in range(4):
            g.box(9,seam,(-.394+k*.058,-.226,s.top+.093),(.029,.059,.068))
        g.box(9,seam,(-.372,0.,s.top+.103),(.042,.438,.018))

FITTINGS=[rear_trim,racks,line_crew,rear_trim,rear_trim,crate_truck,reefer,shuttle]

def export(dest,proof):
    dest.mkdir(parents=True,exist_ok=True)
    proof.mkdir(parents=True,exist_ok=True)
    blob=bytearray(struct.pack('<ii',18363,len(MODELS)))
    with (proof/'bodies.tsv').open('w') as report:
        for k,(rise,height,s) in enumerate(MODELS):
            for distant in (False,True):
                anchor,parts=shell(s,distant,rise*.01,coachtrim)
                g=parts[0]
                if not distant:cabin(g,s,rise)
                FITTINGS[k](g,s,distant)
                assert len(parts)==8 and 1.22+rise*.01<s.top-.18
                assert all(list(lamp.arrays()) for lamp in parts[3:])
                blob.extend(struct.pack('<12f',*anchor[:-1],height,rise))
                triangles=0
                for idx,part in enumerate(parts):
                    arrays=list(part.arrays())
                    assert len(arrays)<=6
                    blob.extend(struct.pack('<i',len(arrays)))
                    for mat,v,f in arrays:
                        assert mat in (9,12,19)
                        a=v[:,[0,2,1,3,5,4,6,7,8,9,10]].astype('<f4')
                        assert np.isfinite(a).all() and len(a)<=90000 and f.size<=270000
                        assert f.max()<len(a) and f.min()>=0
                        p,q,r=a[f,:3].transpose(1,0,2)
                        area=np.linalg.norm(np.cross(q-p,r-p),axis=1)
                        assert area.min()>1.e-9,(k,idx,mat,area.min())
                        if idx==0:
                            assert np.max(a[:,2])<height+.017,(s.shape,np.max(a[:,2]),height)
                        blob.extend(struct.pack('<iii',mat,len(a),f.size))
                        blob.extend(a.tobytes());blob.extend(f.astype('<i4').tobytes())
                        triangles+=len(f)*(4 if idx==2 else 1)
                print(k,s.shape,int(distant),rise,height,triangles,*anchor,sep='\t',file=report)
    assert len(blob)<=18*1024*1024
    payload=zlib.compress(blob,6)
    (dest/'Touring.bin').write_bytes(struct.pack('<i',len(blob))+payload)
    print('touring fleet',len(blob),'->',len(payload))

if __name__=='__main__':export(*map(Path,sys.argv[1:]))

