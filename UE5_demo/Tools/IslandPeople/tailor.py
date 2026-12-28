"""A fitted wardrobe, built in each installed resident's own bind pose.

The face and hands stay on the resident material. Every other cut has separate
panel UVs and its own skin. Centimetres here, physical metres in the weave UVs.
"""
import numpy as np
from skeleton import X,Y,Z,norm,axes,unit,pi,sin,cos
import struct

def mix(a,b,t):
    if t<=0:return {a:1.}
    if t>=1:return {b:1.}
    return {a:1-t,b:t}

def ink(col,scale):return tuple(np.array(col)*scale)
def key(joint):return joint if isinstance(joint,dict) else {joint:1.}

class Pattern:
    def __init__(self,low):
        self.low=low
        self.co=[]
        self.tex=[]
        self.js=[]
        self.wt=[]
        self.col=[]
        self.faces=[]
        self.caps=[]

    def point(self,p,b,c,uv):
        i=len(self.co)
        self.co.append(p)
        self.tex.append(uv)
        self.col.append(c)
        bones=key(b)
        self.js.append(list(bones)+[0]*(4-len(bones)))
        self.wt.append(list(bones.values())+[0.]*(4-len(bones)))
        return i

    def face(self,c,pts,j,normal=None):
        start=len(self.co)
        p=np.array(pts)
        if normal is not None and np.dot(normal,np.cross(p[1]-p[0],p[2]-p[0]))<0:
            p=p[::-1]
            if isinstance(j,list):j=j[::-1]
        for k,v in enumerate(p):
            self.point(v,j[k] if isinstance(j,list) else j,c,(v[0]+.52*v[1],v[2]))
            if k>=2:self.faces.append((start,start+k-1,start+k))

    def loft(self,rows,c,n=None,start=True,end=True,profile=None):
        # Each ring is centre, two semi-axis vectors, weights and optionally
        # a darker fabric at seams. U runs around a panel, V down its length.
        n=n or (9 if self.low else 16)
        u=np.mean([norm(row[1]) for row in rows])*2*pi
        v=0.
        for row_i,row in enumerate(rows):
            base=len(self.co)
            p,a,b,j=row[:4]
            if row_i:v+=norm(p-rows[row_i-1][0])
            col=c if len(row)==4 else ink(c,row[4])
            ring=[]
            for k in range(n):
                angle=(k/n)*2*pi
                x,y=cos(angle),sin(angle)
                if profile:x,y=profile(x,y,row_i)
                pos=p+a*x+b*y
                ring.append(pos)
                self.point(pos,j,col,(u*k/n,v))
            if row_i:
                for k in range(n):
                    f=base+k
                    g=base+(k+1)%n
                    self.faces.extend([(f-n,g-n,g),(f-n,g,f)])
            else:first=ring
        if start:self.face(ink(c,.88),first[::-1],rows[0][3])
        if end:self.face(col,ring,rows[-1][3])

    def cord(self,c,p,q,r,b):
        u,v,_=axes(q-p,Y if abs(unit(q-p)[1])<.9 else X).T
        self.loft([(a,u*r,v*r,b) for a in (p,q)],c,6,False,False)

    def arrays(self):
        xyz=np.array(self.co)
        idx=np.array(self.faces)
        va,vb,vc=xyz[idx].transpose(1,0,2)
        raw=np.cross(vb-va,vc-va)
        keep=norm(raw,axis=1)>.0001
        idx=idx[keep]
        normal=np.zeros_like(xyz)
        raw=raw[keep]
        raw/=norm(raw,axis=1)[:,None]
        for k in range(3):np.add.at(normal,idx[:,k],raw)
        N=norm(normal,axis=1)
        normal[N<1e-7]=Z
        normal/=norm(normal,axis=1)[:,None]
        direction=np.cross(normal,Y)
        vertical=norm(direction,axis=1)<1.e-6
        direction[vertical]=np.cross(normal[vertical],Z)
        direction/=norm(direction,axis=1)[:,None]
        v=np.c_[xyz,normal,np.array(self.tex)*.01,direction,np.ones(len(xyz))].astype('<f4')
        col=np.uint8(np.clip(np.array(self.col)[:,::-1]*255+.5,0,255))
        bgra=np.c_[col,np.full(len(col),255,'u1')]
        return (v,np.array(self.js,'u1'),np.array(self.wt,'<f4'),bgra,idx[:,[0,2,1]].astype('<i4'))

def cut(model,style):
    jacket=[(.052,.092,.164),(.139,.142,.151),(.173,.084,.062)][model]
    shirt=[(.736,.795,.838),(.619,.725,.784),(.859,.799,.653)][model]
    knit=[(.114,.283,.257),(.272,.122,.135),(.189,.226,.342)][model]
    trousers=[(.045,.06,.086),(.058,.078,.106),(.108,.107,.095)][style]
    return [jacket,shirt,knit][style],shirt,trousers

def trousers(g,p,m,style,col):
    shoe=[(.032,.028,.029),(.033,.046,.061),(.092,.079,.063)][style]
    h=p[0,2]
    # Finish the trousers inside the two pelvis-bound rings of the top.
    # A separate belt under the shirt used to cut through the moving hem.
    # Keep the seat attached to the pelvis when either thigh lifts.
    g.loft([(np.array([0.,p[0,1]+offset,h+delta]),X*rx,Y*ry,0) for
            delta,rx,ry,offset in [(-8.34,12.63,7.7,-1),(-6.83,15.41,10.43,-.8),
                              (-1.2,17.,12.28,-.83),(1.61,15.53,10.988,0),(3.97,14.42,10.15,0)]],col)
    for side,hip in ((-1,3),(1,9)):
        knee,ank=hip+1,hip+2
        H,K,A=p[[hip,knee,ank]]
        def pt(t):
            return H+(K-H)*t if t<1 else K+(A-K)*(t-1)
        rings=[]
        # Ring order is low to high. Extra ease above the knee is gathered
        # under the crease, not a sharp tube pivot.
        profile=[(2.122,5.43,5.711),(2.074,5.77,6.078),(2.01,5.391,5.77),
                 (1.823,5.738,6.42),(1.451,6.55,7.07),(1.186,5.83,6.496),
                 (1.087,6.01,6.74),(1.016,6.193,7.53),(.923,6.367,7.439),
                 (.816,6.72,7.17),(.532,7.596,8.54),(.231,8.606,9.433),
                 (.054,8.941,9.71),(-.104,8.22,8.637)]
        for t,w,d in profile:
            joint=mix(hip,knee,(t-.815)/.346) if t>.24 else mix(0,hip,(t+.088)/.341)
            rings.append((pt(t)-Y*(.661 if 1.2<t<1.71 else 0),X*w,Y*d,joint))
        g.loft(rings,col,n=8 if g.low else 13)
        # The ankle opening overlaps the trouser hem. Welt, sole, heel and
        # the leather upper share one asymmetric toe last.
        centre=A.copy()
        centre[2]=0
        toe=lambda x,y,j:(x*(1.-.102*y-.201*y**4)-side*.164*max(y,0),y)
        def boot(rows,color):
            g.loft([(centre+Y*y+Z*z,X*w,Y*d,ank) for z,y,w,d in rows],color,
                   10 if g.low else 18,profile=toe)
        boot([(0,5.41,5.37,12.435),(.67,5.64,5.694,12.724),(1.6,5.591,5.74,12.696)],(.022,.024,.03))
        boot([(1.171,5.68,5.64,12.601),(3.1,5.622,5.61,12.177),(4.72,5.51,5.404,11.16),
              (6.67,2.419,4.996,8.058),(9.227,-.17,4.527,5.61),(A[2]+3.2,-.147,4.286,4.968)],shoe)
        if not g.low:
            for k in range(4):
                a=centre+[0,9.798-k*1.336,6.093+k*.633]
                g.cord(ink(shoe,2.28),a-X*2.281,a+X*2.281,.143,ank)

def sleeves(g,p,m,sty,coat,shirt):
    for side,arm in ((-1,6),(1,12)):
        S,E,W=p[[arm,arm+1,arm+2]]
        u,v,t=axes(W-S,Y).T
        def point(b):
            return S+(E-S)*b if b<1 else E+(W-E)*(b-1)
        rows=[]
        for s,a,d in [(-.181,3.75,4.412),(-.039,6.58,6.769),(.14,6.655,6.771),(.36,6.122,6.21),
                    (.681,5.39,5.382),(.884,5.048,5.083),(.973,5.61,5.914),
                    (1.072,5.519,5.694),(1.186,5.1,5.246),(1.466,4.78,4.679),
                    (1.685,4.408,4.337),(1.781,4.667,4.518),(1.849,4.047,4.09)]:
            joint=mix(16,arm,(s+.169)/.51) if s<.49 else mix(arm,arm+1,(s-.826)/.321)
            ease=1. if sty!=1 else .947
            rows.append((point(s),u*a*ease,v*d*ease,joint))
        g.loft(rows,coat,9 if g.low else 14)
        b=arm+1
        def band(first,last,w,c):
            g.loft([(point(s),u*w,v*w*.975,b) for s in (first,last)],c,n=9 if g.low else 14)
        band(1.801,1.937,4.343,ink(coat,.84 if sty<2 else .693))
        band(1.922,2.019,3.815,shirt if sty!=2 else ink(coat,.72))
        if not g.low:
            # Bound placket terminating in a single stud.
            a=point(1.96)+u*3.819
            g.cord(ink(shirt,.61),a-u*.123,a+u*.106,.351,b)

def jacket(g,p,m,sty,coat,shirt):
    hip,shoulder,throat=p[0,2],p[6,2],p[2,2]
    sy=p[6,1]
    ease=[.87,.243,.52][sty]
    outline=[(hip+2.,16.54+ease,11.89+ease,p[0,1]),
             (hip+4.,16.47+ease,11.51+ease,p[0,1]),
             (hip+7.,15.48+ease,11.03+ease,-1.78),
             (hip+11.4,14.13+ease,10.44+ease,-1.467),
             (hip+17.4,13.89+ease,10.49+ease,-.957),
             (shoulder-17.48,15.78+ease,11.63+ease,-.55),
             (shoulder-11.17,16.572+ease,12.753+ease,.093),
             (shoulder-6.32,16.811+ease,12.144+ease,.094),
             (shoulder-.73,16.24+ease,10.84+ease,-1.41),
             (shoulder+2.742,15.846,9.13,-2.09),
             (shoulder+4.653,11.246,7.295,sy),
             (shoulder+6.021,6.098,6.38,p[17,1])]
    def control(z):
        if z<=hip+4:return 0
        if z<hip+7:return mix(0,1,(z-hip-4)*(5./36.))
        if z<hip+14:return mix(0,1,(z-hip-2)/12)
        if z<shoulder-11:return mix(1,15,(z-hip-14)/(shoulder-hip-25))
        return mix(15,16,(z-shoulder+11)/10)
    rows=[(np.array([0,y,h]),X*rx,Y*ry,control(h)) for h,rx,ry,y in outline]
    g.loft(rows,coat,n=16 if g.low else 28)
    # The collar closes under the head on both LODs. The neck remains
    # hidden inside the turned-up lip even if the original skin is cropped.
    neck=shirt if sty!=2 else ink(coat,.782)
    g.loft([(np.array([0,p[17,1]*(1.-a)+p[2,1]*a,z]),X*rx,Y*ry,mix(16,17,a)) for
            z,a,rx,ry in [(shoulder+3.36,0,7.654,7.83),(shoulder+5.87,.18,6.342,6.568),
                          (throat-4.26,.55,6.07,5.998),(throat-2.38,.89,5.246,5.39)]],neck)
    levels,rx,ry,cy=map(np.array,zip(*outline))
    def panel(col,q,dh):
        pts=[]
        joints=[]
        for x,h in q:
            z=shoulder+h
            w=np.interp(z,levels,rx)
            y=np.interp(z,levels,cy)+np.interp(z,levels,ry)*np.sqrt(max(.01,1-(x/w)**2))
            pts.append([x,y+dh,z])
            joints.append(control(z))
        g.face(col,pts,joints,Y)
    def strip(c,L,R,d):
        for i in range(len(L)-1):panel(c,[L[i],R[i],R[i+1],L[i+1]],d)
    def match(points,d):return [(x*d,y) for x,y in points]
    if sty!=2:
        for s in (-1,1):
            # A shirt inset followed by the lapel roll, notch and folded tip.
            centre=[(0,h) for h in (5.6,2.,-.74,-5.62,-10.87,-16.75,-22.24)]
            edge=match([(5.8,5.6),(6.17,2.),(6.12,-.74),(5.16,-5.62),
                        (3.96,-10.87),(1.91,-16.75),(.12,-22.24)],s)
            if sty==0:
                strip(shirt,centre,edge,.31)
                strip(ink(coat,1.421),edge,match([(8.86,4.18),(9.67,2.),(7.36,-.241),
                     (9.243,-4.23),(6.88,-10.092),(3.25,-16.53),(.32,-22.69)],s),.91)
            strip(ink(shirt,.817),
                  match([(1.124,4.9),(1.38,1.97),(2.62,-.86),(3.788,-3.86)],s),
                  match([(6.076,5.4),(6.374,2.29),(5.627,-1.46),(3.905,-3.89)],s),1.282)
            if not g.low and sty==0:
                panel(ink(coat,1.31),[(s*x,h) for x,h in [(5.17,-27.47),(11.79,-27.031),(11.61,-28.525),(5.4,-29.11)]],1.053)
        if sty==1 and not g.low:
            lev=[1.179,-.865,-6.,-11.,-17.76,-22.91,-28.,-32.7]
            strip(ink(shirt,.848),[(-.866,h) for h in lev],[(.866,h) for h in lev],.21)
            for h in lev[1:-1]:
                panel(ink(shirt,.514),[(.38*cos(k*pi/4),h+.38*sin(k*pi/4)) for k in range(8)],.427)
    if sty!=1:
        # Short woven lanyard, swivel and card case. Place each part in
        # the same curved chest frame so it stays on the shirt when turning.
        cord=[(.078,.316,.323),(.17,.132,.081),(.042,.099,.158)][m]
        for s in (-1,1):
            line=match([(5.7,5.63),(7.52,2.611),(7.113,-.95),(6.144,-6.01),(4.712,-11.19),
                       (2.237,-17.825),(.31,-21.981)],s)
            strip(cord,line,[(x+s*.674,y) for x,y in line],1.433)
        panel((.355,.359,.311),[(-.55,-21.43),(.55,-21.43),(.55,-23.07),(-.55,-23.07)],1.574)
        for c,x0,x1,h0,h1,z in [(cord,-4.13,4.13,-22.73,-28.37,1.47),((.814,.861,.864),-3.843,3.843,-23.25,-28.,1.63),
                (ink(cord,1.86),1.13,3.419,-23.746,-27.1,1.77),(cord,-3.34,.23,-24.89,-25.061,1.79),
                (cord,-3.34,-1.2,-26.22,-26.53,1.805)]:
            panel(c,[(x0,h0),(x1,h0),(x1,h1),(x0,h1)],z)
    if sty==1 and not g.low:
        for k in range(4):
            x0=5.02+k*1.565
            panel(ink(shirt,.918),[(x0,-10.6),(x0+1.566,-10.6),(x0+1.497,-17.69),
                                  (x0,-17.93)],.266)
            panel(ink(shirt,.749),[(x0,-10.45),(x0+1.566,-10.45),
                                  (x0+1.56,-11.034),(x0,-11.034)],.362)

def glasses(g,p,m):
    z=[167.23,158.42,150.391][m]
    y=[7.19,7.12,5.926][m]
    rim=(.037,.041,.048)
    for side in (-1,1):
        def pt(a):
            u=cos(a)
            v=sin(a)
            return np.array([side*(3.154+2.576*np.sign(u)*abs(u)**.764),
                             y+.638-.533*u,z+1.711*np.sign(v)*abs(v)**.818])
        for i in range(14):
            g.cord(rim,pt(i*pi/7.),pt((i+1)*pi/7.),.132,2)
        high=np.array([side*7.166,1.,z+.183])
        g.cord(rim,pt(0),high,.126,2)
        g.cord(rim,high,high-Y*4.97-Z*.386,.129,2)
    a=np.array([0,y+1.331,z+.592])
    g.cord(rim,a-X*.72,a+X*.72,.147,2)

def fit(p,m,sty,level):
    g=Pattern(level)
    coat,shirt,pants=cut(m,sty)
    trousers(g,p,m,sty,pants)
    sleeves(g,p,m,sty,coat,shirt)
    jacket(g,p,m,sty,coat,shirt)
    if not level and (sty==m or (sty==0 and m==2)):glasses(g,p,m)
    v,j,w,c,ids=g.arrays()
    assert np.isfinite(v).all() and v.shape[1]==12 and len(v)<65000
    assert np.allclose(w.sum(axis=1),1.) and np.min(w)>=0 and np.max(j)<52
    assert np.min(v[:,2])==0 and ids.max()<len(v) and ids.size<300000
    return v,j,w,c,ids
