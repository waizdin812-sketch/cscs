"""Mattress contact motion. Coordinates are anchored at the two planted feet
beside the bed. +Y faces away from the mattress, +X towards the pillows.
Bake with the same installed .rig, daily clips and measured pivots as staff.py.
"""
import numpy as np, math, sys, struct
from pathlib import Path
from math import cos,sin,pi
V=lambda *xyz:np.array(xyz,dtype=float)
from skeleton import pivots, read_skin, parents, unit, axes, attach, apply, aim, turn, X,Y,Z, norm, skin_points
from motion import solve, hand
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
def smooth(t,start=0,end=1):
    x=max(0.,min(1.,(t-start)/(end-start)))
    return x*x*(3.-2.*x)
def fade(a,b,f):
    return a+(b-a)*f
def ease(a,b,t,l,r):return fade(a,b,smooth(t,l,r))
def bump(t,a,b,c,d):return smooth(t,a,b)*(1-smooth(t,c,d))
def vecblend(a,b,r):return np.asarray(a)*(1.-r)+np.asarray(b)*r
def blend(a,b,r):
    if r<=0:return a.copy()
    if r>=1:return b.copy()
    q=a*(1-r)+b*r
    aa=R.from_matrix(a[:,:,:3].copy())
    bb=R.from_matrix(b[:,:,:3].copy())
    q[:,:,:3]=(aa*R.from_rotvec((aa.inv()*bb).as_rotvec()*r)).as_matrix()
    return q
def blank():
    q=np.zeros((64,3,4));q[:,:,:3]=np.eye(3)
    return q

class RestBody:
    def __init__(self,p,model):
        self.p,self.m=p,model
    def head(self,q):return apply(q[2],self.p[2])+q[2,:,:3]@V(0,3,6)
    def hip(self,q):return apply(q[0],self.p[0])
    def palm(self,q,s):
        j=8 if s<0 else 14
        return apply(q[j],self.p[j])+q[j,:,:3]@unit(self.p[j]-self.p[j-1])*8.
    def torso(self,q,hip,lean=0,yaw=0,look=0,tilt=-5,roll=0,hipyaw=0,slant=0,pitch=None):
        p=self.p
        pelvis=turn(Z,hipyaw)@turn(X,-.14*lean if pitch is None else pitch)@turn(Y,slant)
        attach(q,0,pelvis,p[0],hip)
        torso=turn(Z,yaw)@turn(X,-lean)@turn(Y,slant)
        attach(q,1,torso,p[1],apply(q[0],p[1]))
        for j in (15,16,18,19):q[j]=q[1]
        neck=turn(Z,fade(yaw,look,.52))@turn(X,fade(-lean,tilt,.56))@turn(Y,.5*roll)
        attach(q,17,neck,p[17],apply(q[16],p[17]))
        face=turn(Z,look)@turn(X,tilt)@turn(Y,roll)
        attach(q,2,face,p[2],apply(q[17],p[2]))
    def arm(self,q,s,target,direction=(0,1,0),pronate=.5,curl=14,pole=None,t=0.):
        a=6 if s<0 else 12
        vec=unit(np.asarray(direction,dtype=float))
        if pole is None:pole=V(s*.78,-.44,-1.)
        elbow,wrist=solve(self.p,q,a,np.array(target),np.array(pole))
        hand(self.p,q,a,s,wrist,vec,pronate,curl,t,8,False)
        return wrist
    def foot(self,j,X0,Y0,z=0):
        return V(X0,Y0,z+self.p[j+2,2])
    def leg(self,q,j,at,face=None,pole=None):
        p=self.p;s=-1 if j==3 else 1
        origin=apply(q[0],p[j])
        upper,lower=p[j+1]-p[j],p[j+2]-p[j+1]
        u,l=norm(upper),norm(lower)
        line=at-origin;d=unit(line);length=min(max(abs(u-l)+.2,norm(line)),u+l-.018)
        front=Y+s*.13*X if pole is None else pole
        side=unit(front-d*np.dot(front,d))
        forward=(u*u-l*l+length*length)/(2*length)
        knee=origin+d*forward+side*math.sqrt(max(0.,u*u-forward**2))
        ankle=origin+d*length
        attach(q,j,aim(upper,knee-origin),p[j],origin)
        attach(q,j+1,aim(lower,ankle-knee),p[j+1],knee)
        attach(q,j+2,turn(Z,-s*4.) if face is None else face,p[j+2],ankle)
        q[20+(s>0)]=q[j+2]
    def heels(self,q):
        for j,s in [(3,-1),(9,1)]:
            self.leg(q,j,self.foot(j,9.3*s,-2.3+2.7*s))
    def rest(self,t=0):
        q=blank()
        wave=sin(2.25*t)
        self.torso(q,V(.7*wave,-1.,self.p[0,2]-2.45),2+.5*wave,1.*wave,-8+4*wave,-5+wave,-2)
        self.heels(q)
        for s in (-1,1):
            self.arm(q,s,(s*18,5.+wave,96.-2.*self.m),(.05*s,.24,-1),.1,18)
        return q
    def turn_out(self,t,down=False,air=0.,shift=0.):
        # Bed is on the right wall. Roll to the edge, drop the near foot first,
        # press up off the mattress, then transfer the pelvis over both ankles.
        q=blank();p=self.p
        torso=smooth(t,.14,.58)
        edge=smooth(t,.23,.685)
        stand=smooth(t,.715,.95)
        support=bump(t,.59,.76,.83,.97)
        alive=(.72*sin(5*pi*t)*sin(pi*t)+air)*(.68 if down else 1.)
        body=V(47-42*edge, -94+36*edge+57*smooth(t,.685,.92),80.3+.18*alive-3.3*edge)
        body[2]=fade(body[2],p[0,2]-2.45,stand)
        # Leave clearance for the washroom return opposite a narrow bed.
        # Scoot forward before lowering the shorter rig's nearer leg.
        body[1]+=14*(1-smooth(t,.689,.91))+self.m*2.35*bump(t,.49,.628,.715,.815)
        body[0]-=4.*smooth(t,.851,.963)
        about=smooth(t,.812,.997)
        face=89.5*(1-smooth(t,.19,.62))+90.*about
        flex=-90.+88.*torso+27*support+8*bump(t,.14,.28,.35,.53)
        self.torso(q,body,flex+.84*alive,face,face-9.+4.*shift+(-11. if down else -24.)*bump(t,.01,.123,.23,.54)+28.*bump(t,.686,.859,.885,.967),-flex-7-13*bump(t,.113,.26,.49,.72),
                   2*alive+7*(1-torso)+shift*2,face,3.7*bump(t,.12,.29,.4,.63),72.*(1.-smooth(t,.14,.52))-.07*flex)
        # Keep the rear and near shoulder's own pivots, including collar line.
        for j,s in ((3,-1),(9,1)):
            drop=smooth(t,.391-.033*s,.674-.024*s)
            swing=smooth(t,.209-.014*s,.498-.033*s)
            ext=norm(p[j+1]-p[j])+norm(p[j+2]-p[j+1])
            theta=90-90*swing
            tip=body+turn(Z,theta)@V(11*s,ext-1.35-16*swing,-4.1)
            tip[1]=np.clip(tip[1],-100.,-4.)
            turn_step=smooth(t,.803 if s<0 else .87,.926 if s<0 else .993)
            rest=self.foot(j,10*s+2.5, -7+4.*s)
            rest=vecblend(rest,turn(Z,90)@self.foot(j,9.3*s,-2.3+2.7*s),turn_step)+4.75*sin(pi*turn_step)*Z
            tip=vecblend(tip,rest,drop)
            tip[2]+=sin(drop*pi)*8.+sin(swing*pi)*5.
            tilt=turn(Z,theta-s*4.+turn_step*90.)@turn(X,88*(1-drop)-8*sin(drop*pi))
            self.leg(q,j,tip,tilt,turn(Z,theta+about*90)@V(s*.11,swing*1.45,1.24-drop*.98))
            rmat=turn(Z,88.-52*swing)@turn(X,88.-62*torso)
            stretch=(.31 if down else 1.)*bump(t,.046,.183,.207,.406)
            curl=22
            goal=body+rmat@V(s*(22-8*(s>0)),9+9*(s>0)+13*stretch,12+44*stretch)
            if s>0:
                # A forearm sweeps down across the turned-back seam. At night
                # the hand finds the hem earlier and pulls it onto the chest.
                wrap=bump(t,.015,.079 if down else .102,.251,.391)
                goal=vecblend(goal,V(64-73*smooth(t,.065,.314),-64,110+7*sin(10*t)),wrap)
            support_at=body+V(s*21,-8-6*support,76.-body[2])
            goal=vecblend(goal,support_at,smooth(t,.27,.52))
            target=vecblend(goal,body+turn(Z,90*about)@V(18*s,7,-4),smooth(t,.75,.955))
            direction=vecblend(rmat@V(-s*.22,.44,-1),V(.19*s,1,-.21),smooth(t,.23,.54))
            direction=vecblend(direction,V(.08*s,.21,-1),smooth(t,.78,.97))
            pole=vecblend(rmat@V(.3*s,-.44,-1.),V(.46*s,-.55,-1),smooth(t,.18,.5))
            self.arm(q,s,target,direction,.31+.34*edge,17,pole)
        finish=self.rest(.5)
        finish[:52]=turn(Z,90.)@finish[:52]
        q=blend(q,finish,smooth(t,.917,1.))
        # Interpolate the orientations, then propagate the measured joint
        # centres down the hierarchy so that even bent fingers stay attached.
        for j,parent in parents().items():
            attach(q,j,q[j,:,:3],p[j],apply(q[parent],p[j]))
        return q

    def rise(self,t):
        # Linger on the mattress, inhale and look round before pushing up.
        phase=float(UP(t))
        q=self.turn_out(phase)
        eye=1.-smooth(t,.056,.092)+.91*bump(t,.18,.194,.201,.229)+.86*bump(t,.71,.726,.73,.758)
        return frame(q,eye,smooth(phase,.08,.323))
    def sleep(self,t):
        q=self.turn_out(0,air=sin(2.*pi*t),shift=sin(2.*pi*t)*.34)
        return frame(q,1.,0.)
    def lie(self,t):
        phase=float(DOWN(t))
        q=self.turn_out(phase,True)
        return frame(q,smooth(t,.78,.952)+.9*bump(t,.35,.37,.377,.403),smooth(phase,.085,.324))

class EndExit(RestBody):
    """In a narrow alcove use the foot of the bed. +Y is the aisle,
    -Y the headboard. Transfer weight twice before planting the feet.
    """
    def turn_out(self,t,down=False,air=0.,shift=0.):
        q=blank()
        p=self.p
        sit=smooth(t,.095,.495)
        pull=smooth(t,.18,.396)
        scoot=smooth(t,.405,.672)
        stand=smooth(t,.713,.95)
        lean=bump(t,.604,.76,.824,.967)
        lift=bump(t,.144,.26,.288,.4)+bump(t,.417,.49,.527,.677)
        wave=(.72*sin(5*pi*t)*sin(pi*t)+air)*(.68 if down else 1.)
        hip=V(3.2+4.3*pull-7.5*scoot,
              -150.5+42*pull+64.5*scoot+43.*smooth(t,.68,.915),
              80.3+.2*wave-3.3*scoot+2.8*lift)
        hip[1]+=self.m*2.0*bump(t,.51,.632,.717,.812)
        hip[2]=fade(hip[2],p[0,2]-2.45,stand)
        bend=-90.+88.*sit+27.*lean+7.*lift
        turn_head=-6.+5*shift+13.*bump(t,.17,.27,.38,.51)-17.*bump(t,.68,.75,.87,.98)
        self.torso(q,hip,bend+.6*wave,3.*wave,turn_head,-bend-6.-14.*bump(t,.1,.19,.29,.42),
                   1.7*wave+6.*(1-sit)+2*shift,3*lift,-2.4*lift,
                   79.*(1.-smooth(t,.12,.5))-.035*bend)
        for j,s in ((3,-1),(9,1)):
            ext=norm(p[j+1]-p[j])+norm(p[j+2]-p[j+1])
            drop=smooth(t,.383-.022*s,.656-.020*s)
            foot=self.foot(j,9.3*s,-2.3+2.7*s)
            heel=hip+V(10.8*s,ext-1.45,-4.2)
            heel[1]=min(-7.4,heel[1])
            tip=vecblend(heel,foot,drop)
            tip[2]+=12*sin(drop*pi)+2.6*sin(pull*pi)
            sole=turn(Z,-s*4.)@turn(X,88*(1-drop)-7*sin(drop*pi))
            self.leg(q,j,tip,sole,V(s*.17,1.8*drop,1.2-drop*.99))
            # Brace on the mattress, release the hem, then put the palm
            # down again at the next support before shifting onto the feet.
            raised=(.28 if down else 1.)*bump(t,.043,.156,.188,.356)
            mat=turn(X,88.-66*sit)
            hand_at=hip+mat@V(s*(21-7*(s>0)),9+11*(s>0)+17*raised,14+37*raised)
            if s>0:
                cover=bump(t,.012,.076 if down else .091,.24,.375)
                hand_at=vecblend(hand_at,V(9,-169+87*smooth(t,.063,.307),110+5*sin(8*t)),cover)
            reach=smooth(t,.283,.437)
            reset=smooth(t,.532,.672)
            palm=V(23*s+hip[0]*.53,-151.+48.*reach+47.*reset,
                   75.8+9.*sin(pi*reach)+8.*sin(pi*reset))
            hand_at=vecblend(hand_at,palm,smooth(t,.167,.378))
            hand_at=vecblend(hand_at,hip+V(s*18,5,-4),smooth(t,.74,.945))
            axis=vecblend(mat@V(-s*.24,.45,-1.),V(.19*s,1,-.25),smooth(t,.215,.388))
            axis=vecblend(axis,V(.08*s,.24,-1),smooth(t,.744,.962))
            pole=vecblend(mat@V(.3*s,-.44,-1.),V(.52*s,-.55,-1),smooth(t,.17,.4))
            self.arm(q,s,hand_at,axis,.32+.30*pull,17,pole)
        q=blend(q,self.rest(.5),smooth(t,.916,1.))
        for j,parent in parents().items():
            attach(q,j,q[j,:,:3],p[j],apply(q[parent],p[j]))
        return q

UP=PchipInterpolator([0.,.102,.28,.483,.598,.71,.842,.945,1.],[0.,.108,.231,.53,.663,.717,.851,.966,1.])
DOWN=PchipInterpolator([0.,.071,.249,.355,.49,.628,.811,.943,1.],[1.,.89,.735,.692,.548,.42,.19,.052,0.])

def frame(q,blink,fold):
    # These three values are metadata on an unused joint, never skin weights.
    q[63,:,3]=(84.,blink,fold)
    return q


# Mirror joints and their bind points together. The face, hands, hair cards
# and winding order therefore stay on the resident's original anatomical side.
PAIRS=[(3,9),(4,10),(5,11),(6,12),(7,13),(8,14),(18,19),(20,21)]
PAIRS.extend([(k,k+15) for k in range(22,37)])
PERM=np.arange(64)
for a,b in PAIRS:PERM[a]=b;PERM[b]=a
FLIP=V(-1.,1.,1.)

def reflected(q):
    v=q[PERM].copy()
    v[:,:,:3]*=FLIP[None,:,None]*FLIP[None,None,:]
    v[:52,:,3]*=FLIP
    return v

def bake(source,out):
    from restwear import outfit
    orig=pivots(source)
    out.mkdir(parents=True,exist_ok=True)
    clothes=[outfit(p,i,0) for i,p in enumerate(orig)]
    with (out/'BedMotion.bin').open('wb') as f:
        f.write(struct.pack('<3i',13812,9,4))
        for direction in (1,-1,0):
            for clip,n in [('lie',132),('sleep',147),('rise',154)]:
                samples=np.linspace(0,1,n,endpoint=clip!='sleep')
                frames=np.zeros((n,4,64,3,4),dtype='<f4')
                for m,p in enumerate(orig):
                    actor=EndExit(p,m) if direction==0 else RestBody(p if direction>0 else p[PERM]*FLIP,m)
                    v=[];h=[]
                    for k,t in enumerate(samples):
                        q=getattr(actor,clip)(t)
                        if direction<0:q=reflected(q)
                        q[62,0,3]=direction
                        frames[k,m]=q
                        for j,a in parents().items():
                            gap=norm(apply(q[j],p[j])-apply(q[a],p[j]))
                            assert gap<.0001,(direction,clip,m,k,j,gap)
                        vv=skin_points(clothes[m],q)
                        # Only vertices inside the mattress, allowing the folded
                        # welt at the edge, count as mattress penetration.
                        inside=(vv[:,1]<-51)&(np.abs(vv[:,0]-36*direction)<100.)
                        sock=(clothes[m][0][:,2]<12)
                        h.append([vv[inside,2].min(initial=999.),vv[sock,2].min(),
                                  vv[inside&sock,2].min(initial=999.),*actor.hip(q),*actor.head(q)])
                        v.append(np.array([apply(q[j],p[j]) for j in (0,2,5,8,11,14)]))
                    h=np.array(h)
                    speed=norm(np.diff(v,axis=0),axis=-1)
                    print(direction,clip,m,'feet %.2f'%h[:,1].min(),'mattress',h[:,:3].min(axis=0).round(2),
                          h[:,:3].argmin(axis=0),'max displacement',speed.max(axis=0).round(1),
                          'head at rest',h[0,-3:].round(1))
                    assert np.isfinite(frames[:,m]).all()
                # Only the three civilian models use Home suits. Slot 3 is
                # kept as padding for the common ResidentPose::Width stride.
                f.write(struct.pack('<i',n))
                f.write(frames.tobytes())
if __name__=='__main__':bake(*map(Path,sys.argv[1:]))
