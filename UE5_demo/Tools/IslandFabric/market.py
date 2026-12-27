"""Local trades shape the span, street entrance and customer side of the counter."""
from PIL import Image,ImageDraw,ImageFont
from village import *
from mesh import *

trades=[
    ('山货集市','HILLSIDE   PRODUCE','395347','f7e7c3'),
    ('海产行','FISH   MARKET','224756','ecf3e9'),
    ('客运站','COACH   STATION','244037','f8d396'),
    ('木作工坊','JOINERY','633b27','eee2ba'),
    ('面包房','BAKERY','8e4631','f7eacb'),
    ('日用品','GENERAL   STORE','25453f','efe5b0'),
    ('茶室','TEA   HOUSE','342f28','eccd8b'),
    ('修理铺','REPAIRS','8a392c','f5eee2')]
def lettering(pack,font):
    im=Image.new('RGB',(1024,1280))
    draw=ImageDraw.Draw(im)
    for j,(label,subtitle,bg,fg) in enumerate(trades):
        y=j*160
        draw.rectangle((0,y,1023,y+159),'#'+bg)
        draw.line([(20,y+22),(1003,y+22)],fill='#'+fg,width=2)
        draw.line([(20,y+139),(1003,y+139)],fill='#'+fg,width=2)
        draw.text((248,y+73),'  '.join(label),font=ImageFont.truetype(str(font),77),anchor='mm',fill='#'+fg)
        draw.text((730,y+77),subtitle,font=ImageFont.truetype(str(font),41),anchor='mm',fill='#'+fg)
    im.save(pack.out/'Shops.png')
def board(f,trade,x,y,z,w):
    h=w*.15625
    f.box(20,iron,(x,y,z),(w+.084,.149,h+.081))
    v=trade/8
    f.face(31,1.,[(x+u*w,y-.077,z+b*h) for u,b in [(.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5)]],
           [(0,v+.0006),(1,v+.0006),(1,v+.1244),(0,v+.1244)],(0,-1,0))

def produce(f,trade,x,y,ix):
    # Individual fruit in half-open wooden trays, a scored loaf or a tapered fish on ice.
    if trade==5:
        f.box(26,(.85,.748,.504),(x,y,1.211),(.182,.178,.269))
        f.box(20,iron,(x,y,1.36),(.154,.139,.035))
        return
    tint=(.732,.421,.174) if trade==4 else (.452,.566,.182) if x<-2 else (.698,.192,.093)
    if trade==1:tint=(.548,.652,.703)
    size=(.096,.105,.089) if trade!=1 else (.061,.185,.066)
    if trade==4:size=(.093,.128,.093)
    center=np.array([x,y,1.201+(.012 if ix==1 else 0)])
    rings=[]
    for k,r in enumerate([.635,1.,.712]):
        rows=[]
        for i in range(7):
            t=(i+.13*ix)*2*pi/7
            rows.append(center+np.array(size)*[r*cos(t),r*sin(t),(k-1)*.708])
        rings.append(rows)
    for a,b in zip(rings,rings[1:]):
        for j in range(7):
            f.face(26,tint,[a[j-1],a[j],b[j],b[j-1]])
    f.face(26,tint,rings[-1])

def stock(f,trade):
    # Containers sized to the actual shelf above each counter. No loose physics bodies.
    for ix,x in enumerate((-3.4,-1.8,-.2)):
        for j,z in enumerate((.17,.737,1.308,1.877)):
            if trade==2:continue
            if trade==3:
                for k in range(3):f.box(6,cedar,(x+.395,3.42,z+.05+.11*k),(.62-.05*k,.566,.099))
            else:
                f.box(6 if trade in (0,4) else 26,[(.63,.381,.193),(.23,.44,.49),stone,cedar][ix],(x+.395,3.4,z+.163),(.66,.511,.31))
                f.box(20,iron,(x+.395,3.137,z+.213),(.17,.021,.053))
    if trade in (0,1,4,5):
        for x in (-2.83,-1.95,-1.07,-.19):
            m=6 if trade!=1 else 26
            c=cedar if m==6 else (.29,.49,.61)
            f.box(m,c,(x,.78,1.097),(.806,.55,.102))
            for s in [-1,1]:
                f.box(m,c,(x,.78+.279*s,1.136),(.83,.027,.179))
                f.box(m,c,(x+.397*s,.78,1.136),(.033,.532,.18))
            for a in (-1,0,1):
                for b in ([0] if trade==1 else [-1,1]):
                    produce(f,trade,x+a*.228,.78+b*.123,a+b)
    if trade==2:
        bench(f,-2.28,3.13,0,3.14)
        for x in (-2.5,-1.51):
            f.box(20,iron,(x,.937,1.49),(.109,.093,.96))
            f.box(26,(.17,.19,.18),(x,.908,1.689),(.83,.096,.51))
            f.box(12,(.14,.43,.47),(x,.854,1.69),(.748,.015,.394))
    for x in (-2.84,.98):
        mount=3.76 if trade<4 else 3.28
        f.box(20,iron,(x,.83,(mount+2.52)/2),(.022,.022,mount-2.52))
        f.box(20,iron,(x,.83,2.517),(.94,.365,.081))
        f.box(12,(.92,.754,.58),(x,.83,2.46),(.911,.328,.04))

def hall(g,f,fit,w,d,h,trade):
    if trade==2:
        # Waiting hall with a low flat roof and cantilevered passenger canopy.
        g.box(0,white,(0,0,h+.12),(2*w+.67,9.13,.275))
        f.box(20,iron,(0,-4.49,h+.29),(2*w+.73,.119,.21))
        for s in (-1,1):
            f.beam(20,iron,(s*4.42,-4.209,h-.053),(s*4.42,-5.64,2.811),.084,.087,(1,0,0))
            f.box(0,stone,(s*(w-.135),-.6,h+.421),(.265,8.023,.404))
        bench(fit,3.39,-4.758,-.023,2.34)
    elif trade==1:
        # A salt-air shed has a continuous high light above a pair of sloped roofs.
        for s in (-1,1):
            g.beam(9,zinc,(s*(w+.67),0,h-.176),(s*1.057,0,h+1.126),2*d+1.17,.16)
            f.box(9,zinc,(s*(w+.62),0,h-.25),(.181,9.206,.218))
            g.box(18,glass,(s*1.077,0,h+1.58),(.048,8.06,1.02))
            for y in (-d,d):
                g.face(3,white,[(s*w,y,h),(s*1.08,y,h+1.14),(s*1.08,y,h)],normal=(0,y,0))
            for y in [-4,-2,0,2,4]:f.box(20,iron,(s*1.077,y,h+1.58),(.132,.126,1.01))
        for y in (-d,d):
            g.box(3,white,(0,y,h+1.03),(2.16,.18,2.06))
        # The weatherproof ridge is part of the building envelope. A vertical
        # navigation or rainfall trace through the clerestory must hit this cap.
        g.box(9,zinc,(0,0,h+2.11),(2.78,8.97,.169))
    else:
        truss(g,f,w,d,h,2.95 if trade==3 else 1.9,1 if trade==3 else 3,white)
        # Ridge vents under a hood. The gable above the principal entry is open to a louvred screen.
        for j in range(7):
            f.box(4,cedar,(0,-4.132,h+.188+.102*j),(1.687,.303,.062))
        for s in (-1,1):
            f.beam(4,cedar,(s*4.96,-4.155,h),(s*.825,-4.155,h+.81),.17,.132)
    board(f,trade,0,-4.229,3.452,4.13)
    # Folding shutters, jambs and the reveal of a wide public opening.
    for s in (-1,1):
        for j in range(3):
            f.box(20 if trade in (1,2) else 4,iron if trade in (1,2) else cedar,(2.094*s,-4.301-j*.134,1.246),(.156,.092,2.485))
        f.box(0,stone,(s*(w-.261),-4.19,.446),(.508,.372,.892))
    stock(fit,trade)
