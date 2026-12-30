"""Bridge West. Five piled wind turbines just outside the shoals.

All rotor geometry, including blade pitch and the nacelle collar, is
authored at the moving shaft. Its fixed tower shares the same page key.
"""
from waterworks import *
from region import height,sample
import machinery

FOGWHITE=(.704,.734,.708)
INTERTIDAL=(.208,.164,.081)
FLAME=(.897,.091,.027)
OCEAN=(.048,.231,.294)
MAX_R=22.37
HUB_Z=44.79
AXLE_X=3.283
FOUNDATIONS=((-174.,99.),(-64.,74.),(24.,108.),(-48.,183.),(-156.,189.))

def around(a,x,y,z):
    return np.array([x,y*cos(a)-z*sin(a),z*cos(a)+y*sin(a)])

def turbine():
    g=Mesh()
    for j in range(3):
        # Circular root transitions to a cambered airfoil. Twist and
        # taper progressively diminish towards the lightning tip.
        angle=j*pi*2./3.
        def profile(r,chord,h,twist,curve,sweep):
            ring=[]
            for i in range(16):
                u=i*pi/8.
                y=.5*chord*cos(u)
                x=.5*h*sin(u)*(1.-curve*cos(u))+.029*curve*sin(u)**2
                x,y=x*cos(twist)-y*sin(twist),y*cos(twist)+x*sin(twist)
                ring.append(around(angle,x+.00093*r*r,y+sweep,r))
            return np.asarray(ring)
        previous=None
        start=g.start(69)
        for r,chord,h,a,c,sweep in (
              (.917,.794,.794,.521,.0,.0),(1.617,.825,.825,.513,.0,.0),
              (2.614,1.264,.816,.492,.116,.123),(4.67,2.022,.617,.421,.39,.384),
              (6.05,2.073,.479,.351,.493,.384),(8.731,1.753,.363,.237,.535,.262),
              (11.64,1.501,.291,.178,.571,.175),(14.31,1.185,.209,.126,.616,.076),
              (17.26,.966,.165,.078,.629,-.073),(19.731,.787,.129,.041,.635,-.23),
              (20.262,.723,.123,.029,.634,-.249),(20.911,.626,.117,.013,.631,-.24),
              (21.24,.59,.102,.012,.629,-.242),(22.13,.374,.083,.016,.611,-.18),
              (MAX_R,.074,.046,.078,.37,-.116)):
            ring=profile(r,chord,h,a,c,sweep)
            if previous is not None:
                axis=(ring.mean(axis=0)+previous.mean(axis=0))*.5
                shade=FLAME if (19.739<r<=20.27 or r>21.229) else FOGWHITE
                for k in range(16):
                    quad=[previous[k-1],previous[k],ring[k],ring[k-1]]
                    g.face(69,shade,quad,normal=np.mean(quad,axis=0)-axis)
            previous=ring
        g.face(69,FLAME,ring,normal=around(angle,0,0,1))
        g.curve(69,start,.68)
        for lo,hi,r,c in ((.41,1.051,.493,FOGWHITE),(1.042,1.166,.467,BRUSH),
                          (1.166,1.258,.469,FOGWHITE)):
            tube(g,69,c,around(angle,0,0,lo),around(angle,0,0,hi),r,14)
    for a,b,h,r in ((-.691,-.589,1.002,1.064),(-.589,.251,1.063,1.051),
                    (.251,.696,1.051,.928),(.696,1.129,.928,.662),
                    (1.129,1.422,.661,.286),(1.422,1.461,.286,.053)):
        tube(g,69,FOGWHITE,(a,0,0),(b,0,0),h,20,r)
    tube(g,69,OCEAN,(.614,.0,.0),(.739,.0,.0),.978,20,.929)
    return g

@lru_cache(None)
def tower():
    g,d=Mesh(),Mesh()
    x=-AXLE_X
    # Keep tower, boss and transition piece in the skyline page.
    for z,w,r,R,col in ((-21.,1.429,2.19,2.151,INTERTIDAL),(1.421,8.173,2.155,1.991,AMBER),
          (8.159,10.419,1.985,1.717,OCEAN),(10.391,21.781,1.721,1.484,FOGWHITE),
          (21.766,34.662,1.481,1.192,FOGWHITE),(34.648,HUB_Z,1.194,.972,FOGWHITE)):
        tube(g,69,col,(x,0,z-HUB_Z),(x,0,w-HUB_Z),r,22,R)
        for j in (-1,1):
            tube(d,68,BRUSH,(x,0,w-HUB_Z-.041+j*.113),(x,0,w-HUB_Z+.013+j*.113),R+.036,22)
    for a,b,h,r,col in ((-6.141,-5.478,1.12,1.406,FOGWHITE),(-5.473,-2.266,1.406,1.424,FOGWHITE),
             (-2.261,-1.128,1.424,1.123,FOGWHITE),(-1.124,-.752,1.122,.997,BRUSH),
             (-.771,-.613,.979,.916,RIVET)):
        tube(g,69,col,(a-.016,0,0),(b,0,0),h,12,r)
    box(g,69,FOGWHITE,-4.017,0.,.07,4.021,2.351,2.314)
    for k in (-1,1):
        box(d,69,OCEAN,-4.587,1.383*k,-.011,1.811,.071,.411)
        for a in range(11):
            box(d,68,RIVET,-5.341+.146*a,1.427*k,.016,.047,.056,.377)
        tube(d,68,BRUSH,(-5.037,.584*k,1.212),(-5.037,.584*k,2.131),.043,6)
        tube(d,68,BRUSH,(-5.037,.582*k,2.129),(-3.281,.582*k,2.129),.044,6)
        tube(d,68,BRUSH,(-3.281,.582*k,2.129),(-3.281,.582*k,1.174),.045,6)
    box(g,69,OCEAN,-4.239,.0,1.321,2.067,1.267,.429)
    tube(g,68,RIVET,(-5.925,0.,1.039),(-5.925,0.,1.927),.096,7)
    tube(g,66,FLAME,(-5.925,0.,1.912),(-5.925,0.,2.34),.161,8,.107)
    return g,d

@lru_cache(None)
def landing():
    g,b,d=Mesh(),Mesh(),Mesh()
    tube(g,32,PEWTER,(0,0,-4.),(0,0,10.),2.066,22)
    tube(g,68,PEWTER,(0,0,6.915),(0,0,7.313),4.124,20)
    tube(b,69,AMBER,(0,0,7.017),(0,0,7.31),4.179,20)
    for i in range(20):
        a=i*pi*.1-.5*pi
        v=np.array([cos(a),sin(a),.0])
        q=v*3.947+(0,0,7.314)
        u=np.array([3.947*cos(a+pi*.1),3.947*sin(a+pi*.1),7.314])
        if i!=0 and i!=19:guard(g,b,q,u,1.117,AMBER,basic=True)
        if i%2==0:tube(b,69,AMBER,q-(0,0,.371),v*2.063+(0,0,4.579),.109,8)
    for k in (-1,1):
        x=k*1.107
        tube(g,68,SLATE,(x,-3.677,-3.516),(x,-3.677,7.082),.188,11)
        tube(b,69,AMBER,(x,-3.671,.617),(x,-3.671,5.332),.261,11)
        for z in range(5):
            tube(b,68,FELT,(x,-3.681,z+.79),(x,-3.681,z+1.124),.271,11)
        for z in (1.241,3.679,6.148):
            tube(b,68,PEWTER,(x,-3.678,z),(x,-1.611,z),.093,8)
    ladder(g,b,.0,-4.253,.076,7.34,False)
    box(g,68,OCEAN,.0,-1.964,8.449,1.258,.376,2.243)
    box(b,68,RIVET,.528,-2.167,8.357,.076,.109,.267)
    marine.ring(b,1.981,-3.317,7.927,.373,.083,life=True)
    for z in (1.767,4.781,6.309):
        tube(b,69,FLAME,(0,0,z),(0,0,z+.212),2.164-.023*(z-1.4),23)
    return g,b,d

def buoys(s):
    p=s.scene
    for i,(x,y) in enumerate(FOUNDATIONS):
        t=Local(p,(*s.xy(x,y),0.),s.angle+pi*.5)
        pivot=t.sub(AXLE_X,0,HUB_Z)
        assert min(abs(np.mod(pivot.origin[:2],64.)-32.))>.01
        ground=height(p.h,t.origin[None,:2])[0]
        if hasattr(p,'flights'):
            rows=p.flights.rows[:,:3]
            margin=np.hypot(np.maximum(np.linalg.norm(rows[:,:2]-pivot.origin[:2],axis=1)-MAX_R,0.),
                            np.maximum(rows[:,2]-HUB_Z-MAX_R,0.)).min()
            print('wind unit',i+1,np.round(t.origin,3),'bed',round(float(ground),3),
                  'flight gap',round(float(margin),2))
            assert ground<-.6 and margin>40.
        for j in range(i):assert np.linalg.norm(np.subtract((x,y),FOUNDATIONS[j]))>MAX_R*3.71
        m,d=tower()
        pivot.put(m,0);pivot.put(d,11)
        place(t,landing(),11)
        machinery.spin(pivot,17,turbine,18.6-.27*i,machinery.WIND,reach=1640,phase=i*35.18+13.41)
        named(t.sub(.0,-2.187,8.943),'QW   0'+str(i+1),1.084,.373,'#1e424e',style='plain',kind=11)
        sound(t,'Rotor',0.,0.,43.791,207.,.36,16.,pitch=.824+.029*i)
        sound(t,'Quay',0.,-1.,.276,39.,.213,7.,pitch=.712)
        p.stats['offshore_turbines']+=1
