"""Close fittings for the island's trading counters. The trays, lamps and
frames stay on the stationary room page. Products stay on the short-range page.
"""
from fittings import *
from ergonomics import Graphite,Alloy,Black,tube,lcd_panel
from circulation import legend

def apple(g,x,y,a,kind):
    # Flat blossom scar, five broad lobes and a depressed socket for the stalk.
    col=[(.716,.137,.052),(.488,.569,.106),(.946,.476,.114),(.657,.192,.08)][kind]
    scale=.873+.072*cos(2.7*a)
    start=g.start(22)
    prev=[]
    for radius,z in [(.023,.003),(.053,.017),(.071,.063),(.067,.101),(.046,.124),(.022,.122),(.009,.111)]:
        ring=[]
        for j in range(10):
            t=j*pi/5+a
            w=scale*radius*(1+.053*cos(5*t+.37))
            ring.append((x+w*cos(t),y+w*sin(t),1.146+z*scale+.0038*cos(5*t)))
        if prev:
            for j in range(10):
                g.face(22,col,[prev[j-1],prev[j],ring[j],ring[j-1]])
        else:g.face(22,col,ring[::-1])
        prev=ring
    g.face(22,col,ring)
    g.curve(22,start,.24)
    tip=(x+.013*cos(a),y+.019*sin(a),1.146+.146*scale)
    g.beam(4,cedar,(x,y,1.146+.108*scale),tip,.005,.006)
    if kind in (0,1) and cos(a)>.34:
        g.face(23,(.165,.34,.07),[tip,(x+.027,y+.024,tip[2]+.012),(x+.047,y+.012,tip[2]+.015),(x+.026,y+.002,tip[2])])

def loaf(g,x,y,a):
    height=1.148
    tone=(.844,.466,.17)
    start=g.start(23)
    previous=None
    for v in (-.181,-.142,-.081,-.024,.026,.081,.14,.181):
        # Each end is pinched. A lightly flattened base keeps the bread on the tray.
        factor=np.sqrt(1.-(v/.19)**2)
        cuts=.014 if v in (-.081,.026) else 0.
        ring=[]
        for j in range(12):
            t=j*pi/6
            u=.089*factor*cos(t)
            z=height+max(0.,.049+.075*factor*sin(t)-cuts*max(0.,sin(t)))
            ring.append((x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),z))
        if previous:
            for j in range(12):
                col=(.941,.671,.323) if j in (2,3,4,5) and cuts else tone
                g.face(23,col,[previous[j-1],ring[j-1],ring[j],previous[j]])
        else:g.face(23,tone,ring)
        previous=ring
    g.face(23,tone,previous[::-1])
    g.curve(23,start,.49)

def catch(g,x,y,i):
    # Fish laid on one side with a narrow caudal peduncle and a forked tail.
    sign=(-1)**i
    col=[(.148,.341,.404),(.26,.379,.415),(.24,.327,.334)][i%3]
    start=g.start(22)
    zv=1.2
    prev=[]
    for v,w,h,z in [(-.212,.012,.007,.001),(-.169,.045,.027,0),(-.107,.061,.046,.0),(-.058,.068,.052,.0),
                    (.056,.045,.033,.001),(.123,.019,.019,.005),(.157,.012,.009,.009)]:
        ring=[]
        for j in range(10):
            a=j*pi/5
            ring.append((x+w*cos(a),y+v*sign,zv+z+h*sin(a)))
        if prev:
            for j in range(10):
                hue=(.759,.771,.666) if j in (4,5,6) else col
                g.face(22,hue,[prev[j-1],ring[j-1],ring[j],prev[j]])
        else:g.face(22,col,ring)
        prev=ring
    g.face(22,col,prev[::-1])
    g.curve(22,start,.41)
    for s in (-1,1):
        g.face(22,col,[(x,y+.141*sign,zv+.01),(x+s*.053,y+.213*sign,zv+.019),
                       (x+s*.019,y+.19*sign,zv+.006),(x,y+.19*sign,zv+.006)],normal=(0,0,1))
    lathe(g,22,Ink,(x+.019,y-.161*sign,zv+.024),[(.012,0),(.009,.01),(0,.011)],7)
    g.face(22,Sea,[(x+.017,y-.079*sign,zv+.045),(x+.067,y+.004*sign,zv+.016),
                   (x+.058,y-.05*sign,zv+.034)],normal=(0,0,1))

def jar(g,x,y,qty):
    color=(.909,.762,.468) if qty%2 else (.511,.351,.154)
    h=[.19,.21,.17][qty%3]
    lathe(g,26,color,(x,y,1.146),[(.065,0),(.078,.014),(.078,h),(.057,h+.029),(.057,h+.042)],10)
    lathe(g,20,Teal,(x,y,1.146+h+.026),[(.064,0),(.063,.037),(.052,.042),(0,.042)],10)
    lathe(g,22,Paper,(x,y,1.203),[(.079,0),(.079,.081)],10)

def goods(r,trade):
    g,b=r.fixed,r.close
    if trade==2:
        # Ticket desks have two schedules with hinged stands and a counter base.
        for i,x in enumerate((-2.5,-1.51)):
            g.box(20,Graphite,(x,.879,1.689),(.837,.081,.498))
            g.box(26,Black,(x,.835,1.689),(.799,.014,.451))
            g.box(20,Alloy,(x,.943,1.689),(.226,.133,.178))
            tube(g,20,Alloy,(x,.997,1.103),(x,.997,1.793),.046)
            lathe(g,20,Graphite,(x,.997,1.041),[(.151,0),(.157,.039),(.047,.079)],10)
            lcd_panel(r.at(x,.824),1.692,.774,.43,2 if i else 10)
            for j in (-1,1):
                b.box(26,Ink,(x+j*.239,.921,1.717),(.111,.011,.185))
        return
    if trade not in (0,1,4,5):return
    for j,x in enumerate((-2.83,-1.95,-1.07,-.19)):
        for a in [-1,0,1]:
            u=x+.228*a
            if trade==4:loaf(b,u,.777,.061*sin(a+j*3))
            elif trade==1:catch(b,u,.778,a+j+1)
            else:
                for i in (-1,1):
                    if a==0 and i==1 and j==2:continue
                    v=.78+i*.106+.021*cos(a+j)
                    if trade==0:apple(b,u+.027*sin(i+a*2+j),v,i*1.83+a*2.7+j*.69,j)
                    else:jar(b,u,v,a+j+i)
        b.box(20,Alloy,(x,.479,1.146),(.311,.017,.129))
        legend(b,{0:12,1:13,4:14,5:15}[trade],x,.468,1.149,.289)
    if trade==1:
        for x in (-2.83,-1.95,-1.07,-.19):
            b.box(22,(.629,.738,.761),(x,.777,1.157),(.744,.498,.041))
    else:
        for x in (-2.83,-1.95,-1.07,-.19):
            for s in (-1,1):
                b.box(4,Ash,(x+s*.347,.782,1.176),(.038,.506,.099))
