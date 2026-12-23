"""Rear ramp, tail clusters, external stowage and folded canvas."""
from math import sin,cos,pi
from mathutils import Vector

def rear(a,mat):
    mat('RedLens',(.32,.009,.004),rough=.23,lit=True)
    mat('Marker',(.38,.083,.009),rough=.26,lit=True)
    mat('Buckle',(.133,.123,.10),rough=.42,metal=True)
    mat('Webbing',(.06,.061,.036),rough=.91)
    mat('Tarpaulin',(.095,.088,.054),'forest_floor',rough=.96)
    mat('RubberTrim',(.018,.019,.017),rough=.81)
    def bolt(x,y,z):
        a.tube((x,y,z),(x-.012,y,z),.022,'Buckle',6)
    def cable(points,r,key):
        for p,q in zip(points,points[1:]):a.tube(p,q,r,key,10)
    # Ribbed ramp, recessed step, continuous hinge.
    a.box((-3.347,0,1.368),(.063,1.68,1.34),'RubberTrim')
    a.box((-3.395,0,1.368),(.063,1.595,1.27),'Armour')
    for i in range(5):
        a.box((-3.443,0,.84+i*.081),(.045,1.47,.039),'Camo',(0,.32,0))
    a.tube((-3.437,-.835,.731),(-3.437,.835,.731),.049,'Steel',20)
    for j in range(6):
        y=-.78+j*.28
        a.tube((-3.437,y,.731),(-3.437,y+.146,.731),.064,'Camo',20)
    for s in [-1,1]:
        a.box((-3.447,s*.73,1.404),(.068,.069,1.023),'Armour')
        for i in range(7):bolt(-3.484,s*.731,.968+i*.151)
        for z in (1.22,1.77):
            a.box((-3.443,s*.81,z),(.087,.23,.078),'Steel')
            a.tube((-3.494,s*.818,z-.065),(-3.494,s*.818,z+.065),.033,'Buckle')
        # Reflectors, rubber gaskets, protective rails, flexible mudflaps.
        a.box((-3.364,s*1.123,1.475),(.21,.55,.263),'Camo')
        a.box((-3.481,s*1.123,1.475),(.038,.48,.184),'RubberTrim')
        for j,key in enumerate(['RedLens','RedLens','Marker']):
            y=s*(.97+j*.15)
            a.tube((-3.50,y,1.475),(-3.53,y,1.475),.064,'Steel',24)
            a.tube((-3.53,y,1.475),(-3.54,y,1.475),.052,key,24)
        for z in (1.39,1.48,1.56):
            cable([(-3.48,s*.87,z),(-3.565,s*.92,z),(-3.565,s*1.32,z),(-3.48,s*1.37,z)],.009,'Buckle')
        a.box((-3.22,s*1.287,.675),(.056,.534,.72),'Rubber',(.04*s,.08,0))
        for j in range(6):
            a.box((-3.256,s*(1.065+j*.085),.605),(.022,.035,.401),'RubberTrim')
        a.box((-3.374,s*1.109,.853),(.164,.48,.18),'Steel')
        cable([(-3.45,s*1.06,.84),(-3.52,s*1.06,.76),(-3.52,s*1.11,.704),
               (-3.52,s*1.16,.76),(-3.45,s*1.16,.84)],.025,'Buckle')
        # Flexible pole whip, instrument head and roof racks.
        for j in range(5):
            a.tube((-2.51,s*.98,2.05+j*.034),(-2.51,s*.98,2.08+j*.034),.064,'RubberTrim')
        cable([(-2.51-.33*(i/10)**2,s*(.98+.07*sin(.18*i)),2.22+i*(.185 if s>0 else .13)) for i in range(11)],.009,'Steel')
        for i in range(6):
            x=-2.92+.42*i
            a.tube((x,s*1.562,2.008),(x,s*1.562,2.393),.017,'Steel')
        for z in (2.29,2.39):
            a.tube((-2.94,s*1.562,z),(-.806,s*1.562,z),.018,'Steel')
    # Rolled cover with alternating compressed folds under the straps.
    def cover(t,theta):
        r=.209+.013*sin(31*t+3*theta)+.011*cos(5*theta+7*t)-.038*abs(t)**8
        if abs(abs(t)-.56)<.06:r=.167
        return (-3.14+r*cos(theta),.84*t,2.16+r*sin(theta)*.84)
    for i in range(48):
        l=i/24-1
        for j in range(24):
            t=j*pi/12
            a.face([cover(l,t),cover(l,t+pi/12),cover(l+1/24,t+pi/12),cover(l+1/24,t)],'Tarpaulin',
                   [(l,j/24),(l,(j+1)/24),(l+1/24,(j+1)/24),(l+1/24,j/24)],True)
    for s in [-1,1]:
        a.tube((-3.14,s*.43,2.16),(-3.14,s*.51,2.16),.192,'Webbing',32)
        a.box((-3.335,s*.47,2.15),(.018,.094,.06),'Buckle')
    # Off-centre spare wheel and strapped utility case.
    for r,x,X,key in [(.445,-3.44,-3.71,'Rubber'),(.31,-3.71,-3.727,'RubberTrim'),(.262,-3.727,-3.75,'Armour'),(.098,-3.75,-3.802,'Steel')]:
        a.tube((x,.231,1.533),(X,.231,1.533),r,key,48)
    for i in range(42):
        t=i*pi/21
        a.box((-3.57,.231+.443*cos(t),1.533+.443*sin(t)),(.27,.034,.051),'Rubber',(t,.11*(-1)**i,0))
        if i%3==0:
            a.tube((-3.75,.231+.207*cos(t),1.533+.207*sin(t)),(-3.76,.231+.207*cos(t),1.533+.207*sin(t)),.031,'RubberTrim',12)
            bolt(-3.76,.231+.143*cos(t),1.533+.143*sin(t))
    a.box((-3.551,-.47,1.52),(.22,.356,.613),'Camo')
    a.box((-3.55,-.47,1.82),(.232,.364,.051),'Armour')
    for s in [-1,1]:
        a.box((-3.672,-.47+s*.113,1.52),(.036,.039,.64),'Webbing')
        a.box((-3.695,-.47+s*.113,1.477),(.029,.062,.054),'Buckle')
    a.box((-3.668,-.47,1.614),(.035,.22,.058),'Steel')
