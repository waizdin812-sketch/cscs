"""Five sporting halls and retail counters. Firing lines are measured from
the same entry reference as the collision tests. No overlap with public paths.
"""
from joinery import *
import sys

SPORT=[
 (1,(2270.,122.,8.22),'铸街装备行','北铸室内射击馆',srgb('315865'),srgb('dfd7be'),116,91),
 (16,(-620.,-2188.,88.13),'松关山野店','松关四季靶馆',srgb('743e2d'),srgb('aa7d51'),87,84),
 (25,(-2080.,-284.,54.13),'驿路枪店','梨丘田野靶场',srgb('764034'),srgb('b48d65'),86,92),
 (39,(5172.,2452.,7.13),'轨岸器械行','铁港竞技中心',srgb('37414a'),srgb('a26247'),80,91),
 (45,(660.,5872.,9.13),'帆影装备店','白帆运动馆',srgb('136364'),srgb('e4d4a6'),99,88)]
RED=srgb('be4331')

def replica(i):
    # Independently drawn display shells for the cabinets and duty belts.
    # Grip at origin. Forward (+X), full visual silhouettes for each type.
    m=Shape()
    pigment=(BLACK,DARK,GREY,BLACK,DENIM,NUT)[i]
    grip=(DARK,BLACK,NUT,DENIM,BLACK,CEDAR)[i]
    body=(.196,.226,.21,.343,.485,.517)[i]
    c=body*.5-.053
    m.block(91,pigment,c,0,.039,body,.036 if i<3 else .056,.047 if i<3 else .078)
    m.strut(97 if i in (0,1,3,4) else 87,grip,(.008,0,.031),(-.026,0,-.103),.036,.052)
    for side in (-1,1):
        m.strut(-91,tone(grip,1.16),(.005,.02*side,.006),(-.021,.02*side,-.087),.006,.033)
        for z in (-.076,-.027):m.pole(-91,GREY,(z*.18,side*.021,z),(z*.18,side*.024,z),.004,n=6)
        for k in range(5+i):m.block(-91,tone(pigment,.58),-.034+k*.009,side*(.019 if i<3 else .03),.047,.004,.004,.024)
    m.pole(-91,BLACK,(body-.063,0,.046),(body-.046,0,.046),.011 if i<3 else .016,n=11)
    m.block(-91,BLACK,.049,0,-.022,.061,.017,.009)
    m.strut(-91,pigment,(.08,0,-.023),(.092,0,.031),.015,.012)
    if i>2:
        m.strut(91,DARK,(.119,0,.018),(.127,0,-.121),.039,.05)
        m.block(-91,BLACK,.067,0,.089,.152,.028,.028)
        m.block(-91,grip,.169,0,.071,.109,.043,.027)
        if i==3:
            m.strut(-91,DARK,(-.042,.0,.042),(-.214,0,-.027),.018,.022)
            m.strut(-91,DARK,(-.214,0,.047),(-.214,0,-.09),.018,.022)
        else:
            m.strut(87 if i==5 else 91,grip,(-.028,0,.026),(-.295,0,-.039),.057,.079)
            m.block(97,BLACK,-.293,0,-.038,.018,.064,.119)
            m.pole(91,DARK,(body-.067,0,.054),(body+.063,0,.054),.017)
            if i==5:
                m.pole(-91,GREY,(.131,-.058,-.063),(.131,.058,-.063),.078,n=16)
                m.strut(87,CEDAR,(.308,0,-.064),(.275,0,.057),.047,.058)
            else:
                m.block(91,BLACK,.312,0,.013,.193,.064,.081)
                for k in range(8):m.block(-91,DARK,.22+.024*k,0,.016,.009,.068,.088)
    elif i==2:
        m.block(90,BRONZE,-.027,0,.058,.026,.036,.039)
        m.drum(-91,GREY,.002,0,.062,.008,.012,n=7)
    elif i==1:m.block(-91,BLACK,.127,0,.021,.094,.036,.024)
    m.block(-91,BLACK,body-.073,0,.067 if i<3 else .091,.012,.009,.011)
    return m

def target(i=0):
    m=Shape()
    m.block(91,DARK,0,.058,.675,.048,.07,.645)
    m.block(-91,BRONZE,0,.02,.479,.717,.033,.05)
    m.block(-96,PAPER,0,.022,0,.937,.026,.927)
    for j in range(10):
        y=.009-j*.00067
        c=[PAPER,DENIM,DARK,RED,BRONZE][j//2]
        m.pole(-96,c,(0,y,0),(0,y-.0005,0),.42-.042*j,n=42)
    for j in range(2):
        for q in range(1,10):
            r=.042*q
            col=WHITE if q<7 else DARK
            t=np.linspace(j*pi,(j+1)*pi,26)
            pts=np.stack((r*np.sin(t),np.full_like(t,-.003),r*np.cos(t)),axis=1)
            for a,b in zip(pts,pts[1:]):m.strut(-96,col,a,b,.0023,.003)
    return m

def cabinet(plot,bay,x,y,yaw,hang=True):
    def build():
        m=Shape()
        width=1.57;h=2.2 if hang else 1.12
        mat=87 if bay in (1,2,4) else 91
        c=SPORT[bay][4]
        m.block(mat,c,0,0,.289,width,.549,.578)
        for i in (-1,1):
            m.block(-mat,tone(c,1.27),i*.375,-.291,.319,.727,.025,.44)
            m.block(-90,BRASS,i*.298,-.317,.475,.161,.028,.022)
            m.block(91,BRONZE,i*.765,0,h*.5,.047,.542,h)
            m.block(-91,DARK,0,i*.249,h-.029,width,.047,.058)
        m.block(91,DARK,0,.251,h*.53,1.53,.047,.94*h)
        m.block(-110,PAPER,0,-.158,h-.061,1.317,.038,.026)
        m.block(111,tone(GLAZE,.72),0,-.248,(h+.63)/2,1.467,.009,h-.69)
        if hang:
            for j in range(11):
                m.block(-91,GREY,0,.199,.66+.131*j,1.536,.019,.017)
            for j in range(3):
                for k in (0,1):
                    m.extend(replica(3*k+j),(-.49+.716*k,.0,.821+j*.513))
        else:
            m.block(111,MIST,0,0,h-.013,1.509,.533,.014)
            for j in range(3):
                m.extend(replica(j),(-.544+j*.437,.004,.759))
                m.block(-96,PAPER,-.49+j*.437,-.139,.63,.168,.092,.009)
        return m
    plot.model(('cabinet',bay,hang),build,x,y,0,yaw,dry=True)

def truss(m,x0,x1,y,low,top,c=DARK,material=91):
    m.block(material,c,(x0+x1)*.5,y,low,x1-x0,.157,.166)
    m.block(material,c,(x0+x1)*.5,y,top,x1-x0,.16,.11)
    xs=np.linspace(x0,x1,15)
    for i,(u,v) in enumerate(zip(xs,xs[1:])):
        m.strut(-material,c,(u,y,low if i%2 else top),(v,y,top if i%2 else low),.082,.079)

def frontage(s,k,w,H,side,door,tint,mat,accent):
    # A divided commercial frontage. Keep the opening and both jambs
    # clear of crossbars and structural mullions.
    l,r=side-w*.5,side+w*.5
    header=3.043
    s.block(mat,tint,side,-12,(H+header)*.5,w,.276,H-header)
    s.block(91,accent,door,-12,2.785,1.86,.178,.506)
    for x,y in ((l,door-.858),(door+.858,r)):
        if y-x<.2:continue
        span=y-x
        s.block(81,tone(tint,.66),(x+y)*.5,-12,.371,span,.286,.742)
        s.block(111,GLAZE,(x+y)*.5,-12,1.882,span,.044,2.284)
        count=max(1,round(span/1.437))
        for i,u in enumerate(np.linspace(x+.06,y-.06,count+1)):
            s.block(91 if k in (0,3) else 87,accent,u,-12,1.904,.117,.225,2.277)
            if k==4 and i<count:
                for j in range(5):s.block(-88,CEDAR,u+span/count*.5,-12.135,2.176+j*.176,span/count,.21,.071)
        for z in (.734,2.61,3.):s.block(91,accent,(x+y)*.5,-12,z,span,.264,.081)
    for sign in (-1,1):
        s.block(mat,tint,door+sign*.834,-12,1.38,.136,.31,2.76)
        s.block(90,BRONZE,door+sign*.793,-12.154,1.342,.054,.123,2.674)
    s.block(91,DARK,door,-12.183,.016,1.61,.441,.032)

def retail(b,k,c,x):
    # Different queues, shelf types, stockrooms, till positions and
    # viewpoints. A short public aisle always leads to the service mark.
    if k==0:
        for j in range(4):cabinet(b,k,-14.49,-9.471+j*2.286,pi/2)
        for j in range(3):cabinet(b,k,-10.321+j*1.865,-3.814,pi,False)
        for j in range(3):
            make(b,'locker',-2.013-j*1.44,-1.616,0)
        make(b,'club',-2.75,-9.943,-pi/2)
        make(b,'drawing',-4.318,-5.448,-pi/2)
        make(b,'desk',-12.4,-1.712,0)
    elif k==1:
        for j in range(4):cabinet(b,k,-2.198-j*1.797,-1.677,0)
        for j in range(3):cabinet(b,k,-9.187,-9.431+j*1.674,pi/2,False)
        make(b,'bench',-4.18,-4.772,0)
        make(b,'coat',-10.652,-1.56,0)
        make(b,'repair',-13.056,-1.843,0)
        m=Shape()
        for j in range(12):
            u=-14.3+j*.283;v=-5.412-.137*cos(j)
            a=PAINT[j%8]
            m.strut(87,a,(u,v,.046),(u+.15,v+.41,2.277),.179,.066,up=(0,1,0))
            m.strut(-91,DARK,(u+.069,v+.093,.76),(u+.09,v+.143,1.06),.113,.081)
        for y in (-9.,-6.762):
            m.block(87,CEDAR,-13.38,y,.471,2.7,.73,.937)
            for j in range(4):m.globe(-114,PAINT[j],(-14.287+j*.595,y,1.066),.196,10,high=.8,rows=5)
        b.put(m,k=13,dry=True)
    elif k==2:
        for j in range(3):cabinet(b,k,-4.96,-9.42+j*1.641,-pi/2)
        for j in range(2):cabinet(b,k,-10.04+j*1.644,-4.51,pi,False)
        for j in range(3):make(b,'case',-14.222,-8.43+j*2.25,pi/2)
        make(b,'repair',-8.,-1.82,0)
        make(b,'stool',-8.111,-2.641)
        make(b,'box',-5.28,-2.017,.126)
        make(b,'crate',-3.003,-1.826)
    elif k==3:
        for j in range(4):cabinet(b,k,-11.644+j*1.791,-1.478,0)
        for side in (-1,1):
            for j in range(2):cabinet(b,k,x+side*3.49,-7.433+1.713*j,-side*pi/2,False)
        for j in range(3):make(b,'archive',-1.72,-4.992-j*2.102,-pi/2)
        make(b,'desk',-13.852,-5.687,pi/2)
        make(b,'planter',-13.43,-9.854)
    else:
        for j in range(3):cabinet(b,k,-13.883,-6.77+j*1.97,pi/2)
        for j in range(3):cabinet(b,k,-11.14+j*1.69,-3.583,pi,False)
        for j in range(2):
            make(b,'settee',-2.413,-6.51-j*2.485,-pi/2)
            make(b,'palm',-2.475,-5.126-j*5.139)
        make(b,'desk',-6.2,-1.511)
        make(b,'planter',-5.671,-10.231)
    for y in (-8.887,-3.521):
        for u in (-12,-7,-2.26):light(b,u,y,3.79,'tube' if k in (0,3) else 'lamp')


def hall(plans,idx,data):
    ward,point,shop,arena,accent,tint,wall,cap=data
    k=idx-1
    height=(5.14,4.82,4.53,7.88,4.77)[k]
    store=(-8.42,-5.04,-9.22,-8.6,-9.541)[k]
    lane=(7.41,8.82,6.91,7.75,8.02)[k]
    indoor=k!=2
    p=Plot(plans,ward,point)
    p.parcel(0,0,35.82,31.,4)
    p.parcel(0,0,30.16,24.35)
    for j,x in enumerate((store,lane)):
        p.site(9000+idx+10*j,'range' if j else 'outfitter',arena if j else shop,x,-13.921,0,90,
            extra='射击中心 射击馆 打靶 场馆 靶场 租枪 试用 挑战' if j else '武器店 枪店 补给 弹药 购买 兑换 枪械',
            opens=6 if k==1 else 8 if k in (2,4) else 0,closes=21 if k in (1,4) else 19 if k==2 else 24)
        p.parcel(x,-13.972,1.21,.62,2)
        p.door(('sport',k,j),x-.746,-12,0.,-pi*.5,lambda:entrance(wall,accent,BRASS,screen=k in (2,4),style=j))
        p.checkpath('sport%d.entry%d'%(idx,j),[(x,-14.89,0.),(x,-9.11,0.),(x,-6.266 if not j else -4.561,0.)])
        p.shot(f'h{idx}_{j}_in',x,-11.34,0.,90,-8)
        p.shot(f'h{idx}_{j}_detail',x,-6.256 if not j else -4.642,0.,(141,90)[j],(-11,-1)[j])
    p.shot(f'h{idx}_approach',-13.92,-24.614,-.083,54,8)
    p.shot(f'h{idx}_evening',12.186,-21.141,-.102,130,7,hour=20)
    p.shot(f'h{idx}_view',11.63,-8.022,0,129,-9)
    s=Shape();d=Shape();f=Shape()
    d.block(wall,tint,0,-1.987 if k==2 else 0,height/2,30.,20 if k==2 else 24.,height)
    d.block(cap,accent,0,-2. if k==2 else 0,height+.186,30.65,20.92 if k==2 else 24.88,.366)
    s.block(82,CREAM,0,0,-.229,35.9,31.66,.412)
    f.block(83 if k in (0,4) else 86,CREAM if k==0 else ASH,-7.5,-6.43,-.077,15,11.17,.154)
    f.block(115 if k!=2 else 86,DARK if indoor else CEDAR,7.5,.0,-.073,15,24,.146)
    f.block(81,GREY,-7.5,5.41,-.103,15,13.19,.206)
    for x in (-15.,0.,15.):s.block(wall,tint,x,0.,height*.5,.284,24.,height)
    s.block(wall,tint,0,12,height*.5,30.11,.312,height)
    s.block(wall,tone(tint,.79),-7.5,-.936,1.925,14.96,.195,3.85)
    # Back-of-house external entrance. Steel slats, lock edge, sealed vents.
    for x in (-13.,-6.,7.):
        s.block(91,DARK,x,12.217,1.62,2.697,.135,3.24)
        for j in range(14):s.block(-92,GREY,x,12.29,.143+.221*j,2.62,.069,.173)
        s.block(-91,accent,x+1.341,12.34,1.63,.228,.242,.311)
    frontage(s,k,15.,height,-7.5,store,tint,wall,accent)
    frontage(s,k,15.,height,7.5,lane,tint,wall,accent)
    for wallx in (-14.772,-.251,.251,14.772):
        for j in range(6):s.block(91 if indoor else 87,accent,wallx,-10+4*j,height*.5,.252,.213,height)
    s.block(cap,accent,0,-7.403 if not indoor else 0,height+.11,30.846,10.201 if not indoor else 24.862,.224)
    f.block(116,MIST,-7.5,-6.297,3.862,15,11.436,.144)
    if k==0:
        # Low civic, pale fluted brick around a gallery with square glass bays.
        for x in (-14.98,-11.83,-3.817,0,3.374,11.578,14.98):
            for r in (-1,0,1):s.block(81,CREAM,x+.144*r,-12.254,2.376,.122,.217,4.774)
            s.block(91,accent,x,-12.269,4.803,.612,.461,.391)
        s.block(91,accent,0,-13.389,3.234,30.62,3.12,.166)
        for x in (-13.,-6.1,1.826,12.18):s.block(91,accent,x,-14.65,1.628,.107,.14,3.255)
        for x in (-13.74,12.1):
            for j in range(2):s.block(91,GREY,x,-.544+j*3.49,height+.683,2.136,2.,.941)
    if k in (1,2):
        # Deep snow gables vs one continuous barn pitch with an open firing field.
        for x in [-7.5,7.5]:
            slope=4.213 if k==1 else 2.555
            ycenter=0 if k==1 or x<0 else -7.115
            span=26.1 if k==1 or x<0 else 11.842
            if k==2 and x<0:s.block(92,accent,x,4.716,height+.168,15.42,15.75,.204)
            for side in (-1,1):
                s.strut(92 if k==1 else 88,accent,(x,ycenter,height+slope),(x+side*7.92,ycenter,height+.094),span,.157)
                d.strut(92,accent,(x,ycenter,height+slope),(x+side*7.91,ycenter,height+.125),span,.221)
                for end,normal in [(-12,-1),(12. if ycenter==0 else -1.811,1)]:
                    s.face(wall,tint,[(x,end,height+slope),(x+side*7.5,end,height),(x,end,height)],normal=(0,normal,0))
                s.strut(87,NUT,(x,-12.357,height+slope-.076),(x+side*7.751,-12.357,height+.036),.208,.234)
                for j in range(8):
                    sx=x+side*(j+.3)*.95
                    z=height+slope*(1.-abs(x-sx)/7.9)
                    s.block(-87,CEDAR,sx,-12.076,(z+height)/2,.105,.167,z-height)
            for y in (-12.821,12.868 if not ycenter else -1.36):
                s.block(87,ASH,x,y,height+.122,15.5,.23,.273)
        if k==1:
            for x in (-14.841,-8.493,-1.669,1.678,6.034,13.887):
                s.block(84,GREY,x,-13.91,.534,.641,.703,1.09)
                s.block(87,NUT,x,-13.91,2.241,.318,.359,2.492)
                s.strut(87,CEDAR,(x,-13.91,2.191),(x,-12.583,3.314),.184,.21)
        else:
            for x in (-.667,14.643):
                for y in (1.67,5.645,10.53):
                    for j in range(3):
                        s.block(86,ASH,x,y+.478*j,.087*j+.046,.62,.479,.181*j+.089)
            for x in (-14.,-5.,1.238,12.923):
                s.block(87,NUT,x,-14.436,1.6,.276,.251,3.201)
        s.block(cap,accent,0,-13.5,3.299,30.82,3.34,.181)
    if k==3:
        # Riveted shed, public spectator mezzanine with enclosed rail.
        for j in range(11):
            u=-14.5+j*2.91
            s.block(91,accent,u,-12.201,6.090,.192,.321,3.431)
            s.block(111,GLAZE,u+1.347,-12.184,6.214,2.492,.259,1.961)
            for z in (5.226,6.153,7.228):s.block(91,accent,u+1.347,-12.343,z,2.579,.165,.12)
        for y in np.linspace(-10,10,6):truss(s,.1,14.9,y,6.211,7.524)
        f.block(91,DARK,9.2,-8.371,3.214,10.27,6.611,.372)
        f.baluster(91,GREY,(4.187,-11.688,3.417),(4.187,-5.146,3.417))
        f.baluster(91,GREY,(6.86,-5.11,3.417),(14.33,-5.11,3.417))
        f.baluster(91,GREY,(14.33,-5.11,3.417),(14.33,-11.78,3.417))
        for j in range(20):
            f.block(-91,accent,1.268,-10.711+.32*j,.17*(j+1)-.081,1.871,.346,.168)
        f.face(91,GREY,[(.33,-10.89,.0),(2.205,-10.89,.0),(2.205,-4.492,3.4),(.33,-4.492,3.4)])
        f.baluster(91,accent,(2.196,-10.89,.0),(2.196,-4.493,3.4))
        f.block(91,DARK,3.632,-3.71,3.251,6.589,1.698,.298)
        f.baluster(91,accent,(.362,-2.938,3.4),(6.831,-2.938,3.4))
        f.baluster(91,accent,(6.887,-2.938,3.4),(6.887,-5.126,3.4))
        f.block(91,DARK,5.532,-4.824,3.251,2.622,.646,.298)
        f.baluster(91,accent,(2.3,-4.492,3.4),(4.126,-4.492,3.4))
        for x in (6.61,9.86,12.72):make(p,'bench',x,-7.363,0.,3.4)
        p.checkpath('sport4.balcony',[(1.268,-11.321,.0),(1.268,-10.89,0.),(1.268,-4.47,3.4),(1.268,-3.745,3.4),(5.521,-3.745,3.4),(5.521,-6.166,3.4),(11.2,-6.166,3.4)])
        p.shot('h4_gallery',9.41,-5.887,3.4,107,-16)
    if k==4:
        for x in (-12.7,-6.66,1.4,5.56,11.761):
            s.drum(87,ASH,x,-14.57,.014,.146,3.512,n=12)
            for z in (.392,2.781):s.drum(-96,PAPER,x,-14.57,z,.155,.16,n=12)
            s.strut(87,CEDAR,(x,-14.551,2.62),(x,-13.355,3.431),.102,.149)
        for j in range(32):s.block(96,WHITE if j%2 else accent,(j-15.5)*.967,-13.58,3.394,.968,3.812,.13)
        for x in np.linspace(-14.,14.,39):
            s.block(-88,CEDAR,x,-.01,5.242,.233,24.781,.636)
    for j,title in enumerate((shop,arena)):
        x=-7.5+j*15
        p.sign(448+2*idx+j,title,'装备服务' if not j else '运动中心',x,-12.619,4.059,6.473,.794,0.,
           bg=('233744','61251b','60362d','313437','15515d')[k],motif=idx)
        light(p,x,-12.95,3.16,'tube')
        for i in (-1,1):s.block(-120,MIST,(store if j==0 else lane)+i*1.182,-14.377,-.009,.079,2.648,.011)
    # Three lanes. The middle target runs on an overhead transverse rail.
    for j,x in enumerate([lane-3.826,lane,lane+3.823]):
        f.block(120,RED if j==1 else CREAM,x,-3.017,.016,2.267,.084,.019)
        for sign in (-1,1):
            f.block(91,accent,x+1.114*sign,-3.271,1.188,.137,1.544,2.369)
            f.block(115,FABRIC[k],x+1.016*sign,-3.244,1.415,.06,1.205,1.726)
            f.block(90,GREY,x+.999*sign,-3.08,1.339,.042,.93,.032)
        f.block(112,CEDAR,x,-2.993,.934,2.211,.755,.106)
        f.block(91,BLACK,x,-3.221,2.386,2.339,1.029,.193)
        f.block(-110,MIST,x,-3.996,2.309,1.81,.123,.07)
        f.block(91,BLACK,x,8.87,2.531,3.692,.142,.087)
        f.block(91,GREY,x,2.971,2.77,.095,11.73,.106)
        if j!=1:p.put(target(),x,8.84,1.519,k=13,hard=False,dry=True)
        for y in (1.12,4.267,7.611):
            f.block(-120,GREY,x,y,.009,1.886,.102,.013)
        for z in (3.0,3.124):f.block(91,DARK,x,11.622,z,3.672,.172,.112)
    for j in range(19):
        f.block(115,tone(DARK,1.+.24*(j%3)),.508+.774*j,11.558,1.448,.756,.601,2.91)
        f.block(-91,DARK,.508+.774*j,11.232,1.434,.042,.071,2.88)
    for y in (-9.361,1.04,6.894):
        if k==2 and y>0:continue
        top=3.026 if k==3 and y<0 else (5.22 if k==3 else height-.287)
        f.block(91,DARK,7.54,y,top+.078,14.633,.14,.147)
        for x in (3.87,8.227,12.23):light(p,x,y,top,'tube')
    p.sign(461+idx,'二号练习道','租借  计分',lane,-3.821,2.59,2.618,.348,0,fg='fff2c1',bg='724534',indoor=True)
    p.sign(467+idx,shop,'柜台  补给',store,-1.101,2.736,3.146,.418,0,bg='354252',indoor=True)
    for n in range(3):make(p,'locker',14.316,-10.552+1.76*n,-pi*.5)
    make(p,'desk',11.98,-5.489,-pi*.5)
    # The instructor never crosses the impact end of a shooting lane.
    # Keep the work station clear of a stool while the employee is on duty.
    p.site(730010+idx,'shifts','值班教练',13.177,-5.522,0.,180.,extra=str(9010+idx))
    p.test('coach'+str(idx),13.177,-5.522)
    p.site(730020+idx,'shifts','场务',3.191,-9.817,0.,4.,extra=str(9010+idx))
    p.test('attendant'+str(idx),3.191,-9.817)
    if k!=3:
        make(p,'settee',1.056,-9.,pi*.5)
        make(p,'club',1.228,-6.575,pi*.5)
        make(p,'planter',1.047,-10.79)
    retail(p,k,accent,store)
    # Cabinets, maintenance benches and service counters occupy different
    # sides of the five rooms. The shopkeeper faces the actual queue.
    cx,cy,facing=((-10.75,-2.346,-66.),(-6.812,-3.162,-60.),(-11.814,-5.638,-23.),
                   (-7.434,-3.953,-113.),(-7.913,-2.231,-94.))[k]
    p.site(730000+idx,'shifts','器材店员',cx,cy,0.,facing,extra=str(9000+idx))
    p.test('outfit'+str(idx),cx,cy)
    p.put(f,k=13,dry=True)
    p.pair(s,d)

def main(plans):
    for i,data in enumerate(SPORT,1):hall(plans,i,data)
    for i in range(6):plans.b.put(replica(i),kind=20,flag=601+i,solid=False,exposure=0)
    plans.b.put(target(),kind=20,flag=610,solid=False,exposure=0)
    m=Shape()
    m.pole(-96,DARK,(0,-.017,0),(0,-.025,0),.021,n=12)
    m.pole(-96,BLACK,(0,-.024,0),(0,-.029,0),.012,n=9)
    plans.b.put(m,kind=20,flag=611,solid=False,exposure=0)
    plans.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Venues'))

