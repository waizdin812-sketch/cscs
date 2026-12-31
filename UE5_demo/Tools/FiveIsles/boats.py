"""Local shipyards. Moving parts are stored at the waterline, bow to +X."""
from forms import *
from atlas import Batch
from pathlib import Path
import sys

STEEL=srgb('59636c')
OXIDE=srgb('7c3826')
NIGHT=srgb('183852')
FOAM=srgb('9bcbd3')
SHELL=srgb('f1e6cb')
ORANGE=srgb('e25d21')
BOTTLE=srgb('246656')

def planking(a,bow,stern,width,deck,paint,accent,chine):
    # Each station has an independent rocker and beam. Flared upper strakes
    # and the spray rail keep the boat's silhouette visible at water level.
    sections=[]
    for t,w,k in chine:
        x=t*(bow if t>0 else stern)
        station=[]
        for dy,h,c in ((.28,-1.5,OXIDE),(.71,-.77,OXIDE),(.91,.14,OXIDE),
                 (.93,.26,SHELL),(.994,deck-.68,paint),(1.012,deck-.59,accent),
                 (1.012,deck-.47,RUBBER),(.993,deck-.42,accent),(1.,deck,paint)):
            station.append(((x+k*(h/deck-1),width*w*dy,h),c))
        sections.append(station)
    for side in (1,-1):
        rev=np.array((1.,side,1.))
        for v,u in zip(sections,sections[1:]):
            for j in range(len(v)-1):
                p,q,r,s=(v[j][0],v[j+1][0],u[j+1][0],u[j][0])
                points=np.array([p,q,r,s])*rev
                if side<0:points=points[::-1]
                a.face(91,v[j+1][1],points)
            left=np.array(v[-1][0])*rev;right=np.array(u[-1][0])*rev
            p=left.copy();q=right.copy();p[1]=0;q[1]=0
            row=[p,q,right,left]
            a.face(91,paint if paint==NIGHT else GREY,row if side>0 else row[::-1])
        for x in np.arange(-stern*.73,bow*.64,2.8):
            p=(x,side*width*.974,deck+.14)
            a.pole(-96,CREAM,p,(x+.04,side*(width+.083),deck-.395),.035)
            a.drum(-91,RUBBER,x,side*(width+.082),deck-1.337,.183,1.217,10,.209)
            a.drum(-120,ASH,x,side*(width+.082),deck-.681,.193,.096,10,.203)
    for end in (0,-1):
        section=sections[end]
        for j in range(len(section)-1):
            p,c=section[j];q=section[j+1][0]
            pts=[p,(-0.+p[0],-p[1],p[2]),(q[0],-q[1],q[2]),q]
            a.face(91,c,pts if end==0 else pts[::-1])

def guard(a,x0,x1,y,z,rail=WHITE):
    span=x1-x0
    a.block(91,rail,x0+span*.5,y,z+.095,span,.089,.22)
    a.pole(-91,rail,(x0,y,z+1.085),(x1,y,z+1.085),.041,n=8)
    for v in (.386,.611,.837):
        a.pole(-91,MIST,(x0,y,z+v),(x1,y,z+v),.013,n=5,cap=False,soft=False)
    for x in np.linspace(x0,x1,max(2,round(span/1.33)+1)):
        a.block(91,rail,x,y,z+.58,.052,.057,1.04)

def lifesaver(a,p,yaw=0.):
    b=Shape()
    for j in range(24):
        root=j*pi/12
        b.pole(-96,WHITE if j%6 in (0,1) else ORANGE,
          (.32*cos(root),0,.32*sin(root)),(.32*cos(root+pi/12),0,.32*sin(root+pi/12)),.081,n=8,cap=False)
    b.block(-91,WHITE,0,.059,-.28,.18,.13,.05)
    a.extend(b,p,yaw)

def wheelhouse(a,x,y,z,w,d,paint,metal,with_radar=True):
    a.block(89,SHELL,x,y,z+.641,w,d,1.31)
    a.block(-91,metal,x,y,z+1.227,w+.12,d+.12,.139)
    a.block(-111,GLAZE,x,y,z+1.883,w-.082,d-.076,1.229)
    a.block(89,SHELL,x,y,z+2.551,w+.25,d+.26,.284)
    a.block(-91,paint,x,y,z+2.547,w+.31,d+.32,.115)
    for side in (-1,1):
        for u in np.linspace(-.5,.5,max(3,round(w/1.09)+1)):
            a.strut(91,metal,(x+u*w,y+side*d*.49,z+1.18),(x+u*w,y+side*d*.5,z+2.52),.073)
        for u in np.linspace(-.5,.5,max(3,round(d/1.044)+1)):
            a.strut(91,metal,(x+side*w*.49,y+u*d,z+1.19),(x+side*w*.50,y+u*d,z+2.522),.063)
        for dx in (-1.,1.):
            a.block(-91,metal,x+w*.4*dx,y+side*(d/2+.116),z+2.42,.45,.175,.073)
            a.drum(-123,LEAF if side>0 else ORANGE,x+w*.4*dx,y+side*(d/2+.165),z+2.459,.079,.13,10)
        a.block(-89,metal,x-.052,y+d*.2*side,z+1.597,.61,.67,.087)
        a.block(-91,BLACK,x-.535,y+d*.2*side,z+1.754,.121,.362,.218)
    if with_radar:
        for s in (-1.,1.):
            a.strut(91,WHITE,(x+.19,y+.55*s,z+2.68),(x-.4,y+.11*s,z+5.03),.091)
        a.strut(-91,WHITE,(x-.24,y-1.61,z+4.3),(x-.24,y+1.61,z+4.3),.095)
        a.block(-91,WHITE,x-.3,y,z+5.018,1.86,.22,.136)
        a.drum(-89,WHITE,x+.62,y,z+2.68,.35,.33,16,.28)
        for s in (-1,1):
            a.drum(-91,GREY,x+.54,y+s*.87,z+2.68,.019,1.44,6,.008)
        a.drum(-123,LAMP,x-.51,y,z+5.142,.072,.197,8)

def freight():
    # Double-ended vehicle ferry with two drive-through lanes, hung bridge
    # and exposed passenger gallery. The outside lane is kept clear.
    a=Shape()
    z=3.55
    planking(a,16.1,16.1,7.95,z,TEAL,CREAM,[
     (-1,.69,.39),(-.91,.938,.15),(-.79,1,.0),(.79,1,.0),(.91,.938,-.15),(1,.69,-.39)])
    a.block(106,srgb('494e4f'),0,0,z+.018,32.05,9.65,.057)
    for y in (-4.48,0,4.48):a.block(-120,WHITE,0,y,z+.051,31.85,.124,.01)
    for x in (-11,-5,1,7):
        for i in range(4):
            a.block(-120,ASH,x+i*.142,-2.29,z+.052,.071,4.,.012)
    for side in (-1,1):
        y=side*5.09
        for x in (-10.,-7.,-4.,-1.,2.,5.):
            a.block(91,SHELL,x,y,z+2.68,.219,.38,5.39)
            a.strut(91,TEAL,(x,y,z+3.76),(x+.99,y,z+5.18),.181)
        guard(a,-13.,13.,side*7.74,z)
        guard(a,-11.,6.,side*7.66,z+5.46)
        for v in (-11.,1.,7.8):
            lifesaver(a,(v,side*7.66,z+.73),0 if side<0 else pi)
        for k in range(3):
            x=-5+k*3.1
            a.block(87,CEDAR,x,side*6.98,z+.48,2.62,.48,.112)
            a.block(87,CEDAR,x,side*7.204,z+.882,2.62,.066,.633)
            for j in (-1.,1.):a.block(91,WHITE,x+j,side*6.98,z+.249,.071,.422,.49)
        a.block(91,WHITE,0.,5.72*side,z+5.32,16.,2.83,.275)
        a.block(-120,TEAL,-4.42,5.92*side,z+5.32,13.,3.37,.143)
        a.block(91,TEAL,-8.91,6.425*side,z+2.615,3.02,2.146,5.31)
        a.block(-89,WHITE,-8.91,6.425*side,z+5.554,2.5,1.611,.352)
        for y1 in (-.54,0,.54):a.drum(-91,STEEL,-8.92,6.425*side+y1,z+5.61,.154,.556,10)
        for j in range(11):
            a.block(-91,BLACK,-8.91,side*7.506,z+2.47+j*.136,2.48,.046,.087)
        for x in (-12.2,12.2):
            a.drum(91,STEEL,x,6.49*side,z,.322,.43)
            a.drum(-91,STEEL,x,6.49*side,z+.417,.411,.086)
    a.block(91,WHITE,-2.5,0,z+5.294,7.22,15.61,.343)
    wheelhouse(a,-2.61,0.,z+5.462,5.92,12.2,TEAL,BRONZE)
    for q in (-1.,1.):
        for k in range(3):
            a.block(-110,MIST,-4.7+k*2.3,2.5*q,z+5.108,1.03,.18,.077)
        for side in (-1.,1.):
            a.block(91,TEAL,q*14.38,side*5.019,z+1.827,.46,.532,3.711)
            a.strut(-91,BLACK,(q*14.38,side*5.019,z+3.61),(q*16.08,side*4.74,z+.19),.046)
        a.block(-91,STEEL,q*16.45,0.,z,1.28,9.48,.123)
        for k in range(26):a.block(-120,ORANGE if k%2 else BLACK,q*16.98,(k-12.5)*.35,z+.072,.221,.346,.015)
    return a


def passenger(index):
    # The shallow-draft day launch uses twin hulls. The city express
    # carries an observation roof. The long sea route keeps a high bow.
    a=Shape()
    z=(2.32,2.72,3.036)[index]
    material=(NUT,NIGHT,SHELL)[index]
    paint=(PLUM,TEAL,srgb('254765'))[index]
    accent=(ASH,FOAM,ORANGE)[index]
    w=(4.12,4.3,4.6)[index]
    length=(11.04,12.05,13.965)[index]
    stations=[(-1,.83,.81),(-.87,1.,.16),(-.5,1.,0),(.28,1.,.03),(.505,.966,.13),(.72,.82,.58),(.89,.52,1.31),(1.,.03,1.78)]
    if index==0:
        hull=Shape()
        planking(hull,length,9.5,1.09,z,paint,accent,stations)
        for s in (-1.,1.):a.extend(hull,(0,s*2.91,0))
        a.block(87,CEDAR,-.5,0,z-.06,17.2,7.8,.24)
    else:planking(a,length,length*.83,w,z,paint,accent,stations)
    a.block(87 if index==0 else 91,material,-.674,0,z+.04,length*1.345,w*1.923,.116)
    for side in (-1,1):
        guard(a,-length*.71,length*.52,side*(w-.164),z+.09,metal(index))
        a.pole(91,metal(index),(length*.518,side*(w-.164),z+1.16),(length*.875,side*w*.45,z+1.16),.043)
        if index==2:
            a.block(89,paint,-.315,side*(w-.165),z+.59,10.35,.108,.98)
            for i in range(8):
                x=(i-3.5)*1.271
                p=(x,side*(w-.153),z+.71);q=(x,side*(w-.072),z+.71)
                a.pole(-90,BRASS,p,q,.217,n=14)
                a.pole(-91,BLACK,p,(x,side*(w-.064),z+.71),.178,n=14)
        for x in (-6.,1.,4.8):
            lifesaver(a,(x,side*(w-.228),z+.758),pi if side>0 else 0)
        for x in (-4.,-2.,0.,2.):
            a.block(91,material,x,side*(w-.58),z+1.681,.125,.115,3.22)
            a.strut(-91,material,(x,side*(w-.58),z+2.41),(x,side*(w-1.18),z+3.194),.058)
        for x in np.arange(-5.6,2.31,1.015):
            a.block(91,STEEL,x,side*1.94,z+.347,.19,2.186,.377)
            a.block(-87,ASH,x,side*1.94,z+.546,.48,2.328,.116)
            for b in np.arange(.0,3.):
                y=side*(1.193+b*.746)
                a.block(-97,DENIM if index else BOTTLE,x,y,z+.635,.398,.636,.108)
                a.block(-97,material,x-.21,y,z+.974,.126,.674,.694)
                a.pole(-91,STEEL,(x-.24,y-.22,z+1.381),(x-.24,y+.22,z+1.381),.026,n=6)
        if index>0:
            a.block(-111,GLAZE,-1.87,side*(w-.60),z+1.962,8.82,.079,2.0)
            a.block(-89,material,-1.87,side*(w-.60),z+.53,8.82,.17,.98)
        a.drum(-91,DARK,-length*.61,side*w*.692,z+.09,.19,.22,9)
        a.drum(-91,DARK,-length*.61,side*w*.692,z+.303,.22,.109,9)
    guard_a=Shape()
    guard(guard_a,-w+.195,w-.195,0,z+.08,metal(index))
    a.extend(guard_a,(-length*.709,0.,0.),pi/2)
    for x in (-5.,-2.,1.):a.block(-110,LAMP,x,0,z+3.098,.246,1.471,.045)
    if index==0:
        for side in (-1.,1.):
            a.strut(-96,CREAM,(-1.56,0.,z+3.58),(-1.56,side*4.11,z+3.02),10.19,.108,up=(0,0,1))
            a.pole(-96,NUT,(-6.6,side*4.11,z+3.02),(3.49,side*4.11,z+3.02),.065)
        wheelhouse(a,-5.24,0.,z+3.18,3.,4.5,paint,CEDAR)
    elif index==1:
        a.block(-89,SHELL,-1.44,0,z+3.193,10.872,8.177,.236)
        wheelhouse(a,.411,0,z+3.25,3.51,6.52,paint,DARK)
        for y in (-3.811,3.811):
            guard(a,-6.6,3.01,y,z+3.314,STEEL)
            a.block(89,paint,-5.533,y*.72,z+4.01,1.64,.94,1.39)
            a.block(-91,DARK,-5.533,y*.72,z+4.757,1.666,.963,.17)
        for x in (-4.9,-3.55,-2.2):a.block(-87,NUT,x,0,z+3.723,.413,4.42,.177)
    else:
        a.block(-89,SHELL,-1.46,0,z+3.205,11.15,8.416,.264)
        wheelhouse(a,-2.4,.0,z+3.337,5.393,7.813,paint,GREY)
        a.drum(91,WHITE,-6.14,0,z+3.33,.59,3.73,16,.474)
        a.drum(91,COPPER,-6.14,0,z+5.43,.529,.72,16,.502)
        a.drum(91,DARK,-6.14,0,z+7.05,.482,.31,16)
        for k in range(9):
            a.block(91,DARK,5.326,k*.322-1.29,z+.375,.485,.037,.577)
        for s in (-1.,1.):
            a.strut(-96,CREAM,(2.12,s*w*.741,z+3.33),(6.63,s*w*.682,z+.26),.023)
    return a

def metal(j):return (NUT,SHELL,WHITE)[j]

def cutter():
    # Naval harbour utility boat. The passenger camera occupies the open
    # starboard walk alongside the deckhouse, beneath the signal mast.
    a=Shape()
    z=3.036
    hull=srgb('43595f');plate=srgb('82928d');deck=srgb('48524c')
    stations=[(-1,.85,.27),(-.81,1.,.16),(-.49,1.,0),(.15,.997,.02),(.47,.932,.19),
              (.63,.853,.45),(.78,.70,.83),(.934,.388,1.65),(1.,.04,2.1)]
    planking(a,14.08,12.4,4.19,z,hull,plate,stations)
    a.block(91,deck,-.28,0,z+.049,20.91,7.06,.127)
    wheelhouse(a,-1.76,0,z+.12,6.84,5.91,hull,STEEL,False)
    a.block(91,hull,-1.22,0,z+2.83,6.01,6.26,.19)
    for s in (-1.,1.):
        guard(a,-11.,5.3,s*3.804,z+.1,plate)
        for dx,dy,u,v in [(5.3,3.804,9.64,3.04),(9.64,3.04,12.4,1.94),(12.4,1.94,13.88,.09)]:
            a.pole(-91,plate,(dx,s*dy,z+1.16),(u,s*v,z+1.16),.044)
            a.pole(91,plate,(u,s*v,z+.02),(u,s*v,z+1.16),.04)
        for x in (-8.2,-6.9):
            a.block(89,hull,x,s*2.1,z+1.27,1.05,1.01,2.46)
            for k in range(5):a.block(-91,DARK,x,s*2.632,z+1.36+k*.19,.79,.075,.061)
            a.pole(91,plate,(x,s*2.1,z+2.41),(x-.4,s*2.1,z+4.13),.33)
        # Inboard crash seats and white pennants.
        for k in range(4):
            x=-3.45+k*1.19
            a.block(-91,plate,x,3.297*s,z+.45,1.096,.49,.09)
            a.block(-91,hull,x,3.08*s,z+.704,1.096,.073,.53)
        a.strut(91,plate,(-1.41,s*1.12,z+2.81),(-2.61,s*.27,z+7.39),.136)
        for x in (6.06,7.4):
            a.drum(-91,plate,x,s*.88,z+.11,.52,.228,12)
            a.drum(91,hull,x,s*.88,z+.337,.34,.422,12)
    a.block(-91,plate,-2.34,0,z+6.74,1.89,4.26,.15)
    a.drum(-91,hull,-2.51,0,z+6.85,.47,.763,16)
    a.globe(-90,WHITE,(-2.51,0,z+7.61),.66,n=12)
    for y in (-1.87,1.87):
        a.drum(-91,DARK,-2.21,y,z+6.82,.035,3.138,8)
        a.drum(-123,COPPER,-2.21,y,z+9.96,.052,.13,8)
    a.block(-91,DARK,-9.76,0,z+.69,3.15,4.,1.18)
    for y in (-1.51,-.57,.57,1.51):
        a.block(-96,ASH,-9.76,y,z+1.29,3.19,.093,.043)
    for x in (-3.24,.64):lifesaver(a,(x,-3.14,z+1.39))
    return a

def launch(dest):
    b=Batch()
    for index in range(5):
        ship=freight() if not index else cutter() if index==4 else passenger(index-1)
        b.put(ship,kind=20,flag=1+index,solid=False,exposure=.65)
    b.write(dest/'Vessels.rdg')
if __name__=='__main__':launch(Path(sys.argv[1]))
