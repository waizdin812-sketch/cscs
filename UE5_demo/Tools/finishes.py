"""Paint tiling vehicle finishes and woven sack cloth at build time."""
import numpy as np
from PIL import Image, ImageDraw

def finishes(out, materials):
    rng=np.random.default_rng(5403)
    side=1024
    y,x=np.mgrid[:side,:side]
    def grain(n):
        src=rng.standard_normal((n,n)).astype('f')
        return np.asarray(Image.fromarray(src).resize((side,side),Image.Resampling.BICUBIC))
    def save(key,color,relief,rough):
        rgb=np.clip(color,0,255).astype('uint8')
        dy,dx=np.gradient(relief)
        v=np.dstack((-dx,dy,np.ones_like(dx)))
        v/=np.linalg.norm(v,axis=2)[:,:,None]
        normal=np.uint8(127.5+127.5*v)
        for data,role in [(rgb,'diff'),(normal,'nor')]:
            Image.fromarray(data).save(out/(key+'_'+role+'.png'))
        materials[key]=dict(color=[1,1,1],diff=key+'_diff.png',normal=key+'_nor.png',rough=rough)
    for key in ['Armour','Camo','Rubber','Tin']:
        camo=grain(5)+.45*grain(10)+.13*grain(25)+.032*grain(70)
        dirt=grain(17)*4+grain(72)*2+grain(380)*2
        worn=np.exp(-np.minimum.reduce([x,y,1023-x,1023-y])/4)
        scratches=Image.new('L',(side,side))
        brush=ImageDraw.Draw(scratches)
        for i in range(500):
            a,b=rng.integers(0,1024,2)
            brush.line((a,b,a+int(rng.normal()*14),b+int(rng.normal()*5)),int(rng.integers(5,90)))
        marks=np.array(scratches)*.45
        col=np.zeros((side,side,3),dtype='f')
        col[:]=[81,87,64]
        col[camo>.62]=[61,67,54]
        col[camo<-.74]=[99,94,72]
        col[camo>1.55]=[49,50,43]
        if key=='Camo': col*=.82
        if key=='Rubber': col[:]=[33,32,30]
        if key=='Tin': col[:]=[106,110,101]
        dust=np.clip(grain(8)*.07+.04,0,.25)
        col=col*(1-dust[:,:,None])+dust[:,:,None]*[163,134,95]
        micro=grain(side)
        col+=(micro*4+dirt+marks+worn*31)[:,:,None]
        save(key,col,micro*.046-marks*.009+worn*.5,.69 if key!='Rubber' else .88)
        if key in ('Armour','Camo','Rubber'):
            abrasion=np.clip((grain(65)+grain(320)*.39+grain(12)*.7)*.8-.72,0,1)
            mud=np.clip(((y/side)**3+.21*grain(22)+.07*micro-.43)*1.7,0,1)
            if key=='Rubber':mud*=.45
            patina=col*(1-.52*mud[:,:,None])+mud[:,:,None]*[63,49,32]
            patina+=(abrasion*18+grain(420)*3)[:,:,None]
            save(key,patina,micro*.056-marks*.012+abrasion*.23,.72)
            rough=np.clip(.63+.24*mud+.095*grain(32)-.16*abrasion+.17*(key=='Rubber'),.32,.96)
            Image.fromarray(np.uint8(255*rough)).save(out/(key+'_wear.png'))
            materials[key]['roughmap']=key+'_wear.png'
    # Alternating warp/weft with local dirt and uneven yarn.
    u=x+.8*grain(16);v=y+.8*grain(17)
    weave=np.sin(u*1.66)*np.cos(v*1.63)+.32*np.sin(v*3.3)
    yarn=grain(side)
    shade=weave*19+yarn*9+grain(26)*6+grain(7)*13-np.maximum(0,grain(13))*18
    cloth=np.array([113,101,72])+shade[:,:,None]
    save('Hessian',cloth,.27*weave+.12*yarn,.96)

