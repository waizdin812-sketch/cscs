"""Ridge R-7 reflex housing. Cross sections run along camera X, in metres."""
from math import cos,sin,pi
from PIL import Image,ImageDraw,ImageFont
import numpy as np

def sight(gun,mat,out):
    mat('Gasket',(.006,.007,.008),rough=.78)
    mat('Parker',(.025,.029,.032),rough=.46,metal=True)
    mat('Engraving',(.38,.36,.31),rough=.66)
    mat('Optical',(.014,.10,.135),opacity=.088)
    mat('LED',(.86,.065,.009),lit=True)
    def profile(y,z,w,h,r):
        result=[]
        for j in range(4):
            for k in range(10):
                t=(j+k/9)*pi/2
                result.append((y+(w-r)*(1 if j in (0,3) else -1)+r*cos(t),
                               z+(h-r)*(1 if j<2 else -1)+r*sin(t)))
        return result
    def join(x,a,X,b,key):
        for i in range(len(a)):
            j=(i+1)%len(a)
            v=i/len(a)
            gun.face([(x,*a[i]),(x,*a[j]),(X,*b[j]),(X,*b[i])],key,
                     [(v,0),(v+.025,0),(v+.025,1),(v,1)],True)
    def cap(x,a,key):
        y=sum(p[0] for p in a)/len(a)
        z=sum(p[1] for p in a)/len(a)
        for i,p in enumerate(a):
            gun.face([(x,y,z),(x,*a[i-1]),(x,*p)],key)
    def rim(x,X,z,w,h,r,wall,key,y=0,solid=False):
        inner=profile(y,z,w-wall,h-wall,max(.0003,r-wall))
        outer=profile(y,z,w,h,r)
        s=min(wall*.27,.00125)
        lip=profile(y,z,w-s,h-s,r-s)
        join(x,inner,x,lip,key)
        join(x,lip,x+s,outer,key)
        join(x+s,outer,X,outer,key)
        join(X,outer,X,inner,key)
        join(X,inner,x,inner,'Gasket')
        if solid:cap(x+.0001,inner,key)
        return inner
    # A single rolled hood with inset seals replaces the disconnected tube corners.
    rim(.180,.236,.003,.036,.032,.015,.0046,'Graphite')
    rim(.181,.187,.003,.032,.028,.012,.0015,'Parker')
    rim(.186,.211,.003,.031,.027,.011,.0018,'Gasket')
    lens=rim(.210,.219,.003,.030,.026,.010,.0014,'Blued')
    cap(.211,lens,'Optical')
    rim(.176,.252,-.032,.040,.012,.006,.003,'Parker',solid=True)
    rim(.162,.241,-.025,.035,.014,.008,.003,'Graphite',solid=True)
    rim(.159,.166,-.025,.029,.010,.006,.0019,'Gasket',solid=True)
    rim(.153,.266,-.046,.038,.007,.003,.0018,'Grip',solid=True)
    for s in [-1,1]:
        y=s*.016
        rim(.157,.161,-.025,.009,.007,.004,.0015,'Parker',y,True)
        gun.box((.1567,y,-.025),(.0005,.007,.00085),'Engraving')
        if s<0:gun.box((.1567,y,-.025),(.0005,.00085,.007),'Engraving')
        for z in (-.038,-.016):
            for r,dx,key,n in [(.0045,0,'Gasket',24),(.0037,.0006,'Parker',24),(.0019,.001,'Grip',6)]:
                gun.tube((.164,s*.031,z),(.161-dx,s*.031,z),r,key,n)
        for rad,y1,y2,m in [(.012,.033,.041,'Graphite'),(.009,.041,.044,'Parker'),(.007,.044,.045,'Grip')]:
            gun.tube((.205,s*y1,-.009),(.205,s*y2,-.009),rad,m,36)
        for i in range(32):
            t=i*pi/16
            gun.tube((.205+.012*cos(t),s*.036,-.009+.012*sin(t)),(.205+.012*cos(t),s*.041,-.009+.012*sin(t)),.00065,'Grip',6)
        gun.tube((.193,s*.034,-.017),(.193,s*.034,.012),.003,'Graphite')
        for j in range(9):
            gun.box((.17+j*.008,s*.037,-.041),(.003,.004,.005),'Parker')
    gun.tube((.156,0,-.025),(.155,0,-.025),.0028,'Gasket')
    gun.tube((.155,0,-.025),(.154,0,-.025),.0013,'LED')
    # Worn inset identification plate, with a narrow rim.
    im=Image.new('RGB',(1024,126),(29,33,35))
    draw=ImageDraw.Draw(im)
    draw.rounded_rectangle((5,5,1019,120),radius=22,outline=(84,88,89),width=3)
    draw.text((50,23),'R7    /    RX-03       04   72861',font=ImageFont.truetype('/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',59),fill=(161,163,154))
    a=np.asarray(im).astype(float)
    a+=np.random.default_rng(9).normal(0,12,(126,1024,1))
    Image.fromarray(a.clip(0,255).astype('uint8')).resize((1024,128)).save(out/'Plate.png')
    mat('Plate',diff='Plate.png',rough=.59)
    gun.face([(.1528,.027,-.0494),(.1528,-.027,-.0494),(.1528,-.027,-.0426),(.1528,.027,-.0426)],'Plate')
