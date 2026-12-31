"""Tileable, physical-scale finishes for the outer coasts.
Generated from analytic relief + periodic splines. No kit or texture dependencies.
The three channels in the linear map are value, roughness, and edge occlusion.
"""
import json
import math
from pathlib import Path
import sys

import cv2
import numpy as np

SIZE=1024
rng=np.random.default_rng(183)
y,x=np.mgrid[0:SIZE,0:SIZE].astype(np.float32)/SIZE
def spline(nx,ny=None):
    ny=nx if ny is None else ny
    src=rng.standard_normal((ny,nx),dtype='f')
    return cv2.remap(src,x*nx,y*ny,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

def pulse(a,width):
    return np.clip(1.0-np.abs(a-np.rint(a))/width,0,1)

def emit(root,name,level,value,rough,contact,strength):
    gradient=lambda axis: .5*strength*(np.roll(level,1,axis)-np.roll(level,-1,axis))
    normal=np.stack((gradient(1),gradient(0),np.ones_like(level)),axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    for k,t in [('N',normal*.5+.5),('M',np.stack((value,rough,contact),axis=-1))]:
        buf=(np.clip(t,0,1)*255+.5).astype('u1')
        assert cv2.imwrite(str(root/f'T_FI_{name}_{k}.png'),buf[:,:,::-1])
    print(name,'centre',np.round([value.mean(),rough.mean(),contact.mean()],3))

def blocks(style,u,v,p,dirt,N):
    # Samples are measured in metres. Vary the courses, grout and stone individually.
    sizes={'Ledge':(4,9,.48,.028),'Fired':(7,18,.5,.035),'Ashlar':(4,6,.5,.013),
        'Paving':(6,8,.5,.022),'Glaze':(7,7,0,.012),'Slate':(9,13,.5,.015),
        'Pearl':(5,5,0,.004),'Board':(1,13,0,.009),'Beam':(2,9,.5,.012),
        'Louver':(1,15,0,.018),'Panel':(4,3,0,.006)}
    a,b,shift,bond=sizes[style]
    v=v*b
    u=u*a+np.floor(v)*shift
    block=rng.uniform(-1.,1.,(b,a)).astype('f')[np.floor(v).astype(int)%b,np.floor(u).astype(int)%a]
    lip=np.minimum(np.abs(u-u.round())/a,np.abs(v-v.round())/b)
    join=np.clip((lip*b-bond*.72)/(bond+.01),0,1)
    grain=.05*N+.056*dirt+.08*block
    rough=.71+N*.03+dirt*.076
    base=join*.8+block*.026+p*.12+N*.031
    if style in ('Board','Beam','Louver'):
        knots=np.zeros_like(x)
        for i in range(13):
            xx,yy=rng.random(2)
            dx=(x-xx+.5)%1-.5
            dy=(y-yy+.5)%1-.5
            knots+=np.exp(-((dx*22)**2+(dy*68)**2))
        tang=np.sin(y*(math.pi*2*145)+spline(4,45)*1.2+knots*8+spline(3,7)*4)
        sliver=np.maximum(0,spline(12,395)-.52)
        grain+=tang*.046-.17*sliver-.17*knots+spline(9,178)*.064
        base+=tang*.065-sliver*.076+knots*.24
        rough-=.18
        if style=='Louver':base+=.85*(v%1)
    elif style in ('Pearl','Glaze','Panel'):
        marble=spline(4,6)+spline(12)*.36+spline(32)*.15+N*.06
        vein=np.exp(-np.abs(marble)*19.)
        grain*=.28
        if style=='Pearl':grain-=vein*.24+marble*.038
        rough=rough*.29+.091+(1-join)*.29
        base=join*.55+p*.016
    elif style=='Slate':
        base+=v%1
        grain-=np.maximum(0.,.18-v%1)
    elif style=='Ledge':
        base+=spline(11)*.34+spline(42)*.19
        grain+=block*.06+p*.06
    return base,.49+grain-(1-join)*.15,rough,.58+.42*join

def build(root):
    root.mkdir(exist_ok=True,parents=True)
    cv2.setNumThreads(2)
    for style in ('Ledge','Fired','Ashlar','Paving','Glaze','Slate','Pearl','Board','Beam','Louver','Panel',
                  'Alloy','Steel','Standing','Thatch','Rammed','Shingle','Canvas','Cloth','Coral','Worn','Schist','Shoal',
                  'Meadow','Granite','Silt','Loam','Tarmac','Snow','Weather','Ripple','Leaf'):
        grains=rng.standard_normal(x.shape,dtype='f')
        speck=spline(380)
        N=grains*.52+speck*.48
        dirt=spline(7)*.46+spline(19)*.29+spline(70)*.24+spline(150)*.11
        p=spline(8)*.41+spline(30)*.32+spline(91)*.22+speck*.16
        a=1.25
        value=.5+.09*N+.13*dirt
        rough=.78+.078*N+.074*dirt
        height=p*.42+N*.09
        oo=np.ones_like(x)
        if style in ('Ledge','Fired','Ashlar','Paving','Glaze','Slate','Pearl','Board','Beam','Louver','Panel'):
            amount=.001 if style in ('Ledge','Fired','Slate') else .00009
            u=x+(spline(13)+p*.52)*amount
            v=y+(spline(10)+dirt*.64)*amount
            height,value,rough,oo=blocks(style,u,v,p,dirt,N)
        elif style in ('Alloy','Steel','Standing'):
            scratches=np.maximum(0.,spline(14,671)-1.34)
            height=spline(7,513)*.024+p*.018+scratches*.023
            rough=rough*.4+.082*scratches
            value=.5+.022*N-.094*scratches+.044*dirt
            if style=='Standing':
                rib=pulse(5.*x,.05)
                bead=pulse(5*x-.071,.01)
                height+=rib*2.6+bead*.18
                oo-=.54*rib
                rough+=.23
            if style=='Steel':
                rust=np.clip((-spline(26,5)-p*.45+N*.26-1.)*2.,0,1)
                value-=rust*.132
                rough+=rust*.39
                height+=rust*.053
        elif style in ('Thatch','Shingle'):
            blade=spline(490,16)
            cut=y*5.0+blade*.034+spline(49,5)*.03
            shadow=np.clip((cut%1)*3.,.27,1.)
            oo*=shadow
            height+=blade*.171+(cut%1)*.76
            value+=blade*.059
            if style=='Shingle':
                slats=np.sin(math.pi*2*10*x)
                height+=slats*1.9
                value+=slats*.07
        elif style=='Rammed':
            band=spline(11,49)+spline(1,21)
            value+=band*.033
            height+=.075*band
        elif style in ('Cloth','Canvas'):
            weave=(np.sin(x*math.pi*218)*np.cos(y*math.pi*218) if style=='Cloth'
                else np.sin((x+y)*math.pi*202)*.5+np.sin(y*math.pi*76)*.5)
            value=.5+.105*weave+.029*N+.046*dirt
            height=weave*.165+p*.096+N*.033
        elif style in ('Schist','Granite','Coral','Worn'):
            # Periodic joint networks cut through bedded stone.
            v=y+(spline(5)*.011+N*.0007+p*.006)
            u=x+spline(9)*.012+dirt*.005
            fissure=pulse(7*v-3*u,.037)*np.clip(p+.62,0,1)+pulse(4*u+2*v,.022)
            if style=='Schist':
                lamina=spline(15,103)*.48+np.sin((7*u-29*v)*math.pi*2)*.33
                height+=lamina*.6
                value+=lamina*.109
            if style=='Coral':
                sponge=np.clip((spline(142)+p*.3-1.47)*2,0,1)
                value-=sponge*.16
                fissure+=sponge*.9
            value-=.114*fissure
            oo-=.65*fissure
            height+=p*.54-fissure*.81+dirt*.83
        elif style in ('Tarmac','Loam','Shoal','Silt','Meadow'):
            dist=np.zeros_like(x)
            for _ in range({'Tarmac':9000,'Loam':2000,'Shoal':4050,'Silt':530,'Meadow':24660}[style]):
                cx,cy=rng.integers(0,SIZE,size=2).tolist()
                radius=int(rng.integers(2,6 if style=='Tarmac' else 15))
                axes=(1,radius) if style=='Meadow' else (radius,max(2,int(.6*radius)))
                z=float(rng.uniform(-.48,1.))
                theta=float(rng.integers(0,180))
                for dx in ([0,SIZE] if cx<radius else [0,-SIZE] if cx>=SIZE-radius else [0]):
                    for dy in ([0,SIZE] if cy<radius else [0,-SIZE] if cy>=SIZE-radius else [0]):
                        cv2.ellipse(dist,(cx+dx,cy+dy),axes,theta,0,360,z,-1)
            value+=(dist-.08)*.27+.058*speck
            height+=dist*.5+speck*.13
            if style=='Tarmac':
                crack=pulse(spline(3)*.2+p*.04,.028)*np.clip(spline(10)-.52,0,1)
                oo-=crack*.69
                height-=.43*crack
                rough-=.14
            if style=='Silt':
                ripple=np.sin(2*math.pi*(y*22+x*4)+p*.42+spline(6)*2)
                height+=ripple*.15
                value+=ripple*.034
        elif style=='Snow':
            value=.49+p*.07+N*.043
            height=.08*speck+.31*spline(23)+.026*N+.085*spline(117)
            oo=.79+.19*grains+.07*dirt
            rough=.82+.063*p
        elif style=='Weather':
            value=.5+.28*dirt
            rough=.5+spline(8,3)*.24+p*.23+N*.06
            oo=.5+.28*spline(3)+.13*dirt+N*.061
        elif style=='Ripple':
            r=spline(47,138)+spline(22,32)*.63
            height=.24*r+.76*spline(8,19)+.025*speck
            rough=.14+.017*r
            value=.5+.056*r
        elif style=='Leaf':
            veins=pulse(17*x+12*y+spline(5)*.13,.061)
            height=.23*veins+N*.048
            value+=veins*.08
        emit(root,style,height,value,rough,oo,a)
    (root/'surfaces.json').write_text(json.dumps({'revision':183}))

if __name__=='__main__':build(Path(sys.argv[1]))

