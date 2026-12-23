"""Bake continuous asphalt, worn wheel tracks and a feathered gravel verge."""
from PIL import Image,ImageDraw
import numpy as np
def paint(out,materials):
    n=2048
    rng=np.random.default_rng(815)
    def noise(k):
        a=rng.normal(size=(k,k)).astype('f')
        a[-1]=a[0]
        return np.array(Image.fromarray(a).resize((n,n),Image.Resampling.BICUBIC))
    y,x=np.mgrid[0:n,0:n].astype('f')/n
    k=np.abs(x-.5)*10
    grain=noise(n)
    r=noise(21)*.09+noise(80)*.04+grain*.027+noise(7)*.08
    mud=np.clip((k-3.11+r)*4,0,1)
    fade=np.clip((k-3.6+r)*1.4,0,1)
    tracks=sum(np.exp(-((k-v-.038*np.sin(y*6.28))/.185)**2) for v in [.68,2.34])
    cracks=Image.new('L',(n,n))
    d=ImageDraw.Draw(cracks)
    for j in range(27):
        x0,y0=rng.uniform(350,1700),rng.uniform(150,1900)
        for i in range(int(rng.integers(7,31))):
            a,b=x0+rng.normal(8,14),y0+rng.normal(0,13)
            d.line((x0,y0,a,b),int(rng.integers(65,190)),int(rng.integers(1,4)))
            x0,y0=a,b
    fracture=np.asarray(cracks)/255
    def tex(key,role):
        im=Image.open(out/materials[key][role]).convert('RGB')
        return np.tile(np.array(im.resize((1024,1024)),dtype='f'),(2,2,1))
    for role in ['diff','normal']:
        a,b,c=[tex(key,role) for key in ['Roadbed','Track','Soil']]
        if role=='diff':
            a*=np.clip(.84+grain*.047+noise(20)*.055-tracks*.116-fracture,.12,1.15)[:,:,None]
            b*=[.85,.79,.69]
            c*=[.56,.77,.49]
        data=a+(b-a)*mud[:,:,None]
        data+=(c-data)*fade[:,:,None]
        path='Verge_'+role+'.png'
        Image.fromarray(data.clip(0,255).astype('uint8')).save(out/path)
        materials['Roadbed'][role]=path
    rough=np.clip(.83+grain*.045-.19*tracks+.05*mud-.32*np.clip(noise(11)-1.1,0,1),.34,1)
    Image.fromarray(np.uint8(255*rough)).save(out/'Damp.png')
    materials['Roadbed'].update(color=(1,1,1),roughmap='Damp.png')
