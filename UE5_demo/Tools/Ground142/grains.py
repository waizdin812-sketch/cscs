from pathlib import Path
import sys,numpy as np,cv2
cv2.setNumThreads(1)
src,out=map(Path,sys.argv[1:])
rng=np.random.default_rng(4021)
def write(name,rgb,h,r):
    dy,dx=np.gradient(h)
    norm=1/np.sqrt(1+dx*dx+dy*dy)
    packed=np.empty(h.shape+(4,),np.uint8)
    for i,c in enumerate([norm,-dy*norm,-dx*norm]):
        t=np.clip(.5+.5*c,0,1)
        packed[:,:,i]=np.clip(255*(1.055*t**(1/2.4)-.055),0,255)
    packed[:,:,3]=np.clip(r*255,0,255)
    for suffix,img in [('Pigment',np.clip(rgb[:,:,::-1],0,255).astype('u1')),('Relief',packed)]:
        assert cv2.imwrite(str(out/(name+suffix+'.png')),img,[cv2.IMWRITE_PNG_COMPRESSION,1])
def noise(m,n):
    return cv2.resize(rng.standard_normal((m,n),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)
w=h=512
y,x=np.mgrid[:h,:w].astype('f')
weave=np.sin(x*np.pi/2)*np.cos(y*np.pi/2)
fold=noise(9,36)
tone=222+noise(8,7)*6+fold*6+weave*18+noise(h,w)*4
write('Canvas',np.dstack([tone+4,tone,tone-6]),.14*weave+.38*fold,.82+.08*weave)
w,h=2720,6560
x=2566+np.arange(w,dtype='f')[None,:]/40
y=916+np.arange(h,dtype='f')[:,None]/40
macro=noise(18,10)
coarse=noise(91,43)
fine=noise(h,w)
patch=noise(351,138)
shore=2616+.076*(y-998)-x+.41*macro+.19*coarse+.05*patch
wet=np.clip((10-shore)/7,0,1)
edge=np.exp(-((shore-6.5)/.19)**2)
wave=np.sin(shore*19+.63*y+noise(148,48)*1.35)*np.clip(.32+.31*macro+.24*coarse,0,1)
# Wind ripples, wrack and broken shell concentrations, no tiled repeats.
wrack=np.clip((np.exp(-((shore-9)/1.4)**2)+np.maximum(0,coarse*.32+macro*.2))*1.2,0,1)
chips=np.clip((fine+patch*.66-1.86)*1.2,0,1)*wrack
pale=np.maximum(0,-fine-1.76)*(.15+wrack)
foot=np.zeros_like(fine)
trail=np.zeros_like(fine)
points=np.load(src/'clusters.npy')
for j,p in enumerate(points):
    start=np.array([2578.,min((948,992,1038),key=lambda t:abs(t-p[1]))])
    for a,b in [(start,p),(p,[2609+.074*(p[1]-998),p[1]+rng.uniform(-9,9)])]:
        a,b=np.array(a),np.array(b)
        path=b-a
        length=np.linalg.norm(path)
        tangent=path/length
        side=np.array([-tangent[1],tangent[0]])
        bow=rng.uniform(-3,3)
        step=0.
        for k in range(130):
            step+=rng.uniform(.48,.81)
            if step>=length:break
            mid=a+step*tangent+side*(bow*np.sin(np.pi*step/length)+(-1)**k*.1+rng.uniform(-.044,.044))
            pos=np.int32((mid-[2566,916])*40)
            angle=np.degrees(np.arctan2(*path[::-1]))+rng.uniform(-13,13)
            opacity=rng.uniform(.24,1.)
            if rng.random()<.14:continue
            cv2.ellipse(foot,pos,(4,2),angle,0,360,opacity,-1)
            cv2.circle(foot,pos-np.int32(tangent*5),1,opacity*.85,-1)
            cv2.circle(trail,pos,14,.28,-1)
    cv2.ellipse(trail,np.int32((p-[2566,916])*40),(65,97),rng.uniform(-30,30),0,360,.6,-1)
trail=cv2.GaussianBlur(trail,(0,0),9)
foot=cv2.GaussianBlur(foot,(0,0),.84)
rim=cv2.GaussianBlur(foot,(0,0),2.4)-foot
tone=217+macro*5+coarse*4+patch*3+fine*6+wave*5-61*chips+23*pale-36*wet+14*edge-34*foot+21*rim-22*trail
rgb=np.dstack([tone+6-11*wet,tone-13,tone-44+wet*12])
height=.125*fine+.23*patch+.89*wave+.78*chips+.3*pale-1.9*foot+1.4*rim
write('Sand',rgb,height,.86-.34*wet+.03*fine-.07*trail)
