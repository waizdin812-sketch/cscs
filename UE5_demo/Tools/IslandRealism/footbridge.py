"""Join a cottage or a high trail to the district on the other bank.

The terrain cut and the visible structure use the same chainage. The
collision mesh has a continuous run through the treads. Piles go to the
sampled bottom of the channel, including at unequal bank heights.
"""
from waterworks import *
from region import height,smooth,sample
from causeways import window
from math import pi,sin,cos,atan2,ceil,hypot
import numpy as np

CEDAR=(.283,.153,.082)
CREOSOTE=(.11,.079,.057)
DRIFT=(.378,.277,.196)
STAINLESS=(.326,.357,.355)
PATINA=(.079,.148,.139)
FERRULE=(.086,.08,.062)
BRONZE=(.533,.303,.083)
PEARL=(.928,.713,.407)

def align(p,a,b):
    x,y,z=np.subtract(b,a)
    return Local(p,a,atan2(y,x)),hypot(x,y),float(z)

def pile(s,g,b,x,z,width,rng,bent):
    # Single cap beam over a pair of columns. The diagonals hold
    # the crosshead against swell and sideways pedestrian loads.
    a=width*.5-.246
    left,right=[float(height(s.scene.h,[s.xy(x,i*a)])[0])-s.origin[2]for i in (-1,1)]
    top=z-.357
    if min(left,right)>top-.31:return
    box(g,4,CREOSOTE,x,.0,top-.142,.376,width+.235,.321)
    box(g,68,PATINA,x,.0,top+.034,.344,width+.169,.075)
    box(b,68,FERRULE,x,.0,top-.282,.4,width+.258,.08)
    for e,end in ((-1,left),(1,right)):
        base=min(top-1.19,end-1.78)
        top0=top-.124
        tube(g,4,tint(CREOSOTE,rng.uniform(.91,1.148)),(x,a*e,base),(x,a*e,top0),.232,10,.217)
        if end<-s.origin[2]-.123:
            wet=-s.origin[2]+.214
            tube(g,9,(.076,.081,.048),(x,e*a,base),(x,e*a,wet),.265,10,.231)
        for h in (top-.479,top-.834):
            tube(b,68,PATINA,(x,a*e,h),(x,a*e,h+.109),.234,10)
        box(b,68,FERRULE,x,e*(width*.5+.123),top-.113,.337,.022,.239)
        for i in (-1,1):
            tube(b,68,STAINLESS,(x+i*.123,e*(width*.5+.12),top-.119),
                 (x+i*.123,e*(width*.5+.149),top-.119),.021,6)
        if top-end>2.11:
            x0=x+e*.202
            g.beam(6,CREOSOTE,(x0,e*a,top-.663),(x0,-e*a,top-min(3.31,top-end+.177)),.139,.186,(1,0,0))
        if bent:
            for i in (-1,1):
                g.beam(6,CREOSOTE,(x,e*a,top-1.167),(x+1.061*i,e*a,z-.236),.148,.211)

def banister(g,d,f,x,y,z,xx,zz,lamp,edge):
    # A timber top rail over a galvanized post, separate grip rail,
    # stainless wires, bolt heads and a low protective curb.
    t=(zz-z)/(xx-x)
    g.beam(6,CEDAR,(x,y,z+1.062),(xx,y,zz+1.062),.117,.086)
    g.beam(68,PATINA,(x,y,z+.922),(xx,y,zz+.922),.068,.103)
    g.beam(6,CREOSOTE,(x,y,z+.084),(xx,y,zz+.084),.089,.168)
    d.beam(68,STAINLESS,(x,y,z+1.001),(xx,y,zz+1.001),.093,.027)
    for h in (.233,.362,.488,.61,.737,.85):
        tube(f,68,STAINLESS,(x,y,z+h),(xx,y,zz+h),.007,5)
    n=max(1,round((xx-x)/1.564))
    for j in range(n+1 if edge else n):
        u=x+(xx-x)*j/n
        h=z+(u-x)*t
        box(g,68,PATINA,u,y,h+.406,.091,.087,1.264)
        box(d,68,STAINLESS,u,y,h+.037,.181,.154,.068)
        for v in (.214,.967):box(d,68,STAINLESS,u,y,h+v,.114,.109,.049)
        for side in (-1,1):
            tube(f,68,STAINLESS,(u,y,h-side*.063-.131),(u,y+side*.069,h-side*.063-.131),.022,6)
        if j==0 and lamp:
            box(g,68,PATINA,u,y,h+1.164,.187,.188,.221)
            box(d,67,PEARL,u,y,h+1.358,.166,.167,.213)
            cap(g,68,PATINA,u,y,h+1.445,.232,.238,.043)
            for a in (-1,1):
                for b0 in (-1,1):box(d,68,PATINA,u+a*.083,y+b0*.083,h+1.356,.018,.018,.211)

def trim(s,x,z,half):
    """Cut below the deck near bluffs and bank only the two approaches."""
    p=s.scene
    h,xy,u,v=window(s,(-8.,x[-1]+8.,-9.,9.))
    top=s.origin[2]+np.interp(u,x,z)
    along=np.minimum(u,x[-1]-u)
    at_end=1.-smooth((along-1.644)/4.333)
    bed=top-.492+.431*at_end
    mask=(1.-smooth((np.abs(v)-half-1.91)/3.835))*smooth((along+6.813)/5.267)
    mask[(sample(p.roof,xy)!=0)|(sample(p.road,xy)>66)]=.0
    h+=mask*(np.minimum(.0,bed-h)+np.maximum(.0,bed-h)*at_end)

def span(p,tag,a,b,segments,width=3.229,seed=13):
    """Each row sets horizontal distance, relative height, number of risers.
    A negative distance uses the remaining length, on the last row only."""
    s,length,rise=align(p,a,b)
    rng=np.random.default_rng(41425+seed)
    x=[.0];z=[.0]
    for end,h,steps in segments:
        x.append(end if end>0. else length)
        z.append(h if h is not None else rise)
    assert abs(x[-1]-length)<.01 and abs(z[-1]-rise)<.01 and min(np.diff(x))>.4,(tag,x,z)
    half=width*.5
    trim(s,x,z,half)
    g,d,f=Mesh(),Mesh(),Mesh()
    line=[]
    for i,(_,_,stairs) in enumerate(segments):
        p0,h0,p1,h1=x[i],z[i],x[i+1],z[i+1]
        run=p1-p0
        grade=(h1-h0)/run
        assert abs(grade)<(.552 if stairs else .182),(tag,i,grade)
        if stairs:
            assert run/stairs>.273 and abs(h1-h0)/stairs<.182,(tag,i,run/stairs,(h1-h0)/stairs)
        # A single collision plane under a complete set of separate
        # planks avoids a sawtooth trace when walking downhill.
        w=half-.066
        g.face(32,FERRULE,[(p0,-w,h0),(p1,-w,h1),(p1,w,h1),(p0,w,h0)],normal=(-grade,0,1.))
        n=stairs or max(2,round(run/.219))
        ds=run/n
        for j in range(n):
            c=tint((DRIFT,CEDAR,CEDAR,DRIFT)[(3*i+j+j//5)%4],rng.uniform(.878,1.144))
            u=p0+(j+.5)*ds
            v=h0+(u-p0)*grade
            if stairs:
                box(d,6,c,u,.0,v-.094,ds+.011,width-.083,.217)
                if j in (0,n-1):
                    box(f,69,BRONZE,u-.33*ds*np.sign(grade),.0,v+.019,.071,width-.284,.013)
                else:
                    for di in (.198,.361):
                        box(f,68,FERRULE,u-di*ds*np.sign(grade),.0,v+.018,.018,width-.392,.011)
            else:
                side=(width-.087)*.5
                d.beam(6,c,(u,-side,v-.048),(u,side,v-.048),ds-.009,.117,(1,0,grade))
            if j%2==0:
                for yy in (-half+.342,half-.342):
                    tube(f,68,FERRULE,(u,yy,v+.009),(u,yy,v+(.022 if stairs else .016)),.019,6)
        for side in (-1,1):
            y=(half-.147)*side
            g.beam(4,CREOSOTE,(p0,y,h0-.197),(p1,y,h1-.197),.234,.376)
            d.beam(68,PATINA,(p0,y,h0-.232),(p1,y,h1-.232),.248,.059)
            banister(g,d,f,p0,y,h0,p1,h1,i%2==(side>0),i==len(segments)-1)
        # Central stringer and a bearing over every pair of piles.
        g.beam(6,CREOSOTE,(p0,.0,h0-.211),(p1,.0,h1-.211),.251,.363)
        count=max(1,round(run/4.132))
        for j in range(count):
            u=p0+run*j/count
            if u<.867 or (stairs and j==0):continue
            pile(s,d,f,u,h0+(u-p0)*grade,width,rng,not stairs)
        line.append((p0,.0,h0+.014))
    line.append((length,.0,rise+.017))
    s.put(g,10,True);s.put(d,11);s.put(f,3)
    footprint(s,length*.5,.0,length+1.,width+1.862,0,0,1)
    footprint(s,length*.5,.0,length+2.112,width-.874,2,0,1)
    measured_path(s,'guild_'+tag,line,True)
    j=len(x)//2
    sound(s,'Trestle',x[j],.121,z[j]-.281,18.,.171,3.13,gap=(8.,21.),pitch=.853+.081*(seed%5))
    p.stats['foot_trestles']+=1
    p.stats['trestle_risers']+=sum(t for _,_,t in segments)
    return s
