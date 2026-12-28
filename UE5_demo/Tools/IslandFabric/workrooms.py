"""Fit-out kits for office floors, shops and public interiors. Local approach is from -Y."""
from fittings import *
from ergonomics import task_seat as spun_chair, island_table, lcd_panel as screen_insert

def deskbank(r,one=False):
    island_table(r,style=1,one=one)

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
    r.at(width*.215,-.264).post('review',1)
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
    # Open on the clerk side under the terminal. The legs fit into the
    # 1.18 m clear bay between the two service pedestals.
    for left,right in ((-1.847,-1.221),(-.041,1.847)):
        x=(left+right)*.5
        g.box(0,iron,(x,0,.068),(right-left-.052,.721,.136))
        g.box(6,body,(x,0,.428),(right-left,.768,.626))
    g.box(6,body,(-.631,-.321,.41),(1.18,.126,.662))
    g.box(0,Bone,(0,-.02,.774),(3.813,.923,.066))
    g.box(6,body,(-.54,-.423,.938),(2.643,.083,.312))
    g.box(0,Paper,(-.54,-.409,1.113),(2.755,.376,.065))
    g.box(0,Bone,(-1.839,-.091,.578),(.12,.936,1.071))
    for j in range(12):
        b.box(4,cedar,(-1.66+.199*j,-.406,.426),(.105,.047,.576),omit=(2,))
    b.box(12,Light,(-.544,-.459,.691),(2.607,.035,.021))
    screen(r.at(-.64,.109,pi),.811,16 if clinic else 3)
    spun_chair(r.at(-.628,.772,pi).post('receive'),Felt)
    cupboard(r.at(.983,.94,pi*.5),1.091,.46,.743,2,Ash)
    book(b,1.507,-.02,.815,Teal)
    mug(b,1.193,.221,.813)
    # Clear stand for the queue and a counter-height illuminated sign.
    for x in [-1.347,.203]:
        lathe(g,9,zinc,(x,-1.619,0),[(.17,.012),(.132,.06),(.03,.073),(.029,.918),(.056,.89),(.055,.954),(0,.955)])
    b.box(23,Felt,(-.572,-1.62,.854),(1.55,.023,.077))
    for k in (-1,1):
        lathe(b,22,Bone,(-1.053+k*.236,-.411,1.147),[(.052,0),(.061,.127),(.028,.169),(.031,.211),(0,.212)],8)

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
            seat=r.at(x,s*.935,pi if s>0 else 0)
            if j==0 or (j==1 and s<0):seat.post('discuss' if j==0 and s<0 else 'listen',int(j!=0))
            chair(seat,Oak,Felt)
            if j==s:mug(b,x+.147,s*.308,.77)
            if j<0:book(b,x,s*.277,.769,Night)
    b.box(9,iron,(0,0,.771),(.593,.176,.023))
    for i in [-1,1]:b.box(26,Ink,(i*.144,.0,.789),(.159,.111,.013))

def lounge(r):
    sofa(r.at(0,1.37),Clay,2.275)
    r.at(.359,1.258,pi-.128).post('break',2)
    for s in [-1,1]:sofa(r.at(s*1.46,-.25,-s*pi*.5),Felt,.9)
    table(r.at(0,.04),1.379,.689,.412,Ash)
    mug(r.close,.472,.165,.413,Teal)
    book(r.close,-.34,-.078,.413,Clay)
    r.fixed.box(23,Canvas,(0,.18,.021),(3.365,2.435,.027),omit=(-3,))

def private_office(r):
    glassline(r.at(0,1.824),4.)
    glassline(r.at(-1.979,.419,pi*.5),2.819)
    table(r.at(-.135,0,pi),2.169,.902,.757,Oak,True)
    screen(r.at(-.287,-.003,pi),.757,2)
    mug(r.close,.627,.139,.758)
    tasklight(r.close,-1.037,.183,.758)
    spun_chair(r.at(-.275,.66,pi).post('type'),Felt)
    for i in [-1,1]:chair(r.at(i*.65,-.851),Oak,Clay)
    cupboard(r.at(1.626,.233,-pi*.5),1.961,.45,.894,3,Ash)
