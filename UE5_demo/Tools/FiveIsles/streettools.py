"""Fittings of the branch studios. Front faces local -Y.
Tool motion is not simulated. Underbody, bench and the large housings
support collision. Thin tools and the contents of cases are decorative.
"""
from rooms import *
from nightwatch import ring
from hearth import pitcher,china,jar

PROGRAMS={
    31:('bench','optic','press','stitch','camera'),
    32:('jewels','optic','reader','keys','camera','bench','stitch'),
    33:('press','reader','camera','map','keys','clay','stitch'),
    34:('stitch','clay','reader','orchid','jewels'),
    35:('sound','camera','keys','press','stitch','bench','optic'),
    36:('chart','sail','map','motor','sound','optic','bench'),
    37:('clay','orchid','press','stitch','reader'),
    38:('motor','sail','chart','mill','map','stitch','bench'),
    39:('mill','motor','dispatch','map','keys'),
    40:('motor','mill','clay','bench','press'),
    62:('sail','chart','motor','dispatch','stitch')
}
NAMES={'bench':'钟表工坊','optic':'眼镜工作室','press':'手工装订','stitch':'裁缝铺','camera':'放映设备室',
       'jewels':'首饰设计','reader':'藏书阅览室','keys':'琴房','sound':'录音室','map':'制图工作室',
       'clay':'陶艺坊','orchid':'育苗室','chart':'船模展厅','sail':'帆具工坊','motor':'船机修配',
       'mill':'金工作坊','dispatch':'理货间'}
ECRU=srgb('e4cc98')
CARD=srgb('a06838')
ZEPHYR=srgb('8ca6a8')
MULBERRY=srgb('78333e')
NAVY=srgb('2b4258')
JADE=srgb('30644e')
BONE=srgb('dec9ac')
NICKEL=srgb('727776')
SAFFRON=srgb('d29332')
INK=srgb('282b2c')
FIRE=srgb('ca5737')
AIR=srgb('778e90')
# Oriented circles in the xz/yz planes.
FRONT=((1.,.0,.0),(.0,.0,1.),(.0,-1.,.0))
SIDE=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))

def bench(a,body,metal,heavy):
    # Clear under the centre for a seat. A drawer stack and a foot bar on
    # either side have different widths on the mill and instrument tables.
    m=91 if heavy else 112
    for s in (-1.,1.):
        x=.787*s
        for dy in (-1.,1.):
            a.block(m,body,x,.316*dy,.398,.076,.076,.77)
            a.block(-91,INK,x,.316*dy,.038,.108,.108,.067)
        a.block(m,body,x,.0,.138,.051,.612,.064)
    a.block(m,body,.0,.248,.173,1.522,.062,.071)
    a.block(m,body,.0,.0,.819,1.834,.824,.113)
    a.block(91 if heavy else 87,metal,.0,.0,.897,1.852,.83,.043)
    for side in ((-1.,1.) if heavy else (-1.,)):
        x=.524*side
        a.block(m,body,x,.0,.453,.44,.649,.594)
        for i in range(3):
            z=.261+.193*i
            a.block(-m,tone(body,1.31),x,-.329,z,.419,.038,.165)
            a.block(-91,NICKEL,x,-.371,z,.147,.038,.021)
    if not heavy:
        a.block(-112,body,.249,-.03,.692,.978,.582,.153)
        a.block(-90,BRASS,.263,-.346,.729,.263,.032,.029)

def diamonds(a,role,c):
    # An illuminated inspection loupe and individual padded trays.
    if role!='optic':
        a.drum(91,BRONZE,.66,.213,.921,.127,.045,12)
        a.pole(91,BRASS,(.66,.213,.944),(.66,.213,1.374),.023)
        a.pole(91,BRASS,(.66,.213,1.374),(.273,.0,1.249),.023)
        ring(a,-91,NICKEL,(.198,-.024,1.247),.127,.029,17)
        a.drum(-111,GLAZE,.198,-.024,1.241,.113,.013,18)
        a.block(-97,c,.153,-.017,.928,.633,.576,.016)
        for i in range(3):
            x=.067+.117*i
            a.pole(-91,NICKEL,(x,.097,.956),(x,.211,.956),.014,n=6)
            a.pole(-91,CARD,(x,.207,.956),(x,.278,.956),.027,n=7)
    if role=='bench':
        a.block(-97,MULBERRY,-.499,.0,.958,.609,.58,.076)
        for j in range(4):
            x=-.689+j*.151
            a.block(-87,INK,x,.0,1.006,.077,.428,.026)
            a.drum(-90,BRASS,x,.0,1.015,.067,.033,13)
            a.drum(-89,BONE,x,.0,1.044,.055,.006,12)
            for i in range(2):a.block(-91,INK,x,.0,1.052,.055,.008,.004,i*1.093+j*.441)
            a.block(-90,BRASS,x,.191,1.027,.097,.03,.015)
    if role=='optic':
        for j in range(3):
            ww=(j-1)*.547
            a.block(-97,c,ww,.0,.936,.528,.685,.037)
            for i in range(3):
                v=.228*(i-1)
                for s in (-1.,1.):
                    x=ww+s*.099
                    tint=(INK,BRONZE,BRASS)[(i+j)%3]
                    ring(a,-91,tint,(x,v,1.003),.081,.012,14)
                    a.drum(-111,GLAZE,x,v,.999,.073,.006,12)
                    a.pole(-91,tint,(x+.087*s,v,1.005),(x+.088*s,v+.089,1.069),.008,n=6)
                a.block(-91,BRONZE,ww,v,1.009,.053,.014,.013)
    if role=='jewels':
        for j in range(2):
            x=-.68+j*.342
            a.lathe(97,MULBERRY,(x,.05,.923),[(.142,.0),(.154,.058),(.123,.194),(.058,.317),(.0,.317)],12)
            for i in range(3):
                ring(a,-90,BRASS if j else MIST,(x,.05,1.005+.051*i),.149-i*.012,.013,17)
            a.drum(-90,BRASS,x,-.231,.926,.052,.042,9)
            a.drum(-89,c,x,-.231,.968,.037,.041,8,top=.022)

def bindery(a,role,c):
    a.block(91,NICKEL,.0,.043,1.014,1.082,.62,.171)
    for s in (-1.,1.):
        x=.46*s
        a.drum(91,INK,x,.034,1.028,.044,.777,10)
        a.drum(-90,BRASS,x,.034,1.657,.084,.073,9)
        a.block(91,c,x,.033,1.764,.169,.23,.125)
    a.block(91,c,.0,.031,1.757,1.031,.167,.141)
    a.drum(91,NICKEL,.0,.043,1.316,.047,.642,12)
    for i in range(9):a.drum(-91,INK,.0,.043,1.394+i*.031,.058,.016,10)
    ring(a,91,INK,(.0,.043,1.909),.269,.033,18)
    for i in range(3):
        t=i*pi*.667
        a.pole(-91,INK,(.0,.043,1.909),(.261*cos(t),.043+.261*sin(t),1.909),.017,n=6)
    a.block(87,ASH,.0,.034,1.297,.72,.511,.098)
    for i in range(5):
        a.block(-96,PAPER if i!=4 else c,.0,.0,1.112+.029*i,.587,.487,.027)
    for i in range(4):book(a,.721,.0,.972+i*.081,.264,.078,PAINT[i],False)
    for j in range(3):a.drum(-87,CARD,-.741,.15*(j-1),.924,.069,.307+.123*(j%2),10)

def tailoring(a,role,c):
    a.block(91,NICKEL,-.104,.0,.946,.922,.448,.056)
    a.block(91,c,.181,.0,1.159,.179,.261,.464)
    a.block(91,c,-.104,.0,1.371,.769,.264,.231)
    a.block(91,c,-.413,.0,1.246,.161,.262,.228)
    a.drum(-91,INK,-.429,.0,.972,.013,.229,8)
    ring(a,91,INK,(.311,.0,1.309),.16,.029,18,axis=SIDE)
    a.pole(-91,NICKEL,(.17,.0,1.311),(.327,.0,1.311),.039)
    for i in range(3):
        x=-.302+i*.173
        a.drum(-91,NICKEL,x,.073,1.473,.012,.174,7)
        a.drum(-96,(BONE,c,SAFFRON)[i],x,.073,1.487,.053,.119,9)
    colour=BONE if role=='sail' else c
    a.block(-96,colour,-.462,-.147,.989,.389,.406,.019)
    a.block(-96,colour,-.462,-.397,.945,.389,.113,.034)
    a.block(-96,colour,-.462,-.426,.852,.389,.015,.177)
    for i in range(4):
        z=.958+.073*i
        loft(a,-96,(c,ECRU,AIR,MULBERRY)[i],.631,.0,z,.37,.526,.066,.013,3)
    if role=='sail':
        for i in range(5):ring(a,-87,CARD,(-.723,.141,.943+.045*i),.14,.044,14)
    else:
        for i in range(3):
            a.drum(-87,ASH,-.728,.151*(i-1),.92,.067,.233,11)
            a.drum(-96,(JADE,MULBERRY,ECRU)[i],-.728,.151*(i-1),.956,.079,.157,11)


def cine(a,role,c):
    # Twin spools linked to a gate, with the lens cone set clear of the
    # take-up drum. The bench can also hold sound decks and a patch bay.
    if role=='camera':
        a.block(91,INK,.0,.0,1.011,.956,.521,.187)
        a.block(91,c,.0,.0,1.308,.707,.463,.453)
        a.pole(91,NICKEL,(.307,.0,1.312),(.673,.0,1.312),.104,.137,14)
        a.pole(-91,INK,(.651,.0,1.312),(.717,.0,1.312),.158,n=12)
        a.pole(-111,GLAZE,(.711,.0,1.312),(.722,.0,1.312),.13,n=16)
        for i in (-1.,1.):
            x=.348*i
            a.strut(91,INK,(.0,-.119,1.479),(x,-.119,1.818),.084,.056)
            a.pole(91,NICKEL,(x,-.284,1.818),(x,-.125,1.818),.258,n=18)
            a.pole(-91,c,(x,-.291,1.818),(x,-.327,1.818),.062,n=8)
            for j in range(6):
                t=j*1.047+.216
                u=x+.164*cos(t);z=1.818+.164*sin(t)
                a.pole(-91,INK,(u,-.286,z),(u,-.293,z),.064,n=8)
            ring(a,-91,c,(x,-.292,1.818),.251,.023,20,axis=FRONT)
        for j in range(3):a.drum(91,INK if j%2 else CARD,-.672,.014,.929+.071*j,.213,.069,16)
    else:
        for side in (-1.,1.):
            x=side*.678
            a.block(91,INK,x,.0,1.175,.364,.381,.507)
            a.pole(-91,GREY,(x,-.17,1.106),(x,-.205,1.106),.133,n=13)
            a.pole(-91,INK,(x,-.198,1.106),(x,-.233,1.106),.094,.062,13)
            a.pole(-91,NICKEL,(x,-.193,1.321),(x,-.211,1.321),.042,n=10)
        a.block(91,c,.0,.0,.987,.962,.644,.134)
        if role=='keys':
            for i in range(21):
                x=.043*(i-10)
                a.block(-89,BONE,x,-.086,1.061,.04,.304,.038)
                if i%7 not in (2,6):a.block(-91,INK,x+.021,-.015,1.099,.023,.133,.041)
            for i in range(5):
                a.drum(-91,NICKEL,-.336+i*.064,.156,1.047,.022,.048,8)
            a.block(-118,TEAL,.054,.202,1.055,.196,.078,.011)
            a.block(91,INK,.0,.263,1.218,.619,.037,.331)
            for s in (-1.,1.):
                a.block(-96,PAPER,.143*s,.237,1.209,.272,.016,.288)
                for j in range(8):a.block(-96,INK,.143*s,.219,1.312-.023*j,.205,.008,.006)
        else:
            a.drum(-91,INK,-.138,.0,1.051,.273,.031,24)
            for i in range(4):ring(a,-91,DARK,(-.138,.0,1.084),.081+.043*i,.013,19)
            a.drum(-96,FIRE,-.138,.0,1.08,.073,.014,13)
            a.drum(-91,NICKEL,.18,.182,1.052,.049,.129,9)
            a.pole(-91,NICKEL,(.18,.182,1.163),(.051,-.121,1.119),.013)
            for i in range(3):
                x=.261+i*.074
                a.block(-91,INK,x,.0,1.066,.013,.412,.016)
                a.block(-91,SAFFRON,x,-.126+.098*i,1.091,.057,.07,.042)

def machinery(a,role,c):
    if role=='mill':
        a.block(91,INK,.0,.0,1.009,1.574,.63,.172)
        a.block(91,c,-.436,.166,1.592,.371,.339,1.114)
        a.block(91,c,-.096,.037,2.011,1.047,.571,.322)
        a.drum(91,NICKEL,.157,-.052,1.646,.133,.239,12)
        a.drum(91,INK,.157,-.052,1.51,.051,.153,10,top=.082)
        a.drum(91,NICKEL,.157,-.052,1.343,.018,.171,7)
        a.block(91,GREY,.134,-.049,1.189,.749,.424,.192)
        for i in range(5):a.block(-91,INK,.134+(i-2)*.129,-.048,1.283,.034,.41,.017)
        ring(a,91,NICKEL,(-.474,-.264,1.507),.174,.024,17,axis=FRONT)
        a.pole(91,INK,(-.474,-.037,1.507),(-.474,-.272,1.507),.047,n=9)
        a.pole(91,NICKEL,(-.649,-.264,1.507),(-.301,-.264,1.507),.019,n=8)
        for i in range(3):a.drum(-91,(JADE,FIRE,SAFFRON)[i],.577,-.16+.176*i,1.097,.048,.034,9)
    else:
        a.block(91,INK,.0,.017,1.082,1.216,.413,.311)
        for i in range(4):
            x=.266*(i-1.5)
            a.drum(91,c,x,.024,1.136,.128,.328,12)
            for j in range(4):a.drum(-91,NICKEL,x,.024,1.203+.053*j,.134,.016,12)
            a.drum(91,c,x,.024,1.434,.136,.064,11)
            a.drum(-91,MIST,x,.009,1.482,.058,.092,8)
            a.pole(91,INK,(x,-.094,1.327),(x,-.216,1.278),.046,n=7)
            a.pole(91,INK,(x,-.215,1.278),(.417,-.247,1.136),.045,n=7)
        a.pole(91,NICKEL,(-.769,.012,1.164),(.78,.012,1.164),.092,n=12)
        for side in (-1.,1.):
            x=side*.638
            ring(a,91,c,(x,.012,1.164),.211,.068,14,axis=SIDE)
            for i in range(3):
                u=2.094*i
                a.pole(91,NICKEL,(x,.012,1.164),(x,.012+.202*cos(u),1.164+.202*sin(u)),.023,n=7)
            a.block(91,INK,x,.012,.942,.204,.29,.055)

def specimens(a,role,c):
    if role=='clay':
        for i in range(3):
            x=-.661+i*.336
            pitcher(a,x,.112,.92,(c,JADE,FIRE)[i])
        china(a,-.29,-.197,.923,3,3,True)
        a.drum(91,INK,.49,.0,.924,.254,.129,12)
        a.drum(91,NICKEL,.49,.0,1.05,.282,.029,16)
        a.lathe(89,CARD,(.49,.0,1.08),[(.106,.0),(.184,.171),(.171,.304),(.106,.461),
                   (.071,.532),(.127,.594),(.105,.611),(.048,.538),(.088,.444),(.148,.284),(.092,.03)],16)
    else:
        for s in (-1.,1.):a.drum(91,NICKEL,s*.851,.223,.92,.034,1.127,8)
        a.block(91,INK,.0,.039,2.003,1.807,.464,.111)
        for j in range(2):a.block(-123,LAMP,.0,-.081+.211*j,1.94,1.563,.113,.018)
        for j in range(4):
            x=(j-1.5)*.407
            a.drum(89,CARD,x,.0,.923,.112,.221,9,top=.168)
            a.drum(-81,PLUM,x,.0,1.116,.159,.037,10)
            for i in range(5):
                t=i*2.42+j
                stem=(x+.139*cos(t),.141*sin(t),1.311+.103*sin(t*3.54))
                a.strut(-97,JADE,(x,.0,1.142),stem,.098,.013)
            end=(x+.052*cos(j),.0,1.638+.163*cos(j))
            a.pole(-87,LEAF,(x,.0,1.115),end,.009,n=5)
            for m in range(4):
                a.globe(-97,c if j%2 else SAFFRON,(end[0]+.055*sin(m*1.57),.043*cos(m*1.57),end[2]+.034*cos(m*1.57)),
                        .047,6,.771,3)

def papers(a,role,c):
    if role=='reader':
        for i in range(3):
            book(a,.641,.073,.925+i*.042,.307-.018*i,.042,(JADE,NAVY,c)[i],False)
        a.block(-115,c,-.156,-.042,.93,.708,.417,.021)
        for s in (-1.,1.):
            x=-.156+s*.17
            a.block(-96,BONE,x,-.042,.956,.328,.396,.038)
            a.strut(-96,WHITE,(-.156+.007*s,-.042,.982),(-.156+.329*s,-.042,1.004),.396,.011)
            for j in range(12):
                a.strut(-96,NICKEL,(-.156+.044*s,.089-.024*j,.992),(-.156+.279*s,.089-.024*j,1.009),.004,.003)
        a.block(-97,FIRE,.001,-.244,.948,.024,.144,.007)
        a.drum(90,BRONZE,-.714,.168,.92,.103,.054,12,.071)
        a.drum(-90,BRASS,-.714,.168,.961,.017,.421,8)
        a.pole(-90,BRASS,(-.714,.168,1.359),(-.631,-.066,1.432),.013,n=8)
        a.block(-89,c,-.631,-.066,1.404,.293,.176,.112)
        a.block(-114,LAMP,-.631,-.066,1.347,.266,.156,.017)
    elif role=='map':
        # A chart clamped along the upper edge, with registration grid,
        # traced contour lines, two dividers and a parallel ruler.
        a.block(-115,NAVY,.123,.0,.927,1.44,.694,.017)
        a.block(-96,ECRU,.123,.0,.939,1.419,.679,.009)
        for j in range(9):
            a.block(-96,CARD,.123+.158*(j-4),.0,.944,.003,.627,.002)
        for j in range(5):
            a.block(-96,CARD,.123,.141*(j-2),.944,1.351,.003,.002)
        for i in range(3):
            path=[(-.413+.097*j,.117*sin(j*.779)+.036*cos(j*2.13)+.054*(i-1),.948) for j in range(12)]
            for a1,a2 in zip(path,path[1:]):a.strut(-96,JADE,a1,a2,.009,.003)
        a.block(-90,BRASS,.123,.331,.952,1.296,.031,.017)
        for y in (-.221,-.145):a.block(-87,CARD,.367,y,.969,.611,.046,.016,-.174)
        for x in (.198,.542):
            a.strut(-91,NICKEL,(x,-.214-(x-.367)*.174,.984),(x+.027,-.139-(x-.367)*.174,.984),.021,.013)
        for x in (-.244,-.087):
            a.pole(-91,NICKEL,(x,-.223,.961),(-.221,.077,.964),.004,.013,6)
        for i in range(3):
            x=-.672-(i%2)*.114
            a.pole(-96,PAPER,(x,-.372,.984+.09*(i//2)),(x,.359,.984+.09*(i//2)),.057,n=11)
            a.pole(-97,c,(x,-.092,.984+.09*(i//2)),(x,-.041,.984+.09*(i//2)),.061,n=11)
    elif role=='dispatch':
        a.block(91,c,.396,.052,1.021,.674,.613,.199)
        a.block(-91,NICKEL,.396,.052,1.147,.723,.616,.046)
        a.drum(91,c,.341,.278,1.159,.042,.47,8)
        a.block(91,c,.341,.29,1.689,.411,.181,.248)
        a.block(-91,BONE,.341,.197,1.689,.388,.011,.214)
        ring(a,-91,INK,(.341,.183,1.674),.092,.009,18,.15*pi,FRONT,.711*pi)
        a.pole(-91,FIRE,(.341,.171,1.636),(.381,.171,1.741),.009,.005,6)
        for j,(x,y,z,w,d,h) in enumerate(((.354,.041,1.17,.381,.323,.239),
                (-.25,-.083,.921,.406,.503,.353),(-.693,.119,.921,.316,.389,.526),
                (-.294,-.013,1.274,.299,.249,.159))):
            a.block(96,tone(CARD,.68+.174*j),x,y,z+h*.5,w,d,h)
            a.block(-97,JADE if j%2 else ECRU,x-.033,y,z+h*.5,.052,d+.008,h+.006)
            a.block(-96,WHITE,x+.078,y-d*.5-.004,z+h*.545,.098,.006,.068)
    else:
        # A table-top cutter under full sail. Three changes in section
        # along the keel, a pair of chocks, curved canvases and stays.
        a.block(87,NUT,.0,.0,.954,1.435,.411,.068)
        for x in (-.384,.39):a.block(90,BRASS,x,.0,1.054,.056,.208,.151)
        lines=[(-.701,.104,.122,.276),(-.386,.203,.021,.233),(.065,.234,.0,.224),
               (.418,.187,.051,.236),(.756,.01,.207,.334)]
        for side in (-1.,1.):
            def station(x,r,h,b):
                return [(x,.011*side,1.102+h),(x,.754*r*side,1.111+.482*(b+h)),
                        (x,r*side,1.102+b),(x,.0,1.102+b)]
            parts=[station(*l) for l in lines]
            for p,q in zip(parts,parts[1:]):
                for i in range(3):
                    surf=[p[i],q[i],q[i+1],p[i+1]]
                    a.face(-87,(FIRE,c,ASH)[i],surf if side<0 else surf[::-1])
                a.pole(-90,BRASS,p[2],q[2],.009,n=6)
        a.face(-87,NUT,[*parts[0][:3],(lines[0][0],-.104,1.378)])
        a.block(-87,CREAM,-.243,.0,1.393,.37,.217,.119)
        a.block(-87,NUT,-.243,.0,1.458,.401,.243,.017)
        for x in (-.334,-.25,-.166):a.pole(-111,NAVY,(x,-.116,1.402),(x,.116,1.402),.029,n=9)
        a.drum(87,NUT,.021,.0,1.317,.024,1.056,8,.012)
        a.pole(-87,CARD,(-.636,.0,1.513),(.062,.0,1.483),.012,n=6)
        for s in (-1,1):
            a.pole(-97,NAVY,(.714*s,.0,1.409),(.018,.0,2.343),.005,n=5)
            for j in range(5):
                def sail(i,z,b):
                    return (.021+s*(.036+.58*i/5)*(1.-b),.092*sin(pi*i/5)*(1.-b),z)
                panel=[sail(j,1.537,.0),sail(j+1,1.537,.0),sail(j+1,2.264,.976),sail(j,2.264,.976)]
                a.face(-97,ECRU if s>0 else WHITE,panel)
                a.face(-97,ECRU if s>0 else WHITE,panel[::-1])
        a.block(-97,FIRE,-.067,.012,2.344,.163,.011,.05)

def station(role,t):
    a=Shape()
    colour=((JADE,MULBERRY,SAFFRON,NAVY,FIRE),(ZEPHYR,NAVY,JADE,MULBERRY,CARD))[t][list(NAMES).index(role)%5]
    industrial=role in ('motor','mill','dispatch','press','camera','orchid')
    bench(a,(INK,NICKEL)[t] if industrial else (NUT,ASH)[t],(ZEPHYR,INK)[t] if industrial else (CARD,ASH)[t],industrial)
    build=diamonds if role in ('jewels','optic','bench') else bindery if role=='press' else (
          tailoring if role in ('sail','stitch') else cine if role in ('camera','sound','keys') else (
          machinery if role in ('motor','mill') else specimens if role in ('clay','orchid') else papers))
    build(a,role,colour)
    return a

def tenants(code,ward,level=0):
    choices=PROGRAMS[ward]
    slot=code+ward*13+level*3
    return (choices[slot%len(choices)],choices[(slot+2+(code//len(choices))%2)%len(choices)])

def workshop(r,role,side,w,d,entry,v,tag):
    # Keep the door return and rear passage free on even the narrowest
    # shopfront. Walking in front of the craft bench is tested separately.
    assert w>=4.136 and d>=5.54,(tag,w,d)
    wide=w>=7.932
    quiet=role in ('keys','jewels','bench','reader','optic','map','chart')
    hand=role in ('stitch','press','sail','clay','orchid')
    seat=('bent','chair','stool','dine')[v%4] if quiet else ('school' if hand else 'stool')
    storage=('case','bookcase','shelf','archive') if quiet else ('supply','locker','case','shelf')
    x=side*(w*.5-.697)
    pose=-side*pi*.5
    mode=v%7
    gap=min(d*.284,2.846)
    at=entry+.064*side if mode<3 else gap if mode%2 else d-gap
    at=max(1.427,min(d-1.457,at))
    t=(v//7)%2
    r.model(('guild',role,t),lambda:station(role,t),x,at,.0,pose,13,dry=True)
    stand=side*max(.0,w*.5-1.947)
    r.checkpath(tag+'counter',[(.0,at,.0),(stand,at,.0)])
    if w>=5.81 and mode not in (1,5):
        make(r,seat,x-side*.986,at+.694*side,-pose+(.247 if v%3 else -.114),var=v%5)
    light(r,x-side*.262,at,3.061,'pendant' if quiet else 'tube')
    def store(xside,lo,hi,n):
        gap=hi-lo
        if gap<1.521:
            if gap>=1.067:
                make(r,'flowers' if quiet or role=='orchid' else 'box',
                    xside*(w*.5-.629),(lo+hi)*.5,-xside*pi*.5,var=(v+n)%4)
            return
        slots=min(6,int(gap/1.521))
        for i in range(slots):
            u=(i+.5)/slots
            item=(v//3+n+i)%6
            y=lo+gap*u
            if item<4:
                item=storage[item]
                r1=.543
            elif item==4:
                item='palm' if quiet or role=='orchid' else 'crate'
                r1=.716
            else:
                item='club' if quiet else 'flowers' if hand else 'box'
                r1=.714
            make(r,item,xside*(w*.5-r1),y,-xside*pi*.5,var=(v+n+i)%5)
    store(side,.324,at-1.147,0)
    store(side,at+1.184,d-.329,1)
    store(-side,.356,entry-1.451,2)
    store(-side,entry+1.486,d-.384,3)
    # Fit a display island, workroom or visitors' group inside broad
    # showrooms. Don't force those units into the thin arcades.
    if wide:
        sx=-side*(w*.5-2.243)
        for i,(start,end) in enumerate(((.39,entry-1.427),(entry+1.367,d-.571))):
            span=end-start
            if span<2.481:continue
            y=(start+end)*.5
            style=(i+v)%4
            if style==0 and quiet:
                pieces(r,[('club',sx,y-.841,2.16,v),('club',sx,y+.841,-.237,v+1),
                          ('.tea',sx,y,1,v),('.rug',sx,y,1,v+2)])
            elif style==1 and span>3.3:
                pieces(r,[('drawing' if quiet else 'repair',sx,y,side,v),
                          (seat,sx+side*.865,y+.071,-side,v+1)])
            elif style==2 and span>3.1 and not quiet:
                for j in range(3):
                    make(r,('box','basket','crate')[j],sx,y+.946*(j-1),pose,var=(j+v)%4)
            else:
                aux=('drawing' if quiet else 'repair') if mode%2 else 'desk'
                pieces(r,[(aux,sx,y,side,v),('stool',sx+side*.922,y,-side,v+1)])
            light(r,sx,y,3.04,'lamp' if quiet else 'tube')
    from guilds import sales_floor
    sales_floor(r,role,side,w,d,entry,at,v,tag)
    if d>7.87:
        y=(d-1.651 if at<d*.5 else 1.876)
        light(r,-.437*side,y,3.041,'lamp' if quiet else 'tube')

