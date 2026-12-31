"""Two original aircraft for the windward apron at Falcon Sound.
Every station is described relative to the uncompressed landing gear.
Wings are separate upper and lower skins with a swept trailing edge.
"""
from forms import *

PLATE=srgb('75817e')
SKY=srgb('97a4a7')
DEEP=srgb('3d515c')
SHADE=srgb('29363d')
OLEO=srgb('c4c9c5')
TIRE=srgb('202326')
DRAB=srgb('4c5948')
VERMILION=srgb('bb4735')
GOLD=srgb('e6ad34')
GLASS=srgb('3a6b77')

def fuselage(a,stations,top,bottom,n,mat=89,smooth=True):
    # Tuples are x, centre height, half width and height. Widen the belly,
    # flatten the cabin windows and close the ends without a pole singularity.
    circles=[]
    for x,z,r,d in stations:
        circles.append([(x,cos(t)*r,z+sin(t)*d) for t in np.arange(n)*(2*pi/n)])
    base=a.start(mat)
    for left,right in zip(circles,circles[1:]):
        for j in range(n):
            a.face(mat,top if j<n//2 else bottom,[left[j-1],left[j],right[j],right[j-1]])
    a.face(mat,bottom,circles[0][::-1]);a.face(mat,top,circles[-1])
    if smooth:a.curve(mat,base,.55)

def foil(a,axis,stations,c,low,m=89,far=False):
    # The leading edge, shoulder, hinge and sharp trailing edge of a foil.
    # Span is positive for the right side and negative for its mirror.
    rings=[]
    edge=[(.0,0.),(.29,.48),(.75,.39),(.976,.19),(1.,0.),(.97,-.21),(.42,-.39)]
    if far:edge=[(.0,0.),(.64,.49),(1.,0.),(.69,-.5)]
    for u,v,w,d,h in stations:
        if axis==1:rings.append([(u+t*d,v,w+hh*h) for t,hh in edge])
        else:rings.append([(u+t*d,v-hh*h,w) for t,hh in edge])
    forward=stations[-1][axis]>stations[0][axis]
    for p,q in zip(rings,rings[1:]):
        for i in range(len(edge)):
            pts=[p[i-1],p[i],q[i],q[i-1]]
            if not forward:pts.reverse()
            a.face(m,c if i<=len(edge)//2 and i else low,pts)
    a.face(m,c,rings[-1] if forward else rings[-1][::-1])

def landing(a,x,y,height,r,twin=True):
    a.pole(91,OLEO,(x-.125,y,height),(x,y,r),.087)
    a.pole(91,PLATE,(x-.115,y,height),(x-.05,y,height*.47),.134)
    a.pole(-91,DEEP,(x-.61,y,height+.22),(x-.04,y,r+.326),.053)
    for s in (-1.,1.) if twin else (1.,):
        c=y+s*r*.356
        a.pole(91,TIRE,(x,c-r*.295,r),(x,c+r*.295,r),r,n=18)
        for h,t,p in ((.301,.626,PLATE),(.319,.522,SHADE),(.337,.441,OLEO),(.38,.194,DEEP)):
            a.pole(-91,p,(x,c,r),(x,c+r*h*s,r),r*t,n=14)
        for j in range(8):
            t=pi*j*.25
            a.pole(-91,SHADE,(x+r*.329*cos(t),c+r*.311*s,r+r*.329*sin(t)),
                (x+r*.329*cos(t),c+r*.35*s,r+r*.329*sin(t)),.026,n=5)
    # Parking chocks.
    for sign in (-1.,1.):
        a.block(-120,GOLD,x+sign*r*.861,y,.085,.244,r*1.66,.167)

def navigator(far=False):
    a=Shape()
    fuselage(a,[(-8.3,2.48,.463,.511),(-7.44,2.42,.816,.643),(-4.8,2.38,1.246,.825),
        (-1.32,2.34,1.331,.879),(1.6,2.315,1.114,.708),(4.02,2.327,.819,.663),
        (5.63,2.214,.738,.49),(6.44,2.16,.54,.363),(8.421,2.1,.029,.061)],SKY,PLATE,9 if far else 18)
    fuselage(a,[(.89,2.86,.154,.121),(1.89,2.928,.53,.423),(3.46,2.886,.627,.543),
                (4.57,2.777,.47,.36),(5.33,2.6,.067,.063)],GLASS,DEEP,8 if far else 18,111)
    for side in (1,-1):
        foil(a,1,[(-6.46,side*.79,2.56,9.84,.724),(-5.26,side*2.17,2.44,5.95,.46),
              (-5.08,side*3.11,2.392,4.46,.326),(-5.863,side*6.7,2.49,1.39,.106)],SKY,PLATE,far=far)
        foil(a,1,[(-8.23,side*.39,2.49,3.28,.28),(-8.572,side*3.554,2.62,1.468,.125)],PLATE,DEEP,far=far)
        foil(a,2,[(-7.52,side*.65,2.68,4.29,.317),(-7.3,side*1.426,4.69,2.31,.236),
                  (-7.56,side*1.85,5.612,1.43,.075)],DEEP,DEEP,far=far)
        a.pole(91,SHADE,(-5.9,side*.645,2.23),(-8.234,side*.645,2.23),.608,.46,10 if far else 18)
        if not far:
            a.pole(-91,BLACK,(-8.243,side*.645,2.23),(-8.259,side*.645,2.23),.352,n=18)
            for j in range(18):
                t=j*pi/9.
                a.pole(-91,PLATE,(-8.233,side*.645+.447*cos(t),2.23+.447*sin(t)),
                       (-7.76,side*.645+.48*cos(t),2.23+.48*sin(t)),.032,n=5)
            a.strut(-120,VERMILION,(-7.37,side*1.782,5.231),(-5.85,side*1.782,5.231),.215,.16)
            a.strut(-91,DEEP,(-5.23,side*2.316,2.461),(-5.88,side*6.58,2.534),.116,.067)
            a.strut(-91,PLATE,(-5.974,side*6.735,2.49),(-4.16,side*6.735,2.49),.137)
            a.globe(-123,VERMILION if side<0 else LEAF,(-4.16,side*6.735,2.49),.084,8)
            a.strut(-114,VERMILION,(.81,side*1.081,2.543),(3.54,side*.892,2.41),.068)
            a.pole(-91,DEEP,(-2.44,side*1.16,2.17),(1.4,side*1.187,2.14),.639,.42,10)
            a.pole(-91,BLACK,(1.401,side*1.187,2.14),(1.415,side*1.187,2.14),.362,n=12)
            landing(a,-1.6,1.772*side,2.38,.41,False)
            a.block(-91,SKY,-1.438,side*1.49,1.425,.927,.073,1.293)
    if not far:
        landing(a,4.165,0,2.076,.338)
        a.pole(-91,OLEO,(8.315,0.,2.125),(9.018,0.,2.1),.036,.009)
        for x,r,h in [(1.92,.533,.424),(3.99,.606,.455)]:
            prev=(x,-r,2.857)
            for t in np.linspace(pi,0,13)[1:]:
                point=(x,r*cos(t),2.856+h*sin(t))
                a.pole(-91,PLATE,prev,point,.038,n=6)
                prev=point
    return a

def transport(far=False):
    a=Shape()
    fuselage(a,[(-17.4,6.76,.29,.33),(-14.67,5.91,.951,1.111),(-10.57,4.49,1.84,1.91),
        (-7.82,3.923,2.231,2.415),(5.71,3.923,2.231,2.415),(9.96,3.92,2.123,2.39),
        (11.93,3.65,1.748,2.034),(13.27,3.392,1.431,1.123),(14.592,3.345,.698,.702),
        (14.873,3.344,.042,.061)],PLATE,DEEP,10 if far else 24)
    foil(a,2,[(-17.,0,6.38,8.23,.899),(-17.7,0,10.721,4.82,.533),(-18.,0,12.71,3.238,.219)],DEEP,PLATE,far=far)
    for s in (-1.,1.):
        foil(a,1,[(-2.73,s*.57,5.971,7.96,1.22),(-2.63,s*8.15,6.056,7.1,1.003),
             (-3.346,s*18.594,6.424,3.42,.58),(-3.21,s*19.147,6.463,3.109,.261)],PLATE,DEEP,far=far)
        foil(a,1,[(-17.34,s*.15,7.136,6.74,.761),(-18.63,s*7.72,7.381,2.743,.29)],SKY,PLATE,far=far)
        for y in (5.644,11.69):
            dy=s*y
            a.pole(91,PLATE,(-.91,dy,5.01),(5.368,dy,4.815),.573,1.254,12 if far else 24)
            a.pole(91,DEEP,(5.38,dy,4.815),(5.63,dy,4.815),1.269,1.128,12)
            a.pole(-91,BLACK,(5.639,dy,4.815),(5.671,dy,4.815),.966,n=15)
            if not far:
                a.pole(-91,OLEO,(5.66,dy,4.815),(6.69,dy,4.815),.416,.094,14)
                for k in range(6):
                    t=pi*(k/3+y*.18)
                    tip=(6.022,dy+1.954*cos(t),4.815+1.954*sin(t))
                    a.strut(91,TIRE,(5.89,dy,4.815),tip,.174,.284,up=(1,0,0))
                    a.strut(-120,GOLD,tip,(6.04,dy+2.15*cos(t),4.815+2.15*sin(t)),.173,.292,up=(1,0,0))
                a.pole(-91,SHADE,(-.89,dy,5.01),(-1.086,dy,5.03),.47,.543)
        if not far:
            for dx in (-3.7,-2.37):landing(a,dx,s*2.04,2.809,.622)
            a.strut(91,DEEP,(-6.74,2.044*s,2.533),(1.81,2.044*s,2.512),1.291,1.354)
            a.block(-91,PLATE,-2.464,s*2.67,2.123,7.479,.14,.785)
            for x in np.arange(-7.16,9.65,1.639):
                a.pole(-91,OLEO,(x,2.157*s,4.38),(x,2.246*s,4.38),.284,n=12)
                a.pole(-111,GLASS,(x,2.216*s,4.38),(x,2.255*s,4.38),.236,n=12)
            for x in (-7.85,7.356):
                a.block(-91,DEEP,x,2.189*s,3.664,1.51,.099,2.113)
                a.block(-89,PLATE,x,2.256*s,3.664,1.352,.058,1.989)
                a.block(-120,GOLD,x+.399,2.297*s,3.62,.328,.026,.097)
            for i in (1,2,3,4):
                a.block(-120,PAPER,-16.645+i*.371,s*.281,10.101,.199,.039,.476)
            a.strut(-120,VERMILION,(-17.844,.178*s,12.077),(-14.296,.178*s,12.077),.19,.482)
            a.pole(-91,BLACK,(-3.116,s*18.94,6.495),(.21,s*18.94,6.495),.153)
            a.globe(-123,LEAF if s>0 else VERMILION,(.174,s*18.94,6.495),.169,9)
        for j in range(3):
            a.block(-111,GLASS,11.18+j*.781,s*(1.78-j*.344),4.868-j*.176,.968,.206,.737,-s*(.236+j*.24))
    if not far:
        landing(a,10.42,0,2.31,.524)
        a.drum(-123,VERMILION,-18.,0.,12.725,.101,.17)
        a.drum(-123,VERMILION,.0,.0,6.674,.086,.16)
        a.pole(-91,DARK,(2.,.0,6.2),(1.74,.0,7.346),.092,.049)
    return a

