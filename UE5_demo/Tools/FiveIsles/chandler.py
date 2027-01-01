"""Sheltered handling bays, weighed produce and outdoor sale tables.
Tubs, rope handles and different pack sizes fit the cargo on each row.
"""
from forecourts import *

PLUMS=srgb('673244')
PEAR=srgb('9cae4a')
BEET=srgb('994549')
APPLE=srgb('b94324')
SILVER=srgb('a3b9be')
ORANGE=srgb('ed9025')
COAL=srgb('434956')

def fruit_tray(q,x,y,z,style,yaw=.0,dry=False):
    # Slatted sides; short ends have an open grip slot.
    def tray():
        a=Shape()
        c=[CEDAR,ASH,NUT,PINE,COPPER][style%5]
        a.block(87,c,.0,.0,.036,.761,.533,.069)
        for s in (-1.,1.):
            for k in range(2):a.block(87,c,.0,s*.252,.103+.093*k,.761,.031,.078)
            a.block(87,c,s*.364,.0,.106,.029,.474,.127)
            a.block(87,c,s*.364,.0,.226,.029,.467,.041)
            for v in (-1.,1.):
                a.block(87,NUT,s*.341,v*.207,.158,.051,.048,.245)
                a.block(87,c,s*.364,v*.167,.182,.029,.133,.084)
        return a
    def harvest():
        a=Shape()
        r=np.random.default_rng(139+style*71)
        if style<6:
            for i in range(4):
                for j in range(3):
                    x=(i-1.5)*.157+r.uniform(-.011,.011)
                    y=(j-1)*.142+r.uniform(-.012,.012)
                    v=r.uniform(.93,1.13)
                    c=tone((PEAR,APPLE,ORANGE,PLUMS,BEET,STRAW)[style],r.uniform(.767,1.121))
                    a.globe(-86,c,(x,y,.184),v*.066,7,1.38 if style in (0,4) else 1.,4)
                    if style in (0,4):
                        a.drum(-86,c,x,y,.206,.051,.083,7,top=.028)
                        a.pole(-87,LEAF,(x,y,.273),(x+.027,y,.322),.007,n=5)
                    else:a.drum(-87,NUT,x,y,.238,.007,.032,5)
        elif style==6:
            for i in range(5):
                x=.132*(i-2)
                y=.043*(1 if i%2 else -1)
                a.pole(-91,SILVER,(x,y-.151,.186),(x,y+.043,.188),.041,.064,8)
                a.pole(-91,GLAZE,(x,y+.043,.188),(x,y+.147,.182),.064,.021,8)
                a.block(-91,SLATE,x,y+.164,.19,.085,.05,.013,.146)
                a.globe(-91,CHAR,(x+.018,y-.119,.225),.011,n=6,rows=3)
        elif style==7:
            for i in range(7):
                u=.039*(i%2)
                a.pole(-87,STRAW,(-.29+u,(i%4-1.61)*.114,.124+i//4*.115),
                    (.26+u,(i%4-1.61)*.114,.124+i//4*.115),.053,.045,8)
        else:
            for i in range(16):
                x=(i%4-1.5)*.15;y=(i//4-1.5)*.108
                a.globe(-81,tone(MIST if i%3 else BLOCK,r.uniform(.681,1.18)),
                    (x,y,r.uniform(.143,.176)),r.uniform(.049,.081),7,.713,3)
        return a
    solid(q,('tray',style%5),tray,x,y,z,yaw,dry=dry)
    close(q,('yield',style),harvest,x,y,z,yaw,dry=dry)

def balance(q,x,y,z,yaw=.0):
    def build():
        a=Shape()
        a.block(91,TEAL,.0,.0,.056,.451,.397,.112)
        a.block(91,TEAL,.0,.032,.243,.212,.172,.353)
        a.pole(91,TEAL,(.0,-.102,.319),(.0,-.173,.319),.209,n=18)
        a.pole(-91,PAPER,(.0,-.173,.319),(.0,-.178,.319),.187,n=18)
        for i in range(-8,9):
            t=i*.292
            a.strut(-91,CHAR,(.127*sin(t),-.182,.319+.127*cos(t)),(.159*sin(t),-.182,.319+.159*cos(t)),.009)
        a.strut(-91,SHED_RED,(.0,-.187,.319),(.062,-.187,.442),.013)
        a.drum(91,ZINC,.0,.04,.34,.038,.213,9)
        a.lathe(91,MIST,(.0,.04,.524),[(.001,.0),(.161,.0),(.268,.091),(.264,.112),(.156,.037),(.001,.033)],14)
        return a
    solid(q,'counter_scale',build,x,y,z,yaw)

def table(q,x,y,yaw=.0,style=0,dry=False):
    # 3.12 x 1.18 x .86. The upper edge takes a row of four crates.
    def stand():
        a=Shape()
        c=(CEDAR,ASH,ENAMEL,SHINGLE,RUST)[style]
        m=87 if style<2 else 91
        a.block(m,c,.0,.0,.54,2.967,1.07,.413)
        for j in range(6):
            a.block(88,tone(ASH,.71+.061*(j%4)),.0,(j-2.5)*.192,.803,3.119,.187,.114)
        for s in (-1.,1.):
            a.block(87,NUT,.0,s*.561,.711,3.093,.067,.121)
            a.block(87,c,.0,s*.542,.461,2.949,.05,.384)
            for v in (-1.,1.):
                a.block(m,c,s*1.376,v*.46,.371,.132,.135,.769)
                a.block(91,CHAR,s*1.376,v*.46,.045,.183,.178,.105)
        return a
    solid(q,('porters',style),stand,x,y,.0,yaw,dry=dry)

def market_table(q,x,y,yaw,goods,style=0,scale=False,wet=False):
    t=q.shift(x,y,theta=yaw)
    table(t,.0,.0,style=style,dry=not wet)
    for i in range(4):
        for j in range(2):
            if i==3 and scale and not j:continue
            u=(i-1.5)*.77;v=(j-.5)*.552
            g=goods[(i+2*j)%len(goods)]
            fruit_tray(t,u,v,.861,g,dry=not wet)
    if scale:balance(t,1.162,-.207,.861)

def striped_cover(q,x,y,yaw,style=0,height=2.94):
    # A shallow awning with a separate front valance and tie blocks.
    def make():
        a=Shape()
        c=(SHED_RED,PINE,RIVER,OCHRE,PLUM)[style%5]
        for s in (-1.,1.):
            for v in (-1.,1.):
                h=height+.199*v
                a.drum(81,SLATE,s*1.713,v*1.172,-.036,.162,.237,10)
                a.drum(91,DARK,s*1.713,v*1.172,.112,.048,h-.111,8)
                a.strut(91,DARK,(s*1.713,v*1.172,h-.662),(s*1.172,v*1.172,h-.084),.044)
            a.strut(91,DARK,(-1.856,s*1.172,height+.199*s-.058),(1.856,s*1.172,height+.199*s-.058),.086)
        for i in range(13):
            u=(i-6.)*.306
            co=CREAM if i%2==0 else c
            a.strut(86,co,(u,-1.582,height-.272),(u,1.537,height+.262),.306,.071)
            a.block(86,co,u,-1.551,height-.383,.306,.05,.219)
            a.pole(-86,co,(u,-1.541,height-.487),(u,-1.583,height-.487),.151,n=10)
        a.block(-110,LAMP,.0,.693,height-.016,2.,.136,.121)
        a.block(91,CHAR,.0,.693,height+.051,2.089,.186,.092)
        return a
    solid(q,('stripe',style,height),make,x,y,.0,yaw)

def hamper(q,x,y,z=.0,k=0,yaw=0.):
    def basket():
        a=Shape()
        a.lathe(87,ASH,(.0,.0,.0),[(.012,.0),(.213,.0),(.341,.511),(.349,.55),(.319,.55),(.191,.037),(.004,.035)],14)
        for z in (.06,.184,.29,.471,.54):
            r=.216+z*.25
            a.lathe(-87,CEDAR,(.0,.0,z),[(r,-.017),(r+.009,.0),(r,.017)],14)
        for i in range(12):
            t=2*pi*i/12
            a.strut(-87,NUT,(.215*cos(t),.215*sin(t),.02),(.354*cos(t),.354*sin(t),.531),.017)
        if k:
            for i in range(11):
                t=pi*.644*i
                u=.197*cos(t);v=.197*sin(t)
                a.globe(-86,(LEAF,PEAR,APPLE,ORANGE)[k%4],(u,v,.501+.041*(i%3)),.086,7,1.11,4)
            a.globe(-86,STRAW,(.0,.0,.486),.178,8,.76,4)
        return a
    solid(q,('basket',k),basket,x,y,z,yaw)

