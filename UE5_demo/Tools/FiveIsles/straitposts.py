"""North channel landings. Local +Y looks out to sea, -Y faces traffic."""
from math import sin,cos,pi
import numpy as np
from forms import (Shape,srgb,tone,BRONZE,BRASS,DARK,MIST,WHITE,ASH,NUT,PAPER,
                   CEDAR,TEAL,PLUM,DENIM,COPPER,LAMP,CREAM,GREY,RUBBER)
from civic import route_map,panel,motion
from parks import sit,refuse
from headlands import vending,lifesaver,optic,INK,WAVE,BONE,FAWN,BLUE,OCHRE,RED
from verges import face

LARCH=srgb('979053')
FOAM=srgb('dfdfc8')
FIR=srgb('29483e')
BARK=srgb('786049')
SEAL=srgb('526b76')
ZINC=srgb('98a6a4')
TANGERINE=srgb('e15722')
WAX=srgb('d5a15c')
REGATTA=srgb('1f4262')

def tern(dark):
    # Centre the toes on a perch. Dark cap, hooked bill, white bib,
    # overlapping primaries and a long, forked tail.
    a=Shape()
    cap=INK if dark else GREY
    for s in (-1.,1.):
        a.pole(-91,WAX,(.02,.032*s,.127),(.02,.036*s,.04),.008,n=6)
        a.pole(-91,WAX,(.02,.036*s,.04),(.061,.039*s,.004),.006,n=5)
        a.pole(-96,cap,(-.065,.047*s,.151),(-.276,.082*s,.207),.034,.001,8)
    along=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
    a.lathe(-96,WHITE,(0.,0.,.149),[(.0,-.182),(.053,-.104),(.084,.0),(.067,.079),
                 (.044,.117),(.0,.123)],12,orient=along)
    for s in (-1.,1.):
        a.lathe(-96,SEAL,(-.022,s*.058,.168),[(.0,-.195),(.023,-.099),
                (.043,-.022),(.035,.048),(.0,.076)],9,orient=along)
    a.globe(-96,PAPER,(.103,.0,.219),.061,12)
    a.globe(-96,cap,(.098,.0,.248),.058,12,.7)
    a.pole(-96,TANGERINE,(.134,.0,.208),(.222,.0,.204),.018,.003,9)
    for s in (-1.,1.):a.globe(-96,DARK,(.131,s*.047,.228),.011)
    return a

def bird_hide(deck,sign):
    p=deck.base(87,BARK)
    q=deck.stop
    y=deck.start+6.212
    f=p.shift(.0,y)
    a=Shape()
    proxy=Shape()
    def arch(x):return 3.393+.78*cos(.337*x+.223)-.063*x
    def beam(x):return 3.086+.676*cos(.337*x+.223)-.053*x
    # A bent plywood canopy in full-length strips. The ribs remain
    # separate from the exterior copper standing seams.
    ribs=np.linspace(-8.39,7.54,7)
    for x in ribs:
        h=beam(x)
        a.strut(87,NUT,(x,-3.659,h),(x,3.698,h+.607),.217,.264)
        for j in (-1.,1.):
            z=h+.349+j*.246
            a.drum(87,ASH,x,2.677*j,-.061,.149,z+.057,9,.113)
            a.drum(91,FIR,x,2.677*j,-.052,.188,.436,10,.166)
            a.drum(91,ZINC,x,2.677*j,z-.148,.169,.186,10)
            proxy.block(87,BARK,x,2.677*j,z*.5,.21,.21,z)
        a.strut(87,ASH,(x,2.671,h-.37),(x,1.772,h+.473),.125)
    for x in np.linspace(-8.54,7.754,34):
        a.strut(-91,FIR,(x,-3.746,arch(x)+.038),(x,3.752,arch(x)+.658),.035,.084)
        a.strut(87,ASH,(x,-3.68,arch(x)-.161),(x,3.71,arch(x)+.45),.098,.127)
    for left,right in zip(np.linspace(-8.54,7.754,34),np.linspace(-8.54,7.754,34)[1:]):
        for v,u in [(-3.75,.0),(.0,3.75)]:
            roof=[(x,t,arch(x)+.31+t*.0826) for x,t in [(left,v),(right,v),(right,u),(left,u)]]
            face(a,91,tone(FIR,.96+.07*cos(left)),roof)
            a.face(87,CEDAR,[(x,t,z-.103) for x,t,z in reversed(roof)])
            face(proxy,91,FIR,roof)
        for j in (-1.,1.):
            a.strut(87,FAWN,(left,j*3.739,arch(left)+.219+j*.31),
                    (right,j*3.739,arch(right)+.219+j*.31),.092,.297)
    # Recessed service window in the west wing and three eye-level
    # openings to watch the rocks without standing on the handrail.
    for i in range(65):
        x=-8.33+i*.247
        high=arch(x)+.389
        base=tone(BARK,.829+(i*7%6)*.043)
        a.block(87,base,x,2.736,.47,.23,.136,.94)
        start=1.966 if x>-.37 else .876
        a.block(87,base,x,2.736,(start+high)*.5,.23,.131,high-start)
    for frame in (a,proxy):
        frame.block(87,FIR,-4.51,2.826,1.46,7.722,.099,3.004)
        frame.block(87,FIR,3.533,2.813,.41,8.353,.117,.879)
        frame.block(87,BARK,-8.346,.0,1.142,.178,5.422,2.346)
    for x in (.823,3.471,6.109):
        a.block(87,ASH,x,2.463,.954,2.474,.779,.132)
        a.strut(87,FIR,(x,2.729,1.992),(x,2.21,2.245),2.411,.096)
        for s in (-1.,1.):
            a.strut(91,BRASS,(x+s*.961,2.686,1.625),(x+s*.961,2.22,2.197),.044)
            a.block(-91,INK,x+1.031*s,2.258,.891,.12,.045,.053)
    a.extend(panel(87,FIR,2.671,1.414,2),(-4.911,2.591,1.783))
    # Short slatted screen keeps the service counter out of the sightline.
    for i in range(13):
        a.block(87,tone(ASH,.93+.03*(i%3)),-1.344,.31+i*.181,1.02,.145,.091,2.046,-.34)
    for x in (-5.02,.79,3.43):
        h=arch(x)+.058
        a.drum(-91,DARK,x,-1.114,h-.411,.029,.434,8)
        a.drum(-91,FIR,x,-1.114,h-.464,.239,.151,13,.06)
        a.globe(-110,LAMP,(x,-1.114,h-.448),.118,12,.7)
    f.pair(a,proxy)
    f.sign(sign,q.title,'迁徙记录 · 摄影',-4.503,-3.831,3.105,4.061,.754,.0,bg='345044',fg='ffe5af',motif=1)
    vending(f.shift(-4.527,0.),q,'shop','雁翎 相机 候鸟 观鸟 摄影','camera','camera',sign,(9,18))
    f.model('spotter',optic,3.543,1.719,.0,.043,10)
    f.model('spotter',optic,6.108,1.743,.0,-.143,10)
    sit(f,1.128,1.081,pi,2,True)
    refuse(p,deck.w-.73,deck.start+3.641,0)
    f.checkpath('birds.outside',[(.0,-4.901,.0),(-4.527,-4.901,.0),(-4.527,-1.24,.0)])
    f.checkpath('birds.glass',[(3.319,-5.009,.0),(3.319,.684,.0),(6.322,.684,.0)])
    # Roosting piles and a nesting box outside the safety railing.
    for i,(x,depth) in enumerate([(-2.31,1.48),(.61,2.65),(1.34,2.43),(5.321,1.324)]):
        v=deck.end+depth
        bottom=deck.terrain(x,v)-.714
        h=1.48+.586*cos(i*2.54)
        post=Shape()
        post.drum(87,BARK,0.,0.,bottom,.133,h-bottom,10,.091)
        post.drum(91,FIR,0.,0.,h-.221,.133,.144,9)
        if i==0:
            post.block(87,FAWN,.0,.0,h+.198,.363,.347,.412)
            post.drum(-91,INK,.0,-.19,h+.311,.066,.076,12)
            post.strut(87,TEAL,(.0,-.246,h+.471),(.0,.236,h+.407),.451,.058)
            h+=.469
        p.put(post,x,v)
        p.model(('tern',i%2),lambda:tern(i%2),x,v,h,2.835-2.264*i,13,hard=False)
    f.shot('ornithology',-1.098,-4.539,.0,53.,4.,hour=13.014)
    f.shot('viewslit',3.939,.37,.0,108.,-5.,hour=10.213)
    f.shot('wingroof',-10.39,-11.309,1.83,40.,.5,hour=15.81)


def spool():
    s=Shape()
    s.drum(87,ASH,.0,.0,0.,.529,.081,18)
    s.drum(87,ASH,.0,.0,.68,.529,.081,18)
    s.drum(91,INK,.0,.0,.033,.386,.685,16)
    for z in np.linspace(.111,.65,12):
        s.lathe(-96,FAWN,(.0,.0,z),[(.402+.027*cos(t),.028*sin(t))
                 for t in np.linspace(0.,2*pi,7)],17)
    for i in range(6):
        t=pi*i/3
        s.drum(-91,BRASS,.317*cos(t),.317*sin(t),.756,.026,.019,8)
    s.drum(-91,DARK,.0,.0,.765,.102,.014,11)
    return s

def hoist(deck,sign):
    # A cast-iron marine winch, chain block, pallet cage and a line
    # chandlery occupy separate bays of this windward pier.
    q=deck.stop
    p=deck.base(87,ASH)
    t=p.shift(-4.918,deck.start+5.772)
    c=Shape()
    far=Shape()
    for a in (c,far):
        for i in (-1.,1.):
            for j in (-1.,1.):
                a.block(91,PLUM,i*3.29,j*2.78,1.69,.189,.213,3.57)
            a.strut(91,DENIM,(i*3.81,.0,3.365),(.0,.0,4.797),6.81,.166)
        a.block(87,NUT,0.,2.834,1.429,6.716,.15,2.98)
    for i in (-1.,1.):
        for j in (-1.,1.):
            c.strut(91,ZINC,(i*3.288,j*2.756,2.459),(i*2.415,j*2.756,3.408),.14)
            c.strut(91,PLUM,(i*3.219,j*2.78,3.489),(.0,j*2.78,4.706),.135)
            c.block(81,GREY,i*3.282,j*2.774,.111,.433,.448,.253)
            c.block(91,OCHRE,i*3.282,j*2.774,1.003,.24,.248,.541)
        for y in np.linspace(-3.383,3.383,22):
            c.strut(91,ZINC,(i*3.777,y,3.443),(.0,y,4.871),.04,.072)
        c.block(91,ZINC,i*3.789,0.,3.357,.111,6.93,.227)
        for y in (-2.78,.0,2.78):
            c.block(91,PLUM,.0,y,3.432,6.742,.165,.226)
        c.drum(91,ZINC,i*2.211,-2.183,2.938,.041,.561,8)
        c.drum(-91,PLUM,i*2.211,-2.183,2.892,.283,.147,13,.147)
        c.globe(-110,LAMP,(i*2.211,-2.183,2.843),.119,9)
    for j in range(12):
        c.block(87,(NUT,CEDAR,BARK)[j%3],0.,2.717,.154+.232*j,6.47,.134,.2)
    for i in (-1.,1.):
        for hx in (-1.1,1.1):
            c.strut(91,OCHRE,(i*3.284,hx-.347,2.61),(i*3.282,hx+.352,2.24),.072)
            c.strut(91,ZINC,(i*3.284,hx-.347,.144),(i*3.282,hx+.352,2.26),.083)
    t.pair(c,far)
    t.sign(sign,q.title,'渔具 · 缆索',.0,-3.503,3.427,4.33,.773,.0,bg='602e32',fg='fadc8c',motif=4)
    vending(t,q,'shop','筛贝 渔具 钓具 吊装 缆索','tackle','tackle',sign,(5,19))
    for i,k in enumerate((.15,.26,.27)):
        t.model('cable roll',spool,(-2.553,-2.626,2.913)[i],(.12,-1.181,.724)[i],.0,k,10)
    # Travelling hoist. Rails on the two heads, a rolling carriage
    # and its four-part line lead down to the sling.
    a=Shape()
    simple=Shape()
    h=p.shift(4.481,deck.start+6.077)
    for side in (-1.,1.):
        x=side*2.891
        for k in (-1.,1.):
            y=k*2.788
            a.block(81,GREY,x,y,.168,.771,.736,.365)
            a.block(91,PLUM,x,y,.362,.617,.673,.119)
            a.block(91,OCHRE,x,y,2.261,.304,.17,3.862)
            for t0 in (-1.,1.):
                a.block(91,OCHRE,x,y+t0*.125,2.261,.405,.073,3.862)
            a.strut(91,OCHRE,(x,y,3.226),(x,y-k*1.177,4.264),.178)
            a.strut(91,PLUM,(x,y,3.343),(x-side*1.054,y,4.192),.132)
            for z in (.51,.863,1.216):
                a.block(91,INK,x,y,z,.414,.34,.138)
            simple.block(91,OCHRE,x,y,2.172,.32,.29,4.525)
        a.block(91,srgb('e3a932'),x,.0,4.259,.431,6.279,.471)
        a.block(91,INK,x,.0,4.522,.251,6.284,.075)
        a.block(91,PLUM,.0,side*2.797,4.265,5.836,.114,.165)
        simple.block(91,OCHRE,x,.0,4.265,.424,6.233,.432)
    a.strut(91,ZINC,(-2.86,2.782,.448),(2.85,2.782,4.189),.047)
    a.strut(91,ZINC,(-2.86,2.782,4.189),(2.85,2.782,.448),.047)
    for y in (-.566,.566):
        a.block(91,srgb('e3a932'),0.,y,4.835,6.31,.334,.549)
        a.block(91,OCHRE,0.,y,5.112,6.421,.417,.081)
        simple.block(91,srgb('e3a932'),0.,y,4.846,6.32,.351,.601)
        for side in (-1.,1.):
            a.pole(-91,INK,(side*2.783,y,4.693),(side*3.058,y,4.693),.147,n=14)
            a.block(91,INK,side*3.012,y,5.286,.053,.189,.417)
            a.globe(-123,TANGERINE,(side*3.012,y,5.518),.092)
    u=.614
    a.block(91,PLUM,u,.0,4.62,1.692,1.643,.277)
    a.pole(91,ZINC,(u-.49,.0,4.377),(u+.49,.0,4.377),.245,n=16)
    a.block(91,INK,u+.624,.0,4.355,.336,.537,.478)
    for side in (-1.,1.):
        a.pole(91,DARK,(u+.278*side,.0,2.94),(u+.351*side,.0,4.325),.023,n=8)
        a.block(91,srgb('e3a932'),u,side*.126,2.946,.741,.092,.332)
        a.strut(91,INK,(u,.0,2.839),(u+side*.798,.0,2.195),.056)
        for t0 in (-.5,.5):
            a.strut(91,PLUM,(u+side*.798,.0,2.203),(u+side*.813,t0,1.359),.038)
    # Lift cage, net floats and two spare caged lanterns on the beam.
    a.block(91,TEAL,u,.0,.58,1.813,1.167,.198)
    for v in (-.579,.579):
        for w in np.linspace(-.85,.85,12):
            a.block(91,WAVE,u+w,v,.949,.029,.04,.871)
        a.block(91,TEAL,u,v,1.367,1.841,.083,.099)
    for w in (-.874,.874):
        for v in np.linspace(-.529,.529,8):a.block(91,TEAL,u+w,v,.95,.042,.037,.891)
        a.block(91,TEAL,u+w,.0,1.367,.057,1.153,.081)
    for i in range(4):
        for j in (-1.,1.):
            a.globe(-94,(WAX,TANGERINE,BONE)[(i+int(j))%3],(u-.619+i*.42,j*.226,1.113+.141*cos(i*j*2.15)),.216,12,1.351)
    simple.block(91,TEAL,u,.0,.912,1.83,1.14,.849)
    simple.strut(91,DARK,(u,.0,1.273),(u,.0,4.796),.058)
    h.pair(a,simple)
    lifesaver(p,4.321,deck.start+10.739,.0,7)
    p.checkpath('cable.quay',[(0.,deck.start+1.61,0.),(-4.918,deck.start+1.61,0.),(-4.918,deck.start+4.532,0.)])
    h.checkpath('cable.service',[(-4.49,-4.715,0.),(-4.49,3.71,0.),(3.94,3.71,0.),(3.94,-4.715,0.)])
    h.shot('cage',-3.921,-4.438,.0,47.,11.,hour=8.43)
    t.shot('rigging',3.936,-4.637,.0,135.,4.,hour=14.06)


def inflatable():
    # Starboard view faces traffic. A hard chine keel, segmented sponsons,
    # an outboard with skeg and propeller, rubber handlines and signal gear.
    a=Shape()
    rows=[(-2.706,.875,.34),(-1.382,.996,.31),(.337,.987,.333),
          (1.48,.828,.439),(2.17,.533,.607),(2.694,.183,.736)]
    def rib(x,r,z):
        return [(x,r*u,z+e) for u,e in [(-1,.596),(-.876,.277),(-.477,.116),
            (.0,.0),(.477,.116),(.876,.277),(1.,.596)]]
    ends=[rib(*r) for r in rows]
    for m,n in zip(ends,ends[1:]):
        for i in range(6):a.face(91,FOAM,[m[i],m[i+1],n[i+1],n[i]])
        face(a,91,ZINC,[m[0],n[0],n[6],m[6]])
    for k in (0,-1):
        for j in range(3):
            ring=ends[k]
            quad=[ring[j],ring[j+1],ring[5-j],ring[6-j]]
            if j==2:quad.pop(1)
            a.face(91,FOAM,quad if k==0 else quad[::-1])
    for side in (-1.,1.):
        def tube(i):
            x,r,z=rows[i]
            return np.array([x,r*side,z+.632])
        for i in range(5):
            v,w=tube(i),tube(i+1)
            a.pole(94,TANGERINE,v,w,.221,.215,14)
            a.globe(94,TANGERINE,v,.221,n=12,rows=7)
            line=side*np.array([0.,.209,.0])
            a.pole(-91,RUBBER,v+line,w+line,.037,n=7)
            a.pole(-94,INK,v+(w-v)*.12,v+(w-v)*.19,.227,n=14)
            for j in range(4):
                def at(t):return v+(w-v)*t+[0.,side*.109,.224-.062*sin(t*pi)]
                a.pole(-96,INK,at(j/4),at((j+1)/4),.016,n=7)
        a.globe(94,TANGERINE,tube(-1),.226,13,rows=8)
        a.pole(91,INK,(-1.941,side*.623,.88),(-2.223,side*.621,2.508),.052,n=10)
        a.pole(91,INK,(-2.544,side*.643,.942),(-2.223,side*.621,2.441),.036,n=8)
        a.drum(-123,RED if side<0 else WAVE,-2.227,side*.627,2.501,.069,.114,10)
    a.pole(91,INK,(-2.233,-.692,2.489),(-2.233,.692,2.489),.05,n=9)
    a.drum(91,MIST,-2.231,.0,2.469,.101,.294,11)
    a.drum(-123,LAMP,-2.231,.0,2.746,.089,.15,11)
    a.drum(-91,INK,-2.238,-.423,2.443,.025,1.103,6)
    a.block(91,REGATTA,.234,0.,1.222,.743,.791,.622)
    a.block(91,FOAM,.234,0.,1.549,.819,.862,.092)
    a.strut(91,SEAL,(.574,.0,1.544),(.437,.0,1.918),.819,.047)
    a.block(91,INK,-.014,.213,1.709,.14,.294,.192)
    a.block(-91,TEAL,-.089,.213,1.716,.019,.253,.146)
    a.pole(91,INK,(-.094,-.141,1.442),(-.326,-.142,1.533),.039,n=8)
    a.lathe(-91,RUBBER,(-.33,-.141,1.529),[(.153+.019*cos(t),.019*sin(t)) for t in np.linspace(.0,2*pi,7)],
            n=16,orient=((.0,1.,.0),(.28,.0,.96),(.96,.0,-.28)))
    for x in (-1.68,-.871):
        a.block(91,INK,x,.0,1.137,.297,.464,.499)
        a.block(94,CREAM,x,.0,1.4,.548,.68,.168)
        a.block(94,INK,x-.2,.0,1.553,.119,.664,.411)
    a.block(91,INK,-2.883,.0,.793,.264,.259,1.236)
    a.block(91,REGATTA,-2.921,.0,1.285,.678,.493,.701)
    a.block(91,MIST,-2.931,.0,1.399,.679,.526,.128)
    a.pole(-91,ZINC,(-3.192,.0,.284),(-2.805,.0,.284),.073,n=11)
    for t in [-2.09,.0,2.09]:
        a.strut(-91,ZINC,(-3.113,.0,.284),(-3.094,.191*cos(t),.284+.191*sin(t)),.097,.036)
    for x in (-1.99,.944):
        a.block(91,INK,x,0.,.122,.349,2.337,.217)
        for side in (-1.,1.):
            a.strut(87,NUT,(x,.0,.154),(x,side*1.108,.799),.233,.153)
    return a

def radar():
    m=Shape()
    m.drum(-91,SEAL,.0,.0,.0,.138,.235,12)
    m.block(-91,WHITE,.0,.0,.296,2.614,.264,.239)
    m.block(-91,DENIM,.0,-.141,.299,2.401,.023,.134)
    for i in (-1.,1.):m.block(-91,RED,1.268*i,.0,.299,.122,.324,.251)
    return m

def pilots(deck,sign):
    p=deck.base(81,FOAM)
    q=deck.stop
    # A pilot's weather desk and a ready rescue craft share this slipway.
    # Doorless open-sided bays have separate entry, service and work aisles.
    h=p.shift(-4.522,deck.start+5.898)
    a=Shape()
    distant=Shape()
    for material in (a,distant):
        for s in (-1.,1.):
            x=3.213*s
            material.block(81,FOAM,x,.0,1.931,.273,5.206,3.893)
            for y in (-2.803,2.803):
                material.block(91,REGATTA,x,y,1.842,.358,.393,3.79)
        material.block(81,REGATTA,.0,2.918,1.956,6.865,.267,3.969)
        material.block(81,FOAM,.0,.0,3.834,7.62,7.02,.429)
        material.block(91,TANGERINE,.0,.0,4.112,7.744,7.151,.215)
    for s in (-1.,1.):
        for i in range(5):
            a.strut(91,ZINC,(s*3.442,-2.134+i*.732,2.241),(s*3.452,-1.361+i*.732,3.817),.145)
        for z in (.527,1.174,2.51):
            a.block(91,SEAL,s*3.385,.0,z,.148,5.437,.178)
        a.block(91,TEAL,s*2.781,.0,1.065,.614,3.883,.158)
        a.block(91,REGATTA,s*2.781,.0,.531,.481,3.687,1.047)
        for i in range(3):
            a.block(91,INK,s*2.887,(i-1)*1.114,1.581,.15,.873,.722)
            a.block(-91,(SEAL,TEAL,DENIM)[i],s*2.797,(i-1)*1.114,1.578,.033,.815,.631)
            for j in range(6):
                a.block(-110,LAMP,s*2.772,(i-1)*1.114-.313+j*.121,1.398+.153*cos(i*2.317+j*1.73),
                        .022,.062,.022)
        a.block(-110,LAMP,s*1.637,.0,3.541,.156,3.013,.074)
    a.extend(panel(91,INK,2.417,1.411,3),(.0,2.624,1.88))
    mast=(1.964,.534)
    a.drum(91,INK,*mast,4.203,.464,.263,13)
    for i in range(4):
        x,y=cos(i*pi/2),sin(i*pi/2)
        a.pole(91,ZINC,(mast[0]+x*.947,mast[1]+y*.947,4.204),(*mast,6.839),.062,n=7)
    a.drum(91,FOAM,*mast,4.308,.172,3.343,12,.108)
    a.drum(91,REGATTA,*mast,7.41,.296,.29,14)
    a.drum(91,INK,-1.813,-.739,4.208,.104,1.974,11)
    a.drum(-123,RED,-1.813,-.739,6.152,.129,.201,11)
    distant.drum(91,FOAM,*mast,4.166,.176,3.603,8)
    h.pair(a,distant)
    motion(h,3942,radar,*mast,7.704,v=43.,mode=2,reach=385.)
    h.sign(sign,q.title,'引航 · 海况值守',0.,-3.611,3.704,5.059,.837,.0,bg='203e6a',fg='ffe4b5',motif=6)
    h.site(q.address,'station',q.title,.0,-2.52,.0,-90.,extra='海铃 航道 救援 海况 引航')
    route_map(p,-.102,deck.end-.98,3)
    # Navigation service, with a sheltered duty position behind the desk.
    from civic import signal
    signal(h,q.address,q.title,.0,.0,'info',variant=1)
    for i,dx in enumerate((-.781,.781)):
        route=[(.0,1.075,.0),(dx,1.075,.0),(dx,1.448,.0)]
        for point in route:p.plans.record('duty',2200000+10*q.address,i,*h.at(*point))
        h.checkpath('pilot.duty'+str(i),route)
    h.checkpath('pilot.window',[(.0,-4.755,.0),(.0,-1.24,.0),(1.88,-1.24,.0),(1.88,1.075,.0),(.0,1.075,.0)])
    p.checkpath('pilot.hall',[(.0,deck.start+1.31,.0),(-4.522,deck.start+1.31,.0),(-4.522,deck.start+4.658,.0)])
    yard=p.shift(4.096,deck.start+6.176,theta=.119)
    yard.put(inflatable())
    cradle=Shape()
    cradle.block(91,TANGERINE,.0,.0,.856,5.551,2.061,.679)
    cradle.block(91,FOAM,.0,.0,1.421,.634,.996,.726)
    cradle.block(91,INK,-2.757,.0,.78,.513,.612,1.293)
    yard.put(cradle,k=11,flag=1,hard=False)
    lifesaver(p,8.848,deck.start+6.133,-pi*.5,8)
    sit(p,5.748,deck.end-1.311,0.,3)
    # Pass outside the orange inflatable collar at the bow.
    yard.checkpath('pilot.rib',[(-3.812,-2.354,.0),(3.687,-2.354,.0),(3.687,2.32,.0),(-3.812,2.32,.0)])
    h.shot('harbourmaster',1.321,-3.908,.0,111.,-5.,hour=11.27)
    yard.shot('rubberboat',2.091,-5.13,.0,117.,-6.,hour=14.4)
    yard.shot('radar',6.317,-7.489,3.613,139.,-8.,hour=15.14)

