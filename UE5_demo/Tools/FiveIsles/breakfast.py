"""Hotel food service. Access is from the aisle at local -Y.
The serving side and the staff shelf are part of the same fitted bay.
"""
from rooms import *
from counterstock import cup,teapot,refreshments,stem
from parlours import textile

DICE=srgb('262933')
WICKER=srgb('b88e57')
PASS=srgb('965947')
SAFFRON=srgb('c7842c')
MARMALADE=srgb('dc8037')
MELON=srgb('a1b466')
BRUSHED=srgb('adb2b0')
FRONT=(srgb('715144'),srgb('365251'),srgb('926648'),srgb('283846'),srgb('354761'),srgb('955f40'))

def stand(a,style,brass=False):
    c=FRONT[style]
    foot=.099 if brass else .161
    if brass:
        a.block(91,DICE,.0,.0,.101,2.291,.871,.194)
        a.block(-90,BRASS,.0,.0,.158,2.331,.899,.044)
    else:
        for x in (-1.,1.):
            for y in (-1.,1.):a.block(87,NUT,x*1.039,y*.366,.143,.102,.094,.276)
    a.block(89,c,.0,.0,.481,2.357,.967,.71)
    for j in (-1.,1.):
        a.block(87,tone(c,.835),j*.591,-.469,.502,1.131,.092,.577)
        for i in range(9):
            a.block(-87,tone(c,1.19),j*.591+(i-4)*.123,-.523,.502,.049,.033,.535)
        a.block(-87,NUT,.0,-.515,.499+j*.323,2.381,.038,.072)
        a.block(-90,BRASS,j*.581,-.554,.749,.261,.033,.031)
    a.block(85 if brass else 88,CREAM if brass else ASH,.0,.0,.876,2.458,1.115,.092)
    if brass:
        a.block(-123,LAMP,0.,-.523,.827,2.329,.02,.012)
        a.block(-90,BRASS,0.,-.548,.882,2.466,.028,.017)

def warmer(a,x,y,z,open_top):
    # Round chafing dish with a hinged roll-top, wire stand and wick.
    for i in (-1.,1.):
        a.block(-91,BRUSHED,x,y+i*.187,z+.02,.539,.034,.036)
        for j in (-1.,1.):
            a.strut(-91,BRUSHED,(x+j*.251,y+i*.187,z+.02),(x+j*.271,y+i*.137,z+.167),.029)
    a.drum(-91,DICE,x,y,z,.115,.048,11)
    a.drum(-91,COPPER,x,y,z+.038,.086,.046,11)
    a.lathe(-91,BRUSHED,(x,y,z),[(0,.145),(.211,.145),(.299,.199),(.326,.302),(.332,.319),(.321,.33),(.279,.277),(.0,.254)],20)
    a.drum(-90,BRASS,x,y,z+.301,.334,.017,20)
    for i in (-1.,1.):a.block(-90,BRASS,x+i*.333,y,z+.295,.094,.12,.035)
    if not open_top:
        a.lathe(-91,BRUSHED,(x,y,z),[(.333,.324),(.33,.344),(.29,.424),(.184,.511),(.067,.55),(0.,.558)],20)
        a.drum(-90,BRASS,x,y,z+.544,.042,.054,11)
        a.block(-91,DICE,x,y,z+.599,.182,.049,.041)
    else:
        a.drum(-85,PAPER,x,y,z+.27,.297,.044,16)
        for i in range(11):
            a.globe(-85,(SAFFRON,MELON,MARMALADE)[i%3],(x+.187*cos(i*2.4),y+.177*sin(i*2.4),z+.352),.067,7,.627,4)
        a.strut(-91,BRUSHED,(x+.149,y-.085,z+.361),(x+.322,y-.348,z+.439),.028,.025)
        a.globe(-91,BRUSHED,(x+.159,y-.107,z+.375),.054,8,.261)

def place_setting(a,x,y,z,k):
    a.drum(-85,PAPER,x,y,z,.146,.017,14,top=.171)
    a.drum(-90,BRASS,x,y,z+.014,.168,.006,14)
    a.drum(-85,PAPER,x,y,z+.019,.159,.006,14)
    a.block(-97,FRONT[k],x,y,z+.031,.076,.21,.017,.315)
    a.block(-90,BRASS,x,y,z+.042,.093,.033,.019,.315)
    for sign in (-1,1):
        a.strut(-91,BRUSHED,(x+sign*.213,y-.105,z+.014),(x+sign*.213,y+.057,z+.017),.017,.012)
        a.block(-91,BRUSHED,x+sign*.213,y+.083,z+.013,.027,.076,.01)
    a.drum(-111,GLAZE,x+.186,y+.198,z,.052,.119,10,top=.042)

def round_table(k):
    a=Shape()
    a.drum(91,BRONZE,0.,0.,.0,.414,.055,19,top=.358)
    a.drum(87,FRONT[k],.0,.0,.043,.155,.64,16,top=.107)
    a.drum(-90,BRASS,.0,.0,.251,.158,.046,16)
    a.drum(88,ASH,.0,.0,.679,.839,.083,30)
    a.drum(-97,CREAM,.0,.0,.748,.85,.028,30)
    for j in range(4):
        p=Shape()
        place_setting(p,0.,-.56,.775,k)
        a.extend(p,angle=j*pi*.5)
    a.lathe(-85,FRONT[k],(0.,.0,.776),[(.0,.0),(.09,.0),(.107,.131),(.041,.212),(.044,.255),(.031,.255),(.0,.086)],12)
    for i in range(4):
        u=.089*cos(i*1.61);v=.09*sin(i*1.61)
        a.pole(-104,LEAF,(.0,.0,.984),(u,v,1.277),.007,n=6)
        a.globe(-104,(CREAM,SAFFRON,PASS,PAPER)[i],(u,v,1.287),.054,7,.843,4)
    return a

def circular(p,x,y,k,az=.0):
    q=p.shift(x,y,0.,az)
    q.model(('breakfast.corner',k),lambda:round_table(k),dry=True)
    for j in range(4):
        a=j*pi*.5
        make(q,'dine' if k>=3 else 'bent',-1.158*sin(a),1.158*cos(a),a,var=k)
    light(q,.0,.0,3.076,'pendant' if k>=3 else 'lamp')

def drinks(a,k,z):
    for x,c in ((-.716,SAFFRON),(-.242,MELON)):
        a.drum(-91,BRUSHED,x,.019,z,.199,.061,14)
        a.drum(-91,DICE,x,.041,z+.057,.107,.136,10)
        a.drum(-91,BRUSHED,x,.041,z+.188,.176,.054,15)
        a.drum(-85,c,x,.041,z+.237,.152,.344,14)
        a.drum(-111,GLAZE,x,.041,z+.236,.162,.394,14)
        a.drum(-91,BRUSHED,x,.041,z+.618,.181,.031,14,top=.099)
        a.drum(-91,DICE,x,.041,z+.649,.049,.043,8)
        a.strut(-91,BLACK,(x,-.082,z+.265),(x,-.196,z+.265),.034)
        a.drum(-91,DICE,x,-.203,z+.179,.027,.121,9)
        a.block(-91,BRONZE,x,-.211,z+.309,.126,.041,.033)
    teapot(a,.459,.183,z,FRONT[k])
    for j in (-1,0,1):cup(a,.553+.289*j,-.206,z,CREAM,k%2==1)

def pass_bay(form,k):
    a=Shape()
    raised=k>=3
    stand(a,k,raised)
    z=.922
    if form=='hot':
        for j in (-1.,1.):warmer(a,j*.479,.017,z,j>0.)
        for j in range(8):a.drum(-85,PAPER,.919,.159,z+.027*j,.146,.037,14,top=.176)
    elif form=='tea':
        drinks(a,k,z)
    elif form=='grain':
        for j in (-1.,1.):
            tray=Shape()
            refreshments(tray,'bake' if j<0 else 'fresh',k)
            a.extend(tray,(j*.481,-.146,z+.009))
            a.block(-88,WICKER,j*.483,.326,z+.062,.898,.368,.123)
            for i in range(4):stem(a,j*.492+(i-1.5)*.209,.292,z+.124,.224,FRONT[(k+i)%6],0)
        for j in (-1.,1.):a.block(-91,BRONZE,j*1.065,-.131,z+.319,.03,.029,.647)
        a.block(-111,GLAZE,.0,-.194,z+.62,2.23,.66,.031)
        a.block(-91,BRONZE,.0,-.511,z+.648,2.274,.041,.057)
    elif form=='local':
        tray=Shape()
        refreshments(tray,'smoke' if k==1 else 'noodle',k)
        a.extend(tray,(-.5,-.078,z))
        for j in range(7):a.drum(-85,FRONT[k],.796,.062,z+.033*j,.158,.079,15,top=.203)
        teapot(a,.064,.23,z,CREAM)
        for i in range(2):cup(a,.141+i*.296,-.213,z,CREAM,False)
    else:raise ValueError(form)
    return a

def pass_line(p,x,y,form,k):
    p.model(('buffet',form,k),lambda:pass_bay(form,k),x,y,.0,.0,dry=True)

def sky_runner(q,length):
    def runner():
        a=Shape()
        textile(a,2.119,length,FRONT[4],WICKER,True)
        return a
    q.model(('sky.aisle',round(length,3)),runner,0.,1.293+length*.5,.0,.0,dry=True,hard=False)
    for i in range(3):
        light(q,.0,3.211+i*5.82,3.056,'pendant')

def meal_room(p,width,grade,theme,serial):
    k={'family':0,'boat':1,'springs':2,'thermal':1,'executive':3,'atrium':4,
       'resort':5,'ski':2,'boots':0,'pilot':1,'conference':2}.get(theme,0)
    compact=width<=9.3
    feed=('local','tea') if compact else ('grain','hot','tea')
    if theme in ('ski','springs','thermal'):feed=('tea','local','hot')
    for i,kind in enumerate(feed):
        u=(i-.5*(len(feed)-1))*2.463
        pass_line(p,u,7.092,kind,k)
        light(p,u,6.981,3.049,'tube' if grade<3 else 'pendant')
    if compact:
        dining(p,.0,3.047,pi*.5 if theme=='boat' else 0.,'chair' if theme=='family' else 'bent',serial%5,6)
        make(p,'case',-width*.5+.6,4.765,pi*.5,var=k)
        light(p,0.,3.152,3.063,'lamp')
    else:
        u=min(3.47,width*.256)
        for s in (-1.,1.):
            x=u*s
            if theme in ('resort','ski','executive') or (grade>=4 and s<0):
                circular(p,x,2.867,k,.201*s)
            else:
                dining(p,x,2.913,.0,'dine' if grade>=3 else 'chair',(k+int(s))%4,6)
                light(p,x,2.872,3.069,'pendant' if grade>3 else 'lamp')
    if width>=11.73:
        for s in (-1,1):
            x=s*(width*.5-1.253)
            make(p,'palm' if theme=='resort' else 'planter',x,7.046,var=k)
            if width>13.23:make(p,'shelf',s*(width*.5-.626),3.346,-s*pi*.5,var=serial%5)
    if grade>=3:
        def carpet():
            a=Shape()
            textile(a,1.557,4.991,FRONT[k],WICKER,grade>=4)
            return a
        p.model(('buffet.aisle',k),carpet,0.,2.847,.0,.0,dry=True,hard=False)
        p.checkpath('breakfast'+str(p.key),[(0.,.57,.0),(0.,5.647,.0),(2.445,5.647,.0)])
    p.shot('pass'+str(p.key),-.168,5.191,.0,88,-12,hour=9.18)
    p.test('counter'+str(p.key),-.168,5.191)

