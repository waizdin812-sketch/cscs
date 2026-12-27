"""Shop-window display, open terrace and roof drainage in the local street frame."""
from fittings import *
from ergonomics import tube,Powder,Graphite,Alloy,Black,lcd_panel
from circulation import legend
from goods import apple,loaf,jar
from homelife import long_seat

def shop_window(room,trade):
    x=-3.467 if trade<4 else -3.283
    r=room.at(x,-3.424)
    g,b=r.fixed,r.close
    if trade==2:
        # A station map in a clamped pavement-facing display. Rear access
        # for the agent is inside the glass, beyond the waiting seats.
        for s in (-1,1):
            g.box(20,iron,(s*.532,0,.92),(.077,.085,1.84))
            g.box(20,Alloy,(s*.532,0,.041),(.229,.383,.071))
        g.box(20,Graphite,(0.,0.,1.52),(1.367,.186,.852))
        g.box(26,Black,(0.,-.091,1.52),(1.302,.044,.747))
        lcd_panel(r.at(0,-.116),1.52,1.247,.706,10)
        for i in range(3):b.box(20,Steel,(0,.108,1.63+.041*i),(.628,.028,.022))
    elif trade in (0,1,4,5):
        # Shelves open into the shop. The display faces the street.
        wet=trade==1
        paint=Alloy if wet else Oak
        m=20 if wet else 4
        for s in (-1,1):
            for t in (-1,1):
                g.box(m,paint,(s*.691,t*.241,.479),(.069,.071,.955))
            g.box(m,paint,(s*.689,.0,.379),(.073,.536,.058))
        for k in range(2 if not wet else 1):
            z=.391+.501*k
            g.box(m,paint,(0.,.0,z),(1.491,.583,.069))
            b.box(m,paint,(0.,-.299,z+.036),(1.521,.034,.115))
            b.box(20,iron,(-.379,-.327,z+.044),(.269,.015,.104))
            legend(b,{0:12,1:13,4:14,5:15}[trade],-.379,-.338,z+.045,.24)
            tray=r.at(z=z+.036-1.148)
            for i in range(5):
                u=.271*(i-2)
                if trade==0:apple(tray.close,u,-.119,.863*i+k,(i+k)%4)
                if trade==4:loaf(tray.close,u,.008,.121*sin(i))
                if trade==5:jar(tray.close,u,-.086,i+k)
        if wet:
            # Insulated ice box over the drain. Sliding glass panels retract
            # into separate tracks, with the motor under the side return.
            g.box(20,Paper,(0.,.0,.612),(1.493,.593,.371))
            g.box(20,Sea,(0.,-.309,.637),(1.312,.04,.114))
            for s in (-1,1):
                g.box(20,Steel,(s*.711,.0,1.016),(.078,.567,.547))
                b.box(20,Steel,(0.,s*.257,1.243),(1.46,.046,.069))
                b.box(18,Glass,(s*.364,0.,1.284+s*.008),(.749,.524,.012))
            g.face(19,Glass,[(-.68,-.262,.784),(.68,-.262,.784),(.68,-.262,1.243),(-.68,-.262,1.243)],normal=(0,-1,0))
            for i in range(5):b.box(20,Graphite,(.526,-.305,.452+i*.024),(.114,.019,.011))
    elif trade==6:
        table(r,1.416,.692,.846,Ash)
        for i in (-1,1):
            mug(b,i*.394,-.086,.853,Clay)
        lathe(g,22,Teal,(0.,0.,.85),[(.143,0),(.176,.079),(.163,.156),(.093,.196),(.072,.229),(.055,.215),(0,.214)])
        tube(b,22,Teal,(.095,0.,.889),(.249,0.,1.081),.046)
        tube(b,22,Teal,(-.112,0.,.93),(-.19,0.,1.18),.012)
        tube(b,22,Teal,(.111,0.,.99),(.093,0.,1.18),.012)
        b.beam(4,Oak,(-.19,0.,1.18),(.093,0.,1.18),.048,.038)
    elif trade==3:
        long_seat(r,1.577)
        for j in range(3):
            for i in range(j+1):
                b.box(4,Ash,(j*.513-.51,.0,.481+.074*i),(.425,.378,.067))
    else:cycle(r)

def cycle(r):
    # A serviced bicycle held upright by its rear axle.
    a,b=r.fixed,r.close
    for x in (-.483,.525):
        def hoop(m,tone,radius,t):
            beg=a.start(m)
            prev=[]
            for i in range(25):
                p=i*pi/12
                ring=[]
                for j in range(6):
                    z=j*pi/3
                    v=radius+t*cos(z)
                    ring.append((x+v*cos(p),t*sin(z),.327+v*sin(p)))
                if prev:
                    for k in range(6):a.face(m,tone,[prev[k-1],prev[k],ring[k],ring[k-1]])
                prev=ring
            a.curve(m,beg,.32)
        hoop(26,Black,.301,.026)
        hoop(9,Alloy,.271,.011)
        tube(a,9,Alloy,(x,-.057,.327),(x,.057,.327),.026)
        for j in range(16):
            a0=j*pi/8
            b.beam(9,zinc,(x,.046*(-1)**j,.327),(x+.274*cos(a0),0.,.327+.274*sin(a0)),.005,.005)
    head=(.372,0.,.821)
    seat=(-.194,0.,.765)
    crank=(-.067,0.,.311)
    for p,q in [(seat,head),(head,crank),(crank,seat),(head,(.35,0,.917))]:
        tube(a,20,Clay,p,q,.021)
    for y in (-.049,.049):
        for p,q in [(seat,(-.483,y,.327)),(crank,(-.483,y,.327)),(head,(.525,y,.327))]:
            tube(a,20,Clay,p,q,.014)
        a.beam(9,Graphite,(-.483,y,.327),(-.553,3*y,.013),.017,.02,(1,0,0))
    tube(a,9,Steel,(.352,-.272,.917),(.352,.272,.917),.016)
    tube(a,9,Steel,seat,(-.224,0.,.875),.019)
    padded(b,Ink,(-.206,0.,.878),(.226,.138,.049))
    tube(b,20,iron,(-.067,-.057,.311),(-.067,.057,.311),.084,12)
    for t in (-1,1):
        tube(b,26,Black,(.352,.176*t,.917),(.352,.277*t,.917),.023)
        b.beam(9,Steel,(-.067,.071*t,.311),(-.067+.146*t,.071*t,.254),.019,.02)
        b.box(20,iron,(-.067+.146*t,.115*t,.254),(.068,.111,.021))

def upper(f,w,h,trade,hand):
    # Collect the side terrace's scupper in a chased service stack. Its
    # return avoids the stairwell and is on the blank side of the shop.
    side=-hand
    for x,y,top in [(side*(w+.152),-2.209,h+3.482),(side*(w-.194),-5.341,h+.158)]:
        f.box(9,zinc,(x,y,top-.093),(.309,.23,.209))
        tube(f,9,Alloy,(x,y,top-.174),(x,y,.213),.052)
        for z in np.arange(.361,top-.239,1.873):
            # Attach to masonry at the back or the covered walkway's posts.
            f.box(20,Graphite,(x-side*.076,y,z),(.278,.127,.04))
        tube(f,9,zinc,(x,y,.237),(x+side*.196,y,.054),.052)
        f.box(0,stone,(x+side*.18,y,-.285),(.563,.367,.618),omit=(-3,))
    # Vary the balcony's protected working area with the use below.
    if trade in (4,6):
        dx=2.976*hand
        for s in (-1,1):
            u=dx+.99*s
            f.beam(20,iron,(u,-2.786,h+1.931),(u,-4.08,h+2.423),.061,.051,(1,0,0))
        f.beam(23,Teal if trade==6 else Clay,(dx,-2.745,h+2.769),(dx,-4.156,h+2.412),2.253,.049,(1,0,0))
    else:
        dx=2.12*hand
        for s in (-1,1):
            u=dx+.811*s
            f.box(20,iron,(u,-5.255,h+1.107),(.052,.052,1.551))
            f.beam(20,zinc,(u,-5.231,h+1.84),(u,-4.808,h+1.79),.04,.046,(1,0,0))
        for y in (-5.237,-4.849):
            tube(f,9,Steel,(dx-.831,y,h+1.818),(dx+.826,y,h+1.818),.019)
