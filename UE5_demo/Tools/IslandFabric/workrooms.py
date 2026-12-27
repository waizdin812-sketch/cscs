"""Fit-out kits for office floors, shops and public interiors. Local approach is from -Y."""
from fittings import *

def spun_chair(r,hue):
    a,d=r.fixed,r.close
    lathe(a,20,iron,(0,0,0),[(.142,.058),(.083,.147),(.042,.148),(.038,.323),(.131,.378)],8)
    for i in range(5):
        c,s=cos(2*pi*i/5),sin(2*pi*i/5)
        a.beam(20,iron,(0,0,.143),(.291*c,.291*s,.079),.048,.042,(0,0,1))
        lathe(d,26,Ink,(.291*c,.291*s,0),[(.036,.005),(.043,.044),(.033,.071)],6)
    padded(a,hue,(0,0,.435),(.549,.54,.143),.015)
    padded(a,hue,(0,-.264,.781),(.511,.141,.674),tilt=.126)
    a.beam(20,iron,(0,-.042,.35),(0,-.326,.482),.084,.049,(1,0,0))
    a.beam(20,iron,(0,-.315,.468),(0,-.363,.88),.073,.034,(1,0,0))
    for s in [-1,1]:
        d.box(20,iron,(s*.268,-.05,.524),(.031,.053,.274))
        d.box(26,Ink,(s*.273,-.046,.65),(.052,.268,.043))

def shelf(r,width=2.685,h=2.284,stock='archive'):
    a,b=r.fixed,r.close
    x0=width/2-.032
    a.box(4,cedar,(0,.216,h/2),(width,.057,h))
    n=int(width/.71)+1
    span=(width-.065)/n
    for j in range(n+1):a.box(6,Oak,(-x0+span*j,0,h/2),(.055,.481,h))
    count=4 if h<1.91 else 5
    rise=(h-.16)/count
    for i in range(count+1):
        z=.129+i*rise
        a.box(6,Ash,(0,0,z),(width,.512,.05))
        if i==count:break
        for j in range(n):
            x=-x0+(j+.5)*span
            c=[Felt,Bone,Clay,Teal,Paper][(i+3*j)%5]
            if stock=='tea':
                for u in [-.139,.117]:
                    lathe(b,22,c,(x+u,0,z+.026),[(.091,0),(.086,.205),(.058,.245),(.062,.26),(0,.26)],7)
            elif stock=='store':
                b.box(4,c,(x,0,z+.144),(span-.123,.377,.227))
                b.box(22,Bone,(x-.036,-.193,z+.15),(.186,.012,.072))
            elif stock=='book':
                # Different height groupings follow binding format. Use the actual book-spine atlas.
                shelf_books(b,x,span-.093,z+.025,i*n+j)
            elif i<3 or j%2:
                for k in range(4):
                    u=x+(k-1.5)*(span-.102)/4.
                    b.box(23,Felt if k==0 else c,(u,.001,z+.188),((span-.131)/4,.348,.318),omit=(-3,2))
                    b.box(22,Paper,(u,-.177,z+.243),(.069,.01,.101),omit=(-3,2))
            else:
                b.box(23,Canvas,(x,.012,z+.127),(span-.129,.335,.213))
                b.box(9,iron,(x,-.17,z+.128),(.118,.029,.042))
def shelf_books(b,x,span,base,series):
    n=7
    for k in range(n):
        index=238+(series*3+k)%12
        u=index%8/8;v=index//8/32
        w=span/n
        h=(.271,.32,.306,.313,.238)[(k+series)%5]
        left=x-span/2+w*k
        b.box(23,[Teal,Night,Clay][k%3],(left+w/2,.0,base+h/2),(w-.006,.324,h),omit=(-3,2))
        b.face(29,Paper,[(left+.003,-.164,base),(left+w-.003,-.164,base),(left+w-.003,-.164,base+h),(left+.003,-.164,base+h)],
               [(u+.122,v+.001),(u+.122,v+.030),(u+.001,v+.030),(u+.001,v+.001)],(0,-1,0))

def ceiling(d,h,x=0,y=0,span=2.29):
    for s in [-1,1]:
        d.box(9,zinc,(x+s*span*.354,y,h-.18),(.025,.025,.355))
    d.box(20,iron,(x,y,h-.375),(span,.19,.078))
    d.box(12,(.85,.875,.817),(x,y,h-.421),(span-.103,.151,.022))

def gallery(r,width,art=0):
    g,b=r.fixed,r.close
    g.box(3,Bone,(0,1.538,1.428),(width,.174,2.856))
    for i in [-1,1]:
        x=i*width*.228
        # Flat storage drawer below the architectural section model.
        g.box(0,stone,(x,.614,.479),(width*.323,.714,.954))
        g.box(6,Ash,(x,.614,.984),(width*.366,.789,.06))
        for j in range(3):
            u=x+(j-1)*.206
            h=(.272,.428,.631,.309)[(j+art+(1 if i==1 else 0))%4]
            b.box(0,Paper,(u,.634,1.012+h*.5),(.17,.326,h))
        b.box(20,iron,(x,1.407,1.931),(width*.397,.092,1.443))
        b.box(22,Paper,(x,1.356,1.931),(width*.364,.054,1.334))
        for j in range(4):b.box(6,Oak,(x-.28+j*.181,1.308,1.96),(.118,.1,.4+.107*((j+art)%4)))

def welcome(r,clinic=False):
    g,b=r.fixed,r.close
    body=Teal if clinic else Oak
    # The accessible end is lower, leaving a view to the seated receptionist.
    g.box(0,iron,(0,0,.068),(3.53,.721,.136))
    g.box(6,body,(0,.0,.428),(3.694,.768,.626))
    g.box(0,Bone,(0,-.02,.774),(3.813,.923,.066))
    g.box(6,body,(-.54,-.423,.938),(2.643,.083,.312))
    g.box(0,Paper,(-.54,-.409,1.113),(2.755,.376,.065))
    g.box(0,Bone,(-1.839,-.091,.578),(.12,.936,1.071))
    for j in range(12):
        b.box(4,cedar,(-1.66+.199*j,-.406,.426),(.105,.047,.576),omit=(2,))
    b.box(12,Light,(-.544,-.459,.691),(2.607,.035,.021))
    screen(r.at(-.64,.109,pi),.811,3)
    spun_chair(r.at(-.507,.864,pi+.088),Felt)
    cupboard(r.at(.983,.94,pi*.5),1.091,.46,.743,2,Ash)
    book(b,1.507,-.02,.815,Teal)
    mug(b,1.193,.221,.813)
    # Clear stand for the queue and a counter-height illuminated sign.
    for x in [-1.347,.203]:
        lathe(g,9,zinc,(x,-1.619,0),[(.17,.012),(.132,.06),(.03,.073),(.029,.918),(.056,.89),(.055,.954),(0,.955)])
    b.box(23,Felt,(-.572,-1.62,.854),(1.55,.023,.077))
    for k in (-1,1):
        lathe(b,22,Bone,(-1.053+k*.236,-.411,1.147),[(.052,0),(.061,.127),(.028,.169),(.031,.211),(0,.212)],8)

def deskbank(r,one=False):
    """The privacy screen is supported on the service tray between the desks."""
    g,b=r.fixed,r.close
    n=1 if one else 2
    width=1.445*n
    for s in (-1,1):
        for j in range(n):
            x=(j-(n-1)*.5)*1.445
            work=r.at(x,s*.415,pi if s==1 else 0)
            w,d=work.fixed,work.close
            w.box(6,Ash,(0,0,.754),(1.437,.775,.051))
            for a in (-1,1):
                w.box(20,iron,(a*.645,0,.373),(.062,.069,.721))
                w.box(20,iron,(a*.645,0,.033),(.076,.669,.061))
            d.box(20,iron,(0,.257,.686),(1.369,.22,.081))
            screen(work,.784,j+(2 if s==1 else 0))
            spun_chair(work.at(.12 if j else -.034,-.764,(-.112 if j else .09)*s),Sea if j else Felt)
            if j==0:book(d,-.50,.084,.782,Clay,.183,.243,.032)
            else:mug(d,.571,.28,.78,Felt)
            if j and s>0:tasklight(d,-.634,.226,.782,iron)
    g.box(23,Felt,(0,0,1.041),(width,.051,.695))
    b.box(9,zinc,(0,0,1.397),(width,.062,.035))

def glassline(r,length,top=2.79):
    a,d=r.fixed,r.close
    divisions=max(2,round(length/1.01))
    # Framed panels between jambs. Each glass pane has its own reveal and clear collision.
    for k in range(divisions+1):
        x=-length*.5+k*length/divisions
        a.box(20,iron,(x,0,top/2),(.047,.094,top))
        if k==divisions:break
        y=x+length/divisions
        a.face(18,Glass,[(x+.02,0,.12),(y-.02,0,.12),(y-.02,0,top-.059),(x+.02,0,top-.059)],normal=(0,-1,0))
    for z in [.083,top-.053]:
        a.box(20,iron,(0,0,z),(length,.084,.103))
    d.box(23,Paper,(0,-.014,1.148),(length,.014,.055))
    d.box(23,Bone,(0,.014,1.148),(length,.014,.055))

def meeting(r,wide=True):
    a,b=r.fixed,r.close
    # Clear width 4.7 m. A board in reach of the presenter and a side entrance at the return.
    if wide:
        glassline(r.at(0,2.21),4.936)
        glassline(r.at(2.44,.792,pi*.5),2.86)
        a.box(3,white,(-2.438,.001,1.392),(.105,4.392,2.784))
        a.box(20,iron,(-2.369,0,1.623),(.079,2.317,1.331))
        screen_insert(r.at(-2.308,0,pi*.5),1.608,2.18,1.215,2)
        b.box(9,zinc,(-2.285,.0,.909),(.163,2.249,.06))
    length=2.978 if wide else 2.286
    table(r,length,1.11,.764,Oak)
    for s in (-1,1):
        for j in (-1,0,1):
            x=j*length*.319
            chair(r.at(x,s*.875,pi if s>0 else 0),Oak,Felt)
            if j==s:mug(b,x+.147,s*.308,.77)
            if j<0:book(b,x,s*.277,.769,Night)
    b.box(9,iron,(0,0,.771),(.593,.176,.023))
    for i in [-1,1]:b.box(26,Ink,(i*.144,.0,.789),(.159,.111,.013))

def screen_insert(r,z,w,h,index):
    slot=250+index%6
    u=slot%8/8;v=slot//8/32
    r.close.face(29,white,[(-w/2,0,z-h/2),(w/2,0,z-h/2),(w/2,0,z+h/2),(-w/2,0,z+h/2)],
        [(u+.001,v+.030),(u+.124,v+.030),(u+.124,v+.001),(u+.001,v+.001)],(0,-1,0))

def lounge(r):
    sofa(r.at(0,1.37),Clay,2.275)
    for s in [-1,1]:sofa(r.at(s*1.46,-.25,-s*pi*.5),Felt,.9)
    table(r.at(0,.04),1.379,.689,.412,Ash)
    mug(r.close,.472,.165,.413,Teal)
    book(r.close,-.34,-.078,.413,Clay)
    r.fixed.box(23,Canvas,(0,.18,.021),(3.365,2.435,.027),omit=(-3,))

def private_office(r):
    glassline(r.at(0,1.824),4.)
    glassline(r.at(-1.979,.419,pi*.5),2.819)
    table(r.at(-.135,0,pi),2.169,.902,.777,Oak,True)
    screen(r.at(-.287,-.084,pi),.779,2)
    mug(r.close,.627,.139,.779)
    tasklight(r.close,-1.037,.183,.78)
    spun_chair(r.at(.046,.969,pi+.153),Felt)
    for i in [-1,1]:chair(r.at(i*.65,-.851),Oak,Clay)
    cupboard(r.at(1.626,.233,-pi*.5),1.961,.45,.894,3,Ash)
