"""Loopable work actions in bind space. Feet stay planted during gestures.

Shoulder, elbow and wrist come from the actual resident rig. Roll the wrist
before curling the fingers. Do not rotate the entire actor over the desk.
"""
from skeleton import *
from math import sqrt

def saturate(a):return min(1.,max(0.,a))
def pulse(t,centre,span):
    q=abs((t-centre+.5)%1.-.5)/span
    return (.5+.5*cos(pi*q)) if q<1 else 0.

def solve(p,q,j,goal,pole):
    # Preserve upper and lower limb dimensions even at the end of reach.
    a=apply(q[j+12 if j==6 else j+7],p[j])
    b0,c0=p[j+1]-p[j],p[j+2]-p[j+1]
    upper,lower=norm(b0),norm(c0)
    d=unit(goal-a)
    length=np.clip(norm(goal-a),abs(upper-lower)+.4,upper+lower-.47)
    bend=unit(pole-d*np.dot(pole,d))
    forward=(upper*upper-lower*lower+length*length)/(2*length)
    b=a+d*forward+bend*sqrt(max(0.,upper**2-forward**2))
    c=a+d*length
    attach(q,j,aim(b0,b-a),p[j],a)
    attach(q,j+1,aim(c0,c-b),p[j+1],b)
    return b,c

def supported(p,q,j,s,m,seat,job):
    origin=apply(q[0],p[j])
    thigh,shin=p[j+1]-p[j],p[j+2]-p[j+1]
    if not seat:
        # Leave both shoes planted under the measured hips. Turn out the
        # toes together with the shoe leather, not just the toe bones.
        bend=p[j+1]
        ankle=p[j+2]
    else:
        # Leave the heel in front of the five star base, even on the short
        # rig. Stagger the ankles with the knee angle rather than folding
        # one shin back through the caster. Both soles remain at floor height.
        trail=(s<0) ^ (job in (3,5,7))
        dz=min(53.47,p[j+2,2]+norm(shin)-(.23 if trail else 1.62))-origin[2]
        dx=s*(4.56+1.27*(s>0)+1.2*(job==7))
        bend=origin+[dx,sqrt(norm(thigh)**2-dx**2-dz**2),dz]
        dz=p[j+2,2]-bend[2]
        offset=s*1.34
        step=sqrt(norm(shin)**2-offset**2-dz**2)
        ankle=bend+[offset,step,dz]
    attach(q,j,aim(thigh,bend-origin),p[j],origin)
    attach(q,j+1,aim(shin,ankle-bend),p[j+1],bend)
    attach(q,j+2,turn(Z,-s*(5 if seat else 3)),p[j+2],ankle)
    q[20+(s>0)]=q[j+2]

def upper(p,q,m,job,t):
    seat=job<8 or job==12
    look=pulse(t,.653,.208)
    talk=pulse(t,.332,.157)+.66*pulse(t,.553,.135)
    wave=sin(t*2*pi)
    breath=cos(t*2*pi)
    yaw=3.43*wave
    pitch=-9
    nod=0
    lean=6.6 if seat else 1.436
    if job<=2:
        lean=[6.9,8.94,11.3][m]+(2.17 if job==2 else .436)*look
        yaw+=(-11.27 if job==2 else 7.69)*talk
        pitch=-7.21-16.226*look
    elif job==3:
        yaw+=13.228*look
        lean=4.167
        pitch=2.31-18.13*talk
    elif job in (4,5):
        lean=1.972+talk*4.32
        yaw+=-12.41+24.86*look
        nod=-6.17*pulse(t,.24,.081)-4.8*pulse(t,.417,.067)
        pitch=1.726+nod
    elif job in (14,15):
        # The clerk glances from a receipt to the customer. The cook
        # stays over the sorting board and follows the working hand.
        lean=(8.3+1.47*m)+(1.78 if job==15 else -3.19)*talk
        yaw+=(-6.24 if job==14 else 9.14)*wave+7.3*look
        pitch=(-26.42+19.31*talk) if job==14 else (-27.54+7.36*look)
    elif job in (6,9,10,11):
        lean=[9.1,11.34,12.166][m] if seat else 7.2+4.49*look
        yaw+=6.43*wave-3.1
        pitch=-23.+7.656*talk if seat else -24.68+9.83*look
    elif job==7:
        lean=-2.67+look*5.39
        yaw=-17.39+4.62*wave
        pitch=-8.+4.1*talk
    elif job==8:
        yaw=9.147*wave+14.6*talk-7.63
        pitch=-6.92+2.71*wave
    else:
        yaw=16.2+8.1*wave
        pitch=7.54 if seat else -2.692
        lean=1.36
        pitch+=4.12*sin(t*pi*6)*talk
    hip=p[0].copy()
    if seat:
        z=[55.251,55.32,55.211,54.41,54.287,54.29,54.11,51.62][job if job<8 else 0]
        hip=np.array([0.,-1.441,z])
    attach(q,0,np.eye(3),p[0],hip)
    rotation=turn(Z,yaw*.29)@turn(X,-lean+.516*breath)
    attach(q,1,rotation,p[0],hip)
    for j in [15,16,18,19]:q[j]=q[1]
    neck=turn(Z,yaw*.61)@turn(X,(pitch-lean)*.5)
    face=turn(Z,yaw)@turn(X,pitch+breath*.816)@turn(Y,wave*1.632)
    attach(q,17,neck,p[17],apply(q[16],p[17]))
    attach(q,2,face,p[2],apply(q[17],p[2]))
    return seat,talk,look

def targets(m,job,t,s,talk,look):
    u=t*pi*2
    wave=sin(u+s)
    yaw=-.228*s
    dz=-.064
    pointer=job in (1,2) and s>0
    pronate=1.
    curl=8.
    if job in (0,1,2):
        if pointer:
            x=29.46+.28*wave
            y=41.33+.41*cos(2*u)
            z=83.56+.37*cos(u*3)
            yaw=.071
            dz=-.097
            curl=17.12+2.38*pulse(t,.41,.141)
        else:
            x=(12.7 if s<0 else 8.2)*s+.884*wave
            y=35.11+.758*cos(3*u)+.784*look
            z=82.421+.37*wave+.568*(1.-look)*cos(5*u+s)
            dz=-.152
            curl=13.31
    elif job in (3,4,5,6,12):
        # Short keyboard, a shared document, and a lecturer each have a
        # different work plane. Withdraw over the near edge before gesturing.
        gesture=job in (3,5,12) and s<0
        lift=talk if gesture else 0.
        x=s*(14.47+lift*3.4)+wave
        y=(33.431 if job in (3,6) else 31.7)+.642*wave-6.41*lift
        z=81.354+lift*17.31+.459*wave
        if job==3:
            x-=2.5
            z+=7.09
            yaw=-s*(.231+.57*lift)
        if job in (4,5):z+=.318
        if job==6 and s>0:x+=look*4.78;y+=3.44*look
        if job!=3:yaw=-s*(.571+.32*lift)
        dz=-.12+.663*lift
        pronate-=.826*lift
        curl=7.+2.52*wave
    elif job==7:
        x=s*12.51
        y=23.381+wave*.841
        z=63.19+wave*.61
        yaw=-s*.36
        dz=-.079
    elif job in (8,13):
        lift=(.631+.369*wave if job==8 else .29+.661*talk) if s<0 else .146+.218*look
        x=s*(11.97+16.753*lift)
        y=19.72+6.19*lift+1.437*wave
        z=99.22+38.*lift-3.33*m
        pronate=.193
        yaw=s*(.734*lift-.446)
        dz=.189+.519*lift
        curl=9.+14.*(1.-lift)
    elif job in (14,15):
        sweep=sin(3*u+.91*s)
        x=s*(10.39+2.34*wave)
        y=32.63+1.34*sweep
        z=110.9+2.17*(job==15)
        if job==14:
            if s>0:x+=2.36*sweep;y+=3.53*look
            else:y+=.51*wave
        else:
            x+=3.64*sweep
            y+=1.717*wave
        yaw=-.185*s
        dz=-.165
        curl=12.7+2.61*wave
    else:
        scan=look*(1 if s>0 else -.22)
        x=s*13.64+4.316*scan
        y=29.442+4.156*scan+wave
        z=[102.21,116.47,105.5][job-9]+1.78*scan
        yaw=-s*.31
        dz=-.21
        curl=13.
    return np.array([x,y,z]),unit(np.array([yaw,1.,dz])),pronate,curl,pointer

def hand(p,q,arm,s,wrist,dir,amount,curl,t,job,pointer):
    bind=unit(p[arm+2]-p[arm+1])
    normal=-s*X*amount+Z*(1-amount)
    rot=axes(dir,normal)@axes(bind,Y).T
    attach(q,arm+2,rot,p[arm+2],wrist)
    first=22 if s<0 else 37
    axis=unit(rot@Y*s)
    for digit in range(5):
        last=arm+2
        stroke=0.
        if job<3 and digit:
            if pointer:
                if digit==1:stroke=8*pulse(t,.37,.041)+6*pulse(t,.51,.057)
            else:
                i=(t*4.+.23*digit+s*.117)%1
                stroke=(9.7*pulse(i,.31,.232)-4.2*pulse(i,.723,.181))*(1-pulse(t,.757,.124))
        if digit==0:
            # The thumb in the bind mesh is opposed in a weapon grip.
            # Release the basal joint, then swing the pad toward the space
            # bar or the side of the mouse. Keep the wrist seam fixed.
            if job<=2 or job in (14,15):
                pivot=p[arm+2]+bind*3.136+Y*2.17-unit(np.cross(bind,Y))*.681*s
                oppose=turn(dir,s*(21.8 if pointer else 38.7))
                fold=turn(unit(np.cross(dir,axis)),-s*(36.3 if pointer else 27.2))
                attach(q,first,fold@oppose@rot,pivot,apply(q[arm+2],pivot))
                q[first+1:first+3]=q[first]
            else:q[first:first+3]=q[arm+2]
            continue
        for link in range(3):
            j=first+digit*3+link
            # Recover the rest knuckle from the measured palm plane.
            joint=p[arm+2]+bind*(7.4+[0,3.32,5.45][link]-.53*max(0,digit-2))+Y*(3.52-2.13*(digit-1))
            bend=curl+(9.35 if pointer and digit>=3 else 0.)
            angle=bend*[.16,.951,.586][link]+stroke*[.765,.392,.103][link]
            turn_hand=turn(axis,angle)@q[last,:,:3]
            attach(q,j,turn_hand,joint,apply(q[last],joint))
            last=j

def pose(model,p,job,t,palms=None):
    q=np.zeros((64,3,4))
    q[:,:,:3]=np.eye(3)
    seat,talk,look=upper(p,q,model,job,t)
    for side,j in [(-1,3),(1,9)]:
        supported(p,q,j,side,model,seat,job)
        target,dir,pronate,curl,pointer=targets(model,job,t,side,talk,look)
        arm=j+3
        pole=np.array([side*.484,-.323,-1.])
        elbow,wrist=solve(p,q,arm,target,pole)
        hand(p,q,arm,side,wrist,dir,pronate,curl,t,job,pointer)
        if palms and job in (14,15):
            # Clear the pad, scales and counter whilst turning a page
            # or transferring greens. The counter is 104 cm above the slab.
            lift=(.23+3.79*talk if side>0 else .18+.62*look) if job==14 else (
                .31+2.54*pulse(t,.24+.36*(side>0),.176)+.67*look)
            plane=105.99 if job==14 else 108.62
            for _ in range(3):
                pad=skin_points(palms[side],q)[:,2].min()
                if abs(plane+lift-pad)<.073:break
                target[2]+=np.clip(plane+lift-pad,-7.,6.)
                elbow,wrist=solve(p,q,arm,target,pole)
                hand(p,q,arm,side,wrist,dir,pronate,curl,t,job,pointer)
        elif palms and job<=2:
            # Fit the real hand mesh rather than a universal point at the
            # end of the index finger. Preserve key travel and pauses.
            cloud=skin_points(palms[side],q)
            pad=contact(cloud,pointer)
            lift=.116+.072*sin(2*pi*t*7+side)+.171*look
            target[2]+=np.clip(lift-pad,-7.46,5.22)
            elbow,wrist=solve(p,q,arm,target,pole)
            hand(p,q,arm,side,wrist,dir,pronate,curl,t,job,pointer)
            # The reach of a shorter forearm can couple a vertical
            # correction back into the distance over the mouse arch.
            residual=contact(skin_points(palms[side],q),pointer)-lift
            if abs(residual)>.079:
                target[2]-=np.clip(residual,-1.7,1.7)
                elbow,wrist=solve(p,q,arm,target,pole)
                hand(p,q,arm,side,wrist,dir,pronate,curl,t,job,pointer)
    q[63,0,3]=job+32
    return q

def pad_distance(cloud,pointer):
    x,y,z=cloud.T
    if pointer:
        # Transform into the pitched mouse shell. The six sections and the
        # wheel come from the same profiles as the actual pointer mesh.
        dx=x-28.2
        dy=y-53.5
        u,v=dx*cos(.082)+dy*sin(.082),dy*cos(.082)-dx*sin(.082)
        stations=[-5.8,-4.2,-1.4,1.7,5.2,6.2]
        radius=np.interp(v,stations,[1.3,3.3,3.6,3.1,2.8,1.7])
        height=np.interp(v,stations,[1.3,3.3,4.8,3.9,2.4,1.7])
        active=(abs(u)<=radius)&(v>=-5.8)&(v<=6.2)
        profile=np.interp(abs(u)/radius,[0,.68,1],[1,.91,.56])
        surface=np.where(active,76.1+height*profile,75.98)
        wheel=(abs(u)<.5)&(abs(v-2.8)<.9)
        surface=np.where(wheel,np.maximum(surface,79.3+np.sqrt(np.maximum(0,.81-(v-2.8)**2))),surface)
    else:
        dx=x+2.5
        dy=y-49.5
        u,v=dx*cos(.033)-dy*sin(.033),dy*cos(.033)+dx*sin(.033)
        active=(abs(u)<18.7)&(abs(v)<6.81)
        surface=75.7+np.where(active,2.795+.079*v,0.)
    return z-surface,active

def contact(cloud,pointer):
    gaps,_=pad_distance(cloud,pointer)
    return float(gaps.min())
