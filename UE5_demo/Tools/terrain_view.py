"""Plot Ridge in metres from the same grid as Valley, without Blender or a GPU."""
import math, ast
from math import sin, cos
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

src = ast.parse(Path(__file__).with_name('field.py').read_text())
nodes = [n for n in src.body if
         (isinstance(n,ast.FunctionDef) and n.name in ('height','grade','bend'))
         or (isinstance(n,ast.Assign) and getattr(n.targets[0],'id','') in ('xs','ys'))]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'field.py','exec'))
b=np.array([bend(x) for x in xs])
z=np.array([[height(x,y+shift) for x,shift in zip(xs,b)] for y in ys])
print('bounds',xs[0],xs[-1],ys[0],ys[-1], 'altitudes',z.min(),z.max())
print('area',(xs[-1]-xs[0])*(ys[-1]-ys[0]),'road',sum(math.hypot(.5,bend(i*.5+.5)-bend(i*.5)) for i in range(-160,320)))
# Resample the curved grid at 50 cm, with X right and Y down.
x=np.arange(-510,550,.5)
y=np.arange(-600,600,.5)
off=np.interp(x,xs,b)
zz=np.array([np.interp(x,xs,row) for row in z])
h=np.array([np.interp(y-shift,ys,row) for shift,row in zip(off,zz.T)]).T
mask=(x>=xs[0])&(x<=xs[-1])&((y[:,None]-off)>=ys[0])&((y[:,None]-off)<=ys[-1])
dy,dx=np.gradient(h,.5)
lum=(dx*.64+dy*.53+.56)/np.sqrt(1+dx**2+dy**2)
ramp=np.array([[61,116,96],[105,146,103],[183,182,119],[186,144,98],[151,112,92],[222,213,195],[255,255,250]])
def color(a):
    return np.stack([np.interp(a,[0,35,75,120,175,235,310],c) for c in ramp.T],axis=-1)
rgb=color(h)*(.84+.54*lum[:,:,None])
rgb[np.abs(h-20*np.rint(h/20))<.32*np.hypot(dx,dy)]*=.76
bg='#101d26'
rgb[~mask]=[16,29,38]
im=Image.fromarray(rgb.clip(0,255).astype('uint8'))
d=ImageDraw.Draw(im)
def pt(a,c):return (round((a+510)*2),round((c+600)*2))
def label(at,s,size=36):
    d.text(at,s,font=ImageFont.truetype('/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',size),fill='white',stroke_width=4,stroke_fill=bg)
road=[pt(i/2,bend(i/2)) for i in range(-160,321)]
for w,c in [(21,bg),(12,'#ffd062')]:d.line(road,c,w)
for a,c,u,v,name in [(0,-2.68,-95,-106,'START'),(48,-14,112,-146,'OUTPOST')]:
    p=pt(a,c)
    for col,w in [(bg,10),('white',4)]:d.line([p,pt(u+8,v+26)],col,w)
    d.circle(p,15,'white',bg,5)
    label(pt(u,v),name)
label((56,42),'RIDGE   /   958 × 880 m',48)
for i in range(4):
    d.rectangle((660+i*100,2310,760+i*100,2330),fill='white' if i%2==0 else bg,outline='white',width=2)
for i in [0,100,200]:label((650+2*i,2256),str(i)+' m',30)
for i,c in enumerate(color(np.arange(650)*.5)):
    d.line((1360+i,2260,1360+i,2290),tuple(c.astype(int)))
for i in [0,100,200,300]:label((1350+2*i,2300),str(i)+' m',28)
im.save('plan.png')
im.resize((901,1020),Image.Resampling.LANCZOS).save('plan.jpg',quality=94)
# Orthographic relief, painter's order from back to front.
out=Image.new('RGB',(2320,2040),bg)
d=ImageDraw.Draw(out)
for i in range(len(y)):
    valid=np.where(mask[i])[0]
    if len(valid)==0:continue
    row=(1330+1.32*y[i]-1.5*h[i,valid]).astype(int)
    u=valid+100
    pix=rgb[i,valid].clip(0,255).astype('uint8')
    pix[(np.abs(y[i]-off[valid])<4.5)&(x[valid]>=-80)&(x[valid]<=160)]=[255,208,98]
    for j,k,c in zip(u.tolist(),row.tolist(),pix.tolist()):
        d.line((j,k,j,k+4),tuple(c))
out.save('relief.png')
out.resize((986,867),Image.Resampling.LANCZOS).save('relief.jpg',quality=95)
