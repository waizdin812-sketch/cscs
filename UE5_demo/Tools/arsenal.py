"""Original first-person props, animated effect cards and synthesized game cues."""
from math import cos, sin, pi
import wave
import numpy as np
from PIL import Image
from mathutils import Vector

def build(Model,mat,out):
    mat('Brass',(.42,.24,.068),rough=.31,metal=True)
    mat('Hone',(.56,.6,.63),rough=.19,metal=True)
    mat('Parka',(.052,.065,.025),rough=.55)
    mat('Tritium',(.61,1,.65),lit=True)
    mat('Coal',(.008,.009,.01),rough=.72)
    mat('Ember',(14,3.4,.17),lit=True)
    def skin(m,pts,key):
        path=[Vector(p[:3]) for p in pts]
        rows=[]
        for i,p in enumerate(path):
            f=(path[min(i+1,len(pts)-1)]-path[max(i-1,0)]).normalized()
            a=Vector((0,1,0)).cross(f).normalized()
            b=f.cross(a)
            rows.append([p+pts[i][3]*(a*cos(j*pi/10)+b*sin(j*pi/10)) for j in range(20)])
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j in range(20):
                m.face([a[j-1],a[j],b[j],b[j-1]],key,[(j/20,i/6),((j+1)/20,i/6),((j+1)/20,(i+1)/6),(j/20,(i+1)/6)],True)
    def hand(m,x,z,r=.025):
        skin(m,[(.01,-.225,-.24,.068),(x-.18,-.143,z-.077,.061),(x-.145,-.117,z-.056,.07),
                (x-.106,-.09,z-.043,.055),(x-.086,-.078,z-.037,.06)],'Camo')
        skin(m,[(x-.11,-.093,z-.04,.059),(x-.088,-.074,z-.035,.055),(x-.059,-.06,z-.017,.044)],'Cuff')
        skin(m,[(x-.075,-.065,z-.028,.044),(x-.048,-.051,z-.009,.045),
                (x-.014,-r,z,.042),(x+.021,-r,z,.021),(x+.025,-r,z,.002)],'Glove')
        for j in range(4):
            u=z+.029-.019*j
            skin(m,[(x-.018,-r-.017,u,.011),(x+.014,-r-.009,u,.012),(x+r+.009,-.009,u,.011),
                    (x+r+.007,.014,u,.01),(x+.012,r,u,.009),(x-.005,r,u,.002)],'Glove')
            skin(m,[(x-.008,-r-.028,u,.006),(x+.009,-r-.021,u,.009),(x+.023,-r-.013,u,.005)],'Seam')
        skin(m,[(x-.059,-.027,z,.024),(x-.046,.006,z+.021,.019),(x-.021,r,z+.028,.016),
                (x+.007,r,z+.029,.011),(x+.015,r,z+.027,.003)],'Glove')
    p=Model()
    hand(p,.332,-.104)
    p.box((.324,0,-.107),(.051,.036,.128),'Grip',(0,.19,0))
    for i in range(10):p.box((.317+i*.0017,0,-.145+i*.009),(.055,.037,.003),'Graphite')
    p.box((.39,0,-.05),(.211,.043,.027),'Grip')
    p.box((.39,0,-.067),(.054,.009,.009),'Parker')
    p.box((.413,0,-.059),(.009,.009,.023),'Parker')
    p.save('Sidearm',bevel=.001)
    slide=Model()
    slide.box((.391,0,-.025),(.222,.044,.033),'Blued')
    for s in [-1,1]:
        for i in range(9):
            slide.box((.292+i*.006,.022*s,-.024),(.003,.003,.029),'Grip',(0,-.18,0))
        slide.box((.301,.013*s,-.006),(.021,.011,.016),'Grip')
        slide.tube((.289,.012*s,0),(.288,.012*s,0),.002,'Tritium')
    slide.box((.478,0,-.004),(.011,.005,.011),'Grip')
    slide.box((.471,0,0),(.002,.004,.004),'Indicator')
    slide.box((.36,-.006,-.008),(.031,.022,.004),'Graphite')
    slide.tube((.49,0,-.025),(.514,0,-.025),.013,'Parker')
    slide.save('Slide',bevel=.0008)
    k=Model()
    hand(k,.321,-.078)
    k.tube((.269,0,-.125),(.377,0,-.031),.02,'Grip',24)
    for i in range(10):
        start=Vector((.278+i*.009,0,-.117+i*.0078))
        k.tube(start,start+Vector((.004,0,.0035)),.022,'Cuff')
    k.box((.372,0,-.034),(.013,.032,.096),'Blued',(0,-.73,0))
    # Faceted drop point with a fuller, back and polished cutting edge.
    stations=[(.372,-.039,.024),(.411,-.015,.026),(.547,.048,.025),(.605,.077,.014),(.666,.102,.0004)]
    for s in [-1,1]:
        for l,h in zip(stations,stations[1:]):
            def edge(v,j):
                x,z,r=v
                return (x,s*[.0001,.003,.004,.001][j]+z*.19,z+[-1,-.7,.5,1][j]*r)
            for j,key in enumerate(['Hone','Edge','Blued']):
                k.face([edge(l,j),edge(h,j),edge(h,j+1),edge(l,j+1)],key)
    k.save('Blade',bevel=.0007)
    r=Model()
    hand(r,.221,-.178)
    r.box((.303,0,-.116),(.459,.072,.069),'Parka')
    r.box((.307,0,-.168),(.089,.057,.103),'Graphite')
    r.tube((.25,0,-.082),(.989,0,-.082),.017,'Blued',32)
    r.tube((.854,0,-.082),(1.11,0,-.082),.032,'Parker',32)
    r.tube((.159,0,0),(.535,0,0),.031,'Graphite',48)
    for x,radius,length in [(.146,.047,.083),(.181,.049,.023),(.304,.036,.049),(.466,.052,.096),(.548,.055,.017)]:
        r.tube((x,0,0),(x+length,0,0),radius,'Blued',48)
    for i in range(5):
        r.tube((.151+i*.008,0,0),(.155+i*.008,0,0),.048,'Grip',48)
    r.tube((.144,0,0),(.146,0,0),.041,'Grip',48)
    mat('Coating',(.009,.03,.036),metal=True,rough=.15)
    r.tube((.143,0,0),(.144,0,0),.037,'Coating',48)
    for x in [.262,.399]:
        r.box((x,0,-.059),(.033,.057,.058),'Parker')
        r.tube((x-.014,0,0),(x+.014,0,0),.035,'Grip',40)
    r.tube((.327,0,.015),(.327,0,.056),.026,'Grip',36)
    r.tube((.327,-.057,0),(.327,.051,0),.024,'Blued',32)
    for i in range(32):
        a=i*pi/16
        r.tube((.327+.026*cos(a),.026*sin(a),.035),(.327+.026*cos(a),.026*sin(a),.054),.0015,'Parker',6)
    r.tube((.233,0,-.082),(.203,-.092,-.109),.009,'Parker')
    r.tube((.203,-.088,-.11),(.2,-.12,-.117),.017,'Grip')
    r.save('LongGlass',bevel=.001)
    g=Model()
    hand(g,.317,-.074,.034)
    g.save('ThrowHand',True)
    g=Model()
    for i in range(10):
        a=(i-5)*pi/10;b=a+pi/10
        for j in range(18):
            def v(t,u):
                return (.043*cos(t)*cos(u),.043*cos(t)*sin(u),.057*sin(t))
            t=j*pi/9
            g.face([v(a,t),v(a,t+.335),v(b,t+.335),v(b,t)],'Ochre' if i==7 else 'Parka')
    g.tube((0,0,.045),(0,0,.073),.017,'Graphite',18)
    g.box((0,0,.075),(.057,.021,.008),'Steel')
    g.box((-.034,0,.04),(.01,.021,.08),'Steel',(0,.28,0))
    def ring(t):return (.003+.018*cos(t),.022,.049+.018*sin(t))
    for i in range(24):g.tube(ring(i*pi/12),ring((i+1)*pi/12),.0017,'Buckle',8)
    g.save('Orb',bevel=.0006)
    # Turbulent emission and smoke cards use independent radial profiles.
    rng=np.random.default_rng(773)
    y,x=np.mgrid[-256:256,-256:256]/256
    d=np.hypot(x,y)
    for key,mul in [('BloomCore',(32,19,5)),('Fireball',(14,5,.9)),('Soot',(.23,.22,.215)),('DustRing',(.56,.43,.31))]:
        noise=sum(np.asarray(Image.fromarray(rng.normal(size=(n,n)).astype('f')).resize((512,512),Image.Resampling.BICUBIC))*a for n,a in [(8,.14),(18,.067),(47,.032),(120,.02)])
        r=d+noise
        if key=='BloomCore':r-=.21*np.cos(np.arctan2(x,y)*7)
        alpha=np.clip((.72-r)*2.7,0,1)*np.clip((1-d)*4,0,1)
        if key=='DustRing':alpha=np.exp(-((d+.2*noise-.78)/.11)**2)*.49
        if key=='Soot':alpha*=.64
        c=np.clip(1-r*.9,.08,1)
        rgb=[c,c**2,c**4] if key in ['Fireball','BloomCore'] else [c]*3
        Image.fromarray(np.uint8(np.stack(rgb+[alpha],axis=-1)*255)).save(out/(key+'.png'))
        mat(key,mul,diff=key+'.png',trans=True)
        m=Model()
        m.face([(0,-1,-1),(0,1,-1),(0,1,1),(0,-1,1)],key)
        m.save('FX'+key)
    shard=Model()
    shard.tube((-.047,0,0),(.047,0,0),.006,'Ember',6,.15)
    shard.save('Cinder')
    cues(out)

def cues(out):
    rng=np.random.default_rng(29)
    for key,length in [('Boom',3.2),('Snap',.44),('Crack',1.4),('Slash',.4),('Thud',.28),('DrawGear',.33),('Toss',.54),('Cycle',.45)]:
        t=np.arange(int(48000*length))/48000
        n=rng.normal(size=t.size)
        def low(k):return np.convolve(n,np.ones(k)/np.sqrt(k),'same')
        def pulse(a,b):return np.exp(-np.maximum(t-a,0)*b)*(t>=a)
        if key=='Boom':
            y=low(300)*pulse(0,1.94)+low(34)*pulse(.055,3.4)+n*pulse(0,22)+np.sin(2*pi*(64*t-16*t*t))*pulse(.02,3)
            for a in rng.uniform(.13,1.45,53):y+=n*pulse(a,140)*.18
        elif key in ['Snap','Crack']:
            y=n*pulse(0,120)+low(36)*pulse(0,33)+np.sin(t*960)*pulse(0,41)
            if key=='Crack':y+=low(155)*pulse(0,6)+low(12)*pulse(.16,14)*.44
        elif key in ['Slash','Toss']:
            y=low(16)*np.sin(t*pi/length)**5*.51
        elif key=='Thud':y=low(80)*pulse(0,28)+n*pulse(0,65)*.56
        else:y=(n+np.sin(t*9400)*.53)*(pulse(.02,80)+pulse(.17,60))*.4
        with wave.open(str(out/(key+'.wav')),'wb') as f:
            f.setparams((1,2,48000,0,'NONE',''))
            f.writeframes(np.int16(30200*np.tanh(.77*y)*np.clip((length-t)*50,0,1)).tobytes())
