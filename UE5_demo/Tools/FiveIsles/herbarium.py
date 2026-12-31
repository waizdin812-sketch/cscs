"""Procedural frond, branch, bark and herb source maps for the outlying islands.
All distances in the leaf drawings describe one branchlet. Rerun at 2x
sampling for the cook. No inputs from the city flora library are needed.
"""
import math
import random
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

# Albedo at the broadest part of a mature lamina in open shade. A warm
# second flush is drawn at the extremities, a separate vein down the midrib.
PIGMENT = [
 (52,88,70),(109,129,52),(97,129,59),(125,149,78),
 (69,101,44),(107,133,48),(98,127,42),(85,112,47),
 (73,108,54),(97,126,41),(50,100,60),(79,108,58),
 (47,83,58),(79,134,59),(66,94,57),(174,89,42),
 (106,134,49),(177,149,83),(125,125,53),(57,116,46),
 (128,140,49),(124,147,59),(101,142,81),(147,159,69),
]
SIZE=1024
def unit(deg):
    a=math.radians(deg)
    return np.array([math.sin(a),-math.cos(a)])

def rgb(c,v=1.):
    return tuple(max(2,min(255,round(x*v))) for x in c)

def normal(h,scale):
    h=cv2.GaussianBlur(h.astype('f4'),(5,5),.86)
    a,b=np.gradient(h*scale)
    n=np.stack((-b,a,np.ones_like(h)),axis=2)
    return np.clip(n*(127./np.linalg.norm(n,axis=2))[:,:,None]+128,0,255).astype('u1')

def noise(r,n,width,height=None):
    height=height or width
    # Low frequencies have continuity across tiled bark boundaries.
    a=r.normal(size=(height,width)).astype('f4')
    b=cv2.resize(np.pad(a,2,mode='wrap'),(n+4*(n//width),n+4*(n//height)),interpolation=cv2.INTER_CUBIC)
    return b[2*(n//height):2*(n//height)+n,2*(n//width):2*(n//width)+n]

class Drawing:
    def __init__(self,key):
        self.n=key
        self.dice=random.Random(553341+key*721)
        self.r=self.dice.uniform
        self.rng=np.random.default_rng(582+key)
        self.im=Image.new('RGBA',(2*SIZE,2*SIZE))
        self.g=ImageDraw.Draw(self.im)
        self.c=np.asarray(PIGMENT[key],float)
    def points(self,q):
        return [(round(x*2),round(y*2)) for x,y in q]
    def line(self,q,c,w=1.):
        self.g.line(self.points(q),fill=rgb(c),width=max(1,round(2*w)),joint='curve')
    def stalk(self,x,y,r1,r2,c):
        v=y-x
        side=np.array([v[1],-v[0]])/max(.01,np.linalg.norm(v))
        self.g.polygon(self.points((x-side*r1,x+side*r1,y+side*r2,y-side*r2)),rgb(c))
        if r1>1.3:self.line([x+side*(.51*r1),y+side*(.51*r2)],np.array(c)*1.37,r1*.49)
    def blade(self,root,a,l,w,tint=1.,curl=None,lobes=None,midrib=True):
        r=self.r
        reach=unit(a)*l
        bow=unit(a+90)*w
        curl=r(-.71,.71) if curl is None else curl
        lobes=(7 if self.n==4 else 3 if self.n in [7,15,23] else 0) if lobes is None else lobes
        def centre(t):
            return root+t*reach+t*t*bow*curl
        length=18 if lobes else (10 if w>8 else 6)
        def rib(t):
            width=math.sin(math.pi*t)
            if lobes:width*=.914+.29*math.sin(math.pi*t*2*lobes)
            return max(.002,width)**(.54 if self.n in [4,5,8,11] else .78)
        shade=self.c*tint*r(.79,1.18)
        split=r(.81,.97)
        for side in (-1,1):
            edge=[centre(j/length)+bow*(side*rib(j/length)*r(.954,1.046)) for j in range(length+1)]
            q=edge+[centre(j/6) for j in range(5,0,-1)]
            self.g.polygon(self.points(q),fill=rgb(shade,split if side<0 else 1.047))
            if w>=11:
                for j in range(1,5):
                    t=j*.18
                    self.line([centre(t-.043),centre(t+.068)+bow*side*rib(t)*.91],shade*1.146,.83 if w<23 else 1.22)
                self.line(edge,shade*.872,.92)
        if midrib:self.line([centre(j/6) for j in range(7)],shade*1.32,max(.59,w*.047))
    def berry(self,centre,radius,c):
        x,y=centre
        for x1,y1,size,v in [(0,0,1,.58),(-.07,-.1,.89,.96),(-.3,-.3,.42,1.23),(-.46,-.46,.16,1.76)]:
            a=radius*size
            b=centre+np.array([x1,y1])*radius
            self.g.ellipse(self.points((b-a,b+a)),rgb(c,v))
    def conifer(self):
        r=self.r
        def fan(start,deg,length,minor=False):
            n=int(length/26)+3
            curvature=r(-9,9)
            x=start
            count=14 if self.n!=12 else 19
            for j in range(n):
                a=deg+curvature*j/n
                y=x+unit(a)*(length/n)
                self.stalk(x,y,3.-j/n*2,2.45-j/n*1.5,(100,78,44))
                for i in range(count):
                    side=(-1)**i
                    d=r(48,100) if self.n==12 else r(23,71) if self.n==0 else r(32,58)
                    l=d*(.65+.38*j/n)*(.76 if minor else 1)
                    w=r(1.95,3.29) if self.n==1 else r(2.15,4.92)
                    self.blade(x+(y-x)*i/count,a+side*r(18,71),l,w,.77+.39*j/n,curl=r(-1,1),midrib=False)
                x=y
            if r(0,1)<.12:
                for k in range(5):self.berry(y-unit(deg)*k*6,6+k*1.9,(104,76,42))
        x=np.array([510.,991.])
        for j in range(14):
            t=j/14.
            y=x+unit(r(-10,8))*62.
            self.stalk(x,y,12.-t*10.,11.-t*10.,(111,85,55))
            for s in (-1,1):
                a=r(37,69)-18*t
                l=(323.-214.*t)*r(.91,1.27)
                fan(x+(y-x)*r(.05,.89),s*a,l)
                if j<11:
                    fan(x+unit(s*a)*l*.5,s*(a+r(21,41)),l*.41,True)
            x=y
        fan(x,7.,85.)
    def deciduous(self):
        r=self.r
        n=self.n
        pencil=n==3
        thick=n in [4,5,7,8,10,14,15]
        a=r(-4.,4.)
        colour=(117,90,55) if n not in [2,10] else (123,117,98)
        def twig(start,yaw,length,order):
            steps=10 if order==0 else 7
            sign=self.dice.choice([-1,1])
            root=start
            bend=r(-8.,8.)
            for j in range(steps):
                t=j/steps
                deg=yaw+bend*t+r(-6.,6.)
                y=root+unit(deg)*(length/steps)
                s=sign*(-1)**j
                w=(10.4 if not order else 3.87)*(1.-.84*t)
                self.stalk(root,y,w,w*.932,colour)
                if not order and j<9:
                    span=(286 if not pencil else 217)*(.96-.42*t)
                    for u in (s,-s):
                        twig(root+unit(deg)*r(11,46),deg+u*(r(38,68)-t*16),span*r(.87,1.16),1)
                else:
                    l=r(67,102) if thick else r(56,88)
                    if pencil:l*=1.65
                    width=(r(.29,.46) if thick else r(.214,.338))*l
                    if n in [8,10]:width*=.72
                    if pencil:width*=.332
                    turn=r(21,67)*s
                    if pencil:turn=turn*.61-deg*.79
                    self.blade(root,deg+turn,l,width,.92+.17*t)
                    if n in [2,3,6] or r(0,1)<.4:self.blade(.25*root+.75*y,deg-turn,l*.86,width*.79,.96+.17*t)
                    if n in [5,11,14] and r(0,1)<.112:
                        tint={5:(193,163,45),11:(155,44,22),14:(192,76,126)}[n]
                        pos=root+unit(deg+turn+75)*17
                        if n==5:self.berry(pos,17,tint)
                        else:
                            for k in range(6):self.berry(pos+unit(k*60.)*9,7.4,tint)
                            self.berry(pos,5,(211,156,41))
                root=y
            if order:self.blade(y,deg,85 if not pencil else 129,17 if not pencil else 7,1.21)
        twig(np.array([530.,986.]),a,752 if not pencil else 694,0)
    def palm(self):
        r=self.r
        if self.n==9:
            for j in range(53):
                t=j/53
                s=(-1)**j
                pos=np.array([512.+51*math.sin(math.pi*t),981-833*t])
                reach=(.56+.61*math.sin(t*math.pi))*(1.-.38*t)
                a=s*r(44,78)*(1.-.47*t)
                l=397*reach*r(.88,1.11)
                for k in range(2):
                    self.blade(pos-unit(0)*k*7,a+k*s*3,l*(1.+.037*k),r(9,19),.84+.26*t,curl=r(-4.,1.4))
            for j in range(53):
                def point(t):return np.array([512.+51*math.sin(math.pi*t),991-931*t])
                self.stalk(point(j/53),point((j+1)/53),16-j*.28,16-(j+1)*.28,(156,150,67))
        else:
            for s in (-1,1):
                for j in range(50):
                    t=j/50.
                    x=np.array([517.+68*math.sin(t*math.pi),950.-811*t])
                    a=s*(65.+9*math.sin(t*math.pi*2))
                    l=(234-56*t)*math.sin(.1+math.pi*.96*t)**.44*r(.9,1.07)
                    self.blade(x,a,l,r(15,23),r(.91,1.11),curl=-s*1.35)
            self.blade(np.array([517.,983.]),4.,909,60,1.03,curl=-.31)
    def tuft(self):
        r=self.r
        if self.n==19:
            for s in (-1,1):
                for k in range(26):
                    t=k/26
                    pos=np.array([510+78*math.sin(t*math.pi),970.-880*t])
                    self.blade(pos,49*s,304.*(1.-t)**.53,23*(1.-t)**.42,.88+.27*t,curl=-s*1.8)
            self.blade(np.array([510.,970.]),0.,890,10,1.1,curl=5.)
        else:
            for j in range(46 if self.n in (16,22) else 18):
                x=np.array([r(240,780),989.])
                a=r(-.025,.025)*(x[0]-510)+r(-8,8)
                l=r(371,920) if self.n!=17 else r(625,870)
                self.blade(x,a,l,r(5,20) if self.n!=22 else r(24,41),r(.91,1.13),curl=r(-5.,5.))
                if self.n in [17,18,20,21,23]:
                    pos=x+unit(a)*l*.829
                    for i in range(12):
                        t=i/12.
                        self.blade(pos+unit(a)*104*t,a+((-1)**i)*r(11,36),r(40,97),7,.96+.22*t)
                    self.stalk(x,pos+unit(a)*86,5,1.5,(172,158,78))
                    if self.n in [21,23]:
                        for i in range(5):self.berry(pos+unit(i*72)*13,11,(223,196,176) if self.n==21 else (166,94,160))
                        self.berry(pos,7,(213,154,55))
    def finish(self):
        n=self.n
        raw=np.asarray(self.im.resize((SIZE,SIZE),Image.Resampling.LANCZOS)).copy()
        # Protect mips and anisotropic taps along the atlas gutters.
        raw[:15]=0;raw[:,:15]=0;raw[-15:]=0;raw[:,-15:]=0
        a=raw[:,:,3].astype(float)/255
        y,x=distance_transform_edt(a<.74,return_distances=False,return_indices=True)
        c=raw[y,x,:3].astype(float)
        rng=self.rng
        scatter=noise(rng,SIZE,23)+.5*noise(rng,SIZE,55)
        speckle=noise(rng,SIZE,243)+1.19*noise(rng,SIZE,417)
        small=rng.normal(size=a.shape)
        c*=np.clip(.902+.039*scatter+.052*speckle+.048*small+.2*np.linspace(1.,0.,SIZE)[:,None],.544,1.61)[:,:,None]
        raw[:,:,:3]=np.clip(c,0,251).astype('u1')
        veins=np.mean(c,axis=2)*.023+.06*speckle+.41*a
        return raw,normal(veins,1.06)
    def draw(self):
        if self.n>=16:self.tuft()
        elif self.n in [0,1,12]:self.conifer()
        elif self.n in [9,13]:self.palm()
        else:self.deciduous()
        return self.finish()

def bark(index):
    n=1024
    rng=np.random.default_rng(193072+index)
    xx,yy=np.meshgrid(np.linspace(0.,1.,n,endpoint=False),np.linspace(0.,1.,n,endpoint=False))
    fine=noise(rng,n,533,251)
    dust=noise(rng,n,779,621)
    scale=noise(rng,n,70,42)
    swell=noise(rng,n,8,7)
    grain=noise(rng,n,133,16)
    if index==1:
        gouge=noise(rng,n,13,112)
        cracks=np.clip(-1.19-gouge+.12*fine,0,1)
        roll=np.cos(yy*math.pi*40+swell*2.8)
        c=np.array([182,177,156])
        h=.16*scale+.21*fine+.44*swell+.214*roll+gouge*.27-2.65*cracks
        value=.952+.058*scale+.079*roll-.64*cracks+.075*grain
    elif index==2:
        rings=yy*19+.071*noise(rng,n,7,9)+.019*scale
        joint=1.-np.abs(np.sin(math.pi*rings))**.47
        h=3.3*joint+.39*grain+.22*fine+swell
        c=np.array([123,102,78])
        value=.884+.067*scale+.09*grain-.54*joint+.093*swell
    else:
        w=xx*(49 if index==0 else 23)+.36*noise(rng,n,20,9)+.087*scale+.03*fine
        crack=1.-np.abs(np.sin(w*math.pi))**.436
        fungus=np.clip(noise(rng,n,24,27)+.21*scale-1.26,0,1)
        c=np.array([108,85,63]) if index==0 else np.array([92,94,78])
        h=-3.66*crack+.38*grain+.19*fine+swell+fungus
        value=.946+.133*grain+.088*scale-.7*crack+.104*swell+.31*fungus
    v=value+.093*fine+.072*dust
    return np.clip(c*v[:,:,None],3,244).astype('u1'),normal(h,1.24)

def maps(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for title,segments,cols,rows,gen,tag in [
        ('Coppice',range(16),4,4,lambda k:Drawing(k).draw(),'A'),
        ('Tussock',range(16,24),4,2,lambda k:Drawing(k).draw(),'A'),
        ('Furrow',range(4),2,2,bark,'C')]:
        sheet=Image.new('RGBA' if tag=='A' else 'RGB',(SIZE*cols,SIZE*rows))
        grain=Image.new('RGB',sheet.size)
        for j,k in enumerate(segments):
            data,norm=gen(k)
            offset=(j%cols*SIZE,j//cols*SIZE)
            sheet.paste(Image.fromarray(data),offset)
            grain.paste(Image.fromarray(norm),offset)
            print(title,k,round(np.mean(data[:,:,-1]>121),3),flush=True)
        sheet.save(dest/f'T_Wild_Isles{title}_{tag}.png',compress_level=2)
        grain.save(dest/f'T_Wild_Isles{title}_N.png',compress_level=2)
    (dest/'surfaces.json').write_text('{}')
if __name__=='__main__':maps(Path(sys.argv[1]))

